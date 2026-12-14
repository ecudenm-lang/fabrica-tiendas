---
name: tienda-research
description: Fase 1 de Master Tiendas. Research de mercado para una marca nueva (Reddit, TikTok, YouTube, MercadoLibre, anuncios de la competencia, ciencia del ingrediente) y síntesis en un spine con avatares, ángulos, objeciones y lenguaje del cliente. Úsala cuando haya que investigar un producto o un país antes de armar tienda o creativos, cuando digan «haz el research», «arma el spine», «qué dice el mercado de X», «busca los ganadores de la competencia», o cuando la directora master-tiendas mande la fase 1.
---

# Fase 1 · Research → spine

**Estado: COSECHADO (17-nov-2026).** Método, scripts y ejemplos reales copiados de Marca3 (MX-ES, jul),
Marca4 (MX y CL), QuietLab, ajo UK de Marca1 (ago) y el *Manual de research Agencia* (16-nov).
Los scripts todavía tienen rutas y léxicos de su marca de origen, marcados con `# MARCA:`; falta que lean
`--marca <slug>`. Detalle de cada archivo en `references/INVENTARIO.md`.

## Entra
`marca.json` → `producto`, `marca.pais`, `marca.idioma`, `marca.moneda`, `research.competidores`,
`research.fuentes` (+ claves propuestas `research.marcador_pais`, `research.comunidades`, `research.tema`).
Tokens fuera del plugin: Apify y TrendTrack en archivos de `D:\apify\config\`, YouTube en `YOUTUBE_API_KEY`.

## Sale (en `tiendas/<slug>/research/`)
- `FASE0.md`: ficha de parámetros + B0 del producto leído en vivo.
- `raw/` crudos tal cual por fuente + `raw/_corpus.json` (un texto = un registro) o `v3.1/evidence_bank.csv` (EV-IDs).
- `reports/`: capas medidas, banco de voces, ángulos por capa, resúmenes de fuente.
- `competencia.md`: funnels, anuncios que escalan, ofertas, mensajes quemados, huecos, 5-10 ganadores bajados.
- `SPINE.md` + `spine.json`: el veredicto (8 capas, campos obligatorios, 3 etiquetas, huecos declarados).
- `ANGULOS.json`: ángulos con sub-avatar, conciencia, hook semilla y cita de respaldo (formato en `07`).

## Antes de empezar: elegir el camino
Hay dos motores probados (`references/00-mapa-y-ficha.md`):
- **Motor v3.1** (pools venta/inteligencia/competidor, clusters + PI, EV-IDs): el que se usó en español.
- **Método research → spine** (volcado de Reddit con Arctic Shift, capas en arena neutral): el del ajo UK.
**Regla para elegir** (la decide el Claude de cada tienda y la anota en `FASE0.md` y en
`marca.json → research.motor`):
- Mercado en español, o con poca vida en Reddit (LATAM, España) → **Motor v3.1**.
- Mercado en inglés con comunidades de la condición en Reddit → **método Arctic**.
- Mixto o con dudas: medir en 15 minutos cuánto material da cada fuente (hilos de Reddit de la
  condición en el país contra reseñas del marketplace y comentarios de TikTok) y elegir el motor de
  la fuente con más voz en primera persona.
Los dos terminan en el mismo spine y en la misma compuerta.

## Pasos

0. **Ficha de parámetros y FASE 0.** Doce campos (producto, mecanismo, deseo hipótesis, condición, país,
   idioma, moneda, marketplace, plataforma de voz, marcador de país, comunidades, competidores) + producto
   leído en vivo. Un frente = un producto × un deseo × un país.
   → `references/00-mapa-y-ficha.md` · ejemplo `references/ejemplos/FASE0_ajo_uk_2026-08-14.md`

1. **Pilar 1 y 2: hipótesis y lectura a mano.** Prompts del motor → hipótesis (no verdades); después leer con
   los ojos hilos, reseñas 1-5 ★ (las de 2-3 ★ son oro), Ad Library por categoría y, si la marca vende, a un
   cliente. Anotar por separado deseo, cita e idea.
   → `references/manual-research-agencia.md` · prompts del motor en `references/prompts-motor/`
   (1 EAM research de mercado, 2 sofisticación, 3a avatar training, 3b múltiples avatares,
   4 deseo, 5 deseos masivos, 6 extracción de identidad), en orden, rellenando los datos de `FASE0.md`.

2. **Recolección en paralelo** (pilar 3), un agente `investigador` por frente:
   - **Reddit**: volcar comunidades de la CONDICIÓN con Arctic Shift, nunca buscar frases.
     `python -u scripts/reddit/voc_reddit_arctic.py > raw/_arctic.log 2>&1` + `scripts/reddit/espera_arctic.py`;
     alternativa por keyword `scripts/reddit/reddit_free.py`. → `references/01-reddit-arctic-shift.md`
   - **Apify** (marketplace del país, YouTube, TikTok, Ad Library, webs, Trustpilot):
     `python scripts/apify/apify_run.py <token_file> <actor> <input.json> <salida.json>`; inputs en
     `scripts/apify/inputs/`; cadena Amazon `scripts/apify/amazon_chain.py`; filtro por país antes de pedir
     comentarios `scripts/apify/filtra_pais_cl.py`; YouTube gratis `scripts/youtube/youtube_free.py`.
     Un research completo cuesta < USD 10. → `references/02-apify-fuentes.md`
   - **Competencia**: funnels (`lookup_filter_ids type=landing_pages`), anuncios por ángulo con el MCP de
     TrendTrack (`sort_by=mostDuplicates`) y `scripts/competencia/resumen_trendtrack_mcp.py`; por API
     `trendtrack_discover.py`, `trendtrack_ads.py`, `trendtrack_videos.py`, `build_ads_doc.py`; bajar
     ganadores `baja_ads_tt.py` + `contact_sheet.py`. **Ganador = shares en ventana de 3-6 meses, no
     antigüedad**; guardar también formatos de fuera del nicho. → `references/05-competencia.md`
   - **Dato propio** (si la marca ya vende): encuesta post-compra `scripts/dato_propio/zigpoll_analiza.py`,
     transcribir los anuncios con gasto `scripts/dato_propio/transcribe_anuncios_propios.py`.
     → `references/06-dato-propio.md`
   - **Ciencia**: mecanismo e ingrediente con cifras citables; cada estadística verificada hasta la fuente.

3. **Canonizar: un texto = un registro.** Contar crudos vs extractor antes de citar un %.
   Método Arctic: `scripts/corpus/corpus_canonico.py` (corpus deseo / objeción / mercado, nunca mezclados).
   Motor v3.1: adaptar `THEMES`/`SRC` y correr `scripts/motor_v31/v31_foundation.py` → `v31_docs.py`; gate
   en `DATA QUALITY REPORT.md`. → `references/03-corpus-y-motor-v31.md`

4. **Medir capas, creencias y voces.** `scripts/capas/capas_final.py` (arena neutral, léxicos parejos,
   etiquetado múltiple) + convergencia con la mitad + `analiza_capas.py --otro` (destripar el cajón) +
   leer cinco citas antes de creer un número; `voces_capas.py` (primera persona, 40-190 caracteres);
   `angulos_voc.py` (ángulos dentro de su capa; el eje lo fija el spine). Creencias en dos capas
   (condición → ángulo; producto → objeción), «está segura de que ___», APOYAR / ROMPER.
   → `references/04-capas-creencias-voces.md`

5. **Síntesis con el agente `estratega`.** Verificar el producto en vivo y cazar contradicciones; ensamblar
   las 8 capas con los campos obligatorios (awareness, sofisticación, deseo «quiere…», sub-avatar por
   comportamiento, mecanismo en 4 campos, autoridad, creencias, objeciones, mensajes quemados), las tres
   etiquetas (verificado / hipótesis / falta) y los huecos declarados. Emitir `SPINE.md` + `spine.json`
   (`scripts/spine/spine.schema.json`) + `ANGULOS.json`. En el Motor v3.1: DOCs 14→15→18→20→17→19→16→00→10
   y `scripts/motor_v31/validate_v31.py` (cero EV-IDs colgantes).
   → `references/07-sintesis-spine.md` · `references/metodo-research-a-spine.md` ·
   `references/motor-v31/spec-operativo-v31.md`

6. ✋ **Compuerta**: el spine se muestra en un artifact y se espera el OK. Sin spine aprobado no se escribe
   copy ni se gastan créditos de imagen. El HTML del artifact se pasa a disco con
   `scripts/spine/spine_a_md.py <spine.html> <SPINE.md>`. El spine queda vivo: cada test lo actualiza.

## Reglas que más muerden
- Volcar comunidades, no buscar frases (si no, se mide la propia hipótesis).
- Arena neutral = comunidades de la condición; la del propio mecanismo va aparte.
- Un texto = un registro (23.235 «voces» eran 5.565).
- Todo se captura en el idioma del mercado; glosa al lado, nunca traducción.
- Cada cita con sus seis campos: frase, significado, canal, link exacto, fecha, conteo.
- Prompts e IA = hipótesis; el dato propio pesa más que el foro; si no está en disco, no se repite.
- Procesos largos con `python -u` y log; escrituras atómicas; analizar sobre copia.
- El compliance es contexto (lo maneja el usuario): se anota en el spine, no recorta el research.

## Listo cuando
El spine tiene core + al menos dos sub-avatares que pasan la prueba de contraste, con frases reales (con
URL), al menos 6 ángulos con hook semilla, las 10 objeciones principales reescritas como «¿cómo hacemos
para…?», conciencia y sofisticación con evidencia, huecos declarados, pasa el test («otro puede escribir
tres ideas de anuncio sin preguntar») y el usuario lo aprobó.

## Qué hay adentro

| carpeta | contenido |
|---|---|
| `references/00-mapa-y-ficha.md` | los dos motores, ficha de parámetros, mapeo a `marca.json`, orden de ejecución |
| `references/01-reddit-arctic-shift.md` | volcado de Reddit, contrato de la API, trampas con su arreglo |
| `references/02-apify-fuentes.md` | lanzador, costos reales, catálogo de actores que corrieron y sus trampas |
| `references/03-corpus-y-motor-v31.md` | corpus canónico, Motor v3.1 (pools, PI, EV-IDs, validador, saturación) |
| `references/04-capas-creencias-voces.md` | capas en arena neutral, convergencia, creencias, banco de voces, ángulos |
| `references/05-competencia.md` | funnels, validar ganadores, TrendTrack API y MCP, gethookd fit, bajar ganadores |
| `references/06-dato-propio.md` | Zigpoll post-compra, transcribir anuncios con gasto, llamada al cliente |
| `references/07-sintesis-spine.md` | verificación en vivo, 8 capas, campos obligatorios, `spine.json`, `ANGULOS.json`, compuerta |
| `references/manual-research-agencia.md` | el manual de formación (16-nov) resumido |
| `references/metodo-research-a-spine.md` | runbook completo del ajo UK (copia) |
| `references/motor-v31/` | spec operativa y README del Motor v3.1 (copias) |
| `references/ejemplos/` | Master Spine ajo UK, DOC 00 Marca4 Chile, FASE 0 ajo UK |
| `references/INVENTARIO.md` | cada script → origen, uso, ids a parametrizar; lo no copiado; huecos |
| `scripts/apify/` | `apify_run.py`, `apify_dl.py`, `amazon_chain.py`, `filtra_pais_cl.py`, `inputs/` (15 plantillas) |
| `scripts/reddit/`, `scripts/youtube/` | `voc_reddit_arctic.py`, `espera_arctic.py`, `reddit_free.py`, `youtube_free.py` |
| `scripts/corpus/` | `corpus_canonico.py` |
| `scripts/motor_v31/` | `v31_foundation.py`, `v31_foundation_cl.py`, `v31_docs.py`, `validate_v31.py`, `md2docx.py`, `build_xlsx.py`, `sources.example.json` |
| `scripts/capas/` | `capas_final.py`, `analiza_capas.py`, `voces_capas.py`, `angulos_voc.py`, `angulos_voc_c2.py` |
| `scripts/competencia/` | TrendTrack (`trendtrack_*`, `build_ads_doc.py`, `resumen_trendtrack_mcp.py`), gethookd (`score_and_scripts.py`, `fit_marca.py`, `fit_tablas.py`), `baja_ads_tt.py`, `contact_sheet.py`, `digest_fuentes.py` |
| `scripts/dato_propio/` | `zigpoll_analiza.py`, `transcribe_anuncios_propios.py` |
| `scripts/spine/` | `spine_a_md.py`, `spine.schema.json`, `spine.template.json` |

Skills útiles además: `anthropic-skills:emotional-valence-research`, `anthropic-skills:deep-research`
(ciencia), `fabrica-videos` (transcribir y calcar ganadores en la fase 6).
