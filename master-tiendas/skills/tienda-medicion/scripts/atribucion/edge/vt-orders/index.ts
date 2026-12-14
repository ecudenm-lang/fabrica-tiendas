// vt-orders · trae los pedidos de Shopify (Marca2 Chile) con su primera y última visita y los guarda en vt_orders.
// Body: {"dias": 2}  → pedidos creados en los últimos N días (por defecto 2)
//       {"desde": "2026-09-01", "hasta": "2026-09-05"} → rango (respaldo)
// Credenciales de Shopify en vt_secrets (shopify_shop / shopify_client_id / shopify_client_secret).
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPA_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const API = "2025-01";
const EARLY = "1234567890123";

const Q = `query($q:String!,$c:String){orders(first:250,after:$c,query:$q,sortKey:CREATED_AT){pageInfo{hasNextPage endCursor}
 nodes{legacyResourceId name createdAt cancelledAt totalPriceSet{shopMoney{amount}} customer{numberOfOrders}
  lineItems(first:5){nodes{title quantity product{legacyResourceId}}}
  customerJourneySummary{daysToConversion momentsCount{count}
   firstVisit{occurredAt landingPage referrerUrl utmParameters{source medium campaign content term}}
   lastVisit{occurredAt landingPage referrerUrl utmParameters{source medium campaign content term}}}}}}`;

function diaChile(iso: string): string {
  return new Date(iso).toLocaleDateString("en-CA", { timeZone: "America/Santiago" });
}

// deno-lint-ignore no-explicit-any
function visita(v: any, p: string) {
  const u = v?.utmParameters || {};
  return {
    [p + "_at"]: v?.occurredAt ?? null, [p + "_source"]: u.source ?? null, [p + "_medium"]: u.medium ?? null,
    [p + "_campaign"]: u.campaign ?? null, [p + "_content"]: u.content ?? null, [p + "_term"]: u.term ?? null,
    [p + "_landing"]: v?.landingPage ?? null, [p + "_ref"]: v?.referrerUrl ?? null,
  };
}

Deno.serve(async (req) => {
  const sb = createClient(SUPA_URL, SERVICE);
  const sec = Object.fromEntries(((await sb.from("vt_secrets").select("key,value")).data || []).map((r) => [r.key, r.value]));
  if (req.headers.get("x-sync-secret") !== sec.sync_secret) return new Response("no", { status: 401 });
  const body = await req.json().catch(() => ({}));
  const t0 = Date.now();
  await sb.from("vt_attr_status").update({ ultimo_run: new Date().toISOString() }).eq("id", 1);
  try {
    let desde: string, hasta: string;
    if (body.desde) {
      desde = `${body.desde}T00:00:00-03:00`;
      hasta = `${body.hasta || body.desde}T23:59:59-03:00`;
    } else {
      const d = Number(body.dias) > 0 ? Number(body.dias) : 2;
      desde = new Date(Date.now() - d * 86400000).toISOString();
      hasta = new Date(Date.now() + 3600000).toISOString();
    }
    // token de Shopify por client_credentials
    const tr = await fetch(`https://${sec.shopify_shop}/admin/oauth/access_token`, {
      method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ client_id: sec.shopify_client_id, client_secret: sec.shopify_client_secret, grant_type: "client_credentials" }),
    });
    if (!tr.ok) throw new Error("token shopify " + tr.status + " " + (await tr.text()).slice(0, 200));
    const tok = (await tr.json()).access_token;
    const q = `created_at:>='${desde}' created_at:<='${hasta}'`;
    let cursor: string | null = null, leidos = 0;
    // deno-lint-ignore no-explicit-any
    let filas: any[] = [];
    for (let pag = 0; pag < 80; pag++) {
      if (Date.now() - t0 > 125000) throw new Error(`tiempo agotado tras ${leidos} pedidos (pedir un rango menor)`);
      const r = await fetch(`https://${sec.shopify_shop}/admin/api/${API}/graphql.json`, {
        method: "POST", headers: { "Content-Type": "application/json", "X-Shopify-Access-Token": tok },
        body: JSON.stringify({ query: Q, variables: { q, c: cursor } }),
      });
      const j = await r.json();
      if (j.errors) throw new Error("shopify " + JSON.stringify(j.errors).slice(0, 300));
      const o = j.data.orders;
      for (const n of o.nodes) {
        const js = n.customerJourneySummary || {};
        const lis = n.lineItems?.nodes || [];
        filas.push({
          id: Number(n.legacyResourceId), name: n.name, created_at: n.createdAt, dia: diaChile(n.createdAt),
          total_clp: Number(n.totalPriceSet?.shopMoney?.amount || 0), cancelado: !!n.cancelledAt,
          // deno-lint-ignore no-explicit-any
          early: lis.some((li: any) => li.product?.legacyResourceId === EARLY),
          // deno-lint-ignore no-explicit-any
          productos: lis.map((li: any) => `${li.quantity}× ${li.title}`).join(" · ").slice(0, 500),
          cliente_pedidos: n.customer?.numberOfOrders != null ? Number(n.customer.numberOfOrders) : null,
          dias_conv: js.daysToConversion ?? null, momentos: js.momentsCount?.count ?? null,
          hay_visita: !!(js.lastVisit || js.firstVisit),
          ...visita(js.lastVisit, "l"), ...visita(js.firstVisit, "f"),
          updated_at: new Date().toISOString(),
        });
      }
      leidos += o.nodes.length;
      if (filas.length >= 500 || !o.pageInfo.hasNextPage) {
        const { error } = await sb.from("vt_orders").upsert(filas, { onConflict: "id" });
        if (error) throw new Error("upsert " + error.message);
        filas = [];
      }
      if (!o.pageInfo.hasNextPage) break;
      cursor = o.pageInfo.endCursor;
    }
    await sb.from("vt_attr_status").update({ ultimo_ok: new Date().toISOString(), error: null, leidos }).eq("id", 1);
    return new Response(JSON.stringify({ ok: true, leidos, ms: Date.now() - t0 }), { headers: { "Content-Type": "application/json" } });
  } catch (e) {
    await sb.from("vt_attr_status").update({ error: String(e).slice(0, 500) }).eq("id", 1);
    return new Response(JSON.stringify({ ok: false, error: String(e) }), { status: 500, headers: { "Content-Type": "application/json" } });
  }
});
