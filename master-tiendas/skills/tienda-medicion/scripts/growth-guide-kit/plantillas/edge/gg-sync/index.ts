// gg-sync — Meta Graph API -> Supabase (Growth Guide).
//   · Cuentas: tabla gg_cuentas (activa = true). Productos: tabla gg_productos (patrón sobre el nombre
//     de la campaña; lo que no calza va al producto principal).
//   · Las filas cuya campaña calza con gg_status.excluir_campanas NO entran, y nada anterior a reset_date.
//   · Nivel de conciencia y batch salen del NOMBRE DEL ADSET («22/09 - Batch#206 - Problem Aware | …»).
//     El batch crea su ficha mínima en gg_batches (una por número); lo escrito a mano no se pisa.
//   · Previews/estado solo de anuncios con gasto en los últimos 7 días.
//   · Demografía: ventana de 30 días, UNA vez al día (o con body.demo), no en cada pasada.
// Histórico largo: herramientas/backfill.py (llama a esta misma función por semanas).
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPA_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const FALLBACK_ACCOUNTS: string[] = [];
const GV = "v21.0";
const PT = ["omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase"];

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
function actWin(arr: any, types: string[], win: string) {
  if (!Array.isArray(arr)) return null;
  for (const t of types) {
    const f = arr.find((a: any) => a.action_type === t);
    if (f && f[win] != null) return num(f[win]);
  }
  return null;
}
function firstVal(arr: any) { return Array.isArray(arr) && arr[0] ? num(arr[0].value) : null; }

// productos de gg_productos (se cargan al empezar cada pasada)
let PRODS: { k: string; re: RegExp | null }[] = [];
let PRINCIPAL = "Principal";
function prodDe(campaignName: string): string {
  for (const p of PRODS) if (p.re && p.re.test(campaignName || "")) return p.k;
  return PRINCIPAL;
}
// «Problem Aware» / «Most Aware» … en el adset (o el anuncio) → código corto que entiende gg_norm_con
function nivel(...nombres: (string | null | undefined)[]): string | null {
  for (const nm of nombres) {
    const v = (nm || "").toLowerCase();
    if (/\bunaware\b/.test(v)) return "U";
    if (/problem\s*aware/.test(v)) return "PR";
    if (/solution\s*aware/.test(v)) return "SO";
    if (/product\s*aware/.test(v)) return "PD";
    if (/most\s*aware/.test(v)) return "MA";
  }
  return null;
}
// «22/09 - Batch#206 - Problem Aware | «Sal de mi casa»: 4 semanas…» → { n: 206, concepto, fecha }
function batchDe(adset: string | null | undefined, anioRef: string) {
  const s = adset || "";
  const m = s.match(/batch\s*#?\s*(\d{1,4})/i);
  if (!m) return null;
  const concepto = (s.split("|").slice(1).join("|").trim() || s).slice(0, 300);
  const f = s.match(/^\s*(\d{1,2})\/(\d{1,2})/);
  let fecha: string | null = null;
  if (f) {
    const y = Number(anioRef.slice(0, 4));
    const mm = Number(f[2]), dd = Number(f[1]);
    // el nombre no trae año: el del día del dato, o el anterior si la fecha cae «en el futuro»
    let cand = new Date(Date.UTC(y, mm - 1, dd));
    if (cand.toISOString().slice(0, 10) > anioRef) cand = new Date(Date.UTC(y - 1, mm - 1, dd));
    if (!isNaN(cand.getTime())) fecha = cand.toISOString().slice(0, 10);
  }
  return { n: Number(m[1]), concepto, fecha };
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
  const af = cr.asset_feed_spec?.link_urls?.[0]?.website_url;
  return af || cr.link_url || null;
}
function normPath(u: string): string { let m = u.replace(/^https?:\/\/[^/]+/, ""); m = m.replace(/[?#].*$/, ""); return m || u; }
function tipoDestino(path: string): string | null {
  if (path.startsWith("/products/")) return "PDP";
  if (path.startsWith("/pages/")) return "Advertorial";
  if (path === "/" || path === "") return "Home";
  return null;
}
function extractSrc(body: string | null): string | null {
  if (!body) return null;
  const m = body.match(/src=\"([^\"]+)\"/);
  return m ? m[1].replace(/&amp;/g, "&") : null;
}
const ISO = /^\d{4}-\d{2}-\d{2}$/;
const AW = encodeURIComponent(JSON.stringify(["7d_click", "1d_view"]));
const J = { "Content-Type": "application/json" };

Deno.serve(async (req) => {
  const t0 = Date.now();
  const sb = createClient(SUPA_URL, SERVICE);
  const secret = req.headers.get("x-sync-secret") || "";
  const { data: sec } = await sb.from("gg_secrets").select("value").eq("key", "sync_secret").single();
  if (!sec || secret !== sec.value) return new Response("unauthorized", { status: 401 });

  let body: any = {};
  try { body = await req.json(); } catch (_) {}

  if (body.set_token) {
    await sb.from("gg_secrets").upsert({ key: "meta_token", value: String(body.set_token), updated_at: new Date().toISOString() });
    return new Response(JSON.stringify({ ok: true, stored: "meta_token" }), { headers: J });
  }
  const { data: tok } = await sb.from("gg_secrets").select("value").eq("key", "meta_token").single();
  if (!tok) return new Response(JSON.stringify({ error: "no meta_token stored" }), { status: 400, headers: J });
  const TOKEN = tok.value;

  try {
    const { data: pr } = await sb.from("gg_productos").select("k,patron,principal,orden").order("orden");
    PRODS = (pr || []).map((p: any) => ({ k: p.k, re: p.patron ? new RegExp(p.patron, "i") : null }));
    const pp = (pr || []).find((p: any) => p.principal) || (pr || [])[0];
    if (pp) PRINCIPAL = pp.k;
  } catch (_) {}

  let ACCOUNTS: string[] = FALLBACK_ACCOUNTS;
  try {
    const { data: cu } = await sb.from("gg_cuentas").select("account_id").eq("activa", true);
    if (cu && cu.length) ACCOUNTS = cu.map((c: any) => String(c.account_id));
  } catch (_) {}
  if (body.account) ACCOUNTS = [String(body.account)];

  const st: Record<string, string> = {};
  try { const { data } = await sb.from("gg_status").select("key,value"); for (const r of (data || [])) st[r.key] = r.value; } catch (_) {}
  const EXCL = st.excluir_campanas ? new RegExp(st.excluir_campanas, "i") : null;

  const today = new Date();
  let since: string, until: string, backfill = false;
  if (ISO.test(body.since || "") && ISO.test(body.until || "")) {
    since = body.since; until = body.until; backfill = true;
  } else {
    const days = Math.min(Math.max(Number(body.days) || 4, 1), 14);
    until = today.toISOString().slice(0, 10);
    since = new Date(today.getTime() - days * 86400000).toISOString().slice(0, 10);
  }
  if (st.reset_date && ISO.test(st.reset_date) && since < st.reset_date) since = st.reset_date;
  // demografía una vez al día (09 UTC) o a pedido
  const hacerDemo = !!body.demo || (!backfill && today.getUTCHours() === 9);

  const fields = ["ad_id", "ad_name", "campaign_id", "campaign_name", "adset_id", "adset_name", "spend",
    "purchase_roas", "actions", "action_values", "impressions", "ctr", "cpc", "cpm", "frequency", "reach", "clicks",
    "video_thruplay_watched_actions", "video_p25_watched_actions", "video_p50_watched_actions",
    "video_p75_watched_actions", "video_p100_watched_actions", "video_play_actions"].join(",");

  const perf: any[] = []; const reg = new Map<string, any>();
  const batches = new Map<number, any>();
  const porCuenta: Record<string, number> = {};
  let campUp = 0, demoUp = 0, excluidas = 0;
  const avisos: string[] = [];

  const fallo = async (msg: string) => {
    await sb.from("gg_status").upsert([
      { key: "last_sync_ok", value: "false", updated_at: new Date().toISOString() },
      { key: "last_error", value: `${new Date().toISOString()} | ${msg}`.slice(0, 800), updated_at: new Date().toISOString() },
    ]);
  };

  try {
    for (const ACCOUNT of ACCOUNTS) {
      let filasCuenta = 0;
      let url = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/insights?level=ad&time_increment=1&limit=300`
        + `&time_range=${encodeURIComponent(JSON.stringify({ since, until }))}`
        + `&action_attribution_windows=${AW}`
        + `&fields=${fields}&access_token=${encodeURIComponent(TOKEN)}`;
      let pages = 0;
      while (url && pages < 60) {
        let j = await (await fetch(url)).json();
        // código 1/2 («Service temporarily unavailable», 1504044) = la página pesa demasiado:
        // se pide la MISMA página con menos filas (el cursor after se conserva)
        for (const lim of ["100", "50", "25"]) {
          if (!j.error || ![1, 2].includes(j.error.code)) break;
          url = url.replace(/([?&]limit=)\d+/, `$1${lim}`);
          await new Promise((ok) => setTimeout(ok, 1500));
          j = await (await fetch(url)).json();
        }
        if (j.error) {
          await fallo(`act_${ACCOUNT} meta ${j.error.code}: ${j.error.message}`);
          return new Response(JSON.stringify({ account: ACCOUNT, meta_error: j.error }), { status: 502, headers: J });
        }
        for (const e of (j.data || [])) {
          if (EXCL && EXCL.test(e.campaign_name || "")) { excluidas++; continue; }
          const dt = e.date_start;
          const prod = prodDe(e.campaign_name);
          const spend = num(e.spend) ?? 0;
          const purchases = intOr(actVal(e.actions, PT), 0);
          const v3s = intOr(actVal(e.actions, ["video_view"]));
          const imp = intOr(e.impressions, 0);
          let roas = actVal(e.purchase_roas, ["omni_purchase", "purchase"]) ?? firstVal(e.purchase_roas);
          if (roas == null && spend > 0) { const av = actVal(e.action_values, ["omni_purchase", "purchase"]); if (av) roas = av / spend; }
          // gastó y no vendió = ROAS 0, no «sin dato»: con NULL el ROAS ponderado del dashboard deja ese
          // gasto fuera y sale inflado
          if (roas == null && spend > 0 && purchases === 0) roas = 0;
          perf.push({
            snapshot_date: dt, account_id: ACCOUNT, product: prod,
            campaign_label: e.campaign_name, campaign_id: e.campaign_id, ad_id: e.ad_id, ad_name: e.ad_name,
            spend_clp: spend, purchases,
            purchases_7dc: intOr(actWin(e.actions, PT, "7d_click")),
            purchases_1dv: intOr(actWin(e.actions, PT, "1d_view")),
            adds_to_cart: intOr(actVal(e.actions, ["omni_add_to_cart", "add_to_cart"]), 0),
            cpa_clp: purchases > 0 ? spend / purchases : null,
            roas, bep_roas: null,
            ctr: num(e.ctr), cpc_clp: num(e.cpc), cpm_clp: num(e.cpm),
            frequency: num(e.frequency), impressions: imp, clicks: intOr(e.clicks, 0),
            reach: intOr(e.reach), v3s, video_plays: intOr(firstVal(e.video_play_actions)),
            thruplay: intOr(firstVal(e.video_thruplay_watched_actions)),
            p25: intOr(firstVal(e.video_p25_watched_actions)), p50: intOr(firstVal(e.video_p50_watched_actions)),
            p75: intOr(firstVal(e.video_p75_watched_actions)), p100: intOr(firstVal(e.video_p100_watched_actions)),
            // embudo en 0 por defecto (la fila solo existe si entregó); video en NULL (en estático es inaplicable)
            link_clicks: intOr(actVal(e.actions, ["link_click"]), 0),
            landing_page_views: intOr(actVal(e.actions, ["landing_page_view", "omni_landing_page_view"]), 0),
            content_views: intOr(actVal(e.actions, ["view_content", "omni_view_content", "offsite_conversion.fb_pixel_view_content"]), 0),
            hold_rate: imp && v3s ? v3s / imp : null,
          });
          reg.set(e.ad_id, {
            ad_id: e.ad_id, ad_name: e.ad_name, campaign_id: e.campaign_id, campana: e.campaign_name,
            account_id: ACCOUNT, producto: prod, nivel: nivel(e.adset_name, e.ad_name),
            adset_id: e.adset_id || null, adset_name: e.adset_name || null, dia: dt,
          });
          const b = batchDe(e.adset_name, dt);
          if (b) {
            const k = b.n; const prev = batches.get(k);
            if (!prev || dt < prev.primer_dia) batches.set(k, { ...b, producto: prod, account_id: ACCOUNT, campaign_id: e.campaign_id, adset_id: e.adset_id, primer_dia: dt });
          }
          filasCuenta++;
        }
        url = j.paging?.next || ""; pages++;
      }
      porCuenta[ACCOUNT] = filasCuenta;

      // ── snapshot diario de campañas (gasto + presupuesto) ─────────────────────────
      try {
        const budgets: Record<string, { budget: number | null; status: string | null; name: string | null }> = {};
        let curl = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/campaigns?fields=id,name,status,daily_budget&limit=300&access_token=${encodeURIComponent(TOKEN)}`;
        let cp = 0;
        while (curl && cp < 5) {
          const jj = await (await fetch(curl)).json();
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
          const jj = await (await fetch(iurl)).json();
          if (jj.error) break;
          for (const e of (jj.data || [])) {
            if (EXCL && EXCL.test(e.campaign_name || "")) continue;
            const b = budgets[e.campaign_id] || { budget: null, status: null, name: null };
            camp.push({ snapshot_date: e.date_start, campaign_id: e.campaign_id, campaign_name: e.campaign_name || b.name, spend: num(e.spend) ?? 0, daily_budget: b.budget, status: b.status, account_id: ACCOUNT });
          }
          iurl = jj.paging?.next || ""; ip++;
        }
        const acc: Record<string, number> = {};
        for (const c of camp) acc[c.snapshot_date] = (acc[c.snapshot_date] || 0) + (c.spend || 0);
        for (const c of camp) c.account_spend = acc[c.snapshot_date] ?? null;
        for (let i = 0; i < camp.length; i += 500) {
          const { error } = await sb.from("gg_campaign_daily").upsert(camp.slice(i, i + 500), { onConflict: "campaign_id,snapshot_date" });
          if (!error) campUp += Math.min(500, camp.length - i);
        }
      } catch (_) {}

      // ── demografía (30 días), una vez al día ──────────────────────────────────────
      if (hacerDemo) {
        try {
          const dSince = new Date(today.getTime() - 30 * 86400000).toISOString().slice(0, 10);
          const demo: any[] = [];
          for (const brk of ["age", "gender", "region", "country"]) {
            let durl = `https://graph.facebook.com/${GV}/act_${ACCOUNT}/insights?level=ad&limit=500`
              + `&time_range=${encodeURIComponent(JSON.stringify({ since: dSince < (st.reset_date || "") ? st.reset_date : dSince, until }))}`
              + `&breakdowns=${brk}&fields=ad_id,campaign_name,spend,impressions,reach,actions,action_values&access_token=${encodeURIComponent(TOKEN)}`;
            let dp = 0;
            while (durl && dp < 40 && Date.now() - t0 < 100000) {
              const jj = await (await fetch(durl)).json();
              if (jj.error) break;
              for (const e of (jj.data || [])) {
                if (EXCL && EXCL.test(e.campaign_name || "")) continue;
                demo.push({
                  ad_id: e.ad_id, brk, seg: String(e[brk] ?? "(sin dato)"),
                  spend_clp: num(e.spend) ?? 0, impressions: intOr(e.impressions, 0), reach: intOr(e.reach, 0),
                  purchases: intOr(actVal(e.actions, PT), 0),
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
            const { error } = await sb.from("gg_ad_demo").upsert(demo.slice(i, i + 500), { onConflict: "ad_id,brk,seg" });
            if (!error) demoUp += Math.min(500, demo.length - i);
          }
        } catch (_) {}
      }
    }

    // ── registro: producto/nivel calculados solo cuando aciertan; lo escrito a mano gana ──
    const ids = [...reg.keys()];
    const prev: Record<string, any> = {};
    for (let i = 0; i < ids.length; i += 200) {
      const { data } = await sb.from("gg_creative_registry").select("ad_id,producto,nivel_conciencia,batch,batch_id").in("ad_id", ids.slice(i, i + 200));
      for (const d of (data || [])) prev[d.ad_id] = d;
    }
    // fichas de batch: se crean las que faltan; las existentes no se tocan
    const bid: Record<number, number> = {};
    if (batches.size) {
      const nums = [...batches.keys()];
      const { data: ex } = await sb.from("gg_batches").select("id,batch_number,producto,account_id").in("batch_number", nums);
      for (const b of (ex || [])) bid[b.batch_number] = b.id;
      const nuevos = nums.filter((n) => !bid[n]).map((n) => {
        const b = batches.get(n);
        return { batch_number: n, producto: b.producto, account_id: b.account_id, concepto: b.concepto, angulo: "(sin definir)",
          metodo: "sin_definir", autor: "sync", fecha_lanzamiento: b.fecha || b.primer_dia, campaign_id: b.campaign_id,
          adset_id: b.adset_id, naming_verificado: true, estado: "viva" };
      });
      for (let i = 0; i < nuevos.length; i += 200) {
        const { data: ins, error: eb } = await sb.from("gg_batches").insert(nuevos.slice(i, i + 200)).select("id,batch_number");
        if (eb) avisos.push(`gg_batches: ${eb.message}`);
        for (const b of (ins || [])) bid[b.batch_number] = b.id;
      }
    }
    const regRows = ids.map((id) => {
      const r = reg.get(id); const p = prev[id] || {};
      const b = batchDe(r.adset_name, r.dia);
      const row: any = {
        ad_id: id, ad_name: r.ad_name, campaign_id: r.campaign_id, campana: r.campana, account_id: r.account_id,
        adset_id: r.adset_id, adset_name: r.adset_name, updated_at: new Date().toISOString(),
        producto: p.producto ?? r.producto,
        nivel_conciencia: r.nivel ?? p.nivel_conciencia ?? null,
      };
      row.batch = p.batch ?? (b ? `Batch#${b.n}` : null);
      row.batch_id = p.batch_id ?? (b ? bid[b.n] ?? null : null);
      return row;
    });
    for (let i = 0; i < regRows.length; i += 300) {
      const { error } = await sb.from("gg_creative_registry").upsert(regRows.slice(i, i + 300), { onConflict: "ad_id" });
      if (error) avisos.push(`gg_creative_registry: ${error.message}`);
    }

    let up = 0;
    for (let i = 0; i < perf.length; i += 500) {
      const chunk = perf.slice(i, i + 500);
      const { error } = await sb.from("gg_ad_perf").upsert(chunk, { onConflict: "ad_id,snapshot_date" });
      if (error) { await fallo(`upsert ad_perf: ${error.message}`); return new Response(JSON.stringify({ upsert_error: error.message, done: up }), { status: 500, headers: J }); }
      up += chunk.length;
    }

    // ── metadatos de los anuncios nuevos (destino, fecha de creación, estado, miniatura) ──
    let metaUpd = 0;
    try {
      const miss: string[] = [];
      for (let i = 0; i < ids.length; i += 200) {
        const { data } = await sb.from("gg_creative_registry").select("ad_id,destino_url,created_time").in("ad_id", ids.slice(i, i + 200));
        for (const d of (data || [])) if (!d.destino_url || !d.created_time) miss.push(d.ad_id);
      }
      for (let i = 0; i < miss.length && Date.now() - t0 < 95000; i += 50) {
        const lote = miss.slice(i, i + 50);
        const jj = await (await fetch(`https://graph.facebook.com/${GV}/?ids=${lote.join(",")}`
          + `&fields=creative{object_story_spec,asset_feed_spec,link_url,thumbnail_url},created_time,effective_status`
          + `&access_token=${encodeURIComponent(TOKEN)}`)).json();
        if (jj.error) break;
        const filas: any[] = [];
        for (const adId of lote) {
          const a = jj[adId]; if (!a) continue;
          const upd: any = { ad_id: adId };
          const link = extractLink(a.creative);
          if (link) { const path = normPath(link); upd.destino_url = path; upd.tipo_destino = tipoDestino(path); }
          if (a.created_time) { upd.created_time = a.created_time; upd.fecha_lanzamiento = String(a.created_time).slice(0, 10); }
          if (a.effective_status) upd.ad_status = a.effective_status;
          if (a.creative?.thumbnail_url) upd.thumb_url = a.creative.thumbnail_url;
          if (Object.keys(upd).length > 1) filas.push(upd);
        }
        if (filas.length) { await sb.from("gg_creative_registry").upsert(filas, { onConflict: "ad_id" }); metaUpd += filas.length; }
      }
    } catch (_) {}

    // ── estado + motivo de rechazo + preview, solo de lo que gastó en 7 días ──────────
    let prevUp = 0;
    if (!backfill) {
      try {
        const d7 = new Date(today.getTime() - 7 * 86400000).toISOString().slice(0, 10);
        // PostgREST corta cada lectura en 1000 filas: con ~300 anuncios × 7 días se quedaban fuera
        // los días más NUEVOS, o sea los batches recién lanzados sin preview (30-sep). Se pagina,
        // lo más reciente primero, y se suman los anuncios creados en los últimos 3 días aunque
        // todavía no hayan gastado.
        const vivos: any[] = [];
        for (let off = 0; off < 20000; off += 1000) {
          const { data } = await sb.from("gg_ad_perf").select("ad_id").gte("snapshot_date", d7).gt("spend_clp", 0)
            .order("snapshot_date", { ascending: false }).order("ad_id").range(off, off + 999);
          if (!data || !data.length) break;
          vivos.push(...data);
          if (data.length < 1000) break;
        }
        const d3 = new Date(today.getTime() - 3 * 86400000).toISOString();
        const { data: nuevos } = await sb.from("gg_creative_registry").select("ad_id").gte("created_time", d3).limit(1000);
        const adIds = [...new Set([...(nuevos || []), ...vivos].map((r: any) => r.ad_id as string))];
        for (let i = 0; i < adIds.length && Date.now() - t0 < 110000; i += 50) {
          const lote = adIds.slice(i, i + 50);
          const jj = await (await fetch(`https://graph.facebook.com/${GV}/?ids=${lote.join(",")}`
            + `&fields=creative{thumbnail_url},effective_status,ad_review_feedback&access_token=${encodeURIComponent(TOKEN)}`)).json();
          if (jj.error) break;
          const filas: any[] = [];
          for (const id of lote) {
            const a = jj[id]; if (!a) continue;
            const upd: any = { ad_id: id, review_feedback: a.ad_review_feedback ? JSON.stringify(a.ad_review_feedback).slice(0, 900) : null };
            if (a.creative?.thumbnail_url) upd.thumb_url = a.creative.thumbnail_url;
            if (a.effective_status) upd.ad_status = a.effective_status;
            filas.push(upd);
          }
          if (filas.length) { await sb.from("gg_creative_registry").upsert(filas, { onConflict: "ad_id" }); prevUp += filas.length; }
        }
        // previews (iframe) de los que aún no tienen, con techo de tiempo
        // de a 150 ids por consulta (la lista va en la URL); los nuevos van primero en adIds
        const sinPrev: any[] = [];
        for (let i = 0; i < adIds.length && sinPrev.length < 200; i += 150) {
          const { data } = await sb.from("gg_creative_registry").select("ad_id").in("ad_id", adIds.slice(i, i + 150)).is("preview_url", null);
          sinPrev.push(...(data || []));
        }
        for (const r of sinPrev) {
          if (Date.now() - t0 > 125000) break;
          try {
            const jj = await (await fetch(`https://graph.facebook.com/${GV}/${r.ad_id}/previews?ad_format=MOBILE_FEED_STANDARD&access_token=${encodeURIComponent(TOKEN)}`)).json();
            const src = extractSrc(jj?.data?.[0]?.body || null);
            if (src) await sb.from("gg_creative_registry").upsert([{ ad_id: r.ad_id, preview_url: src }], { onConflict: "ad_id" });
          } catch (_) {}
        }
      } catch (_) {}
    }

    const detalle = Object.entries(porCuenta).map(([a, n]) => `${a}:${n}`).join(" ");
    await sb.from("gg_status").upsert([
      { key: "last_sync", value: new Date().toISOString(), updated_at: new Date().toISOString() },
      { key: "last_sync_ok", value: "true", updated_at: new Date().toISOString() },
      { key: "last_sync_rango", value: `${since} -> ${until} (${perf.length} filas | ${detalle} | ${excluidas} excluidas)`, updated_at: new Date().toISOString() },
      { key: "last_sync_cuentas", value: ACCOUNTS.join(","), updated_at: new Date().toISOString() },
      { key: "last_error", value: "", updated_at: new Date().toISOString() },
      { key: "last_warning", value: avisos.join(" | ").slice(0, 800), updated_at: new Date().toISOString() },
    ]);
    return new Response(JSON.stringify({ ok: true, avisos, backfill, window: [since, until], rows: perf.length, upserted: up, ads: ids.length,
      batches_nuevos: batches.size, excluidas, campaigns: campUp, meta_backfilled: metaUpd, demo_rows: demoUp, estados: prevUp, ms: Date.now() - t0 }), { headers: J });
  } catch (e) {
    await fallo(String(e));
    return new Response(JSON.stringify({ error: String(e) }), { status: 500, headers: J });
  }
});
