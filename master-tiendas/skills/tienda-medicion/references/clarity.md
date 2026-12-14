# Microsoft Clarity (paso landing → PDP, scroll, fricción)

Se instala con la **app de Clarity de Shopify**. Consecuencia que mordió en Marca3: el proyecto
(`wtpvvcd1x1`) queda a nombre de la identidad interna de la app y **el dashboard web no es accesible**
con las cuentas del usuario; grabaciones y heatmaps solo entrando por la app en el admin de Shopify.
Todo lo demás se lee por la **Data Export API**.

- Endpoint: `https://www.clarity.ms/export-data/api/v1/project-live-insights?numOfDays=1..3&dimension1=<dim>`
  con `Authorization: Bearer <token>` (token = variable `CLARITY_TOKEN`; nunca en archivo del plugin).
- **Cuota: ~10 requests/día por proyecto** (reset a medianoche UTC; 429 = cuota agotada).
  **Máximo 3 días** por consulta. Agregados top-10 (no cruza página × referrer).
- Dimensiones útiles: `URL` (trae query params → lee utm), `Page`, `Campaign` (lee `utm_campaign`),
  `Referrer`, `Device`, `Source`, `Channel`. Métricas: Traffic, ScrollDepth, EngagementTime,
  QuickbackClick, DeadClickCount, RageClickCount, ScriptErrorCount.
- Parámetros propios como `?via=` los normaliza/quita PopularPages: por eso el tag del funnel va en
  `utm_campaign` (que sí se desglosa).

## Scripts (`scripts/clarity/`)

| script | uso | gasta |
|---|---|---|
| `clarity_report.ps1 [-days 3]` | sesiones, bots, scroll promedio, páginas populares | 1 request |
| `funnel_report.py [días]` | cruza llegadas a la PDP por `utm_campaign` (numerador) con visitas por landing (denominador) → `landing | sesiones | a PDP | % paso | scroll | seg activos | quickbacks` | 1 request (dimensión URL) |

`funnel_report.py` tiene escritos a mano la PDP y las landings de Marca3 USA (`PDP`, `LANDINGS`) y la
ruta del volcado (`D:\CarpetaAnterior\adv_usa_latino\_clarity_url_dump.json`): **cambiarlos por los
`destinos` de `marca.json` antes de usarlo con otra marca.**

## Cómo leer

- % de paso alto = el puente cierra. Scroll bajo + tiempo bajo = se aburren antes del CTA.
  Quickbacks altos = entran y se arrepienten (la landing no matchea el anuncio).
- Si el `utm_campaign` de los CTA se agregó a mitad del día, ese día el % sale subestimado: el primer
  día completo después del cambio es el primero fiable.
- Baseline Marca3 (11-13 jul-2026): 609 sesiones (143 bots), 90 % móvil FacebookApp, scroll 37 %.
- Marca4 (1-6 sep): clic→adv 82 % · adv→PDP 42 % (hub + Clarity + sonda CDP móvil).

## Pendiente de la guía original

`D:\CarpetaAnterior\tools\CLARITY_AUTOMATIZACION.md` describe un reporte diario automático con
historial CSV y alertas (paso cae a la mitad del promedio de 7 días con ≥20 sesiones, scroll < 25 %,
quickbacks de la PDP > 2×, ScriptError/DeadClick nuevos). **Nunca se implementó (POR CONFIRMAR si se quiere).**
