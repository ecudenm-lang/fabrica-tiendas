# Conexiones: instalación, llaves y APIs

Contenido: 1 · Programas · 2 · Llaves · 3 · kie.ai · 4 · ElevenLabs · 5 · Higgsfield · 6 · Remotion · 7 · Cosas que fallan

## 1 · Programas (Windows; los instala Claude, el editor no corre nada a mano)

| programa | para qué | cómo verificar |
|---|---|---|
| Python 3.11+ | todos los `.py` | `python --version` |
| `pip install requests numpy librosa` | Scribe, tiempos, tono de voz | `python -c "import requests, numpy, librosa"` |
| Node 20+ | `grok_lote.mjs`, `wan3.mjs`, Remotion | `node --version` |
| ffmpeg + ffprobe (en el PATH) | todo el video y el audio | `ffmpeg -version` |
| opcional: `pip install demucs` | separar la música de la referencia | `demucs --help` |
| opcional: `pip install webrtcvad-wheels` y `pip install resemblyzer --no-deps` | ver si dos tomas son la MISMA voz | — |

ffmpeg en Windows: `winget install Gyan.FFmpeg` y abrir una terminal nueva.

## 2 · Llaves (variables de entorno, nunca en un archivo del proyecto ni pegadas en un script)

```
setx KIE_API_KEY "…"
setx ELEVENLABS_API_KEY "…"
```
`setx` deja la variable para las terminales NUEVAS: después de correrlo, cerrar y abrir Claude Code.
Verificar sin mostrarla: `python -c "import os; print(bool(os.environ.get('KIE_API_KEY')))"`.

Reglas: la llave no se imprime, no se escribe en un `.py`, no se sube a un artifact ni a ClickUp. Si el usuario la pega
en el chat, Claude la guarda con `setx` y no la repite.

## 3 · kie.ai — imágenes y video (la vía por defecto)

Todo es la misma API de tareas: **crear → esperar → bajar.** `comun.py` y `grok_lote.mjs` ya lo hacen.

```
(si api.kie.ai no resuelve, la misma API está en https://kieai.erweima.ai — comun.py y los .mjs cambian solos)
POST https://api.kie.ai/api/v1/jobs/createTask      {"model": "...", "input": {...}}   → data.taskId
GET  https://api.kie.ai/api/v1/jobs/recordInfo?taskId=...   → data.state = waiting|success|fail
     success: data.resultJson = '{"resultUrls":["https://…"]}', data.creditsConsumed
Header: Authorization: Bearer $KIE_API_KEY
```

**Subir un archivo local** (kie no acepta rutas de tu PC, solo URLs):
```
POST https://kieai.redpandaai.co/api/file-base64-upload
{"base64Data": "data:image/png;base64,...", "uploadPath": "fabrica", "fileName": "P01.png"}  → data.downloadUrl
```
Las URLs subidas caducan en unos días: `kf.py` las recuerda en `_urls_refs.json`; si una referencia vieja da error, borrar
esa línea y se vuelve a subir.

### Modelos que usamos y su `input`

| para qué | model | input | costo |
|---|---|---|---|
| keyframes, fichas, Pixar, 3D, documental | `nano-banana-2-1` | `prompt, aspect_ratio:"9:16", resolution:"1K"\|"2K", output_format:"png", image_input:[urls]` | 4 cr (1K) · 6 cr (2K) |
| foto más «foto» o con mucho texto | `gpt-image-2-5-flare-image-to-image` / `-text-to-image` | `prompt, aspect_ratio, resolution, input_urls:[urls]` | ~10 cr a 2K |
| animar (el que eligió el usuario) | `grok-imagine/image-to-video` («Grok viejo») | `prompt, image_urls:[url], duration:"6".."15" (texto), resolution:"720p", aspect_ratio:"9:16", mode:"normal"` | 4,5 cr/s, mínimo 6 s |
| animar si el viejo entrega horizontal | `grok-imagine-video-1-5-preview` | `prompt, image_urls:[url], duration: 6-15 (número), resolution, aspect_ratio, nsfw_checker:false` | 4,5 cr/s |
| drama de 2 personas con diálogo | `wan/3-0-video` | `prompt, first_frame_url` **o** `reference_image_urls:[≤10]`, `duration 2-30, resolution:"480P", aspect_ratio:"9:16", audio:true` | 8 cr/s a 480P |

1 crédito de kie ≈ **US$0,005**. Un calco Pixar de ~2 min sale entre US$5 y 10; un VSL de mecanismo de 4 min, ~US$14.

Topes: ~20 tareas nuevas por minuto (si no, 429 «call frequency»). Los 500 no se cobran: reintentar. `grok_lote.mjs`
guarda los taskId en `tomas/_tasks.json`: si se corta, se vuelve a correr y retoma sin volver a pagar.

## 4 · ElevenLabs — voz, cambio de voz y transcripción

Header: `xi-api-key: $ELEVENLABS_API_KEY`. Base `https://api.elevenlabs.io/v1`.

| para qué | endpoint | notas |
|---|---|---|
| transcribir con tiempos por palabra (Scribe) | `POST /speech-to-text` multipart: `file`, `model_id=scribe_v1`, `timestamps_granularity=word`, `language_code=es`, `diarize=true` (referencias) | base de TODO el montaje y de la verificación; si sale basura, borrar la caché y repetir |
| voz en off de una toma | `POST /text-to-speech/<voice_id>/with-timestamps` con `model_id: eleven_v3` | `narrador.py`; devuelve `audio_base64` + alineación por carácter |
| narración por beats | mismo endpoint con `eleven_multilingual_v2`, `previous_text`/`next_text` | stability 0,5 · similarity 0,8 · style 0,15 |
| una misma voz en todas las tomas de Grok | `POST /speech-to-speech/<voice_id>` multipart `audio`, `model_id=eleven_multilingual_sts_v2` | `sts.py`; conserva el labio |
| quitar siseo de Wan/Grok | `POST /audio-isolation` multipart `audio` | misma duración, labios intactos |
| buscar voces | `GET /shared-voices?search=…` → `POST /voices/add/<public_owner_id>/<voice_id>` | `muestras_voz.py --buscar / --agregar` |
| clon de una voz | `POST /voices/add` multipart (`files` ≥ 10 s) | «voz maestra»: clon de la mejor toma + STS de las demás |

## 5 · Higgsfield (opcional; hoy NO está disponible: todo va por kie)

Si el usuario dice que hay créditos: conector **Higgsfield** de claude.ai (herramientas `mcp__claude_ai_Higgsfield__*`).
Flujo de una imagen con referencias: `media_upload` → PUT del archivo a la URL que devuelve → `media_confirm` →
`generate_image` (`gpt_image_2`, quality high, 1K; 2K con envase) con `image_references` → `jobs_wait`. Para video:
`grok_video_v15_lite` (1 cr/s, 1-15 s, `aspect_ratio "9:16"`, 720p; si recomienda un preset, pasar `declined_preset_id`).
Tope 8 trabajos simultáneos. Usarlo para UGC realista (gpt_image_2 ganó el A/B en personas reales).

## 6 · Remotion (montaje por código)

Un video nuevo = copiar `assets/molde_remotion/` a `<video>/remotion/` y `npm install` UNA vez (≈ 300 MB). Para el
siguiente video, en vez de reinstalar: junction de `node_modules` al de un video anterior:
`cmd /c mklink /J remotion\node_modules ..\VIDEO_ANTERIOR\remotion\node_modules`.

Antes de renderizar hace falta `remotion/src/tiempos.json` (lo escribe `tiempos.py`) y los clips en `remotion/public/clips/`.
Vista rápida: `npx remotion studio src/index.ts` dentro de `remotion/`. Render: siempre con `render_tramos.py` / `final.py`.

## 7 · Cosas que fallan (y su arreglo)

- kie HTTP 500 si el prompt empieza con `{` → prefijo «Follow this image specification exactly: » (los scripts ya lo ponen).
- kie 429 → esperar un minuto; los scripts van a 20 por minuto.
- Grok entrega 1280×720 aunque el keyframe sea vertical → NUNCA estirar a 1080×1920 (se ve aplastado). Rehacer con
  `GROK_MODEL=grok-imagine-video-1-5-preview` o recortar al centro `crop=ih*9/16:ih`. `tiempos.py` avisa.
- Los mp4 de kie traen una miniatura como segundo stream de video → siempre `-map 0:v:0`.
- Remotion «No frame found» → el clip no está a 30 fps CFR: lo arregla `tiempos.py` al instalarlo.
- Dos renders a la vez tumban la PC por memoria → `render_tramos.py` usa un candado; uno a la vez. Si Claude Code mata el
  render por memoria, NO relanzarlo solo: avisar para que cierren Chrome y otras apps.
- Scribe con timeout → reintentar (los scripts reintentan 3 veces).
- PowerShell 5.1: los heredocs de bash rompen `\n` y `\u` → los scripts con barras invertidas se escriben con el Write tool.
