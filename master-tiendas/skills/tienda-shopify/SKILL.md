---
name: tienda-shopify
description: Fase 2 de Master Tiendas. Monta la tienda Shopify de una marca nueva copiando el tema madre (assets, templates JSON, settings) desde la tienda plantilla, aplica la marca (paleta, logo, textos), configura Markets, moneda, políticas, oferta de bundles y extensiones de checkout, y la deja verificada en móvil. Úsala cuando digan «clona el tema», «copia la plantilla a la tienda nueva», «monta la tienda», «configura Markets / checkout / Kaching», o cuando la directora master-tiendas mande la fase 2.
---

# Fase 2 · Tienda Shopify desde el tema madre

**Estado: COSECHADO (17-nov-2026).** 105 archivos de scripts reales (Marca4, Marca2 CL/AR, Marca1)
copiados en `scripts/` con 11 instructivos en `references/`. Los scripts todavía tienen ids de su marca
(marcados `# MARCA:`) y rutas absolutas a las carpetas de origen: se usan como molde y se parametrizan con
`marca.json` en el sprint 1. **Falta el script de clonado tienda→tienda** (`references/clonar-tema.md` dice
cómo armarlo con las piezas que hay).

La PDP base del sistema es la plantilla `marca2-pdp-nueva` (versión arreglada); la extrae otro agente en
`D:\FabricaTiendas\master-tiendas\biblioteca\pdp-base\LEEME.md`. Los advertoriales y listicles están en
`biblioteca\advertoriales\`. Esta skill no toca contenido de PDP/advertoriales/galería (eso es `tienda-contenido`):
se queda con el tema, la infraestructura y la configuración.

## Entra
`marca.json` → `shopify.tienda`, `shopify.creds`, `shopify.tema_madre`, `marca.*`, `oferta.*`,
`identidad.paleta`, `identidad.logo`. La tienda creada, pagada y con la app propia instalada (checklist humano).

## Sale
- Tema en la tienda nueva (sin publicar hasta pasar el QA) + `tiendas/<slug>/shopify/tema_ids.json`.
- Respaldo de todo lo que se pisa en `tiendas/<slug>/shopify/backup/` (nunca dentro del plugin).
- Markets, moneda, impuestos, envíos, políticas, footer, nombre de tienda (a mano).
- Producto de 1 variante (`shopify.producto_id`, `handle`), regalos, código de descuento, Kaching publicado.
- Checkout: extensiones colocadas (Plus) o textos por locale (sin Plus).

## Pasos

0. **Conectar** — app propia + `~/shopify_data/<slug>/creds.json`, token por client_credentials. Helper canónico
   `scripts/conexion/_cl.py` (edita el tema PUBLICADO del momento). → `references/conexion.md`
1. **Saber qué tema se toca y respaldar** — `themes.json` antes de cada cambio (el equipo publica temas sin
   avisar), respaldo antes de cada PUT, JSON parseado (nunca `re.sub` sobre el crudo), doble lectura con
   cache-buster. → `references/tema-backup-restauracion.md`
2. **Clonar el tema madre** — bajar assets, crear tema sin publicar, subir en orden (layout → snippets →
   sections → assets → locales → templates → settings_data), re-subir imágenes de `shop_images`, adaptar país con
   tabla + aserción (`scripts/clonar/_pdp_mx.py`), blindar CSS (`_blinda_css.py`). Instructivo probado:
   `scripts/clonar/INSTALAR_FUNNEL_AR_ejemplo.md`. → `references/clonar-tema.md`
3. **Rebrand** — paleta del ENVASE (`scripts/rebrand/_rebrand.py`), logo por umbral + favicon (`_logo.py`,
   `_sube_logo.py`), home en `templates/index.json` con aserción (`_home.py`, `_home_vp.py`), políticas y footer
   (`_footer_politicas.py`, `--dominio` aparte), textos de compra en 3 sitios (`_pdp_carrito.py`, `_drawer_90.py`),
   logos de pago, caza de colores por COLOR (rgba, pseudo-elementos, fallbacks). Nombre de la tienda: a mano.
   → `references/rebrand-tema.md`
4. **Markets, moneda, idiomas, impuestos, envíos** — `marketUpdate` con `currencySettings`, listas con precio
   fijo, traducciones con `translationsRegister` (`scripts/markets_y_envios/home_uk_ajo.py`), `taxable:false`,
   zonas por `deliveryProfileUpdate` en lotes (`_envios_andreani.py`). Checklist de migración de moneda base.
   → `references/markets-moneda-envios.md`
5. **Producto y regalos** — producto en borrador con galería optimizada (`scripts/productos/_crea_producto.py`),
   UNA variante para Kaching (`_quita_bundles.py`), regalos digitales con precio fijo por mercado
   (`_sube_cuponera.py`). → `references/productos-variantes.md`
6. **Oferta en Kaching** — por Chrome con `computer` a ciegas, `visibilityState` visible, un bundle por país,
   verificar en `/cart.js`. Scripts de tema alrededor en `scripts/kaching/`. → `references/kaching.md`
7. **Código de descuento** — todos los productos + `combinesWith.productDiscounts`, `startsAt` en UTC, utm AFUERA
   del `redirect`, probar con `scripts/descuentos/_prueba_codigo.py`. → `references/descuentos.md`
8. **Checkout** — Plus: app `scripts/checkout/claude-ops/` (6 extensiones), `shopify app deploy --allow-updates`,
   colocar bloques en Personalizar, colores por `checkoutBrandingUpsert`. Sin Plus: claves de `locales/es.json`
   (`_pon_review*.py`). Probar sin pagar (`_checkout_vivo.py`, `_prueba_checkout.py`). → `references/checkout-propio.md`
9. **QA** (con `auditor-qa`) — aserción de prohibidos (marca vieja, `{{MARCA_`, precios, país), medición móvil real
   con CDP (`scripts/qa_movil/_mide_movil.py`), capturas 390/1440 en un artifact, carrito de prueba hasta el
   checkout (limpiar con `/cart/change.js`, nunca `/cart/clear.js`). → `references/qa-movil-aserciones.md`
10. **Publicar el tema** solo cuando el QA pasa; anotar ids en `ESTADO.json`.

Operación posterior (campañas, crisis): cambios masivos reversibles en todo el tema con `--seco`, aserción,
backup original+publicado y restauración campo a campo (`scripts/tema_backup_y_masivos/`).
→ `references/cambios-masivos.md`

## Compuertas con el usuario
- Qué tema es la madre (decisión abierta en `HOJA_DE_RUTA.md`).
- Precio y oferta antes de publicar el producto (se crea en borrador).
- Dominio/correo de políticas solo cuando el buzón exista.
- Cambio de moneda base y nombre de la tienda: los hace el usuario.
- Capturas de móvil vistas antes de publicar el tema.

## Listo cuando
La aserción pasa, el móvil se ve bien (capturas en un artifact), el carrito de prueba llega al checkout con el
precio, la moneda y los descuentos correctos (Kaching + código), sin IVA sumado, y hay backup de todo lo que se tocó.

## Qué hay adentro
| carpeta | qué |
|---|---|
| `references/` | 11 instructivos (los de arriba) + `INVENTARIO.md` (origen, ids a parametrizar, lo no copiado y por qué) |
| `scripts/conexion/` | `_cl.py` (canónico), `shop_multitienda.py`, `_vt.py`, `shopify_read.ps1` |
| `scripts/tema_backup_y_masivos/` | sin plazos (`_quita_plazos`, `_restaura`, `_aviso_paro`, `_fotos`, `edita_badge`), Cyber en N plantillas |
| `scripts/rebrand/` | paleta, logo, home, políticas/footer, textos de compra, logos de pago |
| `scripts/clonar/` | instructivo AR, `_blinda_css`, `_sube_imagenes`, `_pdp_mx`, `_copia_imgs_pdp_nueva` |
| `scripts/markets_y_envios/` | traducciones por idioma, zonas de envío |
| `scripts/productos/` | producto, variantes, regalos digitales, subida a Files |
| `scripts/descuentos/` | editar código, probar link + Kaching |
| `scripts/kaching/` | bloque Kaching, CTA y sticky hacia los packs, imágenes de regalo, sonda de ATC |
| `scripts/checkout/` | app `claude-ops` (fuente), pruebas de checkout y Mercado Pago, textos por locale, métodos de pago |
| `scripts/qa_movil/` | `_mide_movil` (CDP), capturas, comparación por estilos, sticky, ShopifyQL de sesiones |

Skills de Shopify que ayudan: `shopify-plugin:shopify-admin` (validar GraphQL), `shopify-plugin:shopify-liquid`,
`shopify-plugin:shopify-polaris-checkout-extensions` (validar extensiones).
