# Kaching en el ajo de Marca1 — inventario en vivo (03-dic-2026)

Leído desde Chrome en https://ejemplo.com
(curl recibe el desafío anti-bot de Shopify, 403). Sin tocar el carrito: el /cart/add se interceptó.

## Lo que se ve
- Título del bloque: «LOS MAYORES DESCUENTOS DEL AÑO», vertical, radio 9, precios sin decimales,
  precio tachado = compare-at del producto × cantidad, cambia el precio nativo de la página.
- Packs (tipo `specific` = precio total fijo):
  1. COMPRA 1 + 1 GRATIS · 2 u · $799 (tachado $2.098) · subtítulo « ENVÍO GRATIS»
  2. COMPRA 2, LLEVA 1 GRATIS · 3 u · $1.399 (tachado $3.147) · «Tratamiento 3 Meses» · insignia «EL FAVORITO DE TODOS» · PRESELECCIONADO
  3. COMPRA 3, LLEVA 2 GRATIS · 5 u · $1.937 (tachado $5.245) · «Tratamiento 5 Meses»
- Regalos progresivos «Desbloquea regalos con tu compra!» (horizontal, casillas con «GRATIS» y candado «Bloqueado»):
  - desde pack 1: producto 12345678901234 y producto 12345678901234 (recetario «30 comidas para cuidar el corazón», «Pastillero Semanal Marca1»)
  - desde pack 2: producto 12345678901234
  - desde pack 3: «$350 GIFTCARD» (producto 1234567890123)
- Apagados: upsell con casilla, temporizador, ATC fijo, raspa y gana, alerta de stock.
- Cada pack tiene `subscription_mode` (la barra del Pase VIP/suscripción sale de ahí).
- Post-compra: upsell de Kaching en el checkout nativo (ver checkout-marca1\LEEME.md).

## Lo que manda al carrito (un clic en el pack 2)
- UNA línea: variante 12345678901234, quantity 3, propiedad `__kaching_bundles` = {deal, pp, main, market, v, id, bid}.
- Los regalos van como LÍNEAS HIJAS (`shopify-additional-items[n][parent_id]` = la variante del ajo),
  variantes 12345678901234 · 12345678901234 · 12345678901234, cantidad 1, propiedad `__kaching_bundles` con `gift`.
- El precio del pack y el $0 de los regalos los pone la Discount Function de Kaching en el checkout.

## Restricción que decide la arquitectura
Marca1 está en plan «Shopify» (no Plus; consultado por Admin API el 03-dic).
Shopify: «Only stores on a Shopify Plus plan can use custom apps that contain Shopify Function APIs».
Una Function propia solo corre aquí si la app es PÚBLICA (App Store, puede ser sin listar) o en una tienda de desarrollo.
