# Inventario · tienda-operacion (cosecha del 17-nov-2026)

Todo COPIADO (los originales no se tocaron). Rutas relativas a `skills/tienda-operacion/scripts/`.
Claves de `plantillas/marca.example.json` entre corchetes.

## Secretos reemplazados

| variable | antes |
|---|---|
| `META_TOKEN` | `D:\CarpetaAnterior\growth-marca3\secrets\meta-marca3-token.txt` (leído en 9 scripts: zombie ×3, `_copia_cuenta.py`, `_lanza.py`, `profit/meta.py`, `_inventario.py`, `historia_tienda/meta.py`) |
| `ELEVENLABS_API_KEY` | `D:\CarpetaAnterior\tools\elevenlabs_key.txt` (`_baja_scribe.py`) |
| credenciales de Shopify | NO están en el plugin: `_vs.py` y `_ar.py` leen `~/shopify_data/<tienda>/creds.json` en la máquina [shopify.creds] |

Los scripts que importan `_copia_cuenta` (`_relanza_6am.py`, `_arranque_6am.py`, `_campanas_on_off.py`)
y `_lanza` (`_edita_799.py`) heredan el token de ahí.

## Copiado

| copiado | origen | para qué | ids a parametrizar [clave] |
|---|---|---|---|
| `profit/profit.py` | `D:\apify\marca1\informe_panda7\profit.py` (24-oct) | profit por día | `COGS` [producto.cogs_por_pack]; filtro de títulos [producto.nombre]; zona `CL` |
| `profit/q.py`, `profit/meta.py` | `informe_panda7\` | ShopifyQL y Graph API con reintentos | `ACT = act_<ID_CUENTA>` [meta.cuenta]; `sys.path` a `pdp_v3` |
| `profit/_vs.py` | `D:\apify\marca1\pdp_v3\_vs.py` | token Shopify Marca1 (client_credentials) | `CREDS`, `TEMA = 123456789012` [shopify.creds, shopify.tema_id]; `sys.path` a `marca2\argentina\scripts` |
| `profit/_ar.py` | `D:\apify\marca2\argentina\scripts\_ar.py` | helpers `gql`/`rest`/`asset` que usa `_vs.py` | `CREDS` de Marca2 AR (solo si se llama `_ar.token()`) |
| `zombie/_pasa_zombie_marca1.py` | `D:\apify\marca1\zombie\_pasa_zombie.py` (20-oct; canónico, los `_bk_*` son copias con otras tandas en `ORIGEN`) | paso a Zombie, un adset por anuncio | `ACT` [meta.cuenta], `ZOMBIE` [meta.campanas.zombie], `MOLDE`, `ORIGEN` |
| `zombie/_pasa_zombie_marca2.py` | `D:\apify\marca2\nativos_estratega\_pasa_zombie.py` (01-nov) | paso a Zombie, un adset por adset | `ACT` 1234567890123456, `ZOMBIE` 123456789012345678, `ORIGEN`, `TOPE` |
| `zombie/_baja_bid.py` | `D:\apify\marca1\zombie\_baja_bid.py` | techo de toda la Zombie | `ZOMBIE` [meta.campanas.zombie] |
| `copia-cuentas/_copia_cuenta.py` | `D:\apify\marca1\lanzamiento_panda5\_copia_cuenta.py` (05-nov) | copiar activos a otra cuenta. **Canónico**: generaliza `_copia_a_panda5.py` | `ORIGEN` 123456789012345 [meta.cuenta], `DLG` 123456789012345, `TRABAJOS` (campañas y top 10 Zombie) |
| `copia-cuentas/_relanza_6am.py`, `_arranque_6am.py`, `_campanas_on_off.py` | `lanzamiento_panda5\` | relanzar con `start_time`, poner `start_time`, on/off de campañas | `P5` 1234567890123456, campañas del 05-nov, `START` 2026-11-06T06:00-0600 |
| `edicion-masiva/_edita_799.py` | `D:\apify\marca1\lanzamiento_bofu\_edita_799.py` (25-oct) | editar anuncios vivos a una oferta nueva | `GEN` (carpeta de imágenes), precios, JSON del lanzamiento |
| `edicion-masiva/_lanza.py` | `lanzamiento_bofu\_lanza.py` (12-oct) | dependencia de `_edita_799.py` (crea creativos con la receta BOFU). Puede repetirse en `tienda-creativos` | `ACT`, `PIXEL` 123456789012345 [meta.pixel], `PAGE` 123456789012345 [meta.pagina_pdp] |
| `lecturas/informe_creativos/*.py` (18) + `_analisis_paginas.md` | `D:\apify\marca1\informe_panda7\` (15-oct) | informe de creativos y embudo por destino | `ACT`, `OUT` (ruta absoluta), fecha de corte `2026-05-28`, rutas a `zigpoll\_respuestas.json` |
| `lecturas/historia_tienda/*.py` (18) | `informe_panda7\historia_2026-10-23\` | «por qué cayó la tienda» | `ACT`, cuentas en `otras.py`, fechas |

## NO copiado y por qué

| qué | por qué |
|---|---|
| `lanzamiento_panda5\_copia_a_panda5.py` | versión anterior de `_copia_cuenta.py` (mismo método, una sola cuenta destino fija) |
| `lanzamiento_panda5\_lanza_dlg_*.py`, `_lanza_dlg_buenfin.py` | lanzadores de batches en DLG: son de la fase de creativos (`tienda-creativos`) |
| `zombie\_pasa_zombie_bk_*.py` | respaldos con tandas viejas en `ORIGEN` |
| `lanzamiento_bofu\_lanza_rt.py`, `_lanza_b142.py` | lanzadores (fase de creativos) |
| `_IDS_*.json`, `_FUENTE_*.json`, `_ZOMBIE_IDS.json`, `_RT_*IDS.json`, `_log*.txt`, `_PREVIEWS*.txt`, `_thumb_*.jpg` | ids y logs de corridas (datos) |
| `informe_panda7\*.json`, `_chk.js` (562 KB), `paginas\`, `historia_2026-10-23\*.json` | datos y volcados |
| `marca2\nativos_estratega\_lanza_nativos.py`, `_arma_plan.py`, `FICHAS.md`, `copy_*.md` | lanzamiento de nativos (fase de creativos) |

## Rutas absolutas que siguen dentro (a parametrizar)

`sys.path` a `D:\apify\marca1\pdp_v3` (en `q.py` y los ShopifyQL), a `D:\apify\marca2\argentina\scripts`
(`_vs.py`), `OUT = D:\apify\marca1\informe_panda7` (`_inventario.py`), `GEN = D:\apify\marca1\bofu\gen799`
(`_edita_799.py`). Al usarlos desde el plugin, correr con la carpeta del script en `sys.path` o ajustar estas líneas.
