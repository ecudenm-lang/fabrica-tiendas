# ClickUp: tarjetas de batch y comentario de lanzamiento

Cada batch vive en ClickUp como **tarea madre + una subtarea por anuncio**. La tarjeta nace en la
fase de idea/brief, el equipo la mueve hasta «launch ad», nosotros lanzamos y la pasamos a
«testeando» con un comentario que deja los ids de Meta.

## Listas y quién escribe

| marca | lista | cómo se escribe |
|---|---|---|
| Marca2 Chile | «Workflow Creativo MARCA2 CHILE» `123456789012` | REST con el **token de Usuario** (`CLICKUP_TOKEN`) |
| Marca1 MX | «Workflow Creativo Marca1» `123456789012` (espacio de Christopher Lobos) | **MCP de ClickUp de claude.ai con la cuenta del usuario**: el token de Usuario NO tiene acceso a esa carpeta |
| Marca3 / Marca4 / ajo UK | «Workflow Creativo Marca3» `123456789012` | REST con `CLICKUP_TOKEN` (scripts del motor) |

En el plugin: `marca.json → clickup.lista`. El token va en el entorno (`CLICKUP_TOKEN`); nunca en un
script ni en el plugin.

## Estados

- Motor: las tarjetas nuevas entran en **`idea`** (estado canónico del motor) → idea aprobada → brief
  creativo → … (los define cada lista).
- Marca2: el equipo deja las listas para lanzar en **«launch ad»**. Lo que está en «launch ad» se
  lanza tal cual (sin destino en la tarjeta → PDP directa). Al lanzar: **«testeando»**.
- Las 66 tarjetas viejas #89-#127 que siguen en «launch ad» de Marca2 NO se lanzan (sep).

## Numeración (la trampa)

- El número del batch es **único por lista/cuenta**, no global, y el equipo crea números intercalados
  (Marca1: #120-#125, #130, #136, #137, #142, #145-#147, #150-#155, #157, #160, #162 son del equipo).
- **Siguiente libre = verificar en ClickUp Y en Meta** antes de crear. Un número quemado en una utm no
  se reusa. Si dos productos comparten lista, el producto va en el nombre de la madre
  («BATCH #17 · Ajo UK | C6 · …» convive con «BATCH #1 · canela»).
- El número del adset en Meta = el de la tarjeta = el del hub.

## Formatos de tarjeta en uso

**Motor (metodo/08, `clickup_upload.py`)** — madre «BATCH #N — concepto» con la ficha del batch
(ángulo, hipótesis, avatar, sub-avatar, deseo, valence, emociones 83 %, conciencia, tipo de ad,
assets) y subtareas `V<k> BATCH #N - <concepto corto>` (video) / `G<k> …` (gráfica), numeradas por
tipo. Campo «Brief» = link al Google Doc (se cose después con `clickup_finalize.py`).
Detalle: [metodo/08_Entregable_ClickUp_tarea_madre_y_subtareas.md](metodo/08_Entregable_ClickUp_tarea_madre_y_subtareas.md).

**Marca2 (cuando Claude crea la tarjeta)** — madre
`BATCH #N · <PRODUCTO> | <NIVEL> | <ÁNGULO> — <FORMATO> | <MEDIDA> | META` con `markdown_description`:
archivo final, cómo se hizo, producto/nivel/formato, guion, bloque Meta (cuenta, CBO, destino,
página, «nombre del anuncio = nombre del archivo») y el copy (2 textos + 2 títulos). Subtareas
`V1 BATCH #N - …` (video adjunto en la madre) o `E1 BATCH #N · <archivo>` (estática adjunta en su
subtarea). Estado inicial «launch ad».

**Ajo UK / Marca4 (subidas a posteriori)** — madre en «testeando» con hipótesis, campaña/adset/
cuenta, titular y destino; una subtarea por anuncio con el nombre EXACTO del anuncio en Meta, su
ad_id y su archivo local. Fuente = los mismos JSON que crearon los anuncios.

**Versión en inglés** (editor angloparlante): tarjeta DUPLICADA aparte con «(EN)» en la misma lista,
nunca subtarea; carpeta `EN · …` en el Drive del batch; el video sigue en español (14-oct).

## Scripts

| paso | script | uso |
|---|---|---|
| crear madre + subtareas de **estáticas** con la imagen adjunta | [`scripts/clickup/crea_tarjetas_estaticas.py`](../scripts/clickup/crea_tarjetas_estaticas.py) | lee el `_PLAN*.json`, crea madre (copy en la descripción) + `E<i>` por imagen con adjunto, deja todo en «launch ad», escribe los task_id en `_PLAN.json → _clickup`. Resumible (`_CARDS.json`). Lista en `LISTA` (MARCA: clickup.lista) |
| crear madre + subtarea de **video** con el video adjunto | [`scripts/clickup/crea_tarjetas_video.py`](../scripts/clickup/crea_tarjetas_video.py) | igual, con guion sacado del `.md` de guiones y el mp4 adjunto en la madre. Resumible (`_cards\_<N>.json`) |
| **comentario de lanzamiento** (videos) | [`scripts/clickup/clickup_lanzado_videos.py`](../scripts/clickup/clickup_lanzado_videos.py) `[--seco] [B243 …]` | después de `--activar`: comenta en la madre «🚀 LANZADO · arranca <hora>», cuenta y campaña, página + destino, adset, y por anuncio `ad · creative · video`, más la utm; y pasa la madre a «testeando». `--seco` imprime sin escribir. Claves sueltas = solo esos batches |
| comentario de lanzamiento (estáticas) | [`scripts/clickup/clickup_lanzado_estaticas.py`](../scripts/clickup/clickup_lanzado_estaticas.py) `[--seco]` | lo mismo con `_PLAN_RT.json` |
| motor → ClickUp por REST | [`scripts/motor/clickup_upload.py`](../scripts/motor/clickup_upload.py) `--bundle … --start-num N [--status idea] [--only k] [--dry-run]` | madre + subtareas desde el bundle; deja `finalize_<n>.json` con los ids |
| coser Drive + brief | [`scripts/motor/clickup_finalize.py`](../scripts/motor/clickup_finalize.py) `--bundle … --config finalize_<n>.json` | reescribe descripción de madre y subtareas con carpeta Drive del batch, destino CTA (manual) y link del Doc |
| motor → ClickUp por **MCP** | [`scripts/motor/clickup_mcp_bridge.py`](../scripts/motor/clickup_mcp_bridge.py) `render` → crear con el MCP → `register` | conserva el formato y el ledger anti-duplicados sin token (para listas donde solo entra la cuenta del usuario, como Marca1) |
| texto pegable | [`scripts/motor/clickup_export.py`](../scripts/motor/clickup_export.py) | `.txt` por batch, para pegar a mano |
| ejemplos de marca | `scripts/motor/ejemplos/clickup_vp.py`, `clickup_vp_mrk.py`, `clickup_ajo_uk.py`, `clickup_ajo_finaliza.py`, `clickup_ajo_rebrief.py`, `finalize_*.py` | subidas a posteriori desde los JSON de lanzamiento + `bz_batches` del hub (`SUPABASE_SERVICE_ROLE`); idempotentes con ledger |

## Trampas

- Un `PUT` de tarea **reemplaza la descripción entera**: para añadir un bloque, leer primero y
  concatenar (`clickup_ajo_finaliza.py` lo hace así).
- El MCP viejo `clickup-nz` no creaba subtareas (sin `parent`); por eso existen los scripts REST. En
  Marca1 las madres y subtareas (#131-#135, 25-oct) se crearon con el MCP de claude.ai con la cuenta
  del usuario. POR CONFIRMAR si ese MCP adjunta archivos grandes (videos): hasta ahora los adjuntos se
  subieron por REST en Marca2.
- Un link muerto en «Brief» es peor que ninguno: si se reemplazan los Docs, re-apuntar
  (`clickup_ajo_rebrief.py`).
- Las piezas finales de las estáticas de Marca2 NO están en la tarjeta sino en la carpeta Drive del
  batch; el conector de Drive no lista carpetas: abrirlas en Chrome o pedir el zip al usuario.
