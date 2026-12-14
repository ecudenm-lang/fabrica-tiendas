# 02 · Apify y las demás fuentes (marketplace, YouTube, TikTok, Ad Library, webs)

Fuentes: `metodo-research-a-spine.md` FASE 2, `D:\apify\RESEARCH_OS.md` (26-jun), `D:\apify\marca3\README.md`
(05-jul), `ARCHIVO_MARCA4_DIARIO.md` §0.054 (07-sep), logs `_log_*.txt` de `D:\apify\marca4\raw\`.
Scripts en `scripts/apify/`, plantillas de input en `scripts/apify/inputs/`.

## El lanzador (el único que se usa)

```
python scripts\apify\apify_run.py <archivo_token> <actor user/name> <input.json> <salida.json> [timeoutMin]
```

- POST al actor → polling cada 12 s (imprime estado, items y **USD gastado**) → descarga el dataset limpio
  (`clean=true`) a `<salida.json>`. Timeout por defecto 25 min.
- Con `urllib` puro: **aguanta en background**. El viejo `apify_run.ps1` de PowerShell se colgaba en el
  polling en background (README Marca3, 05-jul): no se usa.
- Si da `TIMEOUT`, el run **sigue vivo en Apify**: se baja después con
  `python scripts\apify\apify_dl.py <archivo_token> <runId> <salida.json>`.
- Token: un archivo de una línea fuera del plugin (hoy `D:\apify\config\apify_token.txt`). Nunca se copia
  al plugin ni a `tiendas/`. La salida del log (`runId`, `usd`) se guarda como `_log_<tag>.txt` junto al dump.

Convención del Motor v3.1: cada fuente es un **tag** (`reddit-ES`, `youtube-comments-CL`…) y el crudo se
llama igual que el tag: `raw/<tag>.json`. El catálogo vive en `config/sources.json` (ejemplo real:
`scripts/motor_v31/sources.example.json`, Marca4) con `tag · pool · source_type · actor · inputFile · note`.

## Costos reales (para presupuestar)

| corrida | gasto | qué trajo |
|---|---|---|
| plan FREE | **USD 5/mes** | solo actores pay-per-event, nada de «rental» (RESEARCH_OS, jun) |
| Marca3 MX-ES (05-jul, plan Starter) | ~USD 9,5 | 7 fuentes, 4.684 confesiones limpias, 91 % voz real |
| Marca4 CL (07-sep) | ~USD 6,7 | YouTube CL, TikTok CL, MercadoLibre CL (765 reseñas = USD 3,06) |
| Marca3 UK (ago, Starter) | ~USD 7,3 | TikTok 320, Amazon.co.uk 127, FB Ad Library 750 ads, Primal, Trustpilot 6 |
| ajo UK (14-ago) | ~USD 3 | Amazon UK 24 listings (~1,30) + 376 reseñas (~1,73); Reddit y YouTube gratis |
| reddit-ES por Apify (Marca4, jul) | USD 1,56 | 400 items. Hoy se usa Arctic Shift (gratis) |

El manual de Agencia (16-nov): **un research completo de un mercado sale por menos de USD 10**. Guardar
siempre los crudos tal cual y trabajar sobre copia.

## Qué se le pide a cada fuente (y qué no)

| fuente | lo único que da | no le pidas |
|---|---|---|
| marketplace del país | **precio real**, detalle técnico que se pregunta, **objeciones** | contexto de vida |
| Meta Ad Library del país | qué mensajes están vivos **ahora** y desde cuándo | voz de cliente (es voz de marca) |
| YouTube | la cadena característica → beneficio → deseo **dicha en voz alta**; los comentarios contradicen al que habla | rapidez |
| TikTok | lenguaje del momento, formato, creadores | profundidad (comentarios de ~53 caracteres) |
| Trustpilot / reseñas de tienda | reseñas malas del competidor = **tu oferta** | cobertura (muchas búsquedas vuelven vacías) |
| foros de la condición | conversación larga sin algoritmo | acceso fiable (captcha) |

Reglas duras (todas del método, valen para cualquier país):
- **Las objeciones viven en las reseñas de 1 a 3 ★**; dentro, las de **2-3 rinden más** (el de 1 ★ cuenta un
  evento, el de 2-3 una **expectativa**, que es lo que el anuncio puede manejar). Las de 5 ★ confirman el deseo.
- Excluir reseñas incentivadas (Amazon Vine y similares) de las citas.
- Todo se captura **en el idioma del mercado**; se agrega glosa, nunca se reemplaza.
- Google con VPN del país y sin historial.
- Tres tramos de precio: por tramo, problemas, pros, contras, motivación y escenarios de uso.
- El marketplace se elige por país (MX/CL/AR/CO = **MercadoLibre**; UK/ES/DE/FR/IT = Amazon local; US =
  Amazon + iHerb). Si no hay marketplace dominante: reseñas de las PDP de los competidores.

## Catálogo de actores que CORRIERON (con su plantilla de input)

| fuente | actor | input de ejemplo (`scripts/apify/inputs/`) | notas y trampas |
|---|---|---|---|
| búsqueda YouTube | `apidojo/youtube-scraper-api` | `youtube-search.json` (`keywords`, `gl`, `hl`, `sort`, `maxItems`) | `gl=cl` / `gl=mx` para el país |
| comentarios YouTube | `clappi/youtube-comments-scraper` | `youtube-comments.json` (`videoUrls`) | **el campo es `maxCommentsPerVideo`**; con otro nombre devuelve 15 por video |
| comentarios YouTube (jun) | `streamers/youtube-comments-scraper` | — | el que usó Marca3 en junio |
| YouTube gratis | API oficial, `scripts/youtube/youtube_free.py` | — | ver abajo |
| TikTok videos | `clockworks/tiktok-scraper` | `tiktok-busqueda-pais.json` (`searchQueries`, `hashtags`, `resultsPerPage`, `proxyCountryCode`) · `tiktok-hashtags.json` | sin descargar videos ni portadas; los comentarios son add-on de costo |
| TikTok comentarios | `xtdata/tiktok-comment-scraper` | `tiktok-comments.json` (`urls`) | `user.account_region` viene **vacío**: el país se infiere por el autor del video o por marcadores |
| MercadoLibre | `sourabhbgp/mercadolibre-scraper` | `mercadolibre-search.json` (`mode: search`, `country`, `searchQuery`) · `mercadolibre-reviews.json` (`mode: reviews`, `productUrls`) | **ignora `startUrls` como objetos `{url}` y corre su ejemplo (iPhones)**: van como cadenas planas o `searchQuery`. El modo search no trae `reviewCount`. El catálogo `.cl` mezcla reseñas MX/BR/AR: filtrar por `reviewCountry` |
| Amazon búsqueda → reseñas | `junglee/amazon-crawler` → `junglee/amazon-reviews-scraper` | `amazon-search.json` · lo arma `scripts/apify/amazon_chain.py` | ~USD 0,0009 por reseña |
| Amazon reseñas por ASIN | `automation-lab/amazon-reviews-scraper` | `amazon-reviews-asin.json` (`asins`, `domainCode`) | los `__ASIN__` se llenan con la FASE 0 o TrendTrack |
| Meta Ad Library | `azzouzana/meta-facebook-instagram-ads-library` | `facebook-ads-azzouzana.json` (`startUrl`, `maxAds`) | **una `startUrl` por corrida** |
| Meta Ad Library (UK, jun-ago) | `apify/facebook-ads-scraper` (probable; POR CONFIRMAR para el ajo) | `meta-ads-library.json` (`startUrls` de la Ad Library con `country=` y `q=`) | 486 creativos GB del ajo; el copy vive en `snapshot.body.text` |
| webs de competidores, Trustpilot, foros | `apify/website-content-crawler` | `site-competencia.json` · `trustpilot.json` · `foros-crawler.json` (`crawlerType: playwright:firefox`, `saveMarkdown`) | las páginas vienen enteras: `corpus_canonico.py` las parte en bloques. Trustpilot UK rindió muy poco (6) |
| Reddit por Apify | `trudax/reddit-scraper-lite` | `reddit-apify.json` | subreddits directos, **no** búsquedas globales (traen subs equivocados). Hoy se reemplaza por Arctic Shift |

La tabla «canónica» del README del Motor v3.1 (`axesso`, `curious_coder`, `saswave`…) es teórica: lo que
de verdad corrió es esta. Antes de correr un actor nuevo, mirar su rating y precio en el store.

## Cadenas listas

**Amazon (búsqueda → top 8 → reseñas):** `python scripts\apify\amazon_chain.py`. Corre
`junglee/amazon-crawler` con `inputs/amazon-search.json`, se queda con las 8 primeras URLs `/dp/`, arma el
input de reseñas (`maxReviews: 150`, `sort: recent`) y corre `junglee/amazon-reviews-scraper`. Rutas
(`R`, `TOK`, `RAW`, nombres de input) escritas a mano arriba del script, marcadas `# MARCA:`.

**Filtro por país antes de pedir comentarios (Marca4 CL):** `scripts\apify\filtra_pais_cl.py`, corrido
desde la carpeta de la marca. Lee `raw/cl/yt-search-CL*.json` y `raw/cl/tiktok-CL.json`, puntúa cada video
por señal chilena (`CL`) y por tema (`TEMA`, con `\b` porque «vista» casaba «entrevista» y metía casos
policiales de Chilevisión; `NEG` saca el ruido) y **escribe los inputs** `config/inputs/youtube-comments-CL.json`
(videos con señal y ≥3 comentarios, `maxCommentsPerVideo: 500`) y el de TikTok (≥10 comentarios). Para otro
país se reescriben `CL`, `TEMA` y `NEG`.

Flujo que salió (07-sep): búsqueda YouTube (500 videos, 154 con señal CL) → comentarios (407) · búsqueda
TikTok (392, 108 con señal, 46 con comentarios) → comentarios (3.278) · MercadoLibre search → reviews (765
reseñas de 43 productos, 343 de Chile, 42 de 1-3 ★).

## YouTube gratis con la API oficial

`scripts/youtube/youtube_free.py`. Cuota: 10.000 unidades/día; `search.list` = 100 (caro), `commentThreads`
= 1 por 100 comentarios (barato) → pocos videos, todos sus comentarios.

```
set YOUTUBE_API_KEY=<key>      (o archivo config\youtube_key.txt junto a scripts\)
python youtube_free.py --queries "high blood pressure" "aged garlic" --videos-per-query 10 ^
       --comments-per-video 200 --region GB --lang en --out raw\voc_youtube.json
```

Mismo formato de salida que `reddit_free.py`. Con él salió `voc_youtube.json` del ajo UK (29 videos +
1.873 comentarios, $0).

## Resúmenes rápidos por fuente (ajo UK)

`scripts/competencia/digest_fuentes.py` (ex `digest_uk_v2.py`, 14-ago) lee `meta_ads_uk_garlic.json`,
`tiktok_uk_garlic.json`, `trustpilot_uk_garlic.json`, `forums_uk_garlic.json` y escribe `_digest_*.txt` en
`reports/` (anuncios con días corriendo, dedup por 140 caracteres, filtrado por léxico `REL`). Rutas
relativas `../raw` y `../reports` respecto del script: copiarlo a `tiendas/<slug>/research/scripts/` o
cambiar `RAW`/`REP`.

## Fuentes que faltaron (huecos declarados en los spines)

Comentarios bajo los anuncios (propios y del competidor), Google Maps de clínicas (mercados locales),
grupos de Facebook, Quora/foros locales, Answer the Public. Si el spine las necesita, se declaran como hueco.
