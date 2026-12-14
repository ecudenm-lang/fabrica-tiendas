# 05 · Competencia: funnels, anuncios ganadores y fit contra la marca

Fuentes: `metodo-research-a-spine.md` FASE 7, `ARCHIVO_AJO_CANELA.md` («Cómo monta el funnel la competencia»,
20-ago), `ARCHIVO_MARCA1.md` («24-oct · Competidores en México»), `D:\apify\marca3\v3.1\` (jul),
`D:\apify\marca4\v3.1\COMPETITOR_DISCOVERY (gethookd2).md` (09-jul), memoria `evolve-market-research-method`
(M3/M4). Scripts: `scripts/competencia/`.

Todo lo de esta etapa es **`COMPETITOR_CLAIM`**: voz de marca, peso 0 en el deseo. Sirve para oferta,
ángulos vivos, mensajes quemados y huecos. Nunca como prueba de lo que quiere el cliente.

## 1. La pregunta correcta: funnel, no anuncio

No es «qué anuncios corren» sino **«a qué páginas mandan el tráfico y a quién le habla cada página»**:
eso da su arquitectura de embudo y su mapa de sub-avatares.

Con el MCP de TrendTrack:
```
lookup_filter_ids  type=landing_pages  scope_domain=<dominio>  limit=60
```
Devuelve las landings con `usageCount` y `activeAdsCount` (= el funnel); `search_ads` da el anuncio. Si el
dominio no está en el feed, **sacar los destinos del corpus local de la Ad Library** (recorrer el JSON
buscando campos `link|url|destination` y agrupar por dominio + ruta).

- **Leer los slugs**: los competidores serios ponen el sub-avatar en la URL (Primus: `premed`, `skep`, `med`,
  `silent`, `perf`, `pages/blackbloodpressure`). Es su mapa de avatares publicado.
- **Medir el solapamiento entre sus páginas** (frases largas de cada una, cruzar conjuntos): Primus solo
  compartía 30-35 % entre sus cinco PDP → reescribe dos tercios por sub-avatar, no solo el titular.
- Resultado del ajo UK (20-ago): Elvarim = **una sola PDP** con 1.672 anuncios activos; Primus = **una PDP por
  sub-avatar** (123 creativos en 5 PDP + 25 en 2 advertoriales). De ahí salieron dos huecos con dueño
  (hombres/rendimiento, población negra británica) y que la garantía no diferencia: diferencia **el plazo**
  (87 % de la categoría ya habla de garantía).

## 2. Validar un ganador ajeno

- **Shares, no antigüedad.** El curso: «tenemos anuncios activos hace más de un año y no son nuestros
  mejores». La antigüedad mide supervivencia. (Los scripts de julio, `trendtrack_ads.py`, todavía puntúan
  `días × 1,5` como señal #1: leer su ranking con esa corrección.)
- Ventana de **3 a 6 meses**; recorrer **5 a 10 marcas enteras**, no buscar por palabra clave; ordenar por
  shares/engagement. Para un anuncio **propio**: mínimo 8 semanas de gasto, sumando duplicados.
- **Guardar formatos de FUERA del nicho** («si vendes suplementos en polvo, el anuncio de café te sirve más
  que el de tu competidor directo»).
- **Mecanismo «nuevo»** que ya usan dos o más competidores activos = estándar de la categoría → se
  **amplifica**, no se inventa otro (ajo UK: el SAC estaba en 60,1 % de 486 creativos GB y en 1 de 75.919
  textos de Reddit → saturado en anuncios, virgen en la cabeza del comprador = información nueva).
- **Mensajes quemados**: toda frase que ya dicen los competidores, con su %, va al spine para no repetirla.

## 3. TrendTrack por API (scripts de julio, Marca3; token en `D:\apify\config\trendtrack_token.txt`)

| script | uso | sale |
|---|---|---|
| `trendtrack_discover.py` | `python trendtrack_discover.py <token_file> <out_dir>` | `trendtrack_raw.json` + `COMPETITOR_DISCOVERY.md`: tiendas DTC candidatas (búsqueda por nombres y términos), anunciantes activos con reach 30d, muestra de copy por país/idioma y **tabla de sofisticación** (total de anuncios por país y término → arbitraje: mucho más volumen en inglés = mecanismo quemado allá, fresco en español) |
| `trendtrack_ads.py` | `python trendtrack_ads.py <token_file> <out_dir>` | `trendtrack_ads_raw.json`: ~100+ anuncios del nicho y competidores, hooks comparados, ranking de «imitables» (link real a la Ad Library + hook + transcript si existe) |
| `trendtrack_videos.py` | `python trendtrack_videos.py <token_file> <out_dir>` | `trendtrack_videos.json`: 100+ anuncios de VIDEO, ranking por imitabilidad, usa brand trackers (`TRACKERS`) |
| `build_ads_doc.py` | `python build_ads_doc.py <token_file> <out_dir>` (lee `trendtrack_videos.json`) | `ADS DE VIDEO PARA IMITAR (TrendTrack).md` (110 fichas + transcripciones ganadoras del nicho, `timePeriod=last1y`) |

Las búsquedas, competidores, léxicos de ángulo y filtros de ruido están escritos a mano arriba de cada
script (`# MARCA:`). `trendtrack_discover_garlic.py` (ajo UK, 14-ago) es el mismo script con otras
búsquedas: no se copió.

**Honestidad del dato:** si el mercado de venta no está bien indexado en TrendTrack (MX), la tabla de
sofisticación es **hipótesis** a confirmar con la VoC.

## 4. TrendTrack por MCP (Marca1 MX, 24-oct, ~475 créditos)

Método que se usó (y se repite):
1. **14 búsquedas por ángulo** (hipertensión, presión arterial, losartán, arterias, colesterol, circulación,
   ajo negro, infarto, triglicéridos, cardiólogo, piernas hinchadas, pastillas para la presión, coágulos,
   várices) con `search_ads` + `ad_countries MX` + idioma `es` + `sort_by=mostDuplicates` +
   `max_ads_per_brand=1` (~30 créditos cada una).
2. `search_shops` exacto por dominio de cada competidor que aparezca (2 créditos cada uno).
3. Juntar: `python scripts\competencia\resumen_trendtrack_mcp.py [desde_ms]` lee los resultados guardados por
   Claude Code en la carpeta `tool-results` de la sesión (`*Trendtrack-search_ads-*.txt`; la ruta `TR` cambia
   en cada sesión), se excluye a sí mismo por dominio y páginas propias (`NUESTRO`, `NUESTRAS_PAG`), imprime
   por ángulo y por dominio (anuncios vivos sumando páginas, días máx, duplicados máx, cuántos ángulos toca,
   3 ejemplos con media) y guarda `comp.json`.

Calibración (24-oct): TrendTrack estimó la propia tienda en $50,1k y 1.474 unidades en 30 días; lo real fue
$35,3k y 667 pedidos → **sobrestima ~1,4×**. Su tráfico (100 % CL) no sirve para tiendas MX. **Alcance y
gasto solo existen para anuncios con exposición en la UE.**

## 5. Bajar los ganadores (para los calcos de la fase 6)

- `python scripts\competencia\baja_ads_tt.py <resultado_search_ads.json> <carpeta_destino>`: de un
  resultado guardado de `search_ads` de TrendTrack baja cada creativo (mp4 o jpg + miniatura) y escribe
  `_COPIES.md` con página, anuncios vivos, reach, gasto estimado, días, duplicados, países, edad, CTA,
  landing, copy y transcript (Marca4, 29-ago).
- `python scripts\competencia\contact_sheet.py <carpeta_imgs> <hoja.jpg> [columnas]`: grilla numerada de
  miniaturas para revisar de un vistazo (y mostrarla en un artifact).
- La transcripción de videos para calcar es de la skill `fabrica-videos` (Scribe). Para leer **a quién le
  habla** un anuncio con gasto, ver `06-dato-propio.md`.

## 6. gethookd: puntuar ganadores contra la marca (Marca3, jul)

Flujo: con el MCP de gethookd se arma `gethookd_transcripts_full.json` (95 ganadores con `id, brand,
page_type, performance_score, performance_title, days_active, landing_page, cta, body, transcript, video_url,
adlib`). **Cómo se armó exactamente ese JSON no quedó en un script** (fue en sesión con el MCP:
búsqueda + `transcribe_ads`; POR CONFIRMAR los parámetros). Después, desde `D:\apify` (rutas relativas
`marca3/v3.1`, marcadas `# MARCA:`):

| script | qué hace | sale |
|---|---|---|
| `score_and_scripts.py` | índice de **imitabilidad** 0-100 sobre copy + audio: performance gethookd 25 % · fit de ángulo 30 % · fit de producto 25 % · idioma 10 % · compliance 10 % | `gethookd_scored_audio.json`, `SCORE ADS vs <MARCA> (audio).md`, `GUIONES GANADORES vs <MARCA>.md` |
| `fit_marca.py` | **FIT de marca** por anuncio contra el ADN del spine: deseo 22 % · mecanismo 20 % · producto 20 % · avatar 15 % · tono 10 % · idioma 8 % · performance 5 % → acción (CLONAR DIRECTO / CLONAR adaptando / MOLDE DE MENSAJE / REFERENCIA / bajo fit) | `gethookd_fit_marca.json`, `FIT DE MARCA POR AD.md` |
| `fit_tablas.py` | lo mismo en tablas legibles, con share URLs si hay `gethookd_share_urls.json` | `FIT POR AD (tablas).md` |

Los diccionarios `AVATARES`, `DESEOS`, `MECA`, `ANGLES`, `SPINE` se llenan **desde el spine aprobado** de
la marca: por eso este paso va después de la compuerta o como insumo de la fase 6.

Aviso que dejó Marca4 (09-jul): la cobertura de gethookd en español/MX era delgada para ese nicho
(salían Ray-Ban Meta, cremas de ojeras); los players reales corrían en inglés-US → de ahí el arbitraje, y
el copy en español salió del run de Apify a la Ad Library MX.

## 7. Qué se entrega (`tiendas/<slug>/research/competencia.md`)

Marcas y dominios · arquitectura de funnel por marca (landings, slugs, sub-avatar de cada una, solapamiento)
· anuncios que escalan (shares, duplicados, días, variantes) · ofertas, precios y garantías · mensajes
quemados con su % · huecos (lo que nadie dice) · 5-10 ganadores bajados con transcript para la fase 6 ·
calibración del dato (qué es estimado y cuánto sobrestima).

## 8. Clasificar por nivel de conciencia (regla del 05-dic-2026)

**La Ola 1 de una marca nueva es SOLO videos unaware y problem-aware.** Los BOF (oferta, -70 %, pack, precio) siempre
salen arriba en alcance y duplicados porque le hablan a público caliente; no prueban que abran mercado. Van al final
(retargeting / Zombie). El análisis v1 de Referencia2 (04-dic) puso la oferta como ganador #1: ese es el error a evitar.

Por eso la competencia se analiza con agentes, no a mano:
1. **Recolectores** (uno por fuente, en paralelo): gethookd marca de referencia (todas sus páginas por país), gethookd competidores
   (descubrimiento por queries + profundo por marca), TrendTrack (anuncios por dominio y nicho, funnels por dominio, tiendas).
   Corpus en `research/ads/<v>/corpus/*.jsonl` con un registro común. Videos transcritos (gethookd `transcribe_ads`, gratis).
2. **Clasificadores** (agente `clasificador-ads`, ~40 anuncios cada uno): MIRAN la pieza y clasifican.
3. **Analista** (agente `analista-competencia`): ganadores dentro de cada nivel, agrupados por concepto, y plan por olas.
Molde de orquestación: el workflow `analisis-ads-competencia` (prueba-referencia2, 05-dic-2026).

Taxonomía:
- `nivel_pieza` / `nivel_copy`: unaware · problem_aware · solution_aware · product_aware · most_aware_bof (se clasifica por lo
  que se ve/oye primero; el copy puede tener otro nivel).
- `formato`: video_ugc_hablado · video_experto_medico_chef · video_demo_mudo · video_demo_voz · video_historia_drama ·
  video_animacion · video_texto_en_pantalla · video_oferta · estatico_oferta_escena_real · estatico_oferta_grafico ·
  estatico_nativo_foto · estatico_captura_testimonio · estatico_comparacion · estatico_mecanismo_infografia · estatico_producto ·
  estatico_meme · carrusel · otro.
- `angulo` (principal + secundarios, se ajusta al nicho), `tipo_gancho` (pregunta · afirmación chocante · historia personal ·
  llamado a avatar · demostración visual · oferta · anti-anuncio · noticia/alerta), `gancho` literal traducido, `avatar`,
  `quien_aparece`, `producto_en_3s`, `oferta_en_pieza`, `concepto` (slug que agrupa traducciones), `copiable` + nota, `confianza`.

Lección Referencia2: una marca multipaís escribe el copy una vez y lo traduce; reusa ~15 textos con decenas de piezas. **Lo que gana es
la pieza**, así que el clasificador que no mira la imagen/video clasifica mal.
