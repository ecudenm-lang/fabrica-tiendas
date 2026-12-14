# Lanzamiento en Meta por Graph API

Cómo subimos un batch a Meta de verdad (Marca2 Chile, Marca1 MX, Marca2 AR, Marca4, ajo UK).
Las reglas de nombres, páginas, rechazos y errores están en [reglas-meta.md](reglas-meta.md); las
variantes (BOF con código, nativos, copias entre cuentas…) en [variantes-lanzador.md](variantes-lanzador.md).

## Los dos lanzadores canónicos

| para | script | por qué este |
|---|---|---|
| **imágenes** | [`scripts/meta/lanza_imagenes.py`](../scripts/meta/lanza_imagenes.py) (origen `D:\apify\marca2\batch_estaticas_nov\_lanza_est_nov.py`, 05-nov) | el más nuevo de la familia de estáticas (sep → cyber → rt → nov). Es el único que lleva **CBO, destino y página POR ADSET** (las versiones anteriores tenían una sola CBO, un destino y una página fijos) |
| **videos** | [`scripts/meta/lanza_videos.py`](../scripts/meta/lanza_videos.py) (origen `D:\apify\marca2\batch_videos_oct\_lanza_videos.py`, 29-oct) | el más usado (decenas de batches de ADC12, oct-nov) y el más completo: CBO/destino/página/género/CTA/start por adset, `--sube` aparte con miniatura y espera de procesado, `--recrea` para cambiar página o copy sin tocar el adset |

El de Marca1 (`variantes/videos_mx_marca1/_lanza.py`) es el mismo esqueleto que el de videos
con tres diferencias de marca (México sin género, `publico_sugerencias`, UTM `meta/pdp|adv`): ver variantes.

Los dos son **un solo archivo Python sin dependencias** (urllib + ffmpeg para la miniatura) y se
copian a la carpeta del batch junto a su plan. Constantes a cambiar por marca: marcadas con
`# MARCA:` (cuenta, píxel, páginas↔IG, país, hora de arranque). Hoy leen `_PLAN_EST_NOV.json` y
`_PLAN_VIDEOS.json`: si el plan se llama distinto, se cambia la constante `PLAN` del script.

**Token:** `META_TOKEN` en el entorno (token de usuario de sistema de la app GrowthGuide, con
`ads_management` sobre la cuenta). Antes se leía de `growth-marca3\secrets\meta-marca3-token.txt`.

## El plan (`_PLAN*.json`)

Plantillas: [`plantillas/_PLAN_imagenes.example.json`](plantillas/_PLAN_imagenes.example.json) y
[`plantillas/_PLAN_videos.example.json`](plantillas/_PLAN_videos.example.json).

| clave | qué es |
|---|---|
| `_nota` | la historia del lanzamiento: qué pidió el usuario, de qué tarjeta sale, por qué esa CBO/página/destino. Se escribe SIEMPRE: es lo que se lee semanas después |
| `_cbo` | alias → id de campaña (`PRINCIPAL`, `HOMBRES`, `RT`, `MENOPAUSIA`…). El adset elige con `"cbo"` |
| `_landings` | alias → URL (`PDP`, `ADV`, `ADV_OG`, `PDP_HOMBRE`…). El adset elige con `"landing"` |
| `_clickup` | número de batch → task_id de la madre (lo llena `crea_tarjetas_*.py` o se pone a mano) |
| `adsets[]` | uno por batch: `clave` (B243), `batch`, `cbo`, `landing`, `pagina` (alias de `PAGINAS`), `generos` ([1] hombres, [2] mujeres; sin clave = todos), `adset` (nombre con `DD/MM` que se reemplaza por `fecha`/`FECHA`), `bodies` (1-5), `titles` (1-5), `ads[]` |
| `ads[]` (imágenes) | `nombre` (Img1 - nivel) + `img` (ruta relativa al lanzador). El nombre del anuncio sale como `nombre | <archivo>` |
| `ads[]` (videos) | `nombre` (Vid1 - nivel), `video` (videos/<video>.mp4), `archivo` (nombre del archivo en Drive, va pegado al nombre del anuncio) |
| video: `start`, `fecha`, `cta`, `descripcion` | por adset: hora de arranque ISO con offset, prefijo DD/MM, `SHOP_NOW` (PDP) o `LEARN_MORE` (advertorial), link_description opcional |

En imágenes `START`/`FECHA` son constantes del script (todas las del plan arrancan juntas) y el CTA es
siempre `SHOP_NOW`.

## Los pasos (los corre Claude, `--activar` incluido)

```
python -u lanza_videos.py --seco       # valida plan y archivos; imprime destino y CTA. NO toca Meta
python -u lanza_videos.py --sube       # sube videos + miniatura (ffmpeg al segundo 2) y espera status=ready
python -u lanza_videos.py              # crea adsets, creativos y anuncios en PAUSED
python -u lanza_videos.py --previews   # un link de preview por anuncio → _PREVIEWS.txt
python -u lanza_videos.py --activar    # enciende adsets y anuncios
python -u lanza_videos.py --recrea B243   # rehace el creativo (otra página, otro copy, otro destino) y se lo pone al anuncio
```

- **Claves sueltas** = solo esos adsets: `--activar B243 B244`, `--seco B240`.
- Imágenes: no hay `--sube`; el modo sin flag sube las imágenes (`adimages` con `bytes` en base64,
  hashes en `_HASHES.json`) y crea todo.
- **Resumible**: cada id se guarda apenas existe (`_META_IDS.json` = video_id + image_hash por video;
  `_LANZAMIENTO_IDS.json` = adset/creative/ad por clave; `_HASHES.json`). Si algo revienta, se vuelve
  a correr el mismo comando y salta lo hecho. **No borrar esos JSON**: son el estado.
- Antes de editar un plan ya lanzado se guarda respaldo (`_PLAN_antes_<NN>.json`,
  `_LANZAMIENTO_IDS_antes_<NN>.json`): así lo hicimos en cada tanda de Marca1.
- `--activar` enciende **adset → anuncios**, NO la campaña: estos lanzadores cuelgan adsets nuevos de
  una One-CBO que ya está ACTIVE. Si la campaña es nueva, se enciende primero (los lanzadores de
  campaña nueva de `variantes/` lo hacen: campaña → adsets → anuncios).
- «Lanza» = crear Y encender en la misma pasada. El preview va en el informe; no se pide un segundo OK
  (regla del usuario 11-nov). Solo se pregunta lo que falte de verdad (destino o CBO ambiguos).

## Qué crea (la receta de la casa)

**Adset** (`act_<cuenta>/adsets`, en PAUSED):
- `optimization_goal=OFFSITE_CONVERSIONS`, `billing_event=IMPRESSIONS`,
  `promoted_object={pixel_id, custom_event_type: PURCHASE}`. Sin presupuesto propio (lo pone la CBO).
- `targeting`: país con `location_types [home, recent, frequently_in]`, 18-65, `genders` si el plan lo
  dice, `brand_safety_content_filter_levels [FACEBOOK_RELAXED, AN_RELAXED]` (Marca2),
  `targeting_automation {advantage_audience: 1, individual_setting: {age: 1, gender: 1}}` = Advantage+
  audience con edad y sexo como SUGERENCIA, no como límite.
- `attribution_spec`: 7 días clic + 1 día vista (+ 1 día vista de video `ENGAGED_VIDEO_VIEW` en videos).
- `start_time` = 06:00 hora de la cuenta del día siguiente (o la hora que diga el usuario).

**Creativo** (`act_<cuenta>/adcreatives`):
- `object_story_spec`: `page_id` + `instagram_user_id` (si la página tiene IG) + `video_data`
  (video_id + image_hash de la miniatura + message + title + CTA con link) o `link_data`
  (image_hash + link + message + name + CTA).
- Con más de un texto o título: `asset_feed_spec {bodies, titles, optimization_type: DEGREES_OF_FREEDOM}`
  (2 textos + 2 títulos es lo normal; Estratega usa 4×3).
- `degrees_of_freedom_spec.creative_features_spec`: `advantage_plus_creative`, `biz_ai` y
  `carousel_to_video` en **OPT_OUT**. Mejoras de creativo de Meta siempre apagadas.
- Link con UTM (ver reglas-meta.md). Nada de utm dentro de un `redirect=` de `/discount/`.

**Anuncio** (`act_<cuenta>/ads`, PAUSED): nombre = `nombre | archivo`,
`tracking_specs` al píxel, `creative_id`.

## Después de encender

1. **Verificar en vivo**, no contra la salida del script: estado del adset y del anuncio
   (`effective_status`). Leer por el MCP `meta-ads-local` (`ads_get_ad_entities`), que usa otro cupo.
   `IN_PROCESS` recién encendido es la revisión, no un fallo. Con `start_time` futuro quedan esperando
   su hora aunque digan ACTIVE.
2. Pasar los links de `_PREVIEWS.txt` en el informe.
3. ClickUp: `scripts/clickup/clickup_lanzado_videos.py <claves>` (o `_estaticas`) → comentario con
   ids y tarjeta a «testeando». Ver [clickup.md](clickup.md).
4. Cerrar en el diario de la marca: adset, anuncio, creativo, video, destino, utm, hora de arranque.

## Lanzar «ahora» y no a las 06:00

Se cambia el `start_time` del adset a ahora por Graph (`POST <adset_id> start_time=<ahora ISO>`) y se
corre `--activar <clave>` (así #126, #127/#128 y #129 de Marca1 el 23/24-oct). En los de copia
(`_lanza_dlg_164.py`) se pone `START` a la hora pedida.

## Trampas que ya nos mordieron

- **Hay que encender por API lo que se sube por API** (error #1870194 en la UI). Ver reglas-meta.md.
- **Cambiar el creativo deja el anuncio PAUSED**: después de `--recrea` hay que volver a `--activar`.
- `video_data` exige miniatura (`image_hash`); se saca con ffmpeg a los 2 s y se sube a `adimages`.
- Video por `graph-video.facebook.com` (multipart `source`), no por graph.facebook.com.
- `ObjectStorySpecRedundant` = sobra `image_url` cuando va `image_hash`.
- Subida de imagen: `bytes` en base64 por POST urlencoded funciona (Marca2 desde sep); por multipart el
  campo es `filename` (Marca4, `_lanza_bof_cl.py`). Lo que falla es mandar `bytes` en multipart.
- Antes de crear el creativo con una página nueva, el usuario del token tiene que tener rol de
  anunciante en la página (Marca1 05-oct: «Usuario Meta NO tiene rol en esa página»).
- Revisar tamaño de los clips/videos (un clip de Grok salió horizontal 1280×720): `--seco` no lo mira.
- Python en Windows: `io.open(..., encoding='utf-8')`, `json.dumps(..., ensure_ascii=False)`,
  `python -u` y log en procesos largos.
