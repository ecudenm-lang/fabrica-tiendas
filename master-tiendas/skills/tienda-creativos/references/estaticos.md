# Estáticos de anuncio: pizarras, nativos de foto, BOF de oferta, promos

Los videos van por la skill **`fabrica-videos`** (`skills/fabrica-videos/`). Las piezas de tienda
(galería con Codex, arreglos de envase en la PDP, fotos realistas, rembg) las cubre
**`tienda-contenido`** (`skills/tienda-contenido/`, ruta prevista: puede estar escribiéndose). Aquí,
lo propio de los anuncios estáticos. Los scripts están en [`scripts/estaticos/`](../scripts/estaticos/).

## Reglas de producción (valen para todos)

- Prompt en **JSON de una línea** (canvas → brand → product → layout → typography → finish →
  forbidden) que **no empieza por `{`** (HTTP 500): prefijo «Follow this image specification exactly: ».
- **Deletrear el texto del envase completo** y pedir **2K cuando hay letra** (etiqueta, pizarra,
  precio); 1K para realismo sin letra.
- **Prohibir un hueco no lo vacía: se dicta lo que va** («cinco sellos, estas palabras»). Una
  instrucción en MAYÚSCULAS con dos puntos se imprime. La palabra a subrayar tiene que estar literal
  en el titular.
- El envase SIEMPRE por referencia (imagen limpia del pouch/frasco). Si la pieza sale bien y solo
  falla el envase, **se arregla editando** con la pieza + el envase como dos referencias
  ([`comun/_arregla_pouch.py`](../scripts/estaticos/comun/_arregla_pouch.py); el crudo a `_raw/` antes
  de sobrescribir), nunca re-tirando la pieza entera (re-tirar vuelve a tirar los dados con todo).
- **Bloques inmutables en UN JSON** ([`comun/_bloques_ajo.json`](../scripts/estaticos/comun/_bloques_ajo.json)
  + [`comun/_ensambla.py`](../scripts/estaticos/comun/_ensambla.py)): regla del pouch, deletreos
  exactos, veto. `arma()` revienta si falta uno obligatorio. Para una marca nueva se hace su
  `_bloques_<marca>.json` con su envase.
- «Mujer de sesenta» sale de 40: nombrar canas y arrugas. Mexicanos 55-65 con canas para Marca1.
- Premium = PROFUNDIDAD (textura, sombra, producto rompiendo el marco, bokeh, sellos rellenos), no «minimal».
- Dos estilos de foto que no se mezclan: UGC imperfecto (persona limpia + foto mal tomada, UNA
  imperfección de cámara, nunca el dedo en el lente) y documental (STYLE + 4 capas). Método en
  `tienda-contenido` (`METODO_FOTOS_REALISTAS.md`).
- **Prueba del lector frío ANTES de gastar créditos**, sobre el texto que va DENTRO de la pieza:
  (1) ancla del nicho (alguna palabra del nicho: presión, tensiómetro, lectura, pastilla, arteria…),
  si no la tiene nadie sabe de qué va; (2) vocabulario de casa prohibido (las metáforas de NUESTRA
  página, p. ej. «la pared», no las usa el cliente).
- Antes de re-tirar, **leer lo que se le mandó**: la mitad de los defectos de una ronda eran del copy
  propio (cortado, duplicado), no del modelo.
- Lotes de imágenes → un agente que espere, descargue y **verifique a ojo** cada pieza; las piezas se
  muestran al usuario en un artifact antes de lanzar (✋). **Cuando una decisión tiene dos
  direcciones, confirmar antes de gastar 40 piezas.**

## Motores de imagen

| motor | cuándo | cómo |
|---|---|---|
| **nano-banana-2 / 2.1 en kie** a 1K (8 cr) | keyframes, escenas, ediciones sobre una pieza (cambiar cifras) | runners de `fabrica-videos` (`scripts/kf.py`); `_799.py` lo usa vía `_kf` |
| **GPT Image 2.5 en kie** (`gpt-image-2-5-flare-*`, 6-10 cr) | pizarras y piezas con letra a 2K, image-to-image con el envase | [`pizarra/kf_gpt25.mjs`](../scripts/estaticos/pizarra/kf_gpt25.mjs) `node kf_gpt25.mjs <tomas.json> [1K\|2K]` (`KIE_API_KEY`); tomas = `[{n, prompt, refs[], ar}]`; resumible (salta `kf_<n>.png` existentes); sube las refs locales a kie |
| **Higgsfield** (MCP o CLI `nano_banana_2` / `gpt_image_2_5`) | piezas con varias referencias (pieza + envase), BOF con referencia de anuncio ganador | MCP: `media_upload` → PUT → `media_confirm` → `generate_image_batch` con `image_references`. CLI: no sube .jpg (SignatureDoesNotMatch); con 2 rutas locales parsear el array y coger la ÚLTIMA `result_url` |
| **Codex CLI** | letra chica perfecta (galería PDP) | ver `tienda-contenido` |

kie: ~20 tareas por lote (429 «call frequency»); los 500 no se cobran; si cae, Higgsfield.

## Pizarra estática · molde 17.1/A

Un diagrama de mecanismo dibujado a mano, no una pizarra de texto. Su argumento vive en la GEOMETRÍA.

| parte | regla |
|---|---|
| titular | una **PREGUNTA que el lector ya se hace**, con el nicho y el villano/fármaco dentro («¿Por qué ves más BORROSO cada año si tus lentes están al día?») |
| dibujo | **el cuerpo** (órgano en corte) y una **flecha entre dos sitios**: donde actúa la pastilla → donde nace el problema; una flecha tachada |
| etiquetas | **DOS**, y cada una **SEÑALA UN SITIO**. El contraste espacial ES el argumento |
| cierre | el puente («llega donde la pastilla no llega») |
| soporte | pizarra REAL en pared, bandeja con rotuladores, **una mano (de persona mayor) sosteniendo el envase** contra el tablero |
| cifras | las reconocibles (148/92, 152/94), no extremas (190/95 = «ese no es mi caso») |

Flujo (Marca4 10-sep): [`pizarra/_arma_piz.py`](../scripts/estaticos/pizarra/_arma_piz.py) (cascarón +
`TABLEROS`, una entrada por pieza) → `_piz_tomas.json` → `node kf_gpt25.mjs _piz_tomas.json 2K` (1:1,
image-to-image con el frasco real) → hoja de contacto → artifact. El molde original del ajo UK, con su
porqué: [`pizarra/_hf_pizarra_C_v4.py`](../scripts/estaticos/pizarra/_hf_pizarra_C_v4.py) (ensayo por defecto;
`TIRAR=1` para gastar). Un video «pizarra animada» es otra cosa (Remotion, `fabrica-videos`).

## Nativos de foto

Leer primero: [`estaticos/GUIA_FOTOS_NATIVOS.md`](estaticos/GUIA_FOTOS_NATIVOS.md) (30 ganadores
desarmados: **ninguna foto ganadora es foto de producto**; 5 arquetipos: escena del copy con el
objeto-tótem, foto de celular en 1ª persona con el número, post personal, documento, cuerpo),
[`estaticos/HALLAZGOS_NATIVOS.md`](estaticos/HALLAZGOS_NATIVOS.md),
[`estaticos/GUIA_Native_Statics_Machine.md`](estaticos/GUIA_Native_Statics_Machine.md) (guía externa:
8 formatos nativos, grilla de ángulos, producción diaria, reglas de corte) y el banco de 220 nativos
de la competencia [`estaticos/BANCO_NATIVOS.md`](estaticos/BANCO_NATIVOS.md) (dominio, páginas usadas,
destino, días corriendo).

Cómo los armamos (ajo UK, ago):
- **Un copy por sub-avatar**, que son los tres primeros tiempos del advertorial de ese avatar
  (escena → inventario del costo → la grieta), cortado donde el advertorial sigue: quien hace clic cae
  en la continuación literal. 900-1.400 caracteres, confesión en 1ª persona con identidad profesional.
  [`nativos/nativos_v2.py`](../scripts/estaticos/nativos/nativos_v2.py).
- **3 headlines × 3 fotos** por sub-avatar; arquetipos de foto **N = el número** (tensiómetro con SU
  lectura, foto de teléfono, cero texto), **C = el cuerpo** (la evidencia física), **D = el documento**
  (etiqueta/análisis/recibos, letra real). Sin gradientes, badges ni producto sobre color plano.
  [`nativos/genera_nativos.py`](../scripts/estaticos/nativos/genera_nativos.py) (Higgsfield CLI, olas de
  8, `--check` baja las listas; ruta del CLI a cambiar por máquina).
- Página = fan page nativa (persona/comunidad), no la de la marca.
- Marca2/Estratega: el copy y las imágenes los entrega Estratega (formato post de X, selfies, antes/hoy):
  nosotros solo lanzamos (`variantes/nativos_estratega/`).

## BOF de oferta (cierre)

Lo que funcionó (Marca4 → Marca1, 07-oct, [`estaticos/BOF_VP_a_Marca1.md`](estaticos/BOF_VP_a_Marca1.md)):
Meta concentra en 2-3 piezas por tanda y los ganadores BOF son **USO** (cómo se usa + cara 60+ +
producto en mano) y **OFERTA** (urgencia, mitad producto mitad texto), no fórmula ni prueba social.

Flujo Marca1 #85-#90:
1. Referencias = los anuncios RT ganadores de otra cuenta (ADC12) con sus métricas.
2. Spec por pieza [`bof/_SPEC_BOFU_VT.json`](../scripts/estaticos/bof/_SPEC_BOFU_VT.json): motor
   (GPT Image 2.5 flare, 2K, 4:5), referencias (imagen 1 = el ganador para layout; imagen 2 = hoja del
   envase), oferta viva de Kaching, tono (de USTED en México), descripción deletreada de la bolsa y
   textos literales por pieza.
3. [`bof/_prompts.py`](../scripts/estaticos/bof/_prompts.py) arma los requests de Higgsfield
   (personas mexicanas 55-65 con canas) → generar → verificar a ojo.
4. Revisión: [`bof/_arma_artifact.py`](../scripts/estaticos/bof/_arma_artifact.py) arma la página con
   cada pieza, su referencia y las métricas del ganador → artifact → ✋ OK.
5. Lanzar con link `/discount/<CÓDIGO>` (variante `bof_descuento`), en la RT, página de MARCA.
6. **Cambio de precio** sin rehacer: [`bof/_799.py`](../scripts/estaticos/bof/_799.py) edita con
   nano-banana (pieza original como referencia, «keep EVERYTHING else pixel-identical», solo cambian
   las cifras listadas) y `_edita_799.py` reasigna creativos.

## Promos de calendario (Cyber, Catrina, Buen Fin, Halloween)

- Marca2 Cyber (04-oct) y RT (05-oct): las estáticas las baja el equipo/usuario; si no hay tarjeta,
  Claude las agrupa por ángulo, crea las tarjetas (`crea_tarjetas_estaticas.py`) y lanza. Todo lo Cyber
  → PDP directa y CBO RT.
- Catrina15 (#142, Día de Muertos): 3 estáticos del equipo en la RT, adset con `start_time` y
  `end_time` (solo los días del código).
- Buen Fin (#159/#161/#163, 13-17 nov): 10 estáticos BOF a partir de conceptos Cyber nunca usados,
  código MIBUENFIN en el link, página Marca1 (`_lanza_dlg_buenfin.py`).
- Una promo vencida no se nombra en el copy («sin nombrar Halloween, ya pasó»), aunque la banda
  siga en la imagen si el usuario lo aprueba.
