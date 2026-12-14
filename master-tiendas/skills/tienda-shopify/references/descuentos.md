# Códigos de descuento y links `/discount/`

Fuentes: `ARCHIVO_MARCA4_DIARIO.md` §0.053 (VISION10, 7-sep), `ARCHIVO_MARCA1.md` (AJO10, CATRINA15,
MIBUENFIN), CLAUDE.md §5. Scripts en `scripts/descuentos/`.

## 1 · Crear el código

`discountCodeBasicCreate` (por API o por el conector Shopify). Configuración que FUNCIONA con Kaching:

| campo | valor | por qué |
|---|---|---|
| `customerGets.items` | **todos los productos** (`all: true`) | un código RESTRINGIDO al producto NO aplica sobre la línea de Kaching (`applicable:false`, 7-sep). Los regalos ya van a 0, así que abrirlo no cuesta |
| `combinesWith.productDiscounts` | **true** | si no, no se suma a Kaching (control: VIP10 con false no aplicó) |
| `combinesWith.shippingDiscounts` | true | envío gratis |
| `appliesOncePerCustomer` | true | |
| `startsAt` | en **UTC** | un código «para mañana» a 00:00Z no existe todavía a las 20:00 de Chile |
| `endsAt` | null o fecha (CATRINA15: 1-nov 00:00 a 2-nov 23:59 CDMX) | |

Ejemplos vivos: VISION10 (10 %, BOF Marca4), AJO10 (10 %, RT BOFU Marca1), MIBUENFIN (10 %, Buen Fin, sin
fin), CATRINA15 (15 %, 2 días). Anotar el `DiscountCodeNode` en `marca.json → oferta.codigo_descuento`.

Editar uno existente: `scripts/descuentos/_codigo_upd.py '<json DiscountCodeBasicInput>'`
(`discountCodeBasicUpdate`; el id del nodo está escrito en el script → parametrizar).

## 2 · El link del anuncio

`https://<dominio>/discount/<CODIGO>?redirect=%2Fproducts%2F<handle>&utm_source=meta&utm_medium=paid&utm_campaign=…&utm_content=…`

**Las utm van AFUERA del `redirect`.** El 302 conserva solo el PATH de `redirect` y le pega los parámetros de
la URL de afuera; las utm codificadas dentro de `redirect` se pierden (probado con curl el 12-oct; los BOFU
#85-#90 de Marca1 salieron mal así). Probar siempre:

```bash
curl -sI "https://<dominio>/discount/AJO10?redirect=%2Fproducts%2Fx&utm_source=meta&utm_content=prueba" | grep -i location
```

## 3 · Probar que se suma a Kaching (`_prueba_codigo.py`)

`python _prueba_codigo.py "COMPRA 1" VISION10`: Chrome headless (CDP, `qa_movil/_mide_movil.py`) entra por el
link, elige la barra de Kaching haciendo `click()` en su `input[type=radio]` (el clic JS sobre la barra no cambia
la selección), agrega al carrito, lee `/cart.js` y el checkout. Resultado esperado:
`discount_codes: [{code, applicable:true}]` y el total con los dos descuentos (24.990 → 22.491). Después,
limpiar SOLO la línea propia con `/cart/change.js` (`line`, `quantity:0`), nunca `/cart/clear.js`.
Ojo: el script tiene el dominio, el handle y la utm escritos (Marca4) → parametrizar.

## 4 · Margen

Recalcular el CPA de equilibrio con el código: VISION10 bajó la contribución por frasco ~$2,7 y el CPA breakeven
de las BOF a ~$24 (vs $26,63). Eso va a `tienda-medicion`.
