# Fábrica de Tiendas — instrucciones de uso para Claude

Este repo es una **fábrica de tiendas DTC**: toma una tienda ganadora de referencia, la calca sobre Shopify (tema Dawn)
con marca propia, investiga los anuncios de la competencia, recrea los ganadores en video con IA y los lanza en Meta,
**sin cortes entre la tienda y los anuncios**. Este archivo se carga solo en cada sesión de Claude Code abierta en la
raíz del repo. **Responde siempre en español.**

> El repo trae el **cómo** (skills, agentes, scripts, plantillas). **No trae datos de ninguna tienda, cuenta ni
> empresa**: los ids, dominios y nombres de marca que aparezcan en los scripts son de ejemplo (`<ID>`, `marca1`,
> `tienda.myshopify.com`, `act_<ID_CUENTA>`) y se reemplazan por los de la tienda en curso, leyéndolos de su
> `marca.json`/`FICHA.md`. Nunca escribas ids reales dentro de `master-tiendas/` ni de `.claude/skills/`.

## Mapa

| dónde | qué |
|---|---|
| `master-tiendas/` | el plugin: skill directora `master-tiendas`, skills por fase `tienda-*`, agentes en `agents/`, plantillas, scripts comunes, `conocimiento/`, `biblioteca/pdp-base` (PDP base por país). `README.md` y `HOJA_DE_RUTA.md` explican las fases |
| `.claude/skills/fabrica-videos/` | la skill de videos con IA (kie.ai: nano-banana para keyframes, Grok para animar; ElevenLabs: TTS, STS, Scribe; Remotion para el montaje). Las mejoras de videos van aquí |
| `tiendas/<slug>/` | **una carpeta por tienda, con todo adentro**. No viene en el repo (está en `.gitignore`): se crea con `python master-tiendas/scripts/nueva_tienda.py <slug> --nombre "Mi Marca" --ref <url>` |

Dentro de cada `tiendas/<slug>/`: `FICHA.md` (una hoja con tienda, dominio, ids de Shopify y Meta, costos y
pendientes: **es lo primero que se lee**), `DIARIO.md` (crónica con fecha: leerla antes de seguir una tienda),
`ESTADO.json` (fase, ids, compuertas), `marca.json` (identidad), `ref/`, `shopify/`, `marca/`, `research/`,
`creativos/olaN/`, `lanzamientos/olaN/`, `entregables/`.

## Arranque de una sesión

1. Si el usuario nombra una tienda: lee `tiendas/<slug>/FICHA.md`, después `DIARIO.md` y `ESTADO.json`, y sigue en la
   fase que toque.
2. Si es una tienda nueva: créala con `nueva_tienda.py`, haz el intake (nombre, mercado, referencia, precios) y entrega
   el `CHECKLIST_HUMANO.md` (lo que sólo puede hacer una persona: crear la tienda, pagar el plan, apps con OAuth, BM de
   Meta, medio de pago).
3. **Al cerrar** la sesión, el detalle va al `DIARIO.md` de la tienda. Lo que sirva para todas las tiendas (un
   script, una lección) se lleva a `master-tiendas/` o a la skill que corresponda, **sin ids de la tienda**.

## El flujo

| fase | qué | cómo |
|---|---|---|
| 1 · tienda | calco de la tienda de referencia sobre Dawn: productos, fotos, videos, páginas, menús, packs, carrito, tema | skill `tienda-shopify` (scripts en `skills/tienda-shopify/scripts/`: calco, bundles propios estilo Kaching) |
| 2 · marca | nombre, logo, favicon, fotos re-marcadas con IA, traducción, piezas de redes, políticas legales | `tienda-shopify` + `tienda-contenido` |
| 3 · research de anuncios | anuncios de la referencia y competidores (gethookd, TrendTrack), clasificados por nivel de conciencia, formato, ángulo y avatar, mirando cada pieza | skill `tienda-research` (`references/05-competencia.md` §8) + workflow `tienda-research/scripts/workflows/analisis-ads-competencia.js` |
| 4 · ola de videos | 4 batches sniper (1 cuerpo + 3 ganchos) calcados de los ganadores | `tienda-creativos` + `fabrica-videos` |
| 5 · lanzamiento | 1 CBO de ventas, 1 adset por batch, 3 videos por adset, un copy por adset, por Graph API con script resumible | `tienda-creativos` / `tienda-operacion` |

Fases opcionales del plugin: `tienda-klaviyo` (5 flows de email), `tienda-medicion` (píxel, TrueProfit, Clarity,
UTMs), `tienda-operacion` (lectura diaria de la CBO, qué pausar, qué iterar).

**Las 3 puertas de una ola de videos** (se para y se espera el OK del usuario, una vez por fase para toda la ola):
1. guiones + fichas de personajes + sets → 2. keyframes + muestras de voz (en un artifact) → 3. videos terminados con
costo desglosado. **Animar sin el OK de la puerta 2 es el error más caro.**

## Reglas de la casa

- Videos = **sniper** (un ángulo, varios ganchos); imágenes = marksman. Un batch = un adset; dentro del adset solo
  cambia el video; el copy es uno por adset. Nombre del anuncio = nombre del archivo.
- **Primeros tests = unaware y problem-aware.** Los BOF (oferta, %, pack) siempre ganan en las métricas de la
  competencia pero van después (retargeting).
- **Calcar la acción de la referencia, no el cuadro.** Personajes del mercado de destino con la piel de su ficha, nunca
  la del cuadro de la referencia.
- Animar con **Grok**; Kling solo para arreglar tomas malas. Keyframes con nano-banana en kie, revisión estricta
  (lista de defectos por cuadro) y artifact antes de animar.
- **El compliance lo maneja el usuario**: claims en bruto, sin suavizar. Copy agresivo, beneficio primero.
- Cada video entregado lleva **costo desglosado** y qué se verificó en concreto.
- Meta: **siempre CBO**; «lanza» = crear Y encender (preview en el informe); arranque 06:00 de la zona de la cuenta;
  sin Advantage+ audience, sin Audience Network, idioma como límite fijo; lo que Meta rechaza se queda rechazado.
- **Un proceso pesado a la vez** (render, LaMa, demucs): no correr renders en paralelo en la PC del usuario. El render
  de una ola entera lo corre el usuario en su terminal.

## Llaves (nunca dentro del repo, nunca impresas, nunca copiadas a otro archivo)

| servicio | dónde vive |
|---|---|
| kie.ai | variable de entorno `KIE_API_KEY` (`setx KIE_API_KEY "…"`) |
| ElevenLabs | `ELEVENLABS_API_KEY` |
| Meta Graph | `META_TOKEN` (el usuario del token necesita la cuenta publicitaria, la página y el píxel **asignados** en el BM de cada tienda) |
| Shopify | app propia de la tienda → `~/shopify_data/<slug>/creds.json` (client_id + secret), token por `client_credentials` |
| Klaviyo / ClickUp / Supabase | `KLAVIYO_API_KEY`, `CLICKUP_TOKEN`, `SUPABASE_SERVICE_ROLE` |

Verificar sin mostrar: `python -c "import os; print(bool(os.environ.get('KIE_API_KEY')))"`.
Los scripts heredados pueden traer rutas de llaves de otra PC (`CarpetaAnterior\...`): cámbialas por la variable de
entorno antes de usarlos.

## Requisitos

Python 3.12 (`pymupdf`, `pillow`, `requests`), Node 20 (Remotion para el montaje: `npm i` dentro de cada carpeta
`remotion/` de un batch), ffmpeg en el PATH, Git. Opcionales: Chrome con la extensión Claude in Chrome (capturas de
tiendas que devuelven 429 a curl, pasos de admin sin API), conectores de gethookd y TrendTrack para el research.

## Gotchas que ya mordieron

- Shopify: el envío de tiendas nuevas se edita en **Mercados → <mercado> → Envío** (admin); `deliveryProfileUpdate`
  cambia otra cosa que el checkout no usa. Verificar SIEMPRE con `draftOrderCalculate` + dirección real.
- Shopify: la vitrina no abre sin dirección comercial completa; `themeCreate` no acepta un zip de GitHub (sí la
  `resourceUrl` de un staged upload); en plan trial Files rechaza videos y zip; la tienda de referencia suele dar 429 a
  curl en las fichas → captura desde Chrome (`tienda-shopify/scripts/calco/captura_chrome.js`).
- Shopify: `checkoutBrandingUpsert` pide Plus; el logo y el color del checkout se ponen en el editor del checkout.
- Meta: video de 100 MB por **subida por partes**; `standard_enhancements` está obsoleto → `advantage_plus_creative`,
  `biz_ai`, `carousel_to_video` en OPT_OUT; «Español (todos)» = 1002, Meta lo guarda como [7, 23]; sin permiso de
  escritura en la cuenta = error 200/2490585.
- kie: si `api.kie.ai` no resuelve, la API sigue en `kieai.erweima.ai` (los scripts de `fabrica-videos` cambian solos;
  `KIE_API_BASE` fuerza otra). Prueba sin gasto: `GET /api/v1/chat/credit`. ~20 tareas/min; 1 crédito ≈ US$0,005.
- Grok a veces devuelve horizontal: `zoompan` del keyframe a 720x1280. Con niños, suavizar el prompt.
- Al editar archivos con scripts: reemplazo exacto + `assert count == 1` + respaldo antes.
