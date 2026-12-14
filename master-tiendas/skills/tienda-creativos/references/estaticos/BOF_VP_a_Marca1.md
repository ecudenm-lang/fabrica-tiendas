# BOFU Marca4 → Marca1 MX (07-oct-2026)

## Fuente
- 19 estáticos BOF de Marca4 Chile (`D:\apify\marca4\assets\bof_cl\B01..B19`, hoja `_HOJA_BOF_CL.jpg`),
  6 adsets BATCH8-13 en la CBO `123456789012345678` de PANDA 4, lanzados 08-sep, link con VISION10 a la PDP.
- Métricas de vida: `_VP_BOF_METRICAS.json` (sacadas hoy de Meta).

| pieza | gasto | compras | CPA | ROAS | lectura |
|---|---|---|---|---|---|
| B06 uso 2 segundos | 275 | 16 | 17,2 | 1,63 | el ganador: cómo se usa + cara 60+ + producto en mano |
| B18 último día (split) | 209 | 9 | 23,2 | 1,39 | oferta pura con urgencia, mitad producto mitad texto |
| B05 uso 1-2-3 | 155 | 6 | 25,8 | 1,19 | pasos numerados |
| B09 regalo | 62 | 3 | 20,8 | 1,15 | comprador familiar |
| B02 oferta minimal | 57 | 4 | 14,3 | 2,47 | premium, mucho aire, oferta en una línea |
| B19 escalera | 4,5 | 1 | 4,5 | 10,3 | sin volumen |
| resto (13) | <31 c/u | 0 | — | — | Meta no les dio gasto |

Regla observada: Meta concentra en 2-3 piezas por tanda; los ganadores BOF fueron **USO** y **OFERTA**, no fórmula ni prueba social.

## Lo que ya corre Marca1 (PANDA 7, 30 días): estáticos = 63% del gasto
- #18 Fórmula y mecanismo (+7500 mg, 4 flechas) $1.215 · 52 compras · ROAS 2,68
- #19 Oferta/reemplazo/garantía («BAJA TU PRESIÓN EN 60 DÍAS O TE DEVOLVEMOS TU DINERO · COMPRA 2 LLEVA 1 GRATIS») $1.147 · 59 · 3,02 (zombie)
- #8 AJO VS «Purifica tu sangre en 90 días» (línea de tiempo) $1.092 · 42 · 2,10
- #16 «La pastilla solo gana tiempo» (antes/después de arteria) $486 · 25 · 2,74
- #71 «Este ajo pasó 24 meses envejeciendo» $378 · 17 · 3,14
Imágenes en `ref_marca1\`. Ya está cubierto: fórmula, garantía, mecanismo, comparativa (AJO VS), pastilla.

## Oferta viva MX (Kaching «OFERTAS IMPERDIBLES!», verificada en la PDP hoy)
COMPRA 1, LLEVA 1 GRATIS $699 + envío gratis (preseleccionada) · COMPRA 2, LLEVA 1 GRATIS $1.399 «EL FAVORITO DE TODOS» (3 meses)
· COMPRA 3, LLEVA 2 GRATIS $1.937 (5 meses). Regalos progresivos: envío rápido, Método Oro Negro, Regalo Misterioso, giftcard $350.
Precio lista 699,95 tachado 1.047,36. Garantía 60 días. PDP `extracto-de-ajo-japones` (plantilla `tienda-xx`).
OJO: el 1+1 es el MÁS barato por bolsa ($350) — la escalera NO se puede vender por «más compras, menos pagas»: se vende por duración + regalos.
OJO 2: el ganador #19 dice «Compra 2 lleva 1 gratis», no el 1+1 que hoy abre la página.

## Adaptación (lo que falta en Marca1)
| VP | Marca1 MX | objeción |
|---|---|---|
| B06 uso 2 seg | «Una cápsula. Con el desayuno. Listo.» Señor/señora 60+ mexicano con la softgel y un vaso de agua, tensiómetro en la mesa, bolsa en la otra mano. Abajo: sin olor · sin reflujo · junto a tu pastilla de siempre | «otra pastilla más / me va a repetir» |
| B05 uso 1-2-3 | 1 cápsula en la mañana · 2 tómala con tu pastilla de siempre · 3 mídete en 3 semanas | «es complicado / cuándo lo noto» |
| B18 último día | split: bolsa sobre guinda | ÚLTIMO DÍA · COMPRA 1 LLEVA 1 GRATIS · ~~$1.398~~ $699 · envío gratis | precio / después |
| B02 minimal | «Ajo envejecido 24 meses. Sin olor.» bolsa en pedestal, una línea: 1+1 gratis · $699 · envío gratis · 60 días | precio, versión premium |
| B09 regalo | «Una para ti, una para él» (o para mamá/papá): las DOS bolsas del 1+1 con moño; el 1+1 hace el regalo gratis | comprador familiar |
| B19 escalera | 3 columnas por DURACIÓN: 2 meses $699 · 3 meses $1.399 · 5 meses $1.937 + regalos | ¿cuántas compro? |
