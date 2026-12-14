# Atribución real (pedidos de Shopify contra lo que dice Meta)

**Para qué:** Meta cuenta ~2× las ventas reales en Marca2 (7 días al 07-oct-2026: Meta dice
2.503 · reales 1.262 · CPA real US$22,4 vs 11,3 de Meta). Esta web cruza cada pedido de Shopify
(primera y última visita con sus utm) con el anuncio que lo trajo y muestra, por campaña › adset ›
anuncio: gasto, «Meta dice», ventas reales, CPA real, asistidas, clientes nuevos y ROAS real.

Instancia viva: `https://ejemplo.com` (Vercel `atribucion-marca2`, scope
`trueprofit`). Vive **dentro de la base de la Growth Guide de la marca** (en Marca2, `lsdeiygbpyrbsiujkpzq`):
usa su `*_ad_perf` (gasto) y su `*_creative_registry` (anuncios). Requiere la Growth Guide antes.

## Piezas (en `scripts/atribucion/`)

| archivo | qué hace |
|---|---|
| `sql/01-schema.sql` | `vt_orders` (pedido con primera/última visita y utm, **sin datos del cliente**), `vt_attr_status`, `vt_attr_config` (FX, p. ej. 940 CLP/USD) |
| `sql/02-funciones.sql` | `vt_canal()` (canal de la última visita: Meta = utm de anuncio o `fbclid`; IG `link_in_bio`/social = orgánico), `bk()` (llave de batch = número + campaña, porque los números viejos se repiten), RPC `vt_attr_datos(clave, desde, hasta)`, `vt_attr_sincronizar(clave)` (botón, 1 cada 2 min) |
| `sql/03-cron.sql` | cron `vt-orders` minutos 4/19/34/49, últimos 2 días (lejos del sync del minuto 13) |
| `sql/04-arbol.sql` | árbol tipo Ads Manager: `vt_attr_resuelve(camp, cont, term)` y `vt_attr_arbol(clave, desde, hasta)` |
| `edge/vt-orders/index.ts` | trae pedidos por GraphQL Admin con `customerJourneySummary` (first/lastVisit + utmParameters). Credenciales de Shopify por client_credentials guardadas en `vt_secrets` (`shopify_shop`, `shopify_client_id`, `shopify_client_secret`). Body `{"dias": 2}` o `{"desde","hasta"}` |
| `_instala.py [sql\|secretos\|clave\|edge\|cron\|todo]` | instala todo en la base (usa `_pg.py` de la Growth Guide) |
| `_backfill.py desde [hasta]` | carga día por día llamando al edge |
| `web/index.plantilla.html` | la web (estática, llave anon `__ANON__`, solo llama a las RPC con la clave) |
| `deploy.sh` | publica (`SUPABASE_ANON_KEY` y `VERCEL_TOKEN` por variable) |
| `_prueba_web.py` | prueba headless en móvil (necesita `_mide_movil.py` de `D:\apify\marca4\scripts`) |

## Cómo se asigna un pedido a un anuncio

Orden: `utm_term` (adset) → `utm_content` (anuncio; numérico = id de anuncio, o «vid1/img2» = primer
token del nombre del anuncio dentro del adset de `utm_term`) → `marca2_bNNN` → id de campaña. Por eso
**las utm de los anuncios importan** (ver `pixel-y-utm.md`). En 30 días, 34 de 4.105 ventas quedaron sin
anuncio (anuncios viejos sin utm).

## Instalar para otra marca

1. Growth Guide de la marca instalada (kit). Las tablas de la atribución usan el prefijo de esa
   instancia: en Marca2 es `vt_`; con el kit es `gg_`. **POR CONFIRMAR:** el SQL está escrito para
   `vt_*` y la zona `America/Santiago` (`diaChile()` en el edge): para otra marca hay que cambiar
   prefijo, zona y FX antes de instalar. No está generalizado todavía.
2. Credenciales Shopify de la app propia (client_credentials) en `~/shopify_data/<slug>/creds.json`
   (MARCA: `shopify.creds`). `_instala.py secretos` las copia a la tabla de secretos (no al plugin).
3. `python _instala.py todo` → `python -u _backfill.py <desde>` → `bash deploy.sh` (con
   `SUPABASE_ANON_KEY`, `VERCEL_TOKEN`).
4. Clave de la web: `_instala.py clave` la genera y guarda su hash bcrypt en la base
   (`attr_clave_hash`); la clave en claro queda en un archivo local de secretos, **nunca en el plugin**.

## Lectura

Comparar `Meta dice` contra `reales` por batch. Meta empieza y otro canal cierra en ~180 pedidos/semana
(→ Directo, Google, WhatsApp, Klaviyo); esos los reclaman Meta Y el otro canal. El MER (ventas Shopify ÷
gasto total) es el número de la tienda; el ROAS de Meta es el de la plataforma.
