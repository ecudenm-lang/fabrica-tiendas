// conta-sync: gasto diario POR CAMPAÑA de todas las cuentas que ve el usuario del sistema
// «Contabilidad» (token ads_read, CONTA_META_TOKEN) → conta_cuentas + conta_campanas + conta_gasto.
// La tienda sale de la URL: cada campaña toma el dominio más repetido en los enlaces de sus anuncios,
// así una cuenta con varias tiendas se reparte sola (01-oct). Si una campaña no tiene enlace legible,
// manda el tramo por fecha de la cuenta (conta_tramos) y luego la tienda de la cuenta.
//
// POST { dias?: 3 }                      re-lee los últimos N días (por defecto 3: Meta ajusta atribución)
// POST { desde: "2026-01-01", hasta: "2026-01-31" }   rango fijo (backfill)
// POST { cuentas: ["1234567890123456"] }  limita a esas cuentas
// POST { solo_tiendas: true }             no lee gasto: solo busca la tienda de campañas pendientes
// POST { sin_tiendas: true }             lee gasto sin buscar tiendas (backfill: el edge corta a los 150 s)
// Las cuentas con excluida = true no se leen.
// Cabecera x-sync-secret = CONTA_SYNC_SECRET.
//
// Cuenta nueva sin tienda: se busca el dominio más repetido en los enlaces de sus anuncios
// (se reintenta a los 7 días si no sale). tienda_manual en conta_cuentas manda sobre lo detectado.

const G = "https://graph.facebook.com/v21.0/";
const TOKEN = Deno.env.get("CONTA_META_TOKEN")!;
const SECRET = Deno.env.get("CONTA_SYNC_SECRET")!;
const SB = Deno.env.get("SUPABASE_URL")!;
const SR = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;

type Obj = Record<string, any>;

async function graph(path: string, params: Obj = {}): Promise<Obj> {
  const u = new URL(path.startsWith("http") ? path : G + path);
  if (!path.startsWith("http")) {
    for (const [k, v] of Object.entries(params)) u.searchParams.set(k, typeof v === "string" ? v : JSON.stringify(v));
    u.searchParams.set("access_token", TOKEN);
  }
  for (let i = 0; ; i++) {
    const d = await (await fetch(u)).json();
    if (!d.error) return d;
    const code = d.error.code;
    // 1/2/4 = transitorio, 17/80004 = cupo: esperar y reintentar con techo
    if (i < 3 && [1, 2, 4, 17, 80004].includes(code)) {
      await new Promise((ok) => setTimeout(ok, 4000 * (i + 1)));
      continue;
    }
    throw new Error(`Graph ${path.split("?")[0].replace(G, "")}: (${code}) ${d.error.message}`);
  }
}

async function todas(path: string, params: Obj = {}): Promise<Obj[]> {
  let d = await graph(path, params);
  const out: Obj[] = [...(d.data || [])];
  while (d.paging?.next) {
    d = await graph(d.paging.next);
    out.push(...(d.data || []));
  }
  return out;
}

async function sb(method: string, path: string, body?: unknown, prefer = "") {
  const r = await fetch(`${SB}/rest/v1/${path}`, {
    method,
    headers: {
      apikey: SR,
      Authorization: `Bearer ${SR}`,
      "Content-Type": "application/json",
      ...(prefer ? { Prefer: prefer } : {}),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const t = await r.text();
  if (!r.ok) throw new Error(`Supabase ${method} ${path.split("?")[0]}: ${r.status} ${t.slice(0, 300)}`);
  return t ? JSON.parse(t) : null;
}

async function upsert(tabla: string, filas: Obj[], clave: string) {
  for (let i = 0; i < filas.length; i += 500) {
    await sb("POST", `${tabla}?on_conflict=${clave}`, filas.slice(i, i + 500), "resolution=merge-duplicates,return=minimal");
  }
}

function hoyEn(zona: string): string {
  try {
    return new Intl.DateTimeFormat("en-CA", { timeZone: zona }).format(new Date());
  } catch {
    return new Date().toISOString().slice(0, 10);
  }
}

function menosDias(fecha: string, n: number): string {
  const d = new Date(fecha + "T12:00:00Z");
  d.setUTCDate(d.getUTCDate() - n);
  return d.toISOString().slice(0, 10);
}

// una sola familia de «compra» por fila, para no contar dos veces
const COMPRA = ["omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase"];
function accion(lista: Obj[] | undefined): number {
  if (!lista) return 0;
  for (const t of COMPRA) {
    const a = lista.find((x) => x.action_type === t);
    if (a) return Number(a.value) || 0;
  }
  return 0;
}

const CLAVES_LINK = new Set(["link", "website_url", "link_url", "object_url"]);
function enlaces(o: unknown, out: string[] = []): string[] {
  if (Array.isArray(o)) o.forEach((x) => enlaces(x, out));
  else if (o && typeof o === "object") {
    for (const [k, v] of Object.entries(o as Obj)) {
      if (CLAVES_LINK.has(k) && typeof v === "string" && v.startsWith("http")) out.push(v);
      else enlaces(v, out);
    }
  }
  return out;
}
function dominio(u: string): string | null {
  try {
    const h = new URL(u).hostname.toLowerCase().replace(/^www\./, "");
    return /facebook|fb\.me|fb\.com|instagram|fbcdn|messenger/.test(h) ? null : h;
  } catch {
    return null;
  }
}

const CAMPOS_ENLACE =
  "creative{link_url,object_url,object_story_spec{link_data{link,call_to_action{value{link}},child_attachments{link}},video_data{call_to_action{value{link}}}},asset_feed_spec{link_urls{website_url}}}";

// dominio más repetido entre los anuncios de la campaña (también los archivados)
async function tiendaDeCampana(cid: string): Promise<{ tienda: string | null; n: number }> {
  const ads = await graph(`${cid}/ads`, {
    fields: CAMPOS_ENLACE,
    effective_status: ["ACTIVE", "PAUSED", "ARCHIVED", "CAMPAIGN_PAUSED", "ADSET_PAUSED", "DISAPPROVED", "WITH_ISSUES", "IN_PROCESS", "PENDING_REVIEW"],
    limit: "25",
  });
  const cuenta: Record<string, number> = {};
  let n = 0;
  for (const a of ads.data || []) {
    const ds = new Set(enlaces(a.creative).map(dominio).filter(Boolean) as string[]);
    if (ds.size) n++;
    for (const d of ds) cuenta[d] = (cuenta[d] || 0) + 1;
  }
  return { tienda: Object.entries(cuenta).sort((a, b) => b[1] - a[1])[0]?.[0] ?? null, n };
}

async function tiendaDeCuenta(act: string): Promise<string | null> {
  const ads = await graph(`${act}/ads`, {
    // solo los campos de enlace: el creativo completo pesa y se come la CPU del edge (546)
    fields: "creative{link_url,object_story_spec{link_data{link,call_to_action{value{link}},child_attachments{link}},video_data{call_to_action{value{link}}}},asset_feed_spec{link_urls{website_url}}}",
    limit: "40",
  });
  const n: Record<string, number> = {};
  for (const a of ads.data || []) {
    for (const d of new Set(enlaces(a.creative).map(dominio).filter(Boolean) as string[])) n[d] = (n[d] || 0) + 1;
  }
  return Object.entries(n).sort((a, b) => b[1] - a[1])[0]?.[0] ?? null;
}

async function sync(body: Obj) {
  const det: Obj = { cuentas: {} };
  const cuentas = await todas("me/adaccounts", { fields: "account_id,name,currency,timezone_name", limit: "200" });
  await upsert("conta_cuentas", cuentas.map((c) => ({
    id: c.account_id, nombre: c.name, moneda: c.currency, zona: c.timezone_name, visto_en: new Date().toISOString(),
  })), "id");

  const filtro: string[] | undefined = body.cuentas;
  const fuera = new Set(((await sb("GET", "conta_cuentas?select=id&excluida=is.true")) as Obj[]).map((x) => x.id));
  for (const c of cuentas) {
    if (body.solo_tiendas) break;
    if (filtro && !filtro.includes(c.account_id)) continue;
    if (fuera.has(c.account_id)) continue;
    const hasta = body.hasta || hoyEn(c.timezone_name);
    const desde = body.desde || menosDias(hasta, Number(body.dias ?? 3));
    const act = "act_" + c.account_id;
    try {
      const filas = await todas(`${act}/insights`, {
        level: "campaign",
        time_increment: "1",
        time_range: { since: desde, until: hasta },
        fields: "campaign_id,campaign_name,spend,impressions,clicks,actions,action_values",
        limit: "500",
      });
      const camps = new Map<string, string>();
      for (const f of filas) camps.set(f.campaign_id, f.campaign_name);
      // solo id/cuenta/nombre: el merge no pisa la tienda ya detectada
      await upsert("conta_campanas", [...camps].map(([id, nombre]) => ({ id, cuenta_id: c.account_id, nombre })), "id");
      await upsert("conta_gasto", filas.map((f) => ({
        fecha: f.date_start,
        campana_id: f.campaign_id,
        cuenta_id: c.account_id,
        gasto: Number(f.spend) || 0,
        impresiones: Number(f.impressions) || 0,
        clics: Number(f.clicks) || 0,
        compras: accion(f.actions),
        valor_compras: accion(f.action_values),
        actualizado: new Date().toISOString(),
      })), "fecha,campana_id");
      det.cuentas[c.name] = { desde, hasta, filas: filas.length, campanas: camps.size };
    } catch (e) {
      det.cuentas[c.name] = { error: String((e as Error).message) };
    }
  }

  // cuentas sin tienda (nuevas, o miradas hace >7 días sin éxito)
  const hace7 = new Date(Date.now() - 7 * 864e5).toISOString();
  const pend: Obj[] = body.sin_tiendas ? [] : await sb("GET",
    `conta_cuentas?select=id&tienda_auto=is.null&or=(tienda_mirada.is.null,tienda_mirada.lt.${hace7})&limit=10`);
  for (const p of pend) {
    let t: string | null = null;
    try { t = await tiendaDeCuenta("act_" + p.id); } catch (_) { /* sin anuncios o sin acceso: se reintenta */ }
    await sb("PATCH", `conta_cuentas?id=eq.${p.id}`, { tienda_auto: t, tienda_mirada: new Date().toISOString() });
    det.tiendas_nuevas = (det.tiendas_nuevas || 0) + 1;
  }

  // campañas sin tienda (nuevas, o miradas hace >7 días sin éxito), con tope de tiempo por corrida
  const t0 = Date.now();
  const pc: Obj[] = await sb("GET",
    `conta_campanas?select=id&tienda_auto=is.null&or=(tienda_mirada.is.null,tienda_mirada.lt.${hace7})&order=id.desc&limit=300`);
  det.campanas_pendientes = pc.length;
  det.campanas_miradas = 0;
  for (const p of body.sin_tiendas ? [] : pc) {
    if (Date.now() - t0 > 60_000) break;
    let r: { tienda: string | null; n: number } = { tienda: null, n: 0 };
    try { r = await tiendaDeCampana(p.id); } catch (_) { /* borrada o sin acceso: queda el respaldo */ }
    await sb("PATCH", `conta_campanas?id=eq.${p.id}`, { tienda_auto: r.tienda, enlaces: r.n, tienda_mirada: new Date().toISOString() });
    det.campanas_miradas++;
  }
  return det;
}

Deno.serve(async (req) => {
  if (req.headers.get("x-sync-secret") !== SECRET) return new Response("no", { status: 401 });
  const body = await req.json().catch(() => ({}));
  const ahora = new Date().toISOString();
  try {
    const det = await sync(body);
    const errores = Object.entries(det.cuentas).filter(([, v]) => (v as Obj).error);
    await sb("PATCH", "conta_status?id=eq.1", {
      ultimo_run: ahora,
      ...(errores.length ? {} : { ultimo_ok: ahora }),
      error: errores.length ? errores.map(([k, v]) => `${k}: ${(v as Obj).error}`).join(" | ") : null,
      detalle: det,
    });
    return Response.json(det);
  } catch (e) {
    const msg = String((e as Error).message);
    await sb("PATCH", "conta_status?id=eq.1", { ultimo_run: ahora, error: msg }).catch(() => {});
    return Response.json({ error: msg }, { status: 500 });
  }
});
