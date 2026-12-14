// bz-sync — Meta Graph API -> Supabase.
// v19 (2-sep): EL FRENTE ES MARCA4 CL. Dos cambios, y el segundo es el que muerde.
//   1) Marca4CL entra en PRODS. Sin su matcher, las 20 filas que ya habia sincronizado
//      la campana 123456789012345678 estaban con product = NULL: existian en el hub pero no
//      pertenecian a ningun frente, asi que ni el motor de 4 etiquetas ni el semaforo ni la
//      ficha de numeros las veian. UK-ADC37 no se toca aqui: sale sola porque esta tabla de
//      cuentas manda y su fila quedo en activa=false.
//   2) `producto` y `nivel_conciencia` YA NO SE PISAN CON NULL. El upsert manda el objeto
//      entero, asi que un campo calculado que sale null BORRA lo que hubiera escrito una
//      persona. Con Marca4 eso era destructivo de verdad: nuestros anuncios se llaman
//      «SD1 AD 16» o «PD3 AD 49», nivel() no reconoce esos prefijos y devuelve null — y el
//      nivel real de SD1 es UNAWARE pese a empezar por SD, o sea que ninguna regex lo
//      acertaria. Lo escrito a mano vale mas que lo adivinado: ahora es el FALLBACK.
// v16: MULTICUENTA. Antes la cuenta estaba hardcodeada en una constante y solo se
// sincronizaba campana1, asi que la cuenta nueva del ajo UK (UK-ADC37) era invisible para el
// hub: sin motor de 4 etiquetas, sin semaforo y sin bitacora. Ahora las cuentas salen de la
// tabla `bz_cuentas` donde activa = true, de modo que anadir otra en el futuro es una fila
// y no un deploy. Cada fila que se escribe lleva su `account_id`, o los dos frentes se
// mezclan y el historico de campana1 contamina la lectura del test nuevo.
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPA_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const FALLBACK_ACCOUNTS = ["123456789012345"]; // si la tabla estuviera vacia (PANDA 7, Marca1, desde 08-oct)
const PANDA7 = "123456789012345";
const GV = "v20.0";

// OJO: dos frentes UK distintos — AjoUK (Aged Garlic, presión) y CanelaUK (Ceylon, azúcar).
const PRODS: { key: string; match: string[]; bep: number | null }[] = [
  // EL FRENTE VIVO desde el 08-oct: Marca1 (ajo envejecido) en PANDA 7. El producto sale del PAIS de la
  // campaña («ONE CBO | MX», «Marca1 · ZOMBIE · MX», «CBO | IMITACIÓN | CL»…), ver prodDe(). Sin BEP hasta tener COGS.
  { key: "Marca1MX", match: [], bep: null },
  { key: "Marca1CL", match: [], bep: null },
  { key: "Marca1USA", match: [], bep: null },
  { key: "Marca1ESP", match: [], bep: null },
  { key: "Marca1PR", match: [], bep: null },
  { key: "Marca1ALL", match: [], bep: null },
  // EL FRENTE VIVO. bep 1.30 = 1 / margen 0,770, el del escenario de SUSCRIPCION, que es
  // lo que esta pasando (los 4 pedidos del 1-sep llevan selling_plan). Meta solo cuenta el
  // PRIMER cobro, asi que este es el breakeven contra el que se lee SU panel.
  { key: "Marca4CL", match: ["marca4", "vision pure"], bep: 1.30 },
  // Lo de abajo es historico y esta archivado. Se conservan los matchers a proposito: si
  // una campana vieja volviera a gastar, es mejor que la fila salga etiquetada y archivada
  // que suelta sin frente.
  { key: "AjoUK", match: ["bz uk", "garlic", "ajo uk"], bep: null },
  { key: "CanelaUK", match: ["marca3 uk", "canela uk", "megan keller"], bep: null },
  { key: "CanelaCL", match: ["canela chile", "imit marca3"], bep: null },
  { key: "Spain", match: ["canela spain"], bep: 1.44 },
  { key: "Mexico", match: ["canela mexico", "canela mex", "marca3 mx", "natives mx"], bep: 1.37 },
  { key: "UsaLatino", match: ["canela usa"], bep: 1.46 },
];

function num(v: any) { if (v == null) return null; const n = parseFloat(String(v).replace(/,/g, "")); return isNaN(n) ? null : n; }
function intOr(v: any, d: any = null) { const n = num(v); return n == null ? d : Math.round(n); }

function actVal(arr: any, types: string[]) {
  if (!Array.isArray(arr)) return null;
  for (const t of types) {
    const f = arr.find((a: any) => a.action_type === t);
    if (f) { const v = f.value ?? f["7d_click"] ?? f["1d_view"]; if (v != null) return num(v); }
  }
  return null;
}
// valor de una ventana específica ('7d_click' | '1d_view')
function actWin(arr: any, types: string[], win: string) {
  if (!Array.isArray(arr)) return null;
  for (const t of types) {
    const f = arr.find((a: any) => a.action_type === t);
    if (f && f[win] != null) return num(f[win]);
  }
  return null;
}
function firstVal(arr: any) { return Array.isArray(arr) && arr[0] ? num(arr[0].value) : null; }

function prodDe(campaignName: string, account?: string) {
  const v = (campaignName || "").toLowerCase();
  if (account === PANDA7) {
    // el país va al final del nombre de la campaña; sin país, México (el mercado vivo)
    const pais = v.match(/(?:^|[\s|·\-])(mx|cl|usa|esp|pr|all)\s*(?:-\s*copia)?\s*$/);
    const key = "Marca1" + (pais ? pais[1].toUpperCase() : "MX");
    return PRODS.find((p) => p.key === key) || PRODS[0];
  }
  return PRODS.find((p) => p.match.some((m) => v.includes(m))) || null;
}
// «BATCH #78 | EXT AJO | PIZARRA | …» o «22/09 - Batch#206 - …» → número + concepto (lo que va tras el primer «|»)
function batchDe(adset: string | null | undefined) {
  const s = adset || "";
  // «BATCH #78 | …», «BATCH CL 3 | …» (numeración propia de Chile) o el adset-anuncio de la Zombie «VT_B58-PRODUCT_…»
  const m = s.match(/batch\s*(?:cl\s*)?#?\s*(\d{1,4})/i) || s.match(/^VT_?B(\d{1,4})(?:[-_ ]|$)/i);
  if (!m) return null;
  const concepto = (s.split("|").slice(1).join("|").trim() || s).slice(0, 300);
  return { n: Number(m[1]), concepto };
}
// nivel escrito en palabras en el adset o el anuncio («P5 MOST AWARE», «Problem Aware»)
function nivelTxt(...nombres: (string | null | undefined)[]): string | null {
  for (const nm of nombres) {
    const v = (nm || "").toLowerCase();
    const w = (x: string) => new RegExp("(?:^|[^a-z])" + x + "(?:[^a-z]|$)").test(v);
    if (/most[\s_-]*aware/.test(v)) return "MA";
    if (w("unaware")) return "U";
    if (w("problem")) return "PR";
    if (w("solution")) return "SO";
    if (w("product")) return "PD";
  }
  return null;
}

function nivel(nm: string): string | null {
  const m = (nm || "").trim().toUpperCase();
  const b = m.match(/^BATCH\d+-(U|PR|SO|PD|MA)-/);
  if (b) return b[1];
  if (/^U\d/.test(m)) return "U";
  if (/^PR\d/.test(m)) return "PR";
  if (/^SO\d/.test(m)) return "SO";
  if (/^AN[_\-\d]/.test(m)) return "MA";
  return null;
}

function extractLink(cr: any): string | null {
  if (!cr) return null;
  const oss = cr.object_story_spec || {};
  for (const k of ["video_data", "link_data", "template_data"]) {
    const d = oss[k] || {};
    const cta = (d.call_to_action || {}).value || {};
    if (cta.link) return cta.link;
    if (d.link) return d.link;
  }
  return cr.link_url || null;
}
function normPath(u: string): string { let m = u.replace(/^https?:\/\/[^/]+/, ""); m = m.replace(/[?#].*$/, ""); return m || u; }
function extractSrc(body: string | null): string | null {
  if (!body) return null;
  const m = body.match(/src=\"([^\"]+)\"/);
  return m ? m[1].replace(/&amp;/g, "&") : null;
}
const ISO = /^\d{4}-\d{2}-\d{2}$/;
const AW = encodeURIComponent(JSON.stringify(["7d_click", "1d_view"]));

Deno.serve(async (req) => {
  const sb = createClient(SUPA_URL, SERVICE);
  const secret = req.headers.get("x-sync-secret") || "";
  const { data: sec } = await sb.from("bz_secrets").select("value").eq("key", "sync_secret").single();
  if (!sec || secret !== sec.value) return new Response("unauthorized", { status: 401 });

  let body: any = {};
  try { body = await req.json(); } catch (_) {}

  if (body.set_token) {
    await sb.from("bz_secrets").upsert({ key: "meta_token", value: String(body.set_token), updated_at: new Date().toISOString() });
    return new Response(JSON.stringify({ ok: true, stored: "meta_token" }), { headers: { "Content-Type": "application/json" } });
  }

  const { data: tok } = await sb.from("bz_secrets").select("value").eq("key", "meta_token").single();
  if (!tok) return new Response(JSON.stringify({ error: "no meta_token stored" }), { status: 400, headers: { "Content-Type": "application/json" } });
  const TOKEN = tok.value;

  // Las cuentas salen de la tabla. `body.account` permite forzar una sola, util para
  // resincronizar una sin tocar la otra.
  let ACCOUNTS: string[] = FALLBACK_ACCOUNTS;
  try {
    const { data: cu } = await sb.from("bz_cuentas").select("account_id").eq("activa", true);
    if (cu && cu.length) ACCOUNTS = cu.map((c: any) => String(c.account_id));
  } catch (_) {}
  if (body.account) ACCOUNTS = [String(body.account)];

  const today = new Date();
  let since: string, until: string, backfill = false;
  if (ISO.test(body.since || "") && ISO.test(body.until || "")) {
    since = body.since; until = body.until; backfill = true;
  } else {
    const days = Math.min(Math.max(Number(body.days) || 4, 1), 14);
    until = today.toISOString().slice(0, 10);
    since = new Date(today.getTime() - days * 86400000).toISOString().slice(0, 10);
  }
  const { data: rd } = await sb.from("bz_status").select("value").eq("key", "reset_date").single();
  if (rd && rd.value && ISO.test(rd.value) && since < rd.value) since = rd.value;

  const fields = ["ad_id", "ad_name", "campaign_id", "campaign_name", "adset_id", "adset_name", "spend",
    "purchase_roas", "actions", "action_values", "impressions", "ctr", "cpc", "cpm", "frequency", "reach", "clicks",
    "video_thruplay_watched_actions", "video_p25_watched_actions", "video_p50_watched_actions",
    "video_p75_watched_actions", "video_p100_watched_actions", "video_play_actions"].join(",");

  // Lo que YA hay escrito en el registro, para no pisarlo con un null calculado.
  const PREV: Record<string, { producto: string | null; nivel: string | null }> = {};
  try {
    const { data: pr } = await sb.from("bz_creative_registry").select("ad_id,producto,nivel_conciencia,batch,batch_id").limit(5000);
    for (const r of (pr || [])) PREV[r.ad_id] = { producto: r.producto ?? null, nivel: r.nivel_conciencia ?? null, batch: r.batch ?? null, batch_id: r.batch_id ?? null } as any;
  } catch (_) {}

  const perf: any[] = []; const reg: any[] = [];
  const BATCHES = new Map<string, any>();   // «cuenta|número» → ficha mínima del batch (se crea si falta)
  const porCuenta: Record<string, number> = {};
  let campUp = 0, demoUp = 0;

  try {
    // ═══ POR CADA CUENTA ═══════════════════════════════════════════════════════
    for (const ACCOUNT of ACCOUNTS) {
      let filasCuenta = 0;
      let url = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/insights?level=ad&time_increment=1&limit=300`
        + `&time_range=${encodeURIComponent(JSON.stringify({ since, until }))}`
        + `&action_attribution_windows=${AW}`
        + `&fields=${fields}&access_token=${encodeURIComponent(TOKEN)}`;
      let pages = 0;

      while (url && pages < 40) {
        const r = await fetch(url); const j = await r.json();
        if (j.error) {
          await sb.from("bz_status").upsert([
            { key: "last_sync_ok", value: "false", updated_at: new Date().toISOString() },
            { key: "last_error", value: `${new Date().toISOString()} | act_${ACCOUNT} meta ${j.error.code}: ${j.error.message}`.slice(0, 800), updated_at: new Date().toISOString() },
          ]);
          return new Response(JSON.stringify({ account: ACCOUNT, meta_error: j.error }), { status: 502, headers: { "Content-Type": "application/json" } });
        }
        for (const e of (j.data || [])) {
          const dt = e.date_start;
          const cm = prodDe(e.campaign_name, ACCOUNT);
          const bt = batchDe(e.adset_name);
          const kbt = bt ? ACCOUNT + "|" + (cm ? cm.key : "") + "|" + bt.n : null;   // batch único por cuenta + producto + número
          if (bt && kbt) { const kb = kbt; const pb = BATCHES.get(kb);
            if (!pb || dt < pb.primer_dia) BATCHES.set(kb, { ...bt, producto: cm ? cm.key : null, account_id: ACCOUNT, campaign_id: e.campaign_id, adset_id: e.adset_id, primer_dia: dt }); }
          const spend = num(e.spend) ?? 0;
          const PT = ["omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase"];
          const purchases = intOr(actVal(e.actions, PT), 0);
          const v3s = intOr(actVal(e.actions, ["video_view"]));
          const imp = intOr(e.impressions, 0);
          let roas = actVal(e.purchase_roas, ["omni_purchase", "purchase"]) ?? firstVal(e.purchase_roas);
          if (roas == null && spend > 0) { const av = actVal(e.action_values, ["omni_purchase", "purchase"]); if (av) roas = av / spend; }
          perf.push({
            snapshot_date: dt, account_id: ACCOUNT, product: cm ? cm.key : null,
            campaign_label: e.campaign_name, campaign_id: e.campaign_id, ad_id: e.ad_id, ad_name: e.ad_name,
            spend_clp: spend, purchases,
            purchases_7dc: intOr(actWin(e.actions, PT, "7d_click")),
            purchases_1dv: intOr(actWin(e.actions, PT, "1d_view")),
            adds_to_cart: intOr(actVal(e.actions, ["omni_add_to_cart", "add_to_cart"]), 0),
            cpa_clp: purchases > 0 ? spend / purchases : null,
            roas,
            bep_roas: cm ? cm.bep : null,
            ctr: num(e.ctr), cpc_clp: num(e.cpc), cpm_clp: num(e.cpm),
            frequency: num(e.frequency), impressions: imp, clicks: intOr(e.clicks, 0),
            reach: intOr(e.reach), v3s, video_plays: intOr(firstVal(e.video_play_actions)),
            thruplay: intOr(firstVal(e.video_thruplay_watched_actions)),
            p25: intOr(firstVal(e.video_p25_watched_actions)), p50: intOr(firstVal(e.video_p50_watched_actions)),
            p75: intOr(firstVal(e.video_p75_watched_actions)), p100: intOr(firstVal(e.video_p100_watched_actions)),
            // Los contadores de EMBUDO llevan 0 por defecto: la fila solo existe si el
            // anuncio entrego, asi que la ausencia de la accion es un cero de verdad.
            // Con NULL, el dashboard no podia distinguir "cero llegadas" de "sin dato" y
            // pintaba un guion en anuncios que si tenian algo que medir.
            // Las metricas de VIDEO siguen en NULL a proposito: en un estatico no son
            // cero, son inaplicables, y hold_rate depende de esa distincion.
            link_clicks: intOr(actVal(e.actions, ["link_click"]), 0),
            landing_page_views: intOr(actVal(e.actions, ["landing_page_view", "omni_landing_page_view"]), 0),
            content_views: intOr(actVal(e.actions, ["view_content", "omni_view_content", "offsite_conversion.fb_pixel_view_content"]), 0),
            hold_rate: imp && v3s ? v3s / imp : null,
          });
          reg.push({
            ad_id: e.ad_id, ad_name: e.ad_name, campaign_id: e.campaign_id, campana: e.campaign_name,
            account_id: ACCOUNT,
            // El calculo manda cuando acierta; cuando devuelve null, gana lo que ya habia.
            producto: (cm ? cm.key : null) ?? PREV[e.ad_id]?.producto ?? null,
            nivel_conciencia: nivel(e.ad_name) ?? nivelTxt(e.adset_name, e.ad_name) ?? PREV[e.ad_id]?.nivel ?? null,
            _bk: kbt, _bn: bt ? bt.n : null,
            adset_id: e.adset_id || null, adset_name: e.adset_name || null,
            updated_at: new Date().toISOString(),
          });
          filasCuenta++;
        }
        url = j.paging?.next || ""; pages++;
      }
      porCuenta[ACCOUNT] = filasCuenta;

      // ── snapshot diario de campañas (gasto + presupuesto), por cuenta ─────────
      try {
        const budgets: Record<string, { budget: number | null; status: string | null; name: string | null }> = {};
        let curl = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/campaigns?fields=id,name,status,daily_budget&limit=200&access_token=${encodeURIComponent(TOKEN)}`;
        let cp = 0;
        while (curl && cp < 5) {
          const rr = await fetch(curl); const jj = await rr.json();
          if (jj.error) break;
          for (const c of (jj.data || [])) budgets[c.id] = { budget: c.daily_budget != null ? num(c.daily_budget)! / 100 : null, status: c.status || null, name: c.name || null };
          curl = jj.paging?.next || ""; cp++;
        }
        const camp: any[] = [];
        let iurl = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/insights?level=campaign&time_increment=1&limit=300`
          + `&time_range=${encodeURIComponent(JSON.stringify({ since, until }))}`
          + `&fields=campaign_id,campaign_name,spend&access_token=${encodeURIComponent(TOKEN)}`;
        let ip = 0;
        while (iurl && ip < 10) {
          const rr = await fetch(iurl); const jj = await rr.json();
          if (jj.error) break;
          for (const e of (jj.data || [])) {
            const b = budgets[e.campaign_id] || { budget: null, status: null, name: null };
            camp.push({ snapshot_date: e.date_start, campaign_id: e.campaign_id, campaign_name: e.campaign_name || b.name, spend: num(e.spend) ?? 0, daily_budget: b.budget, status: b.status, account_id: ACCOUNT });
          }
          iurl = jj.paging?.next || ""; ip++;
        }
        // el gasto de cuenta se suma DENTRO de la cuenta: sumar las dos daria un total falso
        const acc: Record<string, number> = {};
        for (const c of camp) acc[c.snapshot_date] = (acc[c.snapshot_date] || 0) + (c.spend || 0);
        for (const c of camp) c.account_spend = acc[c.snapshot_date] ?? null;
        for (let i = 0; i < camp.length; i += 500) {
          const { error } = await sb.from("bz_campaign_daily").upsert(camp.slice(i, i + 500), { onConflict: "campaign_id,snapshot_date" });
          if (!error) campUp += Math.min(500, camp.length - i);
        }
      } catch (_) {}

      // ── demografía, por cuenta ────────────────────────────────────────────────
      try {
        const demo: any[] = [];
        for (const brk of ["age", "gender", "region", "country"]) {
          let durl = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/insights?level=ad&limit=500`
            + `&time_range=${encodeURIComponent(JSON.stringify({ since, until }))}`
            + `&breakdowns=${brk}`
            + `&fields=ad_id,spend,impressions,reach,actions,action_values&access_token=${encodeURIComponent(TOKEN)}`;
          let dp = 0;
          while (durl && dp < 20) {
            const rr = await fetch(durl); const jj = await rr.json();
            if (jj.error) break;
            for (const e of (jj.data || [])) {
              const seg = e[brk] ?? "(sin dato)";
              demo.push({
                ad_id: e.ad_id, brk, seg: String(seg),
                spend_clp: num(e.spend) ?? 0, impressions: intOr(e.impressions, 0), reach: intOr(e.reach, 0),
                purchases: intOr(actVal(e.actions, ["omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase"]), 0),
                landing_page_views: intOr(actVal(e.actions, ["landing_page_view", "omni_landing_page_view"]), 0),
                content_views: intOr(actVal(e.actions, ["view_content", "omni_view_content", "offsite_conversion.fb_pixel_view_content"]), 0),
                value_clp: num(actVal(e.action_values, ["omni_purchase", "purchase"])) ?? 0,
                updated_at: new Date().toISOString(),
              });
            }
            durl = jj.paging?.next || ""; dp++;
          }
        }
        for (let i = 0; i < demo.length; i += 500) {
          const { error } = await sb.from("bz_ad_demo").upsert(demo.slice(i, i + 500), { onConflict: "ad_id,brk,seg" });
          if (!error) demoUp += Math.min(500, demo.length - i);
        }
      } catch (_) {}
    }
    // ═══ FIN DEL BUCLE DE CUENTAS ══════════════════════════════════════════════

    // fichas de batch: se crean las que faltan (una por cuenta + número); lo escrito a mano no se toca
    const BID: Record<string, number> = {};
    if (BATCHES.size) {
      const cuentas = [...new Set([...BATCHES.values()].map((b: any) => b.account_id))];
      const { data: ex } = await sb.from("bz_batches").select("id,batch_number,account_id,producto").in("account_id", cuentas);
      for (const b of (ex || [])) BID[b.account_id + "|" + (b.producto || "") + "|" + b.batch_number] = b.id;
      const nuevos = [...BATCHES.entries()].filter(([k]) => !BID[k]).map(([, b]: any) => ({
        batch_number: b.n, producto: b.producto, account_id: b.account_id, concepto: b.concepto, angulo: "(sin definir)",
        metodo: "sin_definir", autor: "sync", fecha_lanzamiento: b.primer_dia, campaign_id: b.campaign_id,
        adset_id: b.adset_id, naming_verificado: true, estado: "viva" }));
      for (let i = 0; i < nuevos.length; i += 200) {
        const { data: ins } = await sb.from("bz_batches").insert(nuevos.slice(i, i + 200)).select("id,batch_number,account_id,producto");
        for (const b of (ins || [])) BID[b.account_id + "|" + (b.producto || "") + "|" + b.batch_number] = b.id;
      }
    }
    for (const r of reg) {
      const p: any = PREV[r.ad_id] || {};
      r.batch = p.batch ?? (r._bn != null ? "BATCH " + (r.producto === "Marca1CL" ? "CL " : "#") + r._bn : null);
      r.batch_id = p.batch_id ?? (r._bk ? BID[r._bk] ?? null : null);
      delete r._bk; delete r._bn;
    }
    if (reg.length) {
      const seen = new Set(); const ru = reg.filter((r) => { if (seen.has(r.ad_id)) return false; seen.add(r.ad_id); return true; });
      for (let i = 0; i < ru.length; i += 300) await sb.from("bz_creative_registry").upsert(ru.slice(i, i + 300), { onConflict: "ad_id" });
    }
    let up = 0;
    for (let i = 0; i < perf.length; i += 500) {
      const chunk = perf.slice(i, i + 500);
      const { error } = await sb.from("bz_ad_perf").upsert(chunk, { onConflict: "ad_id,snapshot_date" });
      if (error) return new Response(JSON.stringify({ upsert_error: error.message, done: up }), { status: 500, headers: { "Content-Type": "application/json" } });
      up += chunk.length;
    }

    // PREVIEW + MINIATURA + ESTADO + rechazo. Va fuera del bucle: los ad_id son unicos
    // entre cuentas, asi que se resuelve de una vez sobre todo el registro.
    let prevUp = 0;
    try {
      const { data: allAds } = await sb.from("bz_creative_registry").select("ad_id").not("ad_id", "is", null).limit(500);
      const adIds = [...new Set((allAds || []).map((r: any) => r.ad_id as string))];
      const meta: Record<string, any> = {};
      for (let i = 0; i < adIds.length; i += 50) {
        const lote = adIds.slice(i, i + 50);
        const rr = await fetch(`https://graph.facebook.com/${GV}/?ids=${lote.join(",")}`
          + `&fields=creative{thumbnail_url},effective_status,ad_review_feedback&access_token=${encodeURIComponent(TOKEN)}`);
        const jj = await rr.json();
        if (!jj.error) for (const id of lote) {
          const a = jj[id]; if (!a) continue;
          const fb = a.ad_review_feedback ? JSON.stringify(a.ad_review_feedback).slice(0, 900) : null;
          meta[id] = { thumb: a.creative?.thumbnail_url || null, status: a.effective_status || null, feedback: fb };
        }
      }
      const t0 = Date.now();
      for (const id of adIds) {
        if (Date.now() - t0 > 55000) break;
        const m = meta[id] || {};
        const upd: any = { ad_id: id };
        if (m.thumb) upd.thumb_url = m.thumb;
        if (m.status) upd.ad_status = m.status;
        upd.review_feedback = m.feedback || null;
        try {
          const rr = await fetch(`https://graph.facebook.com/${GV}/${id}/previews?ad_format=MOBILE_FEED_STANDARD&access_token=${encodeURIComponent(TOKEN)}`);
          const jj = await rr.json();
          const src = extractSrc(jj?.data?.[0]?.body || null);
          if (src) upd.preview_url = src;
        } catch (_) {}
        if (Object.keys(upd).length > 1) { const { error } = await sb.from("bz_creative_registry").upsert([upd], { onConflict: "ad_id" }); if (!error) prevUp++; }
      }
    } catch (_) {}

    let metaUpd = 0;
    if (!backfill) {
      try {
        const adIds = [...new Set(perf.map((r) => r.ad_id))];
        const miss: string[] = [];
        for (let i = 0; i < adIds.length; i += 100) {
          const { data } = await sb.from("bz_creative_registry").select("ad_id,destino_url,created_time,ad_status").in("ad_id", adIds.slice(i, i + 100));
          if (data) for (const d of data) if (!d.destino_url || !d.created_time || !d.ad_status) miss.push(d.ad_id);
        }
        const t0 = Date.now();
        for (let i = 0; i < miss.length; i += 50) {
          if (Date.now() - t0 > 60000) break;
          const lote = miss.slice(i, i + 50);
          const rr = await fetch(`https://graph.facebook.com/${GV}/?ids=${lote.join(",")}`
            + `&fields=creative{object_story_spec,link_url,thumbnail_url},created_time,effective_status`
            + `&access_token=${encodeURIComponent(TOKEN)}`);
          const jj = await rr.json();
          if (jj.error) break;
          const filas: any[] = [];
          for (const adId of lote) {
            const a = jj[adId]; if (!a) continue;
            const upd: any = { ad_id: adId };
            const link = extractLink(a.creative);
            if (link) { const path = normPath(link); upd.destino_url = path; upd.tipo_destino = path.startsWith("/products/") ? "PDP" : (path.startsWith("/pages/") || path.startsWith("/en-uk/pages/") ? "Advertorial" : null); }
            if (a.created_time) upd.created_time = a.created_time;
            if (a.effective_status) upd.ad_status = a.effective_status;
            if (a.creative?.thumbnail_url) upd.thumb_url = a.creative.thumbnail_url;
            if (Object.keys(upd).length > 1) filas.push(upd);
          }
          if (filas.length) { await sb.from("bz_creative_registry").upsert(filas, { onConflict: "ad_id" }); metaUpd += filas.length; }
        }
      } catch (_) {}
    }

    const detalle = Object.entries(porCuenta).map(([a, n]) => `${a}:${n}`).join(" ");
    await sb.from("bz_status").upsert([
      { key: "last_sync", value: new Date().toISOString(), updated_at: new Date().toISOString() },
      { key: "last_sync_ok", value: "true", updated_at: new Date().toISOString() },
      { key: "last_sync_rango", value: `${since} -> ${until} (${perf.length} filas | ${detalle})`, updated_at: new Date().toISOString() },
      { key: "last_sync_cuentas", value: ACCOUNTS.join(","), updated_at: new Date().toISOString() },
      { key: "last_error", value: "", updated_at: new Date().toISOString() },
    ]);

    return new Response(JSON.stringify({ ok: true, backfill, accounts: ACCOUNTS, por_cuenta: porCuenta, window: [since, until], rows: perf.length, upserted: up, ads: new Set(perf.map((r) => r.ad_id)).size, campaigns: campUp, meta_backfilled: metaUpd, demo_rows: demoUp, previews: prevUp }), { headers: { "Content-Type": "application/json" } });
  } catch (e) {
    await sb.from("bz_status").upsert([
      { key: "last_sync_ok", value: "false", updated_at: new Date().toISOString() },
      { key: "last_error", value: `${new Date().toISOString()} | ${e}`.slice(0, 800), updated_at: new Date().toISOString() },
    ]);
    return new Response(JSON.stringify({ error: String(e) }), { status: 500, headers: { "Content-Type": "application/json" } });
  }
});
