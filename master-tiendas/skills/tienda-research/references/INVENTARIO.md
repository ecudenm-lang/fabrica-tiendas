# INVENTARIO · tienda-research (cosecha del 17-nov-2026)

34 scripts `.py` + 18 `.json` (15 plantillas de input de Apify, 1 `sources.json` de ejemplo, esquema y
plantilla del `spine.json`). **Todo es COPIA**: los originales siguen en su lugar sirviendo a las marcas.

**Secretos:** ninguno de los scripts copiados tenía una llave escrita adentro (búsqueda de `EAA…`, `shpat_`,
`shpss_`, `sk_`, `eyJ…`, `apify_api_`, `AIza…`, `Bearer` literal y cadenas de 32+ caracteres: cero). Los tokens
se leen de **archivos** que se pasan por argumento o con ruta fija, fuera del plugin:
`D:\apify\config\apify_token.txt` (Apify), `D:\apify\config\trendtrack_token.txt` (TrendTrack API),
`YOUTUBE_API_KEY` o `config\youtube_key.txt` (YouTube Data API). No se reemplazó nada por `os.environ`
porque no hubo secretos embebidos; **pendiente sugerido**: aceptar `APIFY_TOKEN` / `TRENDTRACK_TOKEN` como
alternativa al archivo (no se tocó la lógica en esta pasada).

**Comentarios `# MARCA:`** agregados (58) al final de cada constante por marca: rutas, marcador de país,
comunidades, léxicos, capas, competidores, páginas propias. No se cambió ninguna lógica.

## Scripts copiados

| script (en `scripts/`) | origen | para qué | a parametrizar (clave de `marca.json`) |
|---|---|---|---|
| `apify/apify_run.py` | `D:\apify\marca3\scripts\apify_run.py` (05-jul; idéntico en marca4 y quietlab, md5 igual) | lanzador de cualquier actor: POST + polling + descarga | ninguno (token por argumento) |
| `apify/apify_dl.py` | `D:\apify\marca3\scripts\apify_dl.py` (idéntico en las 3 copias) | bajar un run que pasó el timeout | ninguno |
| `apify/amazon_chain.py` | `D:\apify\marca1\scripts\amazon_chain_garlic_uk.py` (14-ago; más nuevo que `tools\amazon_chain_uk.py` del 08-ago, misma lógica) | Amazon búsqueda → top 8 → reseñas | `R`, `TOK`, `RAW` (rutas); nombres de input del ajo |
| `apify/filtra_pais_cl.py` | `D:\apify\marca4\scripts\_filtra_cl.py` (07-sep) | filtra búsquedas YouTube/TikTok por señal de país y escribe inputs de comentarios | regex `CL`/`TEMA`/`NEG` → propuesta `research.marcador_pais`, `research.tema`; rutas relativas `raw/cl/`, `config/inputs/` |
| `apify/inputs/*.json` (15) | `D:\apify\config\inputs\*_uk_garlic.json` (ajo UK) y `D:\apify\marca4\config\inputs\` (VP MX/CL) | plantillas de input por actor (ver tabla en `02-apify-fuentes.md`) | URLs, búsquedas, países, ASINs, dominios de competidores de Marca4/ajo: **ejemplos**, se reescriben por marca (`research.competidores`, `marca.pais`) |
| `reddit/voc_reddit_arctic.py` | `D:\apify\marca1\scripts\voc_reddit_arctic.py` (20-ago) | volcado de subreddits por Arctic Shift, reanudable | `RAW`, `SUBS` (propuesta `research.comunidades`), `UK` (`research.marcador_pais`), `TEMA` (`research.tema`), `CAPAS` |
| `reddit/espera_arctic.py` | `D:\apify\marca1\scripts\espera_arctic.py` | centinela del volcado + resumen | ruta `S` escrita a mano (sin comentario `# MARCA:`: cambiarla) |
| `reddit/reddit_free.py` | `D:\apify\tools\reddit_free.py` (28-jul) | Reddit por keyword gratis, formato del actor de Apify | ninguno (todo por argumentos) |
| `youtube/youtube_free.py` | `D:\apify\tools\youtube_free.py` (28-jul) | comentarios de YouTube gratis con la API oficial | key por env/archivo |
| `corpus/corpus_canonico.py` | `D:\apify\marca1\scripts\corpus_canonico.py` (19-ago) | un texto = un registro; corpus deseo/objeción/mercado | `RAW`, `UK`, nombres de archivos de entrada en `main()` |
| `motor_v31/v31_foundation.py` | `D:\apify\marca4\scripts\v31_foundation.py` (09-jul). **Canónico** por ser la versión genérica más reciente y comentada (maneja el copy anidado de la Ad Library); las de Marca3 (05-jul), QuietLab (10-jul) y `motor-research-dtc-master` (05-jul) tienen la misma estructura con otro `THEMES` | ingesta + dedup + EV-IDs + clusters + PI | `P_VENTA/P_INTEL/P_COMP` (`marca.idioma`, `marca.pais`), `SRC` (`research.fuentes`), `THEMES` (nicho) |
| `motor_v31/v31_foundation_cl.py` | `D:\apify\marca4\scripts\v31_foundation_cl.py` (07-sep, la más nueva) | ejemplo de cómo sumar un **pool de país** a un research existente | ídem + `P_CL` y bloque Chile |
| `motor_v31/v31_docs.py` | `D:\apify\marca4\scripts\v31_docs.py` (09-jul) | DATA QUALITY, CLUSTER_REPORT, DOC 14 | diccionario `LAB` del nicho |
| `motor_v31/validate_v31.py` | `D:\apify\motor-research-dtc-master\scripts\validate_v31.py` (única copia) | validador de EV-IDs y frases residuales | ninguno |
| `motor_v31/md2docx.py` | `D:\CarpetaAnterior\motor-creativos-dtc\scripts\md2docx.py` (10-ago). **Canónico** sobre el de `motor-research-dtc-master` (05-jul): misma conversión, más nuevo, importable (`convert()`) y con UTF-8 en consola | .md → .docx (python-docx) | ninguno |
| `motor_v31/build_xlsx.py` | `D:\apify\marca3\scripts\build_xlsx.py` (05-jul). **Canónico** porque lee `_pi.json`/`_stats.json` del v3.1; el de `motor-research-dtc-master` lee `theme_ranking.json` del motor v3 | consolidado Excel de 7 pestañas | `LAB`, `DOCS`, nombre del archivo de salida (Marca3) |
| `motor_v31/sources.example.json` | `D:\apify\marca4\config\sources.json` | catálogo tag → pool → actor → input | todo es ejemplo de Marca4 |
| `capas/capas_final.py` | `D:\apify\marca1\scripts\capas_final.py` (20-ago, «el script que vale») | tamaño de capas en arena neutral | `RAW`, `REPORTS`, `UK`, `PRESION` (`research.comunidades`), `CAPAS`, `CAJON`, `CATEG` |
| `capas/analiza_capas.py` | `D:\apify\marca1\scripts\analiza_capas.py` | compara fuentes; `--otro` destripa el cajón | ídem |
| `capas/voces_capas.py` | `D:\apify\marca1\scripts\voces_capas.py` | banco de voces por capa | ídem + `YO`, `FUERA`, lista de comunidades en `main()` |
| `capas/angulos_voc.py` | `D:\apify\marca1\scripts\angulos_voc.py` (24-ago) | volumen por ángulo dentro de su capa | `CAPA`, `ANG`, `NOMBRE` |
| `capas/angulos_voc_c2.py` | `D:\apify\marca1\scripts\angulos_voc_c2.py` (25-ago) | segunda pasada: ángulos nuevos contra los viejos (lección «el eje lo fija el spine») | `CAPA_C`, `VIEJOS`, `NUEVOS` |
| `competencia/trendtrack_discover.py` | `D:\apify\marca3\scripts\trendtrack_discover.py` (05-jul). **Canónico** sobre `marca1\scripts\trendtrack_discover_garlic.py` (misma lógica, otras búsquedas, sin los comentarios) | tiendas, anunciantes, muestra de copy, tabla de sofisticación | `SHOP_QUERIES` y búsquedas de anunciantes/países (`research.competidores`) |
| `competencia/trendtrack_ads.py` | `D:\apify\marca3\scripts\trendtrack_ads.py` | ranking de anuncios a imitar | `SEARCHES`, `ANGLES`, `COMPETS` |
| `competencia/trendtrack_videos.py` | `D:\apify\marca3\scripts\trendtrack_videos.py` | ranking de anuncios de video | `SEARCHES`, `TRACKERS` (ids de brand trackers de TrendTrack; propuesta `research.trendtrack_trackers`), `COMPETS`, `NICHE` |
| `competencia/build_ads_doc.py` | `D:\apify\marca3\scripts\build_ads_doc.py` | doc «ADS DE VIDEO PARA IMITAR» con transcripts | filtros `DROP/BSUGAR/TXNICHE`, `COMPETS`, `TRACKERS` |
| `competencia/score_and_scripts.py` | `D:\apify\marca3\scripts\score_and_scripts.py` (09-jul) | índice de imitabilidad con audio (gethookd) | `V` (ruta), `ANGLES`, `SPINE`, `product_fit()` (Marca3) |
| `competencia/fit_marca.py` | `D:\apify\marca3\scripts\fit_marca.py` (09-jul) | FIT de marca por anuncio | `V`, `AVATARES`, `DESEOS`, `MECA`, tonos |
| `competencia/fit_tablas.py` | `D:\apify\marca3\scripts\fit_tablas.py` | tablas del FIT | `V` |
| `competencia/baja_ads_tt.py` | `D:\apify\marca4\scripts\baja_ads_tt.py` (29-ago) | baja creativos + `_COPIES.md` de un `search_ads` guardado | ninguno |
| `competencia/contact_sheet.py` | `D:\apify\marca4\scripts\contact_sheet.py` | grilla numerada de miniaturas | ninguno |
| `competencia/resumen_trendtrack_mcp.py` | `D:\apify\marca1\informe_panda7\competidores_2026-10-24\resumen.py` (24-oct) | junta las búsquedas del MCP de TrendTrack por dominio | `TR` (carpeta tool-results de la sesión), `NUESTRO` → `marca.dominio`; `NUESTRAS_PAG` = `123456789012345`, `123456789012345` → `meta.pagina_advertorial`, `meta.pagina_pdp` |
| `competencia/digest_fuentes.py` | `D:\apify\marca1\scripts\digest_uk_v2.py` (14-ago) | resúmenes por fuente (Ad Library, TikTok, Trustpilot, foros) | `REL` (léxico), nombres de archivos del ajo, rutas relativas `../raw` `../reports` |
| `dato_propio/zigpoll_analiza.py` | `D:\apify\marca1\zigpoll\_analiza.py` (09-oct) | clasifica respuestas post-compra con ticket y recompra | `FX` (`marca.moneda`), `Q1-Q3`, `CAT` (nicho) |
| `dato_propio/transcribe_anuncios_propios.py` | `D:\apify\marca4\scripts\_transcribe_videos.py` (31-ago) | transcribe con faster-whisper los anuncios con gasto | `VID`, `MINIMO` (`marca.moneda`), `HF_HOME` = `D:\CarpetaAnterior\assets\hf_cache` (ruta de la máquina) |
| `spine/spine_a_md.py` | `D:\apify\marca1\scripts\spine_a_md.py` (21-ago) | HTML del artifact del spine → .md | ninguno (conoce las clases de esa plantilla) |
| `spine/spine.schema.json`, `spine/spine.template.json` | `D:\CarpetaAnterior\motor-creativos-dtc\skills\master-spine\` (10-ago) | contrato `spine.json` para creativos | ninguno |

## Documentos copiados a `references/`

| archivo | origen |
|---|---|
| `metodo-research-a-spine.md` | `D:\apify\marca1\METODO_RESEARCH_A_SPINE.md` (20-ago), con nota de origen arriba |
| `motor-v31/spec-operativo-v31.md` | `D:\apify\motor-research-dtc-master\v3.1\MOTOR DE RESEARCH v3.1 — Spec Operativo.md` |
| `motor-v31/readme-otro-producto.md` | `D:\apify\motor-research-dtc-master\v3.1\README — Cómo ejecutar este motor en otro producto.md` |
| `ejemplos/MASTER_SPINE_ajo_uk_2026-08-20.md` | `D:\apify\marca1\reports\MASTER_SPINE_ajo_uk_2026-08-20.md` |
| `ejemplos/DOC00_master_spine_marca4_CL_2026-09-07.md` | `D:\apify\marca4\v3.1-CL\DOC 00 — Master Spine CHILE (comparado con MX).md` |
| `ejemplos/FASE0_ajo_uk_2026-08-14.md` | `D:\apify\marca1\FASE 0 — Ajo Envejecido UK (Marca1).md` |
| `manual-research-agencia.md` | resumen fiel de `D:\CarpetaAnterior\EVOLVE_CURSO\manual_research_v2\manual_research.html` (16-nov) |
| `00` a `07` | escritos en esta cosecha a partir de los anteriores, `ARCHIVO_AJO_CANELA.md`, `ARCHIVO_MARCA4_*.md`, `ARCHIVO_MARCA1.md`, READMEs y logs |

## Claves nuevas que harían falta en `plantillas/marca.example.json` (propuesta, no se tocó)

`research.marcador_pais` (regex o lista) · `research.comunidades` (subreddits / canales con tope) ·
`research.tema` (léxico de la condición) · `research.marketplace` · `research.mercado_inteligencia`
(país/idioma del pool intel) · `research.trendtrack_trackers` · `research.condicion` (la arena).

## Encontrado pero NO copiado

| qué | dónde | por qué |
|---|---|---|
| `apify_run.ps1` | `D:\apify\tools\` | su polling se cuelga en background (README Marca3 05-jul); reemplazado por `apify_run.py` |
| `amazon_chain_uk.py` | `D:\apify\tools\` | versión anterior de `amazon_chain.py` |
| `trendtrack_discover_garlic.py` | `D:\apify\marca1\scripts\` | duplicado de `trendtrack_discover.py` con otras búsquedas |
| `voc_enfermedad_uk.py` | `D:\apify\marca1\scripts\` | barrido por frases vía PullPush: **descartado por el método** (429 y sesgo de hipótesis) |
| `extract_voc_uk.py`, `extract_voc_uk_v2.py` | `D:\apify\tools\` | conteo por temas sobre la canela UK (ago); superados por `corpus_canonico.py` + `capas_final.py` |
| `kimi.py`, `kimi_agent.py`, `kimi_mcp.py` | `D:\apify\tools\` | experimento de 28-jul (Kimi K3 en Modal para clasificar en volumen); no aparece en ningún research posterior y depende de `config\modal_kimi.json` con credenciales |
| `v31_foundation.py` de Marca3, QuietLab y motor master; `v31_docs.py` de Marca3/QuietLab | sus carpetas | misma estructura que la canónica, con otro nicho |
| `build_xlsx.py` del motor master | `D:\apify\motor-research-dtc-master\scripts\` | lee el formato del motor v3 (`theme_ranking.json`) |
| los prompts del motor (EAM, Sophistication, Avatar Training, Desire, Buyer Psychology, Extracción de identidad) | `D:\apify\motor-research-dtc-master\` (`1) …` a `7) …`, `.docx`/`.pdf`/`.txt`, nombres cruzados: el `1) …docx` contiene el Avatar Training y el `7) …txt` es un PDF) | material del curso Evolve en formato binario; la regla era no copiar el curso. **Decidir con el usuario** si se pasan a `.md` |
| digests del curso Evolve (M1-M14) y el curso completo (`growth-marca3\redesign\curso_full\`) | `D:\CarpetaAnterior\EVOLVE_CURSO\` | regla: solo el método de research (quedó en el manual resumido y en la memoria `evolve-market-research-method`) |
| `RESEARCH_OS.md` | `D:\apify\` | sistema de junio, absorbido por el Motor v3.1 y el método (lo útil quedó en `02`) |
| DOCs 00-21, `evidence_bank.csv`, `_bank/_pi/_stats.json`, `.docx`, `.xlsx`, crudos `raw\*`, digests `_digest_*.txt` | `D:\apify\*\v3.1*`, `raw\`, `reports\` | datos e investigación de cada marca (corpus); solo se copiaron 3 ejemplos terminados |
| artifacts viejos del spine (`ZZ_VIEJO_*`) | `D:\apify\marca1\reports\` | superados por el Master Spine final |
| `INPUT — Spine (plantilla).md` | `D:\CarpetaAnterior\motor-creativos-dtc\plantillas\` | es el contrato del lado de creativos (fase 6); aquí basta el `spine.schema.json` |
| `informe_panda7\_subavatares.py` y compañía | `D:\apify\marca1\informe_panda7\` | lectura de rendimiento por sub-avatar: es de `tienda-operacion` / `tienda-medicion` |
| tokens `apify_token.txt`, `trendtrack_token.txt`, `youtube_key.txt`, `modal_kimi.json`, `marca4\scripts\_tok.txt` | `D:\apify\config\`, `D:\apify\marca4\scripts\` | **secretos**: nunca al plugin |

## Huecos y dudas para el usuario

1. **¿Cuál motor por defecto?** Motor v3.1 (pools, EV-IDs) para español y método Arctic Shift para inglés es
   lo que se infiere de lo hecho; no está escrito como regla. POR CONFIRMAR.
2. **Los 6 prompts del pilar 1** no están en el plugin (ver arriba).
3. **Scripts que no quedaron guardados**: el que armó `gethookd_transcripts_full.json` (MCP gethookd) y el
   que bajó las respuestas de Zigpoll desde los pedidos de Shopify (`_respuestas.json`).
4. **Regla de la cita incompleta**: el volcado de Arctic no guarda permalink y `voces_capas.py` no saca link,
   fecha ni conteo.
5. **No hay script de creencias** (FASE 5) ni de **solapamiento entre páginas del competidor**: se hicieron
   con patrones ad hoc en sesión.
6. **`ANGULOS.json`** no existía en ninguna marca: el formato propuesto en `07` está por validar.
7. Generalización pendiente: todos los scripts leen rutas `D:\apify\<marca>\...` y léxicos escritos a mano;
   el paso siguiente es que lean `--marca <slug>` y `marca.json` (claves propuestas arriba).
