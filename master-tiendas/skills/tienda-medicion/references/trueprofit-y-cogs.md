# COGS, comisiones, ROAS de equilibrio y TrueProfit

**Sin COGS no hay profit ni breakeven.** El hub usa BEP 1,0 si la ficha no tiene costo; la Growth
Guide del kit directamente no muestra profit. Nunca se inventa un margen (el white-label usaba
1,42 por defecto y daba «profit $97k» inventado en Marca2).

## 1. Datos que hay que conseguir (del usuario o del proveedor)

| dato | ejemplo real | dónde va |
|---|---|---|
| COGS **por pack** (landed: producto + flete + última milla), en la moneda del proveedor | Marca1 MX, tabla del 24-oct-2026, USD: 1 $6,70 · 2 $9,60 · 3 $12,80 · 4 $15,80 · 5 $19,20 · 6 $22,40 · 7 $26,20 · 8 $29,20 | `marca.json → producto.cogs_por_pack`, `moneda_cogs` |
| comisión **real** de pagos (medida, no la de lista) | Marca1 ≈ 6,1 % de la venta; Marca3 5,90 % (82 cargos reales: $325,06 de $5.505,44) | `finanzas.comision_pagos` |
| ¿IVA incluido en el precio? | la tienda de Marca1 no cobra IVA | se resta en `profit.py` si `taxesIncluded` |
| precios y packs reales de la oferta | Kaching MX: 1+1 $799 · 2+1 $1.399 · 3+2 $1.937 | `oferta.packs` |

La comisión real se mide con GraphQL `shopifyPaymentsAccount.balanceTransactions` (lo hace
`tienda-operacion/scripts/profit/profit.py`). La de lista (~2,9 % + 30¢) da un BEP optimista = mentira.

## 2. ROAS de equilibrio

```
margen  = (venta − IVA − COGS del pedido − comisión) / venta
BEP     = 1 / margen          (= venta / neto antes de ads)
```

- Medido sobre pedidos reales, no sobre el precio de lista: el mix de packs cambia el COGS por pedido.
  Marca1 octubre 01-24: **BEP 1,37**, profit $6.059 sobre $26.276 de venta.
- `scripts/hub-bz/herramientas/calc_bep.py`: BEP por mercado con COGS por cantidad y AOV/pouches por
  pedido de los últimos 100 pedidos (16-jul, Marca3: ES 1,44 · MX 1,37 · USA 1,46). Tablas escritas a mano dentro.
- Resultado → `marca.json → finanzas.roas_equilibrio` y `bz_kpi_config.breakeven_roas` del producto.

## 3. Ficha de números Evolve (M, kill del día 3, techo de la Zombie)

`scripts/hub-bz/herramientas/ficha_numeros_uk.py` (método de la ficha de la casa «FICHA DE NUMEROS v1.1»):

```
I = A − B − C − (D% × A) − (E% × A)   contribución por pedido (A precio, B COGS, C envío, D fees, E provisiones)
K = I                                  CPA breakeven bruto
O = (A / K) + 1                        ROAS objetivo («la regla del +1», EVOLVE 1.5)
M = A / O                              CPA objetivo
kill día 3 = 3 × M  ·  cost cap Zombie = 0,8 × M  ·  piso de presupuesto por batch = 3 × M
```

- Va **en la moneda de la cuenta de Meta** (USD), no en la de la tienda: M se compara contra el gasto de Meta.
- Producto sin historial: A = precio de la oferta de entrada. **A los ~30 pedidos se cambia a AOV blended**
  (en ajo UK, M subía de $17,91 a $29,61).
- Escribe `_ficha_uk.json`; los valores se cargan en `bz_kpi_config` del hub.

## 4. TrueProfit

- MCP `trueprofit`: **solo lee** (pedidos, productos con COGS, gasto de ads, atribución, costos).
  Los COGS **se editan en su web**, no por el MCP. Las escrituras que sí tiene (métricas y costos
  custom) piden confirmación con `confirm_code`.
- Uso típico: `get_profit_summary` → `get_profit_by_date` → `get_marketing_attribution`. Fecha final
  por defecto = ayer en la zona de la tienda.
- Marca1: TrueProfit conectado por MCP; la ficha del hub sigue SIN COGS (al 17-nov). El informe de
  profit propio (`tienda-operacion/references/informe-profit.md`) es el que se usa para decidir.

## 5. Listo cuando

- `cogs_por_pack`, `comision_pagos` y `roas_equilibrio` llenos en `marca.json`.
- Ficha KPI del producto en el hub (o margen en la Growth Guide del kit) con COGS.
- TrueProfit con COGS por variante cargados en su web (si la marca lo usa).
