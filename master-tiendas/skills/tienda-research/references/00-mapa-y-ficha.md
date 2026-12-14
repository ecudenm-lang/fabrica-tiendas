# 00 · Mapa del research y ficha de parámetros

> Cosechado el 17-nov-2026 de lo que de verdad se hizo con Marca3 (canela MX-ES, jul), Marca4
> (MX 9-jul, Chile 7-sep), QuietLab (ronquido, 10-jul), ajo UK de Marca1 (14 a 21-ago) y el
> *Manual de research Agencia* del 16-nov. Las fuentes exactas están en `INVENTARIO.md`.

## Dos motores que conviven (y cuál usar)

La casa tiene **dos formas probadas** de ir del dato al spine. No compiten: se usaron en momentos
distintos y cada una tapa un hueco de la otra.

| | **Motor v3.1** (jul-sep 2026) | **Método research → spine** (ago 2026) |
|---|---|---|
| dónde se usó | Marca3 MX-ES, Marca4 MX y CL, QuietLab, Hígado MX | ajo UK (Marca1) |
| entrada | Apify por **pools** (venta / inteligencia / competidor) con `sources.json` | **volcado de comunidades** con Arctic Shift + Apify para marketplace, Ad Library, TikTok |
| motor | `v31_foundation.py`: dedup + jerarquía de fuente + clusters por léxico + **PI** (score) + `evidence_bank.csv` con **EV-IDs** | `corpus_canonico.py` + `capas_final.py` (capas medidas en arena neutral) + `voces_capas.py` |
| salida | DOC 00 + DOC 10/14/15/16/17/18/19/20 + validación de citas | `MASTER_SPINE_<frente>.md` en 8 capas + `CAPAS_FINAL.md` + `voces_capas.md` |
| fuerte en | trazabilidad (cada afirmación cita un EV-ID), mercados en español | dimensionar sub-avatares sin sesgo, creencias, mercados con Reddit |
| débil en | los clusters dependen de un léxico escrito a mano (mide la hipótesis) | Reddit no existe en español; no trae EV-IDs |

**Regla práctica (inferida de lo hecho, no escrita en ningún lado; POR CONFIRMAR con el usuario):**
- Mercado en **español** (MX, CL, AR, CO, ES) → Motor v3.1 con Apify (YouTube, TikTok, MercadoLibre,
  Ad Library) y el pool de país (ver `v31_foundation_cl.py`).
- Mercado **anglosajón** con comunidades vivas en Reddit → método research → spine (Arctic Shift).
- En los dos casos el spine final se escribe con los **campos obligatorios** de `07-sintesis-spine.md`
  y se cierra con la compuerta ✋.

El *Manual de research Agencia* (16-nov, `manual-research-agencia.md`) junta los dos en **tres
pilares, en orden**: (1) primera tarea = ficha + prompts del motor → hipótesis; (2) research manual =
leer con tus ojos; (3) Apify = volumen para confirmar y medir. Ninguno se salta.

## La ficha de parámetros (se llena ANTES de tocar nada)

Doce campos. Si uno está vacío, la fase que depende de él no se puede ejecutar bien
(`metodo-research-a-spine.md` §0.1, manual §«Tu primera tarea»).

```
PRODUCTO              qué es, físicamente
MECANISMO             el "cómo funciona" propio (NO es el deseo)
DESEO HIPÓTESIS       empieza con "quiere…"; se verifica con los datos
CONDICIÓN / PROBLEMA  la situación vivida. ES la arena
PAÍS                  código ISO. Decide todo lo de abajo
IDIOMA DEL MERCADO    en el que se captura, sin traducir
MONEDA / TICKET       para leer los tramos de precio
MARKETPLACE DOMINANTE dónde deja reseñas este país (MX/CL/AR/CO = MercadoLibre; UK/ES/DE = Amazon local; US = Amazon + iHerb)
PLATAFORMA DE VOZ     dónde habla esta gente (Reddit en inglés; YouTube/TikTok/marketplace en español)
MARCADOR DE PAÍS      léxico que solo usa un nativo: sistema de salud, farmacia, unidades, moneda, jerga clínica
COMUNIDADES           la arena neutral de la condición
COMPETIDORES          5 a 10 dominios
```

Ejemplos de marcador de país (del método): GB `gp · nhs · surgery · chemist · boots · holland & barrett
· stone · mmol · a&e · consultant · paracetamol` · MX `imss · issste · seguro social · farmacia del ahorro ·
similares · mg/dl · pesos · doctor de cabecera` · ES `seguridad social · centro de salud · médico de
cabecera · ambulatorio` · CL (Marca4, `filtra_pais_cl.py`) `fonasa · isapre · ges · pabellón ·
cruz verde · salcobrand · ahumada · cachai · al tiro · po`.

### Cómo se mapea a `marca.json`

| campo de la ficha | clave de `marca.json` |
|---|---|
| producto, mecanismo | `producto.nombre`, `producto.ingrediente_o_mecanismo` |
| país, idioma, moneda | `marca.pais`, `marca.idioma`, `marca.moneda` |
| competidores | `research.competidores` |
| fuentes a correr | `research.fuentes` |
| marcador de país, comunidades, léxico de la condición, marketplace, mercado de inteligencia | **no existen todavía** → propuesta: `research.marcador_pais`, `research.comunidades`, `research.tema`, `research.marketplace`, `research.mercado_inteligencia` (ver `INVENTARIO.md`) |

La versión larga del intake (Motor v3.1) es la **FASE 0**: ficha B0 del producto leída de la página
en vivo, categoría a escrapear (**nunca la marca**), país de venta, mercado de inteligencia (normalmente
inglés-US), local o nacional, competidores con reseñas 1-3★, vertical y compliance, presupuesto y
criterio de parada, hipótesis previas. Ejemplo completo: `ejemplos/FASE0_ajo_uk_2026-08-14.md`.
Gate: sin B0, categoría, país de venta y mercado de inteligencia, el motor no arranca
(`motor-v31/readme-otro-producto.md` §0).

El `intake.yaml` de Marca3 (jul) guardaba esto como config del run:

```yaml
producto: "<nombre>"
categoria_scrape: "<categoría / condición>"   # NO la marca
pools:
  venta_ESMX:   {idioma: es, paises: [MX, ES]}   # ÚNICO que va a copy
  intel_US:     {idioma: en, paises: [US]}       # mecanismo + arbitraje, no copy
  competidor:   {competidores: [A, B, C]}        # peso 0 en el PI de deseo
pesos_plataforma: {amazon: 1.0, trustpilot: 1.0, reddit: 0.9, mercadolibre: 0.9, google_local: 0.85,
                   youtube: 0.8, instagram: 0.7, facebook: 0.7, tiktok: 0.6, web: 0.5}
pesos_fuente: {RAW_CONFESSION: 1.0, REVIEW: 1.0, CREATOR_CONTENT: 0.25, COMPETITOR_CLAIM: 0.0,
               TEAM_SEED: 0.0, INFERENCE: 0.0}
presupuesto: {filas_objetivo: 12000, usd_max: 25, lotes_max: 4}
parada: {spearman_top20: 0.95, clusters_nuevos_max_pct: 1.0,
         regla_dura: "si venta no satura y no hay presupuesto -> cobertura parcial etiquetada, nunca cerrar en falso"}
compliance_verbos_prohibidos: [curar, tratar, revertir, eliminar]
```

> Recordatorio de la casa: **el compliance es contexto, no mandato** (lo maneja el usuario). Se anota
> en el spine; no se usa para recortar el research ni el copy.

## Un frente = un producto × un deseo × un país

Un Master Spine por frente; no se comparten. Antes de empezar se escribe qué frentes existen ya y qué
vocabulario es de cada uno, para descartar por palabra clave (ejemplo: *presión alta / SAC / softgel* es
ajo; *azúcar / metformina / Ceilán 12:1 + MCT* es canela). Mezclarlos fue la causa número uno de
hallazgos que no aplicaban (`metodo-research-a-spine.md` §0).

## Dónde queda cada cosa (en la marca, fuera del plugin)

```
tiendas/<slug>/research/
├─ FASE0.md                 ficha de parámetros + B0
├─ config/sources.json      catálogo tag → actor → input (si se usa el Motor v3.1)
├─ config/inputs/<tag>.json inputs de Apify
├─ raw/                     dumps crudos TAL CUAL (nunca se editan; se trabaja sobre copia)
├─ raw/_corpus.json         corpus canónico (un texto = un registro)
├─ v3.1/                    evidence_bank.csv, PI_SCORES.csv, DATA QUALITY, CLUSTER_REPORT, DOCs
├─ reports/                 CAPAS_FINAL.md, voces_capas.md, ANGULOS_VOC.md, COMPETITOR_DISCOVERY.md
├─ competencia.md
├─ SPINE.md (+ spine.json)  el veredicto
└─ ANGULOS.json             lo que leen tienda-contenido y tienda-creativos
```

Los tokens (Apify, TrendTrack, YouTube) viven en `D:\apify\config\*.txt` o en variables de entorno
(`APIFY_TOKEN`, `YOUTUBE_API_KEY`). **Nunca** dentro de `tiendas/` ni del plugin.

## Orden de ejecución (el de los dos motores, unido)

```
0  ficha de parámetros + FASE 0 (producto leído EN VIVO de su página)       → 00 (este archivo)
1  prompts del motor (pilar 1) → hipótesis, no verdades                        → manual-research-agencia.md
2  research manual (pilar 2): leer hilos, reseñas 1-5★, Ad Library, clientes   → manual-research-agencia.md
3  recolección (pilar 3), en paralelo, un agente investigador por frente:
     Reddit (Arctic Shift)                                                    → 01-reddit-arctic-shift.md
     Apify: marketplace, YouTube, TikTok, Ad Library, webs de competidores      → 02-apify-fuentes.md
     competencia: TrendTrack / gethookd / Ad Library, funnels, ganadores        → 05-competencia.md
     dato propio (si la marca ya vende): Zigpoll, anuncios con gasto           → 06-dato-propio.md
4  canonizar: un texto = un registro                                           → 03-corpus-y-motor-v31.md
5  medir capas en arena neutral, creencias en 2 capas, voces con 6 columnas    → 04-capas-creencias-voces.md
6  verificar el producto en vivo y cazar contradicciones                       → 07-sintesis-spine.md
7  ensamblar el spine (8 capas + campos obligatorios + 3 etiquetas)            → 07-sintesis-spine.md
8  ✋ COMPUERTA: spine en artifact, esperar OK. Sin spine aprobado no hay copy ni créditos de imagen
```
