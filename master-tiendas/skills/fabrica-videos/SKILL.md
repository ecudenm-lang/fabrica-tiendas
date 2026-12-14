---
name: fabrica-videos
description: Cómo hacemos en Agencia los anuncios en video con IA para Marca1 y Marca2 — calcar un anuncio ganador plano por plano con kie.ai (nano-banana, GPT Image, Grok, Wan), ElevenLabs (TTS, STS, Scribe) y Remotion, con los scripts listos, las conexiones y llaves, y los artifacts de revisión que se le muestran al usuario. Úsala SIEMPRE que haya que producir, calcar, adaptar, animar, montar, re-locutar o corregir un video o un keyframe de anuncio; cuando alguien pregunte cómo conectar o usar kie, Grok, ElevenLabs, Scribe o Remotion; cuando haya que instalar la fábrica en una PC nueva; o cuando un editor nuevo diga «quiero hacer un video», «calca este anuncio», «anima estos keyframes», «arma el montaje», aunque no nombre la skill.
---

# Fábrica de videos (Marca1 · Marca2)

Hacemos anuncios verticales 9:16 **calcando un anuncio ganador**: misma construcción plano por plano (número de planos,
orden, tipo de plano, duración, estilo, tipo de voz), cambiando solo el contenido (avatar, mecanismo, producto, país).
No es «inspirarse»: es copiar la estructura que ya está probada y adaptar lo que no aplica.

La calidad sale del **guion, los prompts y la verificación**, no del modelo. Por eso esta skill trae scripts que ya
resuelven lo mecánico (subir, esperar, bajar, cortar, medir) y reglas que salieron de correcciones del usuario.

## Empieza aquí: cómo usar esta skill

**Lee primero `references/como-usar.md`**: el paso a paso completo con los comandos exactos, qué preguntarle al editor
antes de gastar, cómo hablarle en cada puerta, qué hacer con los pedidos típicos («rehaz el P07», «tapa la cara») y qué
hacer cuando algo falla. Lo que sigue en este archivo es el mapa; ese archivo es el manual de operación.

En una PC nueva, además, `references/conexiones.md`: programas (Python, Node, ffmpeg), llaves como variables de entorno
(`KIE_API_KEY`, `ELEVENLABS_API_KEY`), APIs y modelos con sus precios. Las llaves nunca se escriben en un script ni se
repiten en el chat.

## El proceso y sus tres puertas

Hay tres momentos donde se PARA y se espera al usuario. Animar o lanzar sin ese OK es el error más caro: los créditos se
gastan y el usuario aprueba lo que ve, no lo que se le describe.

```
referencia → análisis → guion (plan.py) ──[1 OK guion]── fichas → keyframes ──[2 OK artifact]──
voz/animación → tiempos → Remotion → render → verificación ──[3 OK video]── entrega con costo
```

| paso | qué se hace | script (correr DESDE la carpeta del video) |
|---|---|---|
| 0 · carpeta | `D:\videos\<NOMBRE>\` (o la que use el editor); copiar `assets/plan_ejemplo.py` → `plan.py` y `assets/molde_remotion/` → `remotion/` | — |
| 1 · referencia | Scribe por palabra con hablantes, cortes de plano, un cuadro por plano, hojas de contacto. **Mirar las hojas.** | `analiza_ref.py <anuncio.mp4>` |
| 2 · guion | tabla «lo de ellos → lo nuestro»; una fila de `ESCENAS` por plano de la ref, misma longitud; reglas en `references/marcas.md` | editar `plan.py` |
| **puerta 1** | mostrar el guion adaptado si cambia algo de fondo | — |
| 3 · fichas | una imagen limpia por personaje, después referencia en todas sus escenas | `kf.py fichas` |
| 4 · keyframes | un keyframe por plano; revisar tú con zoom (caras, etiqueta, manos, texto inventado) | `kf.py escenas [P05 …]` |
| **puerta 2** | **artifact de revisión → esperar el OK.** Rehacer solo lo que el usuario pida | `revision_keyframes.py` + Artifact |
| 5 · animación | una toma de Grok por plano (hablada o muda); revisar orientación y tiras de cada clip | `jobs.py` → `node grok_lote.mjs jobs.json tomas` → `tiras.py tomas/ --fps 2` |
| 6 · voz | modo A (Grok + STS a una voz), B (narrador en off de una toma) o C (voz elegida de oído) | `sts.py --voz <id>` · `narrador.py` · `muestras_voz.py` |
| 7 · tiempos | cortar cada toma tras su última palabra, velocidad pareja, 30 fps CFR, `tiempos.json` | `tiempos.py` |
| 8 · montaje | Remotion: clips secos, subtítulos karaoke bajo el mentón, hook, gráfica anclada a palabras | editar `remotion/src/Video.tsx` |
| 9 · render | por tramos, uno a la vez; música lúgubre → esperanza; -14 LUFS; Scribe vs guion | `final.py --nombre X_v1.mp4 --cambio P13` |
| 10 · verificación | tiras a 1 fps con zona segura, cortes cuadro a cuadro, Scribe ≥ 98 % | `tiras.py <video> --zona` · `revisa_cortes.py <video>` |
| **puerta 3** | entregar: ruta, duración, qué cambió, qué verificaste y **costo desglosado** | — |

Los scripts están en `scripts/` de esta skill; se llaman con su ruta completa, p. ej.
`python "<carpeta de la skill>/scripts/kf.py" escenas`. Cada uno explica su uso si se corre sin argumentos.
Los clips mudos (b-roll) y los dramas de dos personas con diálogo (Wan 3.0, `wan3.mjs`) están en `references/prompts.md`.

## Dónde está cada cosa

| necesito… | leer |
|---|---|
| **el paso a paso con comandos, qué decir en cada puerta, pedidos típicos, errores** | `references/como-usar.md` |
| instalar, llaves, endpoints de kie / ElevenLabs / Higgsfield, modelos y precios, errores típicos | `references/conexiones.md` |
| escribir prompts de fichas, keyframes, UGC, movimiento de Grok, Wan | `references/prompts.md` |
| voz (3 modos y voces aprobadas), tiempos, Remotion, música, render, verificación | `references/voz-y-montaje.md` |
| mostrarle algo al usuario (keyframes, voces, videos) en un artifact | `references/artifacts.md` |
| producto, envase, avatar, mecanismo y tono de Marca1 / Marca2 | `references/marcas.md` |
| un plan.py completo comentado | `assets/plan_ejemplo.py` |

Si el editor trabaja en la PC de Usuario, hay más contexto: `D:\videos\WORKFLOW_VIDEOS_MARCA1.md` (el método
completo de los calcos) y `D:\videos\MANUAL_VIDEOS_MARCA2_MARCA1.md` (formatos de octubre: pizarra, doctor, chat).
Las carpetas `D:\videos\VT_*_MX\` son videos terminados: la más limpia para copiar es `VT_LOSARTAN_VILLANO_MX`.

## Correcciones del usuario que no se repiten

- Hedging o compliance en el guion: se rehace. El compliance lo ve el equipo con legal después.
- Animar sin mostrar los keyframes. Lanzar o publicar algo sin OK.
- Escena que copia lo que HACÍA el de la referencia en vez de lo que DICE nuestra línea (el vaso de agua en «subes la escalera»).
- Personajes que hablan cuando en la ref no hablan; voces distintas entre tomas cuando la ref tiene una.
- Narrador acelerado (atempo por bloque). B-roll acelerado o congelado. Clips horizontales estirados a vertical.
- Subtítulos sobre caras o sobre la boca de la mascota.
- «Camera on a tripod», cámaras o celulares dibujados. Fondo que cambia entre la toma sin y con producto.
- Envase traducido, inventado, abierto, flotando, con «pico» o con dos bocas; presentador con pastillas en la mano.
- UGC de catálogo: casa gringa, maniquí al centro sin camarógrafo, sobreactuación, luz de estudio, mismo plano repetido.
- Ajo blanco cuando el producto es ajo envejecido (negro). Música que no cambia de clima.

## Costos y entrega

Cada script imprime los créditos que gasta (`_log_kf.json`, `tomas/_tasks.json`). En kie 1 crédito ≈ US$0,005:
nano-banana 4-6 cr por imagen, Grok 4,5 cr/s (mínimo 6 s), Wan 8 cr/s a 480P. La entrega SIEMPRE dice el costo desglosado
(imágenes, animación, lo que se rehízo), además de la ruta del archivo, la duración y qué se verificó en concreto
(«P17 ahora está en la escalera con la mano en el barandal»).

## Hábitos de trabajo

- Nada se borra: lo viejo pasa a `_v2`, `tomas/_malas/`, `kf_v1/`. El usuario puede querer volver atrás.
- Si un script o un agente devuelve algo raro, verificar contra el archivo real (abrir la imagen, mirar la tira), no
  contra lo que imprime el script.
- Procesos largos en segundo plano con log; no matar `python` ni `node` en bloque.
- Un render de Remotion a la vez; si se cae por memoria, avisar y no relanzar solo.
- Responder siempre en español.
