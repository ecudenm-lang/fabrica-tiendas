# Runners de imagen: kie, Codex CLI y Higgsfield

Los tres caminos que usamos para generar imágenes de tienda (galería, envase, escenas, UGC,
advertoriales, fan pages). `tienda-creativos` los reutiliza para los estáticos de anuncio y la
skill `fabrica-videos` tiene su propio `kf.py` para keyframes de video (ver
`../../fabrica-videos/references/conexiones.md` para llaves, subida de archivos a kie y costos).

## Cuál usar (estado al 17-nov-2026)

| para qué | herramienta | por qué |
|---|---|---|
| escenas, personas, mecanismo, UGC, piezas con envase | **kie · `nano-banana-2-1`** (desde el 19-oct; antes `nano-banana-2`) | barato, rápido (lote de 12 en ~1 min), acepta varias referencias en `image_input` |
| foto más «foto», más brillante, o mucho texto | **kie · `gpt-image-2-5-flare-*`** (`-text-to-image` sin refs, `-image-to-image` con `input_urls`) | ~6 cr a 1K. Para fan pages y algunas piezas de advertorial |
| **letra chica perfecta** (galería de PDP, etiquetas, recibos, informes) | **Codex CLI** | 0 créditos (cuota de ChatGPT logueada), ~90 s a 2 min por pieza, letra sin erratas |
| UGC realista de personas con el envase en la mano | Higgsfield `gpt_image_2` quality high (MCP o CLI) | ganó el A/B a nano y Soul el 28-oct (`feedback-ugc-realismo-prompts`). Antes de usarlo: mirar el saldo (MCP `balance`); sin créditos → kie (`gpt-image` o nano-banana) con el mismo prompt |

Costos de referencia (1 cr kie ≈ US$0,005): nano-banana-2-1 4 cr a 1K / 6 cr a 2K; nano-banana-2
(viejo) 8 cr a 1K; GPT Image 2.5 ~6 cr a 1K, ~10 cr a 2K. **Cada lote entregado lleva su costo**
(los runners lo dejan en `gen/_log.json` o `kf_<n>.json`).

## 1 · kie con un `_spec.py` (el patrón de la casa)

Scripts: `scripts/runners/kie_gen_spec.py` (canónico: dos motores) y
`scripts/runners/kie_gen_spec_refs_locales.py` (igual, pero sube refs locales a kie).
Otra copia viva del mismo patrón: `scripts/pdp/pdp_v3_marca1/_gen.py` (trae `--saldo`).

Cómo se trabaja:

1. Un `_spec.py` al lado con `PIEZAS = {id: dict(motor='nb2'|'gpt25', ratio='4:3', res='1K'|'2K', refs=[...], prompt='...')}`
   y constantes de estilo (`POUCH`, `UGC`, `DOC`, `PRODUCTO`) que se concatenan. Ejemplos reales:
   `scripts/advertorial/_spec.py`, `scripts/pdp/pdp_v3_marca1/_spec.py`,
   `scripts/advertorial/variantes/adv_monos/_spec.py`.
2. Las referencias son **URLs del CDN de Shopify** (kie no acepta rutas locales): el envase limpio
   se sube una vez a Archivos y su URL vive en un `_urls.json` (`vt-pdp3-ref-pouch`). La variante
   `_refs_locales` sube PNG locales con `https://kieai.redpandaai.co/api/file-base64-upload` y los
   cachea en `_refs.json`.
3. `set KIE_API_KEY=...` y `python _gen.py` (todas las que faltan) o `python _gen.py hero ugc3`
   (rehace esas). La anterior **no se pisa**: pasa a `gen/<id>_v2.png`.
4. El runner antepone siempre `Follow this image specification exactly: ` (un prompt que empieza
   por `{` da HTTP 500), espera hasta 15 min y escribe créditos y URL en `gen/_log.json`.
5. Un agente verifica a ojo cada pieza (envase con zoom: `scripts/envase/_zoom_etiqueta.py`).

Trampas: ~20 tareas por lote (429 «call frequency»); los 500 no se cobran; si kie cae, Higgsfield.
Revisar SIEMPRE el tamaño de lo que vuelve (Grok devolvió un clip horizontal una vez).

Otros runners kie copiados (más viejos, mismo API):
- `batch_keyframes_nb2_kie.mjs` — lote JSON `[{"n","kf_prompt","kf_ref_urls"}]`, `node ... input.json lote 2K`, `AUTO_OK=1` salta la confirmación.
- `kf_gpt25.mjs` — GPT Image 2.5: `node kf_gpt25.mjs tomas.json 1K`, tomas `[{"n","prompt","refs","ar"}]`, sube refs locales solo. Es el que se usó para las fotos de perfil y portadas de fan pages de Marca2.
- `_gen_kie_ar.py` — el de Marca2 AR (`python _gen_kie.py <id> --res 2K`), lee el spec de la galería AR.

### Cómo elegir el proveedor en cada tienda (lo decide el Claude que trabaja)
1. **Antes de cada lote, mirar el saldo** de lo que se va a usar: Higgsfield (MCP `balance`), kie
   (créditos de la cuenta; los runners con `--saldo` lo imprimen) y Codex (cuota de la sesión).
2. Se elige por la pieza (tabla de arriba). Si el proveedor elegido no tiene saldo, se pasa al
   **siguiente que sirve para esa pieza**: Higgsfield ↔ kie (mismos modelos `gpt_image` / nano-banana),
   y para letra chica Codex primero. El prompt no se reescribe: el mismo JSON sirve en los tres.
3. Los scripts de Marca4 que llaman a Higgsfield se pueden correr contra kie cambiando solo el
   runner (`scripts/runners/`); la lógica de la pieza (referencias, layout, verificación) no cambia.
4. Se anota en el informe qué proveedor se usó y cuánto costó el lote. Si ninguno tiene saldo, se
   para y se le avisa al usuario: no se baja la calidad para seguir.

## 2 · Codex CLI (gpt_image sin créditos)

Script: `scripts/runners/batch_fotos_codex.py` (lotes) y `scripts/galeria/_galeria_codex.py` (galería con 2 refs).

```
python batch_fotos_codex.py fotos_input.json <lote>
# fotos_input.json = [{"n":"E_hero","ratio":"3:2","prompt":"<las 4 capas SIN el STYLE>"}]
```

- Se llama `codex.cmd exec --skip-git-repo-check -i <ref1> -i <ref2> -- "<orden>"`. El `-i` es
  variádico: **el prompt va después de `--`**.
- **Nunca pedirle que copie, mueva o renombre el archivo.** El sandbox se lo niega y entonces
  responde «NO PUEDO GENERAR IMÁGENES» aunque la imagen exista. Se le pide «reply with ONLY the
  absolute path... Do NOT copy, move or rename the file» y el runner toma el PNG nuevo **por
  diferencia** en `~/.codex/generated_images/`.
- Es Python porque Node no lanza el `.cmd` de npm (ENOENT / EINVAL).
- Sin la constante `STYLE` devuelve foto de banco de imágenes.
- Sale a 1536×1024 (3:2) por defecto; para editar sin cambiar el encuadre hay que acolchar al
  lienzo de Codex (1:1, 2:3 o 3:2) y recortar después: lo hace `scripts/envase/_reetiqueta_livoria.py`.
- **En serie**, no en paralelo. `~/.codex/generated_images/` no se limpia sola.
- Decisión 22-sep (Marca2 AR): ese funnel dejó Codex y pasó todo a kie por velocidad (lote de 12 en un minuto). Codex queda para letra chica.

## 3 · Higgsfield (CLI local o MCP)

Scripts: `scripts/runners/higgsfield_run_batch.py` (lote en paralelo, salta lo hecho) y
`scripts/runners/higgsfield_run_cola8.py` (`submit` / `poll` / `status`, para respetar el tope de
**8 jobs simultáneos**). Casi todos los generadores de Marca4 (galería, envase, logo, escenas,
UGC, traducción, fan page) llaman a la CLI directamente.

```
higgsfield generate create nano_banana_2 --aspect_ratio 1:1 --resolution 2k --image <ref.png> --prompt "..." --wait
higgsfield generate create gpt_image_2 --quality high --resolution 2k --aspect_ratio 3:2 --image <id1> --image <id2> --prompt "..." --json
higgsfield generate wait <job_id> --timeout 12m --interval 8s --json
```

- El comando es `higgsfield` (o `higgs`), **nunca `hf`** (en esta PC es HuggingFace). Login por
  dispositivo: el usuario corre `! higgsfield auth login`.
- `--aspect_ratio` con guion bajo. Refs = `--image` repetido. `nano_banana_2` en la CLI es NB Pro.
- **No sube `.jpg`** (S3 `SignatureDoesNotMatch`, sale con código 3): convertir a PNG antes
  (`a_png()` en `scripts/traduccion/_adapta_pdp.py`).
- Con dos rutas locales el stdout mezcla progreso y JSON: parsear el array completo y coger la
  **ÚLTIMA** `result_url` (las primeras son las de entrada). El nombre del resultado
  `hf_<fecha>_<hora>_<uuid>.png` no casa con un regex simple: parsear el JSON.
- `gpt_image_2` en high tarda >2 min y la cola se satura (15-25 min): lanzar sin `--wait`,
  guardar el uuid y luego `generate get <id>`. Un job que nunca baja puede estar en `status: nsfw`
  (macros de piel): reencuadrar vestido y más abierto.
- MCP: `media_upload` → PUT → `media_confirm` → `generate_image_batch` con `image_references` → `jobs_wait`.

## Compuerta y verificación

- Lotes de imágenes → **un agente genera, otro verifica a ojo** y baja todo (memoria
  `feedback-higgsfield-agente-verifica`). Nunca polls bloqueantes en el chat.
- Antes de animar o publicar, las piezas van a un **artifact** y se espera el OK.
- **Cuando una decisión tiene dos direcciones, se confirma antes de gastar 40 piezas** (30-ago:
  100 créditos tirados por adaptar 40 fotos al envase equivocado).
