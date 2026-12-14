# Inventario · tienda-medicion (cosecha del 17-nov-2026)

Todo COPIADO (los originales no se tocaron). Rutas relativas a `skills/tienda-medicion/scripts/`.
Claves de `plantillas/marca.example.json` entre corchetes.

## Variables de entorno que reemplazan secretos

| variable | qué es | dónde se usaba en archivo |
|---|---|---|
| `META_TOKEN` | token de Meta (EAA…) | `growth-marca3\secrets\meta-marca3-token.txt` |
| `SUPABASE_ACCESS_TOKEN` | token de la Management API (sbp_…) | `growth-marca3\secrets\supabase-pat-token.txt` |
| `SUPABASE_SERVICE_ROLE_KEY` | service_role de Supabase (eyJ…) | `growth-marca3\secrets\supabase-service-role.txt` |
| `SUPABASE_ANON_KEY` | llave anon/publishable (pública, pero no se deja escrita) | metida en los HTML |
| `VERCEL_TOKEN` | deploy de los dashboards | `growth-marca3\secrets\vercel-token.txt` |
| `CLARITY_TOKEN` | Clarity Data Export | `tools\clarity_key.txt` |
| `ATRIB_CLAVE_WEB` | clave de la web de atribución | `atribucion-marca2\secrets\clave_web.txt` |
| `CONTA_META_TOKEN` | token del usuario del sistema «Contabilidad» | `secrets\token_contador_descuentados.txt` |
| `AGENCIA_SECRETS_DIR` | carpeta local donde el contador guarda su secreto de cron | `growth-marca3\secrets` |
| `__PW__` (placeholder) | clave cosmética del dashboard (`var PW`) | `dashboard.plantilla.html`, `marca.config.plantilla.json` |
| `__SUPABASE_ANON_KEY__` (placeholder) | anon key en el HTML del hub y en el config; llave `sb_publishable_…` en `contador/web/index.html` | idem |
| `__SYNC_SECRET__` (placeholder) | **el `sync_secret` del edge estaba escrito en claro** en el botón «⇄ Sincronizar Meta» del dashboard del hub (línea ~3417, `headers:{"x-sync-secret": …}`) | `dashboard.plantilla.html` |

> **Aviso de seguridad (17-nov):** el dashboard publicado del hub (`vercel-deploy-lac-two.vercel.app`)
> lleva el `sync_secret` dentro del JS, así que cualquiera con la URL puede disparar `bz-sync` (y con
> `set_token`, cambiar el token de Meta guardado). La Growth Guide del kit ya lo resolvió con la RPC
> `*_sincronizar()` (la base llama al edge; el secreto no pasa por el navegador). Recomendación: portar
> ese patrón al hub y rotar `bz_secrets.sync_secret`. No se tocó nada en vivo.

Los edges no tienen secretos en código: leen `SUPABASE_URL`/`SUPABASE_SERVICE_ROLE_KEY` de `Deno.env`
y el token de Meta y el `sync_secret` de la tabla `*_secrets`. Los cron leen el secreto de la tabla
(verificado en vivo el 17-nov: el job 3 no tiene el secreto escrito).

## Copiado

| copiado | origen | para qué | ids a parametrizar [clave] |
|---|---|---|---|
| `hub-bz/edge/bz-sync/index.ts` | `growth-marca3\edge\bz-sync\index.ts` (07-oct) | edge del hub. **= v22 desplegada** (comparado con `get_edge_function` el 17-nov) | `FALLBACK_ACCOUNTS`, `PANDA7` = 123456789012345 [meta.cuenta]; `PRODS` (productos y BEP) [hub.producto_hub, finanzas.roas_equilibrio] |
| `hub-bz/sql/ddl_bz_vivo_2026-09-28.sql` | `growth-marca2\_bz_ref\ddl_bz.sql` | DDL completa del hub (la más reciente en disco) | — |
| `hub-bz/sql/04-parche-2026-10-07.sql` | **escrito aquí** desde la base viva (solo lectura) | CHECK `sin_definir` + cron `bz-sync-cloud` | ref en URL [hub.supabase] |
| `hub-bz/sql/01-schema.sql`, `02-vistas.sql`, `03-permisos.sql` | `growth-marca3\build\` (16-jul) | SQL original del white-label (superado por la DDL viva; se guarda por los comentarios) | ref [hub.supabase] |
| `hub-bz/web/dashboard.plantilla.html` (250 KB) | `growth-marca3\build\dashboard-marca3.html` (07-oct, = el publicado) | dashboard del hub | `SB_URL` [hub.supabase]; dominio/marca/productos dentro del JS |
| `hub-bz/web/vercel.json` | `growth-marca3\vercel-deploy\vercel.json` | sin caché | — |
| `hub-bz/deploy.sh` | `growth-marca3\deploy.sh` | publica el dashboard | scope `trueprofit` |
| `hub-bz/marca.config.plantilla.json` | `growth-marca3\marca.config.json` (07-oct) | config del white-label (histórico, canela) | cuenta, píxel, páginas, campañas |
| `hub-bz/herramientas/_deploy_edge.py` | `growth-marca3\vp\_deploy_edge.py` | deploy del edge desde disco | `REF` [hub.supabase] |
| `hub-bz/herramientas/_pg.py` | `growth-marca2\scripts\_pg.py` | SQL por Management API | `REFS` bz/vt [hub.supabase] |
| `hub-bz/herramientas/_dump_bz.py` | `growth-marca2\scripts\_dump_bz.py` | vuelca la DDL viva (solo lectura) | ruta `OUT` |
| `hub-bz/herramientas/_registra_vp4.py` | `growth-marca3\vp\_registra_vp4.py` (12-sep) | sembrar batches y anuncios en el hub desde los JSON del lanzador. **Canónico**: el más nuevo y el único que acepta números de batch por argumento; vp/vp2/vp3 eran pasadas anteriores del mismo patrón | `CAMP`, `CUENTA` (campana1), producto `Marca4CL`, rutas de JSON [meta.campanas.one_cbo, meta.cuenta] |
| `hub-bz/herramientas/sync_meta.py` | `growth-marca3\sync_meta.py` | sync local/backfill (lee `marca.config.json`) | config |
| `hub-bz/herramientas/calc_bep.py` | `growth-marca3\calc_bep.py` | BEP por mercado | tablas de costo dentro [producto.cogs_por_pack, finanzas.comision_pagos] |
| `hub-bz/herramientas/ficha_numeros_uk.py` | `growth-marca3\ficha_numeros_uk.py` | ficha M / kill día 3 / cap Zombie | precios y COGS del ajo UK dentro |
| `hub-bz/herramientas/parse_research.py` | `growth-marca3\parse_research.py` | carga research al hub | config |
| `hub-bz/herramientas/_nocache_server.py` | `growth-marca3\build\_nocache_server.py` | servir el HTML en local sin caché | — |
| `growth-guide-kit/**` | `growth-marca2\_kit\growth-guide\` (20-oct) | **kit genérico** de Growth Guide para una marca nueva; sin ids ni claves (el armador lo garantiza) | todo vía `config.json` |
| `growth-guide-kit/_arma_kit_desde_marca2.py` | `growth-marca2\scripts\_arma_kit.py` | regenera el kit desde el código vivo de Marca2 | ref y cuenta de Marca2 (los busca para borrarlos) |
| `atribucion/**` (edge, sql 01-04, web, `_instala.py`, `_backfill.py`, `_prueba_web.py`, `deploy.sh`) | `atribucion-marca2\` (07-oct) | atribución real pedido → anuncio | ref `lsdeiygbpyrbsiujkpzq` [hub.supabase], prefijo `vt_`, zona Santiago, `EARLY` (producto early access), creds `marca2_cl` [shopify.creds] |
| `clarity/clarity_report.ps1`, `funnel_report.py` | `D:\CarpetaAnterior\tools\` | lectura Clarity | PDP y landings de Marca3 escritas en `funnel_report.py` [destinos] |
| `zigpoll/_analiza.py`, `zigpoll_postcompra.plantilla.json` | `D:\apify\marca1\zigpoll\` | clasificar respuestas post-compra; plantilla de la encuesta | regex del ajo; FX |
| `utm/_audita.py`, `_pone_utm.py` | `D:\apify\marca1\utm_fix\` (27-oct) | auditar y poner utm a anuncios vivos con el mismo post | cuenta vía `meta.py` [meta.cuenta]; `sys.path` a `informe_panda7` |
| `reporte-xlsx/build_xml_mx7d.py` (canónico), `build_xml.py`, `bz_knowledge.py`, `_transform_7d.py` | `D:\CarpetaAnterior\reporte_meta\` | XLSX Growth Guide por cirugía XML | rutas del master y del tool-result; mapas de Marca3 |
| `contador/**` | `D:\CarpetaAnterior\contabilidad-ads\` | referencia: comparte la base del hub | cuentas y dominios en `sql\003`, `007`, `008`, `009`; ADC12 en el edge |

## Rutas absolutas que siguen dentro de los scripts (a parametrizar)

`sys.path` a `D:\CarpetaAnterior\growth-marca2\scripts` (atribución, `_dump_bz.py`), a
`D:\apify\marca1\informe_panda7` (utm), a `D:\apify\marca4\scripts` (`_prueba_web.py`);
rutas de JSON del lanzador en `_registra_vp4.py`; `OUT` de `_dump_bz.py`; volcado de `funnel_report.py`.

## NO copiado y por qué

| qué | por qué |
|---|---|
| `growth-marca3\secrets\`, `growth-marca2\secrets\`, `atribucion-marca2\secrets\`, `tools\*_key.txt` | secretos |
| `growth-marca3\vp\_registra_vp.py`, `_registra_vp2.py`, `_registra_vp3.py` | versiones anteriores de `_registra_vp4.py` (mismo patrón, batches fijos) |
| `growth-marca3\edge\bz-sync\_edge_v16.txt`, `_v18_antes.txt`, `_v19_antes_marca1.txt`, `_payload.json` | respaldos de versiones viejas del edge |
| `growth-marca3\build\_bk_dashboard*.html`, `vercel-deploy\index.html`, `*.log` | respaldos y copia idéntica del dashboard; logs |
| `growth-marca3\postbuild.py` | paso único del build white-label de julio (ya aplicado) |
| `growth-marca3\_video_winners.json`, `_ficha_uk.json`, `_transcribe_targets.json` | datos |
| `growth-marca3\redesign\`, `imitacion\`, `FALTA.md`, `HALLAZGOS.md`, `ARREGLOS_WHITELABEL.md` | docs largos de diseño/historia; citados por ruta |
| `growth-marca2\web\`, `_deploy\`, `_prueba\`, `edge\vt-sync\`, `sql\` de la instancia, `_port_dashboard.py`, `_build_sql.py` | instancia de Marca2 (con su anon key y clave); el kit es la versión genérica y más nueva (`gg-sync` 20-oct > `vt-sync` 30-sep). `_port_dashboard.py` además trae la anon key de Marca3 |
| `growth-marca2\_kit_fijos\` | idéntico al kit salvo `plantillas\` (el kit lo contiene) |
| `growth-marca2\_bz_ref\seeds_bz.json` | filas de configuración (datos) |
| `atribucion-marca2\_deploy\`, `_prueba\` | build y capturas |
| `reporte_meta\*.xlsx/*.docx/*.json/_xmlbuild\`, `build2.py`, `xlsx_*.py`, `build_docx_spain.py`, otros | datos y versiones openpyxl descartadas por el método XML |
| `zigpoll\_respuestas.json`, `_analisis.json`, `_q*.txt` | datos de clientes |
| `tools\CLARITY_AUTOMATIZACION.md` | resumido en `clarity.md` (lo pendiente queda citado) |
| `contabilidad-ads\*.log`, `conta-meta\.gitignore` | logs |
