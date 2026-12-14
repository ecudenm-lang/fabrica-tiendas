# Instalar el funnel de Marca2 Argentina en OTRA tienda con el MISMO tema

Instrucciones para un asistente (Claude) que recibe este paquete y tiene acceso a la Admin API
de la tienda destino. Todo lo de abajo está probado en `ejemplo.com` (tema «MARCA2
ARGENTINA», derivado de Dawn, con las secciones `shop-product-details`, `sticky-add-to-cart`,
`apps` y los snippets `kaching-bundle-v2` y `reviews-slider-pdp`). Si la tienda destino usa ese
mismo tema, el paso 0 pasa y el resto es copiar archivos.

## Qué hay en el paquete

```
advertorial/
  advertorial-completo.html     página entera con el CSS dentro: para VERLA en un navegador, no se sube
  page-body_html.html           el cuerpo que va en el contenido de la página de Shopify
  assets-adv-ar.css             -> assets/adv-ar.css
  layout-adv-ar.liquid          -> layout/adv-ar.liquid
  sections-adv-ar-body.liquid   -> sections/adv-ar-body.liquid
  templates-page.adv-ar.json    -> templates/page.adv-ar.json
pdp/
  templates-product.gotas-ar-v3.json   -> templates/product.gotas-ar-v3.json
  sections/va3-*.liquid (14)           -> sections/va3-*.liquid  (mismo nombre)
```

Las 39 imágenes y el video del hero están alojados en el CDN de ejemplo.com con URLs
públicas (`https://cdn.shopify.com/s/files/TIENDA/archivo.jpg`). Funcionan
desde cualquier tienda sin hacer nada. Si se quiere independencia, ver el paso 5.

## 0 · Comprobar que el tema es el mismo (1 minuto)

Listar los assets del tema activo y confirmar que existen:

- `sections/shop-product-details.liquid`, `sections/sticky-add-to-cart.liquid`, `sections/apps.liquid`
- `snippets/kaching-bundle-v2.liquid` y `snippets/reviews-slider-pdp.liquid` (los renderiza el buy box)

Si falta `shop-product-details`, el buy box de la plantilla no va a renderizar: hay que reconstruir
la sección `main` con los bloques del tema destino (el resto, los 14 bloques `va3-*`, funciona igual
en cualquier tema porque son HTML+CSS+JS autocontenidos dentro de `{% raw %}`).

## 1 · Advertorial (5 archivos + 1 página)

Subir con `PUT /admin/api/2025-01/themes/<id>/assets.json` (`{"asset":{"key":…,"value":…}}`):

| archivo del paquete | key en el tema |
|---|---|
| `advertorial/assets-adv-ar.css` | `assets/adv-ar.css` |
| `advertorial/layout-adv-ar.liquid` | `layout/adv-ar.liquid` |
| `advertorial/sections-adv-ar-body.liquid` | `sections/adv-ar-body.liquid` |
| `advertorial/templates-page.adv-ar.json` | `templates/page.adv-ar.json` |

Después crear la página (`POST /pages.json`):

```json
{"page":{"title":"Angiólogo líder: el ritual herbal de 30 segundos contra la hinchazón y la retención",
         "handle":"adv-ar-angiologo","template_suffix":"adv-ar","published":true,
         "body_html":"<contenido íntegro de advertorial/page-body_html.html>"}}
```

`body_html` va tal cual, sin escapar ni recortar (son ~70 KB con el `<script>` al final; Shopify lo
acepta). El layout `adv-ar` NO carga el CSS ni el header del tema, solo `content_for_header`
(píxeles y analítica siguen funcionando). Los contadores, el acordeón de preguntas, la fecha y la
barra fija de móvil van en JS plano dentro del cuerpo.

**Cambiar antes de publicar** (buscar/reemplazar en `page-body_html.html`):
- `https://ejemplo.com` → la PDP de la tienda destino (aparece en
  todos los botones; llevan `?utm_source=advertorial&utm_medium=adv&utm_campaign=adv_ar_angiologo`
  y el JS reenvía a la PDP cualquier parámetro que traiga el anuncio, p. ej. `fbclid`).
- La oferta «Llevá 2 y Pagá 1» / «LLEVÁ 2 Y PAGÁ 1» si la tienda destino tiene otra.
- La garantía «45 días» si es otra.

## 2 · PDP (15 archivos + asignar)

1. Subir los 14 `pdp/sections/va3-*.liquid` como `sections/va3-<mismo nombre>.liquid`.
2. Subir `pdp/templates-product.gotas-ar-v3.json` como `templates/product.gotas-ar-v3.json`.
3. Asignar al producto: `PUT /products/<id>.json` con `{"product":{"id":<id>,"template_suffix":"gotas-ar-v3"}}`.
   Para verla antes de asignar: `/products/<handle>?view=gotas-ar-v3`.

La plantilla trae en `sections.main` el buy box del tema (28 bloques: título, precio, bullets,
Kaching, garantías, FAQ, etc.). Sus textos son los de Argentina (voseo, 45 días, envío gratis a
toda Argentina, 6 cuotas): revisar los `settings` de `main` y cambiar lo que aplique.

Las 14 secciones `va3-*` son bloques cerrados: no tienen settings, todo el texto está dentro del
HTML. Para cambiar un texto se edita el `.liquid` (está dentro de `{% raw %}…{% endraw %}`, así que
Liquid no interpreta nada de lo que hay dentro; no meter `{{ }}` ahí).

## 3 · Por qué el CSS tiene `.va3.va3` y `!important` (no «limpiarlo»)

Este tema impone `font-family`, `font-weight` y `color` con `!important` sobre `p/div/span/h*` a
través de variables (`--font-body-family-override`, `--font-weight-regular`, …), y `inherit` no
pasa por `var()`. Por eso cada bloque `va3-*` viene con:
- todos sus selectores prefijados con `.va3.va3` (más especificidad),
- `!important` en toda la tipografía,
- y cada regla que fija `font-family` redefine también la variable del tema.

Si se quita nada de eso, los bloques salen con la fuente Inter del tema, títulos negros y sin
espaciado. Está medido: con esto, 712 elementos dan estilos calculados idénticos a la página de
referencia.

## 4 · Verificar (obligatorio)

- Abrir la PDP y el advertorial a 390 px con emulación de móvil de verdad (CDP
  `Emulation.setDeviceMetricsOverride`, no `resize_window`): un headless sin emulación corta el
  texto a la derecha y engaña.
- En el advertorial: el video del hero arranca solo y en bucle, el acordeón abre, los contadores
  corren, la barra amarilla de abajo aparece al bajar 100 px, los botones llevan a la PDP correcta.
- En la PDP: que ninguna imagen esté estirada (los bloques traen su propio marco), que la tabla
  comparativa y el bloque de garantía tengan fondo verde, que el buy box muestre precio (si el
  producto está sin stock o sin Kaching el tema oculta el precio: es del tema, no de la plantilla).
- `grep` en el HTML servido: no debe quedar `Marca5`, `Livoria` ni `/0923/0552/3073/` (eran la
  tienda de referencia y un rebranding descartado; los generadores originales se niegan a publicar
  si aparecen).

## 5 · Opcional: imágenes en el CDN de la tienda destino

Las URLs de ejemplo.com sirven, pero si esa tienda cambia o borra archivos las fotos se
caen. Para independizarse:

1. Descargar las 39 URLs (`grep -o 'https://cdn.shopify.com/s/files/TIENDA/archivo"]*' pdp/sections/*.liquid advertorial/page-body_html.html | sort -u`).
2. Subirlas a Archivos de la tienda destino (`stagedUploadsCreate` + `fileCreate` por GraphQL, o a mano).
3. Reemplazar URL por URL en los 14 `.liquid` y en `page-body_html.html`, y volver a subir.

El video del hero (`marca2-ar-adv-hero-video.mp4`) se sube igual pero con `resource: VIDEO` y
`contentType: VIDEO`; la URL resultante es la del source `SD-480p`.

## 6 · Lo que NO está en el paquete

- El buy box depende del tema (galería, precio, packs de Kaching, botón): si el tema destino es otro,
  se rehace con sus bloques.
- Los bundles de Kaching se configuran en la app, a mano (corre en un iframe; la API no llega).
- La galería del producto (las 4 imágenes de arriba) son del producto, no de la plantilla: subirlas
  al producto destino.
- Klaviyo, píxeles y dominio: nada de eso viaja con el tema.
