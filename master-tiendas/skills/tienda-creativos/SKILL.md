---
name: tienda-creativos
description: Fase 6 de Master Tiendas. Produce y lanza los creativos de una marca: batches desde el spine (imitación, iteración, ideación), tarjetas en ClickUp (madre + subtareas), estáticos con nano-banana o Codex, videos con la skill fabrica-videos, y la carga en Meta por Graph API dentro de la One-CBO, encendiendo al lanzar. Úsala cuando digan «arma un batch», «haz estáticos», «calca este anuncio», «lanza los creativos», «sube a Meta», «primera ola de anuncios», o cuando la directora master-tiendas mande la fase 6.
---

# Fase 6 · Creativos y lanzamiento

**Estado: v0.2 COSECHADO (17-nov-2026).** Método del motor, scripts de ClickUp, lanzadores de Meta
(canónicos + variantes) y productores de estáticos copiados desde Marca2, Marca1, Marca4 y
ajo UK, con su instrucción de uso. Los scripts todavía traen ids de la marca de origen escritos a mano
(marcados `# MARCA:` en los canónicos; lista completa en [INVENTARIO](references/INVENTARIO.md)): el
siguiente paso es que lean `marca.json`. Las llaves salen del entorno (`META_TOKEN`, `CLICKUP_TOKEN`,
`KIE_API_KEY`, `SUPABASE_SERVICE_ROLE`).

## Entra
`SPINE.md`, `ANGULOS.json`, `research/competencia.md` (ganadores a calcar), `destinos` publicados,
`meta.*` (cuenta, píxel, páginas, IG, campañas), `clickup.*`, `utm.plantilla`, medición lista (fase 5).

## Sale
- `tiendas/<slug>/creativos/batch_<NN>/`: brief, piezas, copies, `_PLAN*.json` del lanzador y los JSON
  de estado (`_META_IDS.json`, `_LANZAMIENTO_IDS.json`, `_HASHES.json`, `_PREVIEWS.txt`).
- Tarjeta madre + subtareas en ClickUp, comentada con los ids y en «testeando».
- Adsets nuevos en la One-CBO, **encendidos**, verificados en vivo, con preview en el informe.

## Reglas (de la casa, no se negocian) → detalle en [reglas-meta.md](references/reglas-meta.md)
- Siempre CBO, nunca ABO («30 por batch» = CBO de 30 × adsets). Un batch = un adset (solo se parte por
  género o CBO). Dentro solo cambia UNA cosa (la imagen o el video); un copy por adset (2 textos + 2 títulos).
- Imágenes = marksman (varios ángulos). Videos = sniper (un ángulo, varios hooks). Shotgun prohibido.
  Cada creativo le habla a UN sub-avatar y la imagen deja ver a quién.
- Primera ola: 3 a 5 batches de ángulos distintos del spine (regla 3-2-2).
- Nombres por marca (adset «BATCH #NN | …» o «DD/MM - Batch#NNN - nivel | ángulo»; anuncio con el
  NOMBRE DEL ARCHIVO), UTMs de `marca.json → utm`. Número de batch = siguiente libre verificado en
  ClickUp Y en Meta.
- Arranque 06:00 hora de la cuenta del día siguiente con `start_time`. **«Lanza» = crear Y encender**;
  el preview va en el informe, sin segundo OK.
- Lo que se sube por API se enciende por API (#1870194): campaña → adsets → anuncios.
- Advantage+ audience con edad/sexo como sugerencia; mejoras de creativo de Meta siempre OPT_OUT.
- Página según destino (PDP / advertorial / oferta con marca); respetar la landing de la tarjeta.
- Lo que Meta rechaza se queda rechazado. El compliance lo maneja el usuario: el material va en bruto.
- Verificar en vivo (leer por el MCP `meta-ads-local`, escribir por scripts), nunca contra la salida
  del script.

## Pasos

1. **Batch** (agente `estratega`). Clasificar: ganador propio → Iteration (`anthropic-skills:perspective-shift`);
   ganador de la competencia → Imitation (default); concepto nuevo → Ideation
   (`anthropic-skills:breakthrough-ad-generator`). Hipótesis falsable escrita antes del primer dato.
   Arranque de marca desde el spine: el motor de creativos (intake → Workflow → persist → ClickUp →
   Drive). Ver [motor-creativos.md](references/motor-creativos.md) y el método en
   [references/metodo/](references/metodo/) (01-09, RUNBOOK, SPEC, INTERFACE, skill subir-batch-dtc).
   Scripts en `scripts/motor/` (`MOTOR_HOME` = carpeta de la marca).
2. **ClickUp**: madre + una subtarea por anuncio, en la lista de la marca, con el número libre
   verificado. Estáticas: `scripts/clickup/crea_tarjetas_estaticas.py`; video:
   `crea_tarjetas_video.py`; desde un bundle: `scripts/motor/clickup_upload.py` (o
   `clickup_mcp_bridge.py` si la lista solo admite la cuenta del usuario por MCP, como Marca1).
   Ver [clickup.md](references/clickup.md).
3. **Producción**:
   - Estáticos → agente `disenador` + `verificador-visual`. Pizarra 17.1/A, nativos de foto (N/C/D),
     BOF de oferta, promos: [estaticos.md](references/estaticos.md), scripts en `scripts/estaticos/`.
     Prueba del lector frío sobre el texto antes de gastar créditos. ✋ piezas en un artifact.
   - Piezas de tienda (galería Codex, fotos realistas, envase) → skill `tienda-contenido`.
   - Videos → skill **`fabrica-videos`** (`skills/fabrica-videos/`), con sus tres compuertas
     (keyframes, clips, montaje). Cada video entregado con su costo desglosado.
4. **Lanzamiento** (agente `media-buyer`): copiar el lanzador canónico a la carpeta del batch y llenar
   el plan ([plantillas](references/plantillas/)):
   - imágenes: `scripts/meta/lanza_imagenes.py` · videos: `scripts/meta/lanza_videos.py`.
   - `--seco` → (`--sube` en videos) → sin flag = crea en PAUSED → `--previews` → `--activar`.
     Claves sueltas = solo esos adsets; `--recrea <clave>` cambia página/copy/destino (y hay que reactivar).
   - Resumible: los ids se guardan después de cada paso; no borrar los JSON de estado.
   - Antes de una carga grande: `scripts/meta/cupo.py`. Si la app llega al tope (#4): MCP
     `meta-ads-local` crea, previsualiza y activa.
   - Casos especiales (BOF con `/discount/`, nativos de Estratega, nativos en cuenta nueva, copiar entre
     cuentas, batch suelto colgado de una CBO existente, varias cuentas, campaña nueva):
     [variantes-lanzador.md](references/variantes-lanzador.md).
   Detalle de la receta y trampas: [lanzamiento-meta.md](references/lanzamiento-meta.md).
5. **Cierre**: verificar en vivo (`effective_status`; `IN_PROCESS` = en revisión), previews en el
   informe, `scripts/clickup/clickup_lanzado_videos.py <claves>` (o `_estaticas`) → comentario con
   ids y tarjeta a «testeando», y entrada en `DIARIO.md` (adset, anuncio, creativo, video, destino,
   utm, hora). Pasar a la Zombie y pausar es de `tienda-operacion`.

## Listo cuando
Los adsets están ACTIVE en Meta (verificado en vivo, no por la salida del script), los previews
están en el informe y ClickUp está actualizado.

## Qué hay adentro

| carpeta | contenido |
|---|---|
| `references/` | [lanzamiento-meta](references/lanzamiento-meta.md) · [variantes-lanzador](references/variantes-lanzador.md) · [reglas-meta](references/reglas-meta.md) · [clickup](references/clickup.md) · [motor-creativos](references/motor-creativos.md) · [estaticos](references/estaticos.md) · [INVENTARIO](references/INVENTARIO.md) |
| `references/metodo/` | el método del motor completo (01-09 + README, RUNBOOK, HANDOFF, SPEC, INTERFACE, skill subir-batch-dtc, plantillas de Spine y bundle) |
| `references/estaticos/` | guías de nativos (fotos, hallazgos, Native Statics Machine), banco de 220 nativos de la competencia, lectura BOF Marca4 → Marca1 |
| `references/plantillas/` | `_PLAN_imagenes.example.json`, `_PLAN_videos.example.json` |
| `scripts/motor/` | workflows `wf_*.js`, `intake.py`, `persist.py`, `motor_config.py`, `clickup_upload/finalize/export/mcp_bridge.py`, `drive_prep.py`, `md2docx.py`, config; `ejemplos/` de Marca3, Marca4 y ajo UK |
| `scripts/clickup/` | crear tarjetas (estáticas, video) y comentario de lanzamiento |
| `scripts/meta/` | `lanza_imagenes.py`, `lanza_videos.py`, `cupo.py`; `variantes/` (videos MX, BOF con descuento, nativos Estratega y DLG, copia entre cuentas, multi-cuenta AR, campaña nueva) |
| `scripts/estaticos/` | `pizarra/` (molde 17.1/A + `kf_gpt25.mjs`), `nativos/`, `bof/`, `comun/` (arreglar envase, bloques inmutables) |

Skills hermanas: `fabrica-videos` (video), `tienda-contenido` (piezas de tienda e imágenes genéricas),
`tienda-operacion` (Zombie, lectura diaria), `tienda-research` (spine). Catálogo de formatos de video:
`D:\CarpetaAnterior\ARCHIVO_HERRAMIENTAS.md` (gethookd 360723).
