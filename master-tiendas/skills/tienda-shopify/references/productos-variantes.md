# Productos, variantes, regalos y archivos

Scripts en `scripts/productos/` (Marca4, 30-ago a 7-sep) y `scripts/clonar/_copia_imgs_pdp_nueva.py`
(Marca2 CL, 01-oct). Fuente: `ARCHIVO_MARCA4_CONSTRUCCION.md`, `ARCHIVO_MARCA4_DIARIO.md` §0.047.
El texto de la PDP (plantilla) es de `tienda-contenido`; la PDP base del sistema está en
`D:\FabricaTiendas\master-tiendas\biblioteca\pdp-base\LEEME.md`.

## 1 · Crear el producto principal (`_crea_producto.py`)

1. `POST products.json` con `status: 'draft'` **a propósito**: sin precio confirmado no se publica («publicarlo
   con un precio inventado es peor que no tenerlo»).
2. Fotos optimizadas antes de subir: 1600 px, JPEG progresivo q85 (las PNG de 2048 pesan 5 MB y una PDP con 40 MB
   de galería es lenta). `POST products/<id>/images.json` en orden.
3. Anotar `id` y `handle` en `marca.json → shopify.producto_id / handle`. **El handle no se cambia nunca después**
   (rompe anuncios); el título sí.
4. Asignar la plantilla: `template_suffix` (previsualizar antes con `/products/<handle>?view=<sufijo>`).
5. La galería de la PDP NO está en el HTML: sale de `/products/<handle>.json → images`.

## 2 · Una sola variante cuando hay Kaching (`_bundles.py` → `_quita_bundles.py`)

- `_bundles.py` montó los packs como variantes nativas (opción «Pack», compare-at = precio real de N frascos
  sueltos, no inflado).
- `_quita_bundles.py` lo deshizo el mismo día: **Kaching monta sus ofertas sobre un producto de variante única**;
  con variantes «2+1/3+2» ofrece packs sobre packs y el carrito suma mal. Regla: producto de 1 variante, los packs
  viven en Kaching (`kaching.md`).
- Precio de la variante: lo que muestra la barra «COMPRA 1» suele ser el de la variante; Kaching calcula su
  «% OFF» contra el **compare-at del producto** (AR 29-sep: compare 78.990 para que las barras digan 39/60/58 %).
- `taxable: false` si la tienda no cobra impuestos (ver `markets-moneda-envios.md` §4).
- Cambiar precio/compare-at en bloque: `productVariantsBulkUpdate`.

## 3 · Regalos y productos digitales (`_sube_regalos.py`, `_sube_cuponera.py`)

Molde = un producto regalo que el usuario creó a mano («Rutina de Cuidado Ocular»): ACTIVE, sin envío, no
gravable, inventario CONTINUE, precio base, precio FIJO en la lista del mercado, publicado en Online Store/POS/Shop,
una imagen (portada). `_sube_cuponera.py` lo replica, resumible (si existe el handle no crea otro):

1. sube PDF y portada al CDN (`_sube_regalos.sube`: `stagedUploadsCreate` → POST → `fileCreate`; PDF con
   `resource/contentType: FILE`, imágenes con `IMAGE`, que es lo que da URL de CDN con `?width=`);
2. `productCreate` con la portada como media;
3. `productVariantsBulkUpdate`: precio, `taxable false`, `requiresShipping false`;
4. `publishablePublish` en las publicaciones;
5. `priceListFixedPricesAdd` en la lista del mercado;
6. relee el producto e imprime: **se verifica contra la tienda, no contra la salida de cada mutación**.

Imágenes de regalo para la fila de Kaching: `scripts/kaching/_regalos_kaching.py` (500×500, sin fondo con
`rembg`, lado mayor al 88 %).

## 4 · Producto por país

Marca4 MX (15-sep): producto NUEVO `marca4-mx` (misma galería, SKU propio) con plantilla clonada de la
CL (`scripts/clonar/_pdp_mx.py`) y el bundle de Kaching de MX encima. Así el país tiene su URL, su Kaching y su
plantilla sin tocar la de Chile. Ojo con dos productos clones en la misma tienda: ambos salen en
`/collections/all` y el buscador (fuga de ~9 % entre ES/MX en canela; quitar «Catálogo» del menú).

## 5 · Compartir galería entre productos (`_copia_imgs_pdp_nueva.py`)

Copia la galería de un producto a otro **sin duplicar archivos**: `fileUpdate` con `referencesToAdd` (el mismo
MediaImage queda referenciado por los dos productos) y deja el mismo orden. Repetible.

## 6 · Reemplazar una foto en su lugar

`fileUpdate` con `originalSource` sobre el MediaImage existente (`scripts/tema_backup_y_masivos/_fotos.py`): misma
posición en la galería y en toda página que la use.

## 7 · Inventario

Tiendas de suplemento venden con inventario 0 y política CONTINUE (AR 29-sep). Si el producto queda «agotado»
(DENY sin stock), el tema oculta el precio y Kaching no aparece.
