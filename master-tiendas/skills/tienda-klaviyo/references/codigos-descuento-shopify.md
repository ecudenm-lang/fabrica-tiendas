# Códigos de descuento en Shopify para los flows (y para los BOF)

## Qué códigos usan los 5 flows

| papel | dónde sale | Marca4 CL (5-sep-2026) | canela/ajo UK (ago-2026) |
|---|---|---|---|
| bienvenida 10 % | Welcome E1, E7 (y la cuponera de VP) | `MARCACLUB10` (nuevo) | `WELCOME10` |
| carrito 10 % | Carrito E3 | `MARCA410` (nuevo) | `MARCA310` |
| VIP 10 % permanente | Post compra, rama 3+ compras | `VIP10` (reusado) | `VIP10` |
| gracias 5 % | Post compra, 1ª compra a los 25 días / cross-sell | `GRACIAS5` (reusado) | `THANKS5` |

Todos: **storewide, una vez por cliente** (10 %, el de gracias 5 %). Clave propuesta en
`marca.json`: `klaviyo.codigos = {"bienvenida": …, "carrito": …, "vip": …, "gracias": …}`
(hoy solo existe `oferta.codigo_descuento`, que es el de los anuncios BOF).

Los códigos se nombran en el HTML de las plantillas Y en las imágenes compuestas: si cambian,
hay que cambiar `COPY` de `transforma.py` y re-componer las piezas que los dibujan.

## Cómo se crearon

- **UK (ago-2026):** por REST, `price_rule` + `discount_code`, `once_per_customer`, en la tienda
  `tienda-xx`. No quedó el script (fue inline).
- **Marca4 (5-sep):** «creados en Shopify» (`MARCACLUB10`, `MARCA410`); el método no quedó
  escrito (POR CONFIRMAR: probablemente GraphQL como el de abajo).
- **`VISION10` (BOF de VP, 7-sep)** y **`MIBUENFIN` (Marca1, 12-nov):** GraphQL
  `discountCodeBasicCreate`, 10 %, una vez por cliente, todos los productos, combina con descuentos
  de producto y de envío. Es la receta que vale hoy.

Receta (reconstruida de lo que dicen los archivos; no quedó el script de creación, así que
correrla primero contra un código de prueba y leer `userErrors`). Token: el helper
`client_credentials` de la tienda (`shopify.creds` de `marca.json`; ver la skill `tienda-shopify`).

```graphql
mutation($d: DiscountCodeBasicInput!) {
  discountCodeBasicCreate(basicCodeDiscount: $d) {
    codeDiscountNode { id codeDiscount { ... on DiscountCodeBasic { title status appliesOncePerCustomer } } }
    userErrors { field message }
  }
}
```
```json
{"d": {"title": "CODIGO10", "code": "CODIGO10", "startsAt": "2026-11-17T03:00:00Z",
       "customerSelection": {"all": true},
       "customerGets": {"value": {"percentage": 0.10}, "items": {"all": true}},
       "appliesOncePerCustomer": true,
       "combinesWith": {"productDiscounts": true, "shippingDiscounts": true, "orderDiscounts": false}}}
```
Si la versión de la API rechaza `customerSelection`, el campo nuevo es `context: {all: ALL}` (POR CONFIRMAR
según la versión que use el helper; `_codigo_upd.py` usa `2025-07`).

## Las tres trampas (Marca4, 7-sep; costaron una prueba cada una)

1. **Un código RESTRINGIDO al producto NO aplica sobre la línea de Kaching** (`applicable:false`).
   Abierto a todos los productos aplica a la primera; los regalos ya van a 0, no cuesta nada.
2. **`combinesWith.productDiscounts` tiene que ir en `true`.** Control: `VIP10` (combina=false) NO
   aplica con Kaching en el carrito. **Abierto:** revisar si `VIP10`/`GRACIAS5` de una marca nueva
   deben combinar (si la oferta va con Kaching, sí).
3. **`startsAt` va en UTC**: un código creado «para mañana» a las 00:00Z no existe todavía a las
   20:00 de Chile.

## Enlaces `/discount/CODIGO`

`https://<dominio>/discount/CODIGO?redirect=%2Fproducts%2F<handle>&utm_source=…` — el 302 conserva
solo el path de `redirect` y le pega los parámetros de AFUERA: **las utm van fuera del `redirect`**
(probado con curl el 12-oct). En tiendas con varios mercados el enlace lleva el prefijo del locale
(`/en-uk/discount/…`), si no aplica en otra moneda (241 enlaces arreglados en los correos UK).

## Probar y editar

- `scripts/shopify_codigos/_prueba_codigo.py [PACK] [CODIGO]` — Chrome headless por CDP: entra por
  el enlace de descuento, pulsa el pack de Kaching, lee `/cart.js` y el checkout. Resultado real de
  VP: 24.990 → 22.491, `VISION10 applicable:true`, el descuento de Kaching se conserva. Necesita
  `_mide_movil.py` (copiado al lado; cambiar el `sys.path.insert` que apunta a `D:\apify\marca4\scripts`)
  y el dominio/handle de la marca (`# MARCA:`).
- `scripts/shopify_codigos/_codigo_upd.py '<json DiscountCodeBasicInput>'` — `discountCodeBasicUpdate`
  sobre un node fijo (`# MARCA:`). Depende de `_pdp_v2.token()` de Marca4 (no copiado: es el
  helper de Shopify; usar el de `tienda-shopify`).
- Verificar que un código está ACTIVO por GraphQL antes de nombrarlo en un correo o una pieza
  (VP verificó `MARCACLUB10` así el 6-sep). Si un código de flow se apaga o cambia, también hay
  que reeditar donde más se use (en VP, la cuponera PDF).
- El MCP de Shopify caduca (token expired); la API local por `client_credentials` no.
