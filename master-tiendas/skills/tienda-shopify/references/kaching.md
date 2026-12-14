# Kaching Bundles (la oferta de packs)

Kaching **no tiene API**: se configura en su panel (iframe `ejemplo.com` dentro del admin) con la
extensión de Chrome. Hecho así en UK (31-jul), Marca2 AR (24-sep, publicado), Marca4 MX/CO/UY (sep).
Fuentes: memoria `kaching-por-chrome-computer`, `ARCHIVO_MARCA2.md` (fila Marca2 AR), `ARCHIVO_MARCA4_*`.
**Nunca decir «Kaching solo a mano».**

## 1 · Antes de tocar

- El producto tiene UNA variante (`productos-variantes.md` §2) y precio + compare-at correctos (el «% OFF» de
  Kaching se calcula contra el compare-at del producto).
- Chrome local de Windows con la sesión de la TIENDA correcta (08-nov: el Chrome estaba logueado en otra cuenta de
  Shopify sin acceso a Marca1 → no se pudo; va al usuario).
- Cargar las herramientas de Chrome en UNA ToolSearch (`tabs_context_mcp, navigate, computer, read_page,
  tabs_create_mcp, tabs_close_mcp, javascript_tool`).

## 2 · La receta (a ciegas con `computer`)

1. `javascript_tool` → `document.visibilityState` debe dar **`visible`**. Si da `hidden` (pantalla del laptop
   apagada, ventana minimizada o tapada, pestaña nueva encima), Chrome congela el iframe: los clics se pierden y
   `Page.captureScreenshot` se cuelga 30 s. Despertar la pantalla (`mouse_event` por PowerShell) y
   `SetForegroundWindow` sobre la ventana «Kaching».
2. `find`/`read_page` NO ven el iframe. Todo por captura → clic por coordenadas → `ctrl+a` → escribir.
3. Selects nativos (Precio, Mercados): el desplegable no se clica; clic en el select + `Down…Enter` o teclear.
4. Colores: clic en el swatch → escribir el hex en la caja del picker + Enter; cerrar con Escape (un clic
   «neutro» sobre el degradado cambia el color). «Guardar y aplicar a la oferta» PISA los colores personalizados
   del bloque: volver a poner después el «Bg seleccionado» personalizado.
5. Cerrar cualquier pestaña que se abra encima (el «Más información» del modal de colores).
6. `Guardar como borrador` (arriba a la derecha) crea el `deal_block` y cambia la URL a `/edit`; `Publicar` lo
   enciende. Anotar el id del deal_block en `ESTADO.json`.

## 3 · Qué se configura (ejemplos reales)

- Producto, mercado, título («ELEGÍ TU PACK Y AHORRÁ»), barras: nombre, tipo de precio (completo / fijo /
  descuento), precio, tachado, subtítulo, insignia («MÁS POPULAR»), preseleccionada.
- Regalos progresivos por barra (envío gratis, ebook, regalo misterioso, giftcard); imágenes de regalo normalizadas
  con `scripts/kaching/_regalos_kaching.py` (500×500, sin fondo, lado mayor 88 %: si una ocupa 95 % y otra 60 %, la
  fila se ve torcida).
- Colores de marca (globales de la app): texto principal, acento, insignia.
- **Por país**: duplicar el bundle (··· → Duplicar) y cambiar SOLO precios y mercado (Marca4 MX 499/999/1.499 ·
  CO 99.900/199.900/299.900 · UY 1.090/2.190/3.290). El bundle del país va sobre el producto del país.
- La oferta viva de cada marca va en `marca.json → oferta.packs`; si cambia, cambiar también todo lo que la
  nombra a mano (colección Cyber con `precios_cyber`, advertoriales, BOF).

## 4 · Verificar (siempre, después de publicar)

1. HTML de la PDP: `kaching-bundles-deal-block-settings` / `#kaching-bundles-config` con lo configurado.
2. Carrito real: forzar país con el form `localization`, elegir la barra con `click()` en su
   `input[type=radio]`, agregar y leer `/cart.js` (Marca4 MX 22-sep: COMPRA 1 549→499 + Rutina a 0; 2+1 → 999).
   `scripts/descuentos/_prueba_codigo.py` lo hace en headless.
3. Checkout con la moneda, el país y sin IVA sumado.
4. Limpiar solo la línea propia (`/cart/change.js`), nunca `/cart/clear.js`: el carrito tiene las pruebas de
   Kaching del usuario.

## 5 · Trampas conocidas

- **Shopify pierde el ATC de «COMPRA 1»** (3-sep): Kaching manda la unidad en DOS líneas; el listener de Shopify
  ve distinto número de ítems entre body y respuesta y descarta el `product_added_to_cart`. Meta lo cuenta bien.
  El arreglo es el flag de servidor de Kaching `cart_interceptor_json_encoding` (se ve en
  `#kaching-bundles-config → featureFlags`): **lo activa su soporte**. Reproducción: `scripts/kaching/_atc_live.py`
  (headless móvil, registra red y consola).
- **Kaching acumula packs**: cada clic suma líneas y el descuento no aplica más allá del 2º pack (checkouts de
  814.302 CLP). Pedir a soporte el mismo flag + reemplazo en vez de suma.
- Sin Kaching (o sin stock) el buy box del tema no muestra precio (`$0` oculto).
- Liquid NO ve los precios de Kaching: lo que muestre precios fuera de la PDP (colecciones, banners) los lleva
  escritos (Marca2 CL: campo `precios_cyber` en `marca2-ea2-grid`, `scripts/tema_backup_y_masivos/_cyber_col_precios.py`).
- El script global de «Ahorra X% OFF» calcula contra el tachado de la barra (si no hay, pone 50 % fijo); una
  plantilla puede fijarlo con `window.__kachingAhorroPct = N` (`_ahorro_real_cyber.py`).
- El código de descuento tiene que ser «todos los productos» + `combinesWith.productDiscounts` (`descuentos.md`).

## 6 · El tema alrededor de Kaching (scripts)

| script | qué |
|---|---|
| `_kaching_como_pack.py` | deja una PDP con el MISMO bloque Kaching que otra: solo `<kaching-bundle product-id="{{ product.id }}">` en un custom_liquid, apaga el bloque de app duplicado y la prueba de Intelligems (`kaching-bundle-v2`) |
| `_ctas_kaching.py` | los CTA de las secciones bajan al bloque de packs: buscar `kaching-bundles-block` (no `[id*=kaching_bundles_app_block]`, que no existe) y cortar el listener del tema sobre `href="#…"` con `stopImmediatePropagation` |
| `_sticky_packs.py` | barra fija propia que NO agrega al carrito: baja a `kaching-bundles-block` (−90 px) y lo resalta; apaga el sticky del tema (su «Scroll up» hacía `scrollTo(0)`). `--quita` revierte |

Sticky del tema (UK, 24-ago): `"scrollup"` no es opción válida de `select_button_behavior` (atc /
scroll_to_section / scroll_to_percentage / link); un valor inválido cae a «agregar al carrito» y **se salta
Kaching**. Con `scroll_to_section` el número cuenta TODAS las `.shopify-section` (drawer, banners, header): si se
agrega una sección antes del buy box, renumerar. Verificar con `scripts/qa_movil/_verifica_sticky.py`.
