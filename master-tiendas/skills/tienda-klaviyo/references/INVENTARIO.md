# Inventario de la cosecha · tienda-klaviyo (17-nov-2026)

Todo se COPIÓ (los originales siguen en su sitio, sin tocar). Claves de `marca.json` según
`plantillas/marca.example.json`; las marcadas *(propuesta)* todavía no existen en el esquema.

Claves propuestas para el esquema: `klaviyo.metricas` (`placed_order`, `checkout_started`,
`viewed_product`), `klaviyo.codigos` (`bienvenida`, `carrito`, `vip`, `gracias`),
`klaviyo.flows_base` (ids de los flows que se clonan), `shopify.codigos.<CODIGO>.node`.

## Secretos

| qué | dónde estaba | cómo quedó |
|---|---|---|
| API key privada de Klaviyo | leída de `D:/CarpetaAnterior/tools/klaviyo_key.txt` en 8 scripts (no estaba pegada en ningún script) | `os.environ['KLAVIYO_API_KEY']`; en `exporta_flows.py`/`importa_flows.py`: `--key RUTA.txt` o `KLAVIYO_API_KEY` |
| credenciales Shipit | ya venían por entorno | `SHIPIT_EMAIL`, `SHIPIT_TOKEN` (sin cambios) |
| token Shopify | los scripts lo piden a un helper (`_cl.token()`, `_pdp_v2.token()`) que lee `client_credentials` de `~/shopify_data/…/creds.json` | sin cambios; helpers NO copiados (son de `tienda-shopify`) |

Búsqueda hecha sobre todo lo copiado: 0 `pk_…`, 0 `shpat_`/`shpss_`, 0 `client_secret`, 0 passwords.
Correos que aparecen: solo remitentes de marca (`correo@ejemplo.com`, `correo@ejemplo.com`)
y ejemplos (`correo@ejemplo.com`). Ningún perfil ni email de cliente.

## Scripts

| archivo copiado | origen | para qué | ids / rutas a parametrizar (clave) |
|---|---|---|---|
| `scripts/paquete/exporta_flows.py` | `KLAVIYO_PAQUETE/` (03-nov) | exporta flows (definición, HTML de las copias, ids con nombre, árbol legible). Solo lee | — (key por arg/entorno) |
| `scripts/paquete/importa_flows.py` | `KLAVIYO_PAQUETE/` (03-nov) | recrea flows exportados en otra cuenta; ensayo / `--crear` → draft | `--prefijo` (`marca.nombre`+`marca.pais`), `--from-email` (`klaviyo.remitente`). Uso real con `--crear`: POR CONFIRMAR |
| `scripts/marca4/transforma_vp.py` | `KLAVIYO_PAQUETE/referencia_marca4/` = `KLAVIYO_VP/` (idénticos) | motor de cambio de marca: enlaces, paleta, imágenes, copy + `comprueba()` | `DOMINIO` (`marca.dominio`), `CORREO` (`klaviyo.remitente`), `PALETA` (`identidad.paleta`), cuenta CDN `KLV017` (`klaviyo.cuenta` de origen), `COPY` (códigos `klaviyo.codigos`*, marca, garantía `oferta.garantia_dias`), `PROHIBIDO` |
| `scripts/marca4/crea_plantillas_vp.py` | idem | transforma + comprueba las 22 y crea plantillas CODE | `BASE` (carpeta de trabajo), prefijo `VP CL` |
| `scripts/marca4/crea_flows_vp.py` | idem | clona los 5 flows, asuntos (`CORREOS`), remitente, PATCH a draft | `FLOWS` ids base `KLV011`… (`klaviyo.flows_base`*), `FROM_LABEL` (`marca.nombre`), `FROM_EMAIL` (`klaviyo.remitente`), `BASE` |
| `scripts/marca4/sube_imgs_vp.py` | idem | sube imágenes al CDN de Klaviyo, escribe `mapa_imgs.json` | `DIR`, ruta de salida, `MAPA` (ids viejos → archivos) |
| `scripts/marca4/enciende_vp.py` | idem | `--live` / `--draft` + GET | ruta de `mapa_flows.json` (`klaviyo.flows`) |
| `scripts/marca4/compositor_vp.py` | idem | primitivas PIL (fuentes, texto, bloques, velos, pastillas) | `FUENTES` (Montserrat), colores (`identidad.paleta`), `DEST` |
| `scripts/marca4/composiciones_vp.py` | idem | las 21 piezas + 3 logos | `FOTOS`, `LOGO`, `LOGO_B` (`identidad.logo`), `PIE` (envío/garantía), textos por pieza |
| `scripts/auditoria/verifica_flows.py` | `KLAVIYO_AJO/` (25-ago) | estructura y trigger heredado antes de encender | rutas de mapas, `ORIG`, `ESPERADOS` |
| `scripts/auditoria/auditoria_final.py` | `KLAVIYO_AJO/` (25-ago) | audita las COPIAS que cuelgan de los flows; viejos en draft | `CANELA` (flows viejos), ruta `mapa_flows.json` (`klaviyo.flows`), `PROHIBIDO`, dominio y locale `/en-uk/` (`marca.dominio`) |
| `scripts/shopify_codigos/_prueba_codigo.py` | `D:\apify\marca4\scripts\` | prueba enlace `/discount/` + Kaching + checkout en Chrome headless | dominio `ejemplo.com` (`marca.dominio`), handle (`shopify.handle`), código por defecto `VISION10` (`oferta.codigo_descuento`), `sys.path` a `_mide_movil` |
| `scripts/shopify_codigos/_mide_movil.py` | `D:\apify\marca4\scripts\` | cliente CDP mínimo que usa `_prueba_codigo.py` | — |
| `scripts/shopify_codigos/_codigo_upd.py` | `D:\apify\marca4\scripts\` | `discountCodeBasicUpdate` de un código | node `1234567890123` (`shopify.codigos.<CODIGO>.node`*), import de `_pdp_v2.py` |
| `scripts/correo_suelto/_compone.py` | `D:\apify\marca2\chile\email_empaque_nuevo\` (13-nov) | hero + tarjetas desde PNG transparentes del envase | nombres de PNG en `fotos/`, colores |
| `scripts/correo_suelto/_sube_imgs.py` | idem | sube imágenes a Archivos de Shopify → `urls.json` | helper `_cl` (`shopify.creds`), prefijo `email-nuevo-envase-` |
| `scripts/listas/_no_enviados.py` | `D:\apify\marca2\chile\entrega_sin_plazo\klaviyo_no_enviados\` (13-nov) | pedidos pagados sin enviar desde Shopify | helper `_cl` (`shopify.creds`) |
| `scripts/listas/_cruza_shipit.py` | idem | cruce con Shipit | `DESDE`, fecha `>= '2026-11-06'` |
| `scripts/listas/_csv_combinado.py` | idem | CSV para importar a una lista Klaviyo | fechas, nombre del CSV, helper `_cl` |

Ediciones hechas en las copias: solo la lectura de la key (→ entorno) y comentarios `# MARCA:`.
Las rutas `D:/CarpetaAnterior/KLAVIYO_VP/…` y `D:/apify/…` se dejaron: son moldes que se copian a la
carpeta de la marca y se adaptan (lo dice cada reference).

## Plantillas base y ejemplos

| archivo copiado | origen | para qué | ids a parametrizar |
|---|---|---|---|
| `assets/export_marca4_cl/flows/*.json` (5) | `KLAVIYO_PAQUETE/export_marca4_cl/` | definición de los 5 flows vivos de VP (base del clonado) | listas/métricas de `KLV017` (se re-mapean por nombre: `klaviyo.lista_principal`, `klaviyo.metricas`*), remitente |
| `assets/export_marca4_cl/templates/<flow>/E<n>__<tpl>.html` (22) | idem | HTML de los 22 correos (base a transformar) | dominio `ejemplo.com`, paleta verde/naranja, imágenes CDN `KLV017`, códigos `MARCACLUB10`/`MARCA410`/`VIP10`/`GRACIAS5` |
| `assets/export_marca4_cl/ESTRUCTURA_FLOWS.md`, `ids_referenciados.json` | idem | árbol legible y listas/métricas con nombre | ids de `KLV017` |
| `assets/ejemplos_mapas_vp/mapa_flows.json`, `mapa_imgs.json`, `mapa_plantillas.json` | `KLAVIYO_VP/` | formato de los mapas que escriben los scripts; `mapa_imgs` da el papel de cada imagen de la base | ids VP |
| `assets/fotos_input_ajo_uk_kie.json` | `KLAVIYO_AJO/fotos_input.json` | lote real de 12 prompts de fotos STOCK FELIZ para kie | marca MARCA3, envase del ajo |
| `assets/correo_suelto/email_nuevo_envase_marca2_PLANTILLA.html` | `D:\apify\marca2\chile\email_empaque_nuevo\email_nuevo_envase.html` | correo suelto con marcadores `{{IMG_*}}` | dominio `ejemplo.com`, redes, fuentes `KLV028` |
| `assets/correo_suelto/email_nuevo_envase_marca2.html` | `…\email_nuevo_envase_FINAL.html` | el mismo con URLs reales | URLs CDN Shopify de Marca2 |
| `references/INSTRUCCIONES_KLAVIYO.md` | `KLAVIYO_PAQUETE/` | el briefing completo (con nota de rutas del plugin al principio) | — |
| `references/ejemplos/ESTADO_marca4_cl.md` | `KLAVIYO_PAQUETE/referencia_marca4/ESTADO.md` = `KLAVIYO_VP/ESTADO.md` | cierre modelo | ids VP |
| `references/ejemplos/ESTADO_ajo_uk.md` | `KLAVIYO_AJO/ESTADO.md` | cierre del ajo (fases, errores del original, fotos) | ids ajo |
| `references/ejemplos/BRIEF_FOTOS_ajo_uk.md`, `CLASIFICACION_ajo_uk.md` | `KLAVIYO_AJO/` (idénticos a los de `referencia_marca4/`, que son copia del ajo) | brief de fotos y clasificación de imágenes | — |

## Escritos nuevos (a partir de los archivos)

`montar-flows.md`, `imagenes-correo.md`, `codigos-descuento-shopify.md`, `encendido-y-auditoria.md`,
`correos-sueltos-y-listas.md`, `historial-cuentas.md`, este inventario.

## Lo que NO se copió (y por qué)

| qué | por qué |
|---|---|
| `KLAVIYO_VP/_tok.txt` | es un token: secreto |
| `D:\CarpetaAnterior\tools\klaviyo_key.txt` | la key de Klaviyo: secreto |
| `KLAVIYO_PAQUETE.zip` | duplicado de la carpeta |
| `KLAVIYO_VP/{fotos,finales}`, `KLAVIYO_AJO/{originales_canela,finales,…}`, `KLAVIYO_FLOWS_EN/`, `KLAVIYO_WELCOME_EN/` (solo imágenes), imágenes de `email_empaque_nuevo/` | imágenes (regla) |
| `KLAVIYO_VP/tpl/*.html` (22 originales canela ES) y `tpl_vp/*.html` (22 VP antes de crear) | versiones intermedias; la versión final y viva es `export_marca4_cl/templates` |
| `KLAVIYO_VP/def/def_*.json` | definiciones de canela ES; mismo formato que `export_marca4_cl/flows`, que es la base actual |
| `KLAVIYO_VP/_body.json`, `_flowbody.json`, `_flows_list.json`, `_imgs_es.json`, `_insights_hoy.json`, `_plantillas_en_flows.json`; `KLAVIYO_AJO/_body.json`, `_flowbody.json` | temporales de depuración / fotos del día |
| `KLAVIYO_AJO/transforma.py`, `crea_plantillas.py`, `crea_flows.py`, `sube_imgs.py`, `compositor.py`, `composiciones.py` | versión anterior (25-ago) de los moldes VP (5-sep), que son la canónica: más recientes, con la regex del código partido y `VALIDOS` |
| `KLAVIYO_AJO/grupo_a.py`, `grupo_c_tipo.py` | primeras piezas de solo tipografía del ajo, absorbidas en `composiciones_vp.py` (`a1`…`c6`) |
| `KLAVIYO_AJO/mapa_*.json`, `mapa_originales.json` | ids del ajo; el formato ya está en los ejemplos de VP |
| `__pycache__/` | regla |
| `klaviyo_no_enviados/*.json, *.csv, viejos_fuera.txt` | **datos personales de clientes** (emails, nombres, teléfonos, direcciones) |
| `email_empaque_nuevo/_preview.html`, `urls.json` | vista previa local y URLs de un caso; el FINAL ya las lleva |
| `D:\apify\marca4\scripts\_pdp_v2.py`, `D:\apify\marca2\chile\scripts\_cl.py` | helpers de Shopify con creds; pertenecen a `tienda-shopify` |
| `D:\apify\marca4\scripts\_cuponera_*.py`, `_sube_cuponera.py` | la cuponera usa el código de bienvenida pero es contenido de tienda (`tienda-contenido`) |

## Huecos (no hay nada que cosechar)

- **Formularios / popups de Klaviyo:** ningún script ni nota; solo se sabe que la lista «Email List» se llena con el popup.
- **Campañas de Klaviyo (envíos puntuales a lista):** ninguna documentada.
- **Script de creación de códigos:** no quedó; la receta se reconstruyó de los archivos.
- **Klaviyo de Marca1 MX y Marca2 AR:** sin rastro.
