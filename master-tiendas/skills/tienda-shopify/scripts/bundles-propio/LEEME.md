# Bundles propio (calco de Kaching) — LEEME

Empezado el 03-dic-2026. Objetivo del usuario: un bundle propio, manejable por API, **casi igual a Kaching
(packs + regalos) para que no cambie la conversión**. Prueba en el ORÉGANO antes de tocar el ajo.

## Qué hay en vivo (Marca1, tema publicado 123456789012)

| pieza | valor |
|---|---|
| producto de prueba | «Marca1® Aceite de Orégano + Comino Negro» (copia) `gid://shopify/Product/1234567890` · https://ejemplo.com · oculto en el buscador (`seo.hidden`), sin colecciones, solo canal Tienda online · etiquetas `bb-bundles`, `prueba-bundle-propio` |
| variantes (una por pack) | opción «Paquete»: 2 frascos `12345678901234` · 3 frascos `12345678901234` · 5 frascos `12345678901234`. Mismo SKU `ORE-GELS-60`, $759 / compare $1.139, sin inventario |
| descuentos automáticos | COMPRA 1 + 1 GRATIS −$719 (`DiscountAutomaticNode/1234567890123`) · COMPRA 2, LLEVA 1 GRATIS −$878 (`…198557`) · COMPRA 3, LLEVA 2 GRATIS −$1.858 (`…231325`). Monto fijo repartido en la línea, mínimo = cantidad del pack, cada uno solo sobre SU variante, se combinan con todo (como Kaching) |
| regalos | Envío Gratis y Pastillero = los productos a $0 que ya usa Kaching · Recetario y «$20 GIFTCARD» = copias OCULTAS a $0 (`regalo-bb-recetario` `12345678901234`, `regalo-bb-giftcard` `12345678901234`) con compare_at 186 / 379 |
| lista de precios México | precio fijo + compare_at para las 3 variantes y las 2 copias (`PriceList/12345678901`). Sin esto, en México el carrito no tachaba el compare_at |
| oferta | metafield `bbundles.oferta` (json) del producto copia ← `ofertas/oregano-bb.json` + ids |
| tema | `snippets/bb-bundles.liquid` (bloque + CSS + JS) · `templates/product.oregano-bb.json` = `oregano-v3` con el bloque de Kaching cambiado por un custom_liquid que hace `render 'bb-bundles'`. Nada más del tema se tocó |

Ids completos en `ofertas/oregano-bb.ids.json`.

## Cómo funciona (igual que Kaching)
- El bloque se pinta en Liquid desde el metafield (sin parpadeo). Al elegir pack escribe en el formulario de compra:
  `id` = variante del pack, `quantity`, `properties[__bb]` y los regalos `bb-regalo[n][…]`.
- Al enviar, el tema hace `fetch('/cart/add', FormData)`. El snippet lo reenvía a `/cart/add.js` como JSON con `items`:
  la línea del pack + los regalos como **líneas hijas** (`parent_id`). Es exactamente lo que hace el JS de Kaching
  (lo vimos en su `kaching-bundles.js`: los campos `shopify-additional-items` NO los procesa Shopify, los convierte Kaching).
- Precio del pack = descuento automático nativo de esa variante. Regalos con precio = copia a $0.

## Por qué así (lo que se descartó)
- **Shopify Function propia: no corre en Marca1** (plan Shopify, no Plus; las Functions de apps custom son solo Plus).
  Solo una app PÚBLICA (aunque sea sin listar) o una tienda de desarrollo.
- **Una sola variante con 3 descuentos:** los códigos (AJO10, PRIMERA5…) solo se suman si el descuento acepta sumarse; si
  los 3 packs aceptan, se apilan entre ellos. Por eso una variante por pack.
- **BXGY para los regalos:** probado y NO aplica. Shopify: los BXGY se apilan solo sobre lo que el cliente recibe, no
  sobre lo que compra, y los frascos ya llevan el descuento del pack. Se borraron.

## Verificado (03-dic, Chrome headless con carrito propio)
- Bloque: mismo alto que Kaching (618 px en móvil 390; 559 px en escritorio), lado a lado en `_verificacion/`.
- Carrito por pack: $799 / $1.399 / $1.937 exactos, una etiqueta de descuento, regalos como líneas hijas a $0.
- Carrito lateral igual que Kaching (tachado $3.417, AHORRA $2.017,98, recetario «GRATIS ~186 $~», total tachado $3.603).
- Diferencias que quedan: la línea dice «Paquete: 3 frascos» bajo el título (también en el checkout); la píldora de
  descuento del total dice −$878 (Kaching −$1.064, porque cuenta el recetario como descuento); el recetario no muestra la
  etiqueta del pack.
- NO probado: pagar un pedido real (checkout, códigos combinados, despacho del recetario digital y de la giftcard copia).

## Carrito lateral verde en el orégano (03-dic, pedido del usuario)
El carrito es global y lleva los rojos del ajo (banner #7d282b, etiquetas #9f3f3f, precios/AHORRA #ef4a65, botón con
degradado y borde rojo): en el orégano «se ve raro y puede matar conversiones». `snippets/bb-carrito-verde.liquid`
(CSS de variables y piezas + respaldo JS que, cada vez que el carrito se repinta, pasa a verde lo que siga en esos rojos)
se renderiza con un bloque `custom_liquid_bbverde` al final del buy box de **`product.oregano-v3`** (el orégano ORIGINAL,
en vivo; respaldo previo en `_respaldos/`) y por herencia de `product.oregano-bb`. Ajo y demás páginas: sin cambios
(verificado lado a lado en `_verificacion/drawer_verde_3.png`). Script: `scripts/_carrito_verde.py`.
Volver atrás: quitar el bloque `custom_liquid_bbverde` de `product.oregano-v3.json` (o subir el respaldo) y `--tema`.

## Scripts (`scripts/`)
- `_monta_oregano_bb.py --seco|--producto|--descuentos|--regalos|--precios|--oferta|--tema|--todo` (resumible).
- `_captura_kaching.py <handle> [ancho]` · `_estilos_kaching.py` · `_verifica_bb.py [handle] [ancho] [--sin-carrito]`
  · `_compara_drawer.py`. Usan Chrome headless (CDP de `D:\apify\marca4\scripts\_mide_movil.py`): curl recibe el
  desafío anti-bot de Shopify (403) y el Chrome del usuario se colgó al mandar datos a localhost.

## Cambiar la oferta
Editar `ofertas/oregano-bb.json` → `--oferta` (textos, imágenes, regalos). Si cambia un precio de pack, también
`--descuentos` (hoy no actualiza un descuento ya creado: borrarlo o editarlo por API y volver a correr).

## Volver atrás
Borrar el producto copia, las 2 copias de regalo y los 3 descuentos (ids en `ofertas/oregano-bb.ids.json`), y los
archivos `snippets/bb-bundles.liquid` y `templates/product.oregano-bb.json` del tema. El orégano original y su Kaching
nunca se tocaron.
