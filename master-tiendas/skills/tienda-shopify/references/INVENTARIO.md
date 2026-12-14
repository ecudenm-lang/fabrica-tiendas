# Inventario · tienda-shopify (cosecha del 17-nov-2026)

Todo se COPIÓ (los originales siguen sirviendo a marcas vivas). Ningún script se reescribió; solo se agregaron
comentarios `# MARCA: <clave de marca.json>` junto a constantes con ids. Secretos: ningún script copiado tenía un
secreto literal (todos leen `~/shopify_data/<slug>/creds.json`). Único reemplazo: el `client_id` de la app en
`checkout/claude-ops/shopify.app.toml` → `REEMPLAZAR_CLIENT_ID_DE_LA_APP` (no es secreto, pero es de una tienda).

Abreviaturas de origen: `VP` = `D:\apify\marca4\scripts\` · `CL` = `D:\apify\marca2\chile\scripts\` ·
`AR` = `D:\apify\marca2\argentina\scripts\` · `SP` = `D:\apify\marca2\chile\entrega_sin_plazo\` ·
`VT` = `D:\apify\marca1\` · `CO` = `D:\apify\marca2\chile\claude-ops\`.

Dependencias rotas a propósito (rutas absolutas a carpetas de marca en `sys.path.insert`): se dejan como están y
se resuelven en el sprint 1 apuntando a `scripts/conexion/` y `scripts/qa_movil/`. Lo marcado «usa `_pdp_v2`» o
«usa `_pdp`» importa `token()/asset()` de la PDP de Marca4 (no copiada: es contenido); el reemplazo es
`conexion/_cl.py`.

## Copiados

| script copiado | origen | para qué | ids / datos a parametrizar (clave `marca.json`) |
|---|---|---|---|
| `conexion/_cl.py` | CL `_cl.py` (05-oct) | **helper canónico** token/gql/rest/asset + `tema_main()`. Elegido sobre `_ar.py` (21-sep, TEMA fijo) porque edita el tema publicado del momento | `CREDS` → `shopify.creds` |
| `conexion/shop_multitienda.py` | VT `nativos\shop.py` | helper con varias tiendas, cache de token, bytes UTF-8 | dict `CREDS` con 2 rutas → `shopify.creds` |
| `conexion/_vt.py` | VT `checkout_review\_vt.py` | helper mínimo de Marca1 (lo importan `_pon_review*`, `_pagos`) | ruta creds → `shopify.creds` |
| `conexion/shopify_read.ps1` | `~\shopify_data\shopify_read.ps1` | lector PowerShell (shop/orders/checkouts/summary) | `$dir` con usuario de Windows |
| `tema_backup_y_masivos/_quita_plazos.py` | SP (12-nov) | cambio masivo de texto en tema + páginas, `--seco`, aserción, backup | `PAGINAS` (ids) → `destinos.advertoriales`; `REEMPLAZOS` son de Marca2 CL |
| `tema_backup_y_masivos/_restaura.py` | SP | restaurar entero o campo a campo sin pisar al equipo | carpeta `backup_20261112_155629` |
| `tema_backup_y_masivos/_aviso_paro.py` | SP | poner/quitar un aviso marcado (`data-aviso-paro`) en FAQ y política | textos del aviso; carpeta de backup |
| `tema_backup_y_masivos/_fotos.py` | SP | reemplazar una foto en su lugar con `fileUpdate originalSource` | `FOTOS` (handles + MediaImage gid) → `shopify.fotos_principales` (clave nueva) |
| `tema_backup_y_masivos/edita_badge.py` | SP `fotos_sin_plazo\` | repintar el texto de un sello dentro de una foto | ruta de la fuente Outfit en un scratchpad viejo; coordenadas del sello |
| `tema_backup_y_masivos/archivos_con_plazo.json` | SP | ejemplo de lista de claves del tema para un cambio masivo | — (ejemplo, 1,5 KB) |
| `tema_backup_y_masivos/_cyber_buybox_todas.py` | CL (05-oct) | insertar un bloque en N plantillas antes del ATC | `PLANTILLAS`, `BK` (ruta backup) |
| `tema_backup_y_masivos/_cyber_figma_todas.py` | CL | copiar una sección de una plantilla a las demás | plantillas, `BK` |
| `tema_backup_y_masivos/_cyber_col_precios.py` | CL | setting nuevo en una sección + reintento | `PRECIOS` (handles/precios) → `oferta.packs` |
| `tema_backup_y_masivos/_ahorro_real_cyber.py` | CL | parche del % OFF de Kaching en `theme.liquid` | `BK` (ruta), `PCT` |
| `rebrand/_rebrand.py` | VP (30-ago) | paleta global del tema + `--revertir` | `CREDS`, `TEMA`, colores → `identidad.paleta` |
| `rebrand/_home.py` | VP | home: textos, reseñas, cifras, `pon()` richtext | `CREDS`, `TEMA`, textos de Marca4 |
| `rebrand/_home_vp.py` | VP (31-ago) | home: colores en secciones, imágenes, enlace del hero, aserción | `CREDS`, `TEMA`, `COLORES`, `IMAGENES`, `ENLACES` |
| `rebrand/_footer_politicas.py` | VP (31-ago) | políticas (`shopPolicyUpdate`) + footer + `--dominio` | `CREDS`, `TEMA`, tablas `MARCA`/`DOMINIO` → `marca.nombre`, `marca.dominio` |
| `rebrand/_logo.py` | VP | 3 direcciones de logo con Higgsfield CLI | ruta del CLI, prompts de Marca4 |
| `rebrand/_sube_logo.py` | VP | logo transparente por umbral + favicon + Files + `settings.logo` | `CREDS`, `TEMA` → `identidad.logo` |
| `rebrand/_logos_pago_viejos.py` | VP (22-sep) | snippet de logos de pago desde los SVG del tema | usa `_pdp_v2` |
| `rebrand/_pdp_carrito.py` | VP (31-ago) | texto del botón en 2 sitios + «Ahorras» gateado por locale | `CREDS`, `TEMA`, ids de bloque de la plantilla |
| `rebrand/_drawer_90.py` | VP (4-sep) | garantía del drawer (setting global) | usa `_pdp`; id de bloque → `oferta.garantia_dias` |
| `clonar/INSTALAR_FUNNEL_AR_ejemplo.md` | `D:\apify\marca2\argentina\INSTALAR_FUNNEL_AR.md` | instructivo probado de instalar PDP+advertorial en otra tienda con el mismo tema | URLs/handles de Marca2 AR |
| `clonar/_blinda_css.py` | AR (21-sep) | blindar CSS trasplantado contra el tema | — |
| `clonar/_sube_imagenes.py` | AR | subir lote a Files con nombre estable, resumible | prefijo `marca2-ar-`, rutas de assets |
| `clonar/_pdp_mx.py` | VP (15-sep) | clonar plantilla a otro país con sustituciones y aserción | usa `_pdp_v2`; rutas de backup, tabla de país |
| `clonar/_copia_imgs_pdp_nueva.py` | CL (01-oct) | compartir galería entre productos sin duplicar | `ORIG`, `DEST` (Product gid) |
| `markets_y_envios/home_uk_ajo.py` | VT `nativos\` | traducciones por `translationsRegister` (texto, imágenes y enlaces por idioma) | `RID` (tema) → `shopify.tema_id`, `LOCALE` |
| `markets_y_envios/_envios_andreani.py` | AR (29-sep) | zonas y tarifas por `deliveryProfileUpdate` en lotes, seco/aplica/verifica | `PERFIL`, `GRUPO` → `shopify.envios.*` (clave nueva); lee un .md de Descargas |
| `productos/_crea_producto.py` | VP (30-ago) | crear producto en borrador + galería optimizada | `CREDS`, datos del producto → `producto.*` |
| `productos/_bundles.py` | VP | packs como variantes nativas (luego deshecho) | `CREDS`, `PRODUCTO` → `shopify.producto_id` |
| `productos/_quita_bundles.py` | VP | volver a 1 variante para Kaching | `CREDS`, `PRODUCTO` |
| `productos/_sube_cuponera.py` | VP (6-sep) | producto digital regalo: Files + productCreate + variantes + publicar + precio fijo por lista | `LISTA_CHILE`, `PUBLICACIONES` → `shopify.markets` (clave nueva) |
| `productos/_sube_regalos.py` | VP (31-ago) | subir imágenes y PDF a Files (`FILE` vs `IMAGE`) | `CREDS`, rutas |
| `descuentos/_codigo_upd.py` | VP (7-sep) | `discountCodeBasicUpdate` | usa `_pdp_v2`; DiscountCodeNode → `oferta.codigo_descuento` |
| `descuentos/_prueba_codigo.py` | VP | link `/discount/` + Kaching + `/cart.js` en headless | dominio, handle, utm |
| `kaching/_kaching_como_pack.py` | CL (05-oct) | mismo bloque Kaching en dos plantillas | plantillas, `BK` |
| `kaching/_ctas_kaching.py` | CL (01-oct) | CTA de secciones → bloque de packs | secciones, `BK` |
| `kaching/_sticky_packs.py` | AR (29-sep) | sticky propio que baja a Kaching, `--quita` | plantilla, id del sticky del tema |
| `kaching/_regalos_kaching.py` | VP | imágenes de regalo 500×500 normalizadas | rutas |
| `kaching/_atc_live.py` | VP (3-sep) | reproduce la pérdida del ATC de Kaching (red + consola) | URL; `sys.path` a VP |
| `checkout/claude-ops/` (toml, package.json, `.graphqlrc.js`, `.gitignore`, 6 extensiones: toml, package.json, tsconfig, `src/`, `locales/`, README) | CO | app de extensiones de checkout | `client_id` (reemplazado), `uid` de cada extensión, textos «Marca2» |
| `checkout/_checkout_vivo.py` | CL (01-oct) | captura del checkout a 390 | `VARIANTE` |
| `checkout/_prueba_checkout.py` | AR (29-sep) | campos y métodos de envío del checkout | `VAR`, `TIENDA` → `marca.dominio` |
| `checkout/_prueba_pago_mp.py`, `_prueba_mp_visible.py` | AR (13-nov) | redirección a Mercado Pago sin pagar | — (importa `_prueba_checkout`) |
| `checkout/_pon_review.py`, `_pon_review_o.py`, `_pon_review_stack.py` | VT `checkout_review\` (11-nov) | textos del checkout por `locales/es.json` | `TEMA`, texto de la reseña |
| `checkout/_prueba_anchos.py`, `_mira_checkout.py` | VT `checkout_review\` | probar cortes de línea sin tocar la tienda; capturar el checkout por permalink | dominio, variante |
| `checkout/_pagos.py`, `_pagos_resumen.py` | VT `checkout_review\` | mezcla de métodos de pago por mes | — (escribe `_pedidos_pagos.json` local) |
| `qa_movil/_mide_movil.py` | VP (31-ago) | Chrome headless + CDP móvil real (lo usan casi todos) | `CHROME` (ruta Windows) |
| `qa_movil/_verifica_sticky.py` | VP | sticky en 3 momentos del scroll | `URL` |
| `qa_movil/_captura.py`, `_capta_bloques.py`, `_compara.py`, `_compara_pdp.py` | AR (21-sep) | capturas por bloque y comparación por estilos calculados | URLs; `_capta_bloques`/`_compara_pdp` importan `_pdp_mapa` (AR, no copiado: es mapa de contenido) |
| `qa_movil/_sesiones_shopify.py` | VP (3-sep) | ShopifyQL de sesiones y ATC | ruta creds |

## Elegidos entre varias copias

- Helper: `_cl.py` (CL, 05-oct) sobre `_ar.py` (AR, 21-sep, idéntico salvo `TEMA` fijo), `_vs.py` (Marca1, envuelve
  `_ar`), `_vt.py` y el `token()` repetido dentro de cada script de Marca4. `_cl.py` es el más nuevo y el único
  que resuelve el tema publicado.
- Extensiones de checkout: `claude-ops\extensions\*\src` (desplegadas, la de `vt-confianza` editada el 12-nov) sobre
  `chile\checkout_src\` (copias validadas del 01-oct, más viejas).
- `_mide_movil.py`: una sola versión (VP, 31-ago); otras skills del plugin tienen su propia copia idéntica.

## Encontrado y NO copiado (por qué)

| qué | dónde | por qué no |
|---|---|---|
| `_tok.txt` | VP | contiene un token `shpat_` (muerto, pero secreto) |
| `judgeme_token.txt`, `figma_token.txt`, todos los `creds.json` | `~\shopify_data\` | secretos; solo se documentó la forma de `creds.json` |
| `_pdp*.py`, `_pdp_v2.py`, `_pdp_fix*.py`, `_pdp_copy.py`, `_galeria*.py`, `_advertorial*.py`, `_pdp_ar*.py`, `_pdp_clorofila.py`, `_pdp_early.py`, `_pdp_cyber_early.py`, `_pdp21_aviso_cyber.py`, `pdp_v3\*`, `entrega\` (paquete AR) | VP, CL, AR, VT | contenido de PDP/advertoriales/galería: skill `tienda-contenido` y `biblioteca\pdp-base\` |
| `_fix_comparativa*.py`, `_iconos_bullets.py`, `_widget_93_sube.py`, `_fix_barra_oferta.py`, `_pdp_subtitulo_movil.py` | VP | parches puntuales de PDP (ejemplos de los gotchas ya documentados en `rebrand-tema.md` y `qa-movil-aserciones.md`) |
| `_cyber_banner_figma.py`, `_adv_cl_fix.py`, `_swap_*.py`, `_sube_imgs.py` | CL | puntuales de una campaña o de imágenes; el patrón ya está en los copiados |
| `_anmat_pdp.py`, `_sello_anmat.py`, `_reetiqueta_livoria.py`, `_spec_*.py`, `_gen_*.py`, `_grok_one_ar.mjs` | AR | contenido / generación de imágenes |
| `pdp_liviandad_fix\_aplica.py`, `_diseno_cl.py` | `D:\apify\marca2\argentina\` | igualar diseño de PDP entre tiendas (contenido); idea útil para el clonado: copiar `<style>` verificando que el HTML no cambia |
| `_backup_ads_cbo.py`, `_lanza_*.py`, `_revierte_destinos.py`, `utm_fix\*` | VP, VT | Meta: skill `tienda-creativos` |
| `klaviyo_no_enviados\*` | SP | Klaviyo/Shipit: skill `tienda-klaviyo` |
| `_shopifyql.py`, `informe_panda7\*` | VT | medición: skill `tienda-medicion` |
| `buen_fin\*` | VT | piezas de campaña (imágenes) |
| `diag_pdp*.ps1`, `fetch_live_adxes.ps1`, `apply_fixes.ps1`, `create_page.ps1` | `~\shopify_data\` | diagnósticos puntuales de canela (jul); el patrón PowerShell queda en `shopify_read.ps1` |
| backups (`backup_tema\`, `backup_20261112_155629\`, `_es_json_*.json`, `_checkout_branding_*.json`) | todas | DATOS de marca, no plantillas |
| `.shopify\`, `.git\`, `.vscode\`, `node_modules\`, `dist\`, `shopify.d.ts`, `package-lock.json` | CO | generado / dependencias |

## Lo que NO existe como script (hecho a mano o inline, documentado en references)

- Clonar un tema completo tienda→tienda (`clonar-tema.md`).
- `checkoutBrandingUpsert` (inline con `_cl.gql`, 01/07-oct) (`checkout-propio.md` §2).
- `discountCodeBasicCreate` (inline / conector) (`descuentos.md`).
- `marketUpdate` con `currencySettings`, `priceListFixedPricesAdd` para el producto principal (inline, 15-sep).
- Cambio de moneda base y nombre de la tienda: a mano por el usuario.
- Kaching: por Chrome con `computer`.
