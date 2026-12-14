# Markets, moneda, idiomas, impuestos y envíos

Fuentes: `ARCHIVO_MARCA4_ESTADO.md` (mercados MX/CO/UY, 15-22 sep), `ARCHIVO_MARCA4_DIARIO.md`
§0.048 y §0.069, memoria `marca3-uk-funnel`, `ARCHIVO_MARCA2.md` (envíos AR), CLAUDE.md (Marca1 a MXN).

## 1 · Mercados y monedas

- Un mercado por país con su moneda y su **lista de precios con precio FIJO** por variante. Ejemplo Marca4
  (15-sep): MÉXICO MXN, COLOMBIA COP, URUGUAY UYU, cada uno con `PriceList` y `MarketCatalog`.
- Crear/editar la moneda del mercado: `marketCurrencySettingsUpdate` da «restricted if unified markets» → se usa
  **`marketUpdate` con `currencySettings`**.
- Precio fijo: `priceListFixedPricesAdd` (patrón en `scripts/productos/_sube_cuponera.py`, paso 5).
- Verificar el precio que ve cada país: `contextualPricing(context:{country:MX})` sobre la variante. El 21-sep CO
  devolvió 97.000 (conversión) aunque la lista COP tenía 109.900 fijo → revisar que el catálogo del mercado
  enlace la lista.
- **Kaching convierte su precio fijo por FX**: en UK se puso FX **Manual 1:1 + «No redondear»** para que el número
  base se viera idéntico en £, y la lista UK fija la variante (£79,95) para que los tachados del bundle salgan
  exactos (jul-2026).
- Sin precio fijo, un mercado ve la conversión del precio base: si el base está en otra moneda que el número
  (29.990 «USD» por un precio pensado en CLP), sale un disparate.

## 2 · Cambiar la moneda BASE de la tienda (migración)

Lo hace **el usuario a mano** (Configuración → Datos de la tienda → moneda). Pasó tres veces:
Marca4 USD→CLP (3/4-sep), CLP→USD (21-sep); Marca1 USD→MXN (08-nov ~20:50 MX, primer pedido en pesos
#V7769W). Checklist del después (todo lo que se hizo o mordió):

1. **Precios de variantes**: siguen con el mismo NÚMERO, ahora leído en la moneda nueva. Repasarlos con
   `productVariantsBulkUpdate` (Marca4 21-sep: 29.990 → 29,90 USD, compare-at null). Incluir productos regalo.
2. **Kaching**: sus barras están en moneda de tienda → todas pasan a la moneda nueva. Rehacer precios (a mano).
3. Listas de precios por mercado: revisar que sigan fijas.
4. Formato de moneda de la tienda (`${{amount}}` / `${{amount}} USD`).
5. Textos del tema y de las páginas con precios escritos a mano (aserción por precio viejo).
6. **Análisis**: `shopMoney` de los pedidos cambia de moneda a mitad de la serie; para series usar
   `presentmentMoney`. Hub/TrueProfit/COGS: avisar a `tienda-medicion`.
7. Anuncios BOF con precio en la pieza o el copy (`tienda-creativos`).

## 3 · Idiomas y traducciones

- Un mercado puede servir otro idioma por subcarpeta (`/en-uk/`). **`/pages/*` sin prefijo sirve el idioma y la
  moneda por defecto**: la versión inglesa solo existe bajo `/en-uk/`.
- El texto de un template vive UNA vez (idioma por defecto); el otro idioma son traducciones de Shopify:
  `translatableResource(resourceId)` → `translationsRegister(resourceId, translations:[{key, locale, value,
  translatableContentDigest}])`. Molde: `scripts/markets_y_envios/home_uk_ajo.py` (`python home_uk_ajo.py` simula,
  `--apply` escribe). Hallazgo: también son traducibles las IMÁGENES de las secciones y el enlace del botón →
  foto y destino por idioma sin trucos de CSS. `resourceId` del home:
  `gid://shopify/OnlineStoreThemeJsonTemplate/index?theme_id=<tema>`.
- Textos del tema/checkout: `locales/<idioma>.json` del tema publicado (ver `checkout-propio.md` §4). Respaldar el
  JSON entero antes.
- Lo que es del tema y lo comparten todos los mercados (cart-drawer, garantías globales) se gatea por
  `request.locale.iso_code`.

## 4 · Impuestos

Hallazgo 22-sep (Marca4 MX): el checkout sumaba IVA 16 % encima (999 → 1.158,75) porque
`shop.taxesIncluded=false` y México tiene 0,16 en Configuración → Impuestos. Arreglo del usuario: `taxable=false`
en las variantes (VP CL, VP MX, regalos). **Cualquier producto NUEVO con `taxable=true` vuelve a sumar IVA**:
crear las variantes con `taxable: false` (lo hace `_sube_cuponera.py`) o decidir «impuestos incluidos». Marca1:
«la tienda no cobra IVA» (CLAUDE.md).

## 5 · Envíos

- Por API: `deliveryProfileUpdate` sobre el perfil general. Molde `scripts/markets_y_envios/_envios_andreani.py`
  (Marca2 AR, 29-sep): `python _envios_andreani.py` (seco: valida, respalda la zona actual, imprime el plan) →
  `--aplica` (borra la zona del país y crea 24 zonas, una por provincia, 183 tarifas, **lotes de 3** con
  reintento ante `THROTTLED`) → `--verifica` (relee y cuenta). No toca otras zonas.
- Trampa: hubo que separar la zona Argentina de Chile con `includeAllProvinces: true`.
- Decisión de casa AR: NUNCA decir «sucursal» ni «retiro» en las páginas; el envío gratis es el método base y
  domicilio/express son extras del checkout.
- El código postal obligatorio y su etiqueta «(opcional)» venían escritos a mano en `locales/es.json`.
- UK: «Free Tracked Shipping» en el perfil General, zona UK (GB).

## 6 · Pasarelas

Mercado Pago solo en Chile (Marca4 usaba la app **Kip** para ocultarlo fuera); Shopify Payments cobra el
resto. Wallet de Shop Pay en la API = `SHOPIFY_PAY` (REST no lo trae; GraphQL `CardPaymentDetails.wallet` sí):
`scripts/checkout/_pagos.py` + `_pagos_resumen.py` sacan la mezcla de métodos de pago por mes. Probar la
redirección a Mercado Pago sin pagar: `scripts/checkout/_prueba_pago_mp.py`.

## 7 · Forzar país en pruebas

Enviar el form `localization` de la página con `country_code=MX` (un POST a mano a `/localization` da 404).
El drawer puede mostrar estado viejo: leer `/cart.js`.
