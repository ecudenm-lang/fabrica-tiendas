# Informe de profit por día (Shopify real − COGS − comisión − Meta)

Script: `scripts/profit/profit.py [desde AAAA-MM-DD]` (original `D:\apify\marca1\informe_panda7\profit.py`,
24-oct-2026). Junto a él: `q.py` (cliente ShopifyQL + token Shopify), `meta.py` (Graph API con
paginación y reintentos), `_vs.py` (token Shopify por client_credentials) y `_ar.py` (helpers `gql`/`rest`).

```bash
export META_TOKEN=EAA...
cd scripts/profit
python profit.py 2026-10-01
```

## Qué hace

1. Baja los pedidos de Shopify desde `desde` (GraphQL `orders`, paginado): total actual, IVA si
   `taxesIncluded`, líneas con cantidad. Descarta `test`, cancelados y total ≤ 0.
2. Frascos por pedido = líneas cuyo título empieza por «extracto de ajo» o «pack» (escrito para el
   ajo: **cambiar el filtro por producto**). COGS = tabla por pack (`COGS = {1: 6.70 … 8: 29.20}`,
   más de 8 = recursivo).
3. Comisión **real** por pedido desde `shopifyPaymentsAccount.balanceTransactions` (no la de lista).
4. Gasto de Meta por día a nivel cuenta (`meta.ACT`, `time_increment=1`).
5. Tabla por día: pedidos · frascos · ventas · IVA · COGS · comisión · Meta · **PROFIT** · ROAS; total;
   y la línea final: margen antes de ads por pedido · **ROAS de equilibrio** · ticket · frascos/pedido.

El día se corta en hora de Chile (`CL = -3`), que es la zona de la cuenta de Meta: así el gasto y
las ventas caen en el mismo día.

## Entradas a parametrizar

| en el script | hoy | clave `marca.json` |
|---|---|---|
| `COGS` | tabla USD del 24-oct (Marca1 MX) | `producto.cogs_por_pack` |
| filtro de títulos | `('extracto de ajo', 'pack')` | `producto.nombre` |
| `meta.ACT` | `act_<ID_CUENTA>` (PANDA 7) | `meta.cuenta` |
| `CL` | -03:00 | zona de la cuenta de Meta |
| creds Shopify (`_vs.CREDS`) | `~/shopify_data/marca1/creds.json` | `shopify.creds` |
| `sys.path` | `D:\apify\marca1\pdp_v3`, `D:\apify\marca2\argentina\scripts` | carpeta del plugin |

## Trampas

- **Monedas (abierto):** el script suma `shopMoney` como si fuera USD y resta COGS y gasto en USD.
  Marca1 pasó a **base MXN el 08-nov-2026 ~20:50 MX**: desde ahí las ventas vienen en pesos y el
  informe sale mal si no se convierte. **POR CONFIRMAR** con el usuario: convertir con el FX del día o
  leer `presentmentMoney`. La cuenta nueva DLG - MX `123456789012345` también hay que ponerla en `meta.ACT`
  (desde el 06-nov es la única cuenta de Marca1).
- El IVA solo se resta si el pedido lo trae incluido; Marca1 MX no cobra IVA.
- Meta cuenta de más (en Marca2 ~2×): el profit se calcula con pedidos de Shopify, nunca con las compras de Meta.
- Varias cuentas gastando para la misma tienda: sumar el gasto de todas (`meta.todas` por cada cuenta).

## Lectura de referencia

Marca1 octubre 01-24: venta $26.276, profit $6.059, **ROAS de equilibrio 1,37**, comisión ≈ 6,1 %.
Con el 1+1 a $799 quedan ~$30 por pedido tras COGS y comisión.

## Alternativas

TrueProfit (MCP `trueprofit`: `get_profit_summary`, `get_profit_by_date`) si la marca tiene los COGS
cargados en su web. Para decidir se usa este script, porque los COGS de la tabla del usuario son los buenos.
