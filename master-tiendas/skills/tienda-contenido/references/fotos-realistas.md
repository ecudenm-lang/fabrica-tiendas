# Fotos realistas: documental, UGC de reseña y avatares

Dos estilos que **no se mezclan nunca** (memoria `dos-estilos-de-foto`). Anexos:
`anexos/METODO_FOTOS_REALISTAS.md` (documental, completo con ejemplos y criterios de rechazo),
`anexos/GUIA_FOTOS_NATIVOS.md` (5 arquetipos que funcionan en nativos, de 30 ganadores),
`anexos/guia_prompts_review_realistas.md` (UGC de reseña: fórmula, palabras obligatorias y
prohibidas, banco de errores de cámara; los ejemplos 4 a 8 son la plantilla).

| dónde va | estilo |
|---|---|
| tarjetas de reseña, carrusel UGC de la PDP, collage de clientes del advertorial | **UGC imperfecto** |
| hero, escenas del copy, mecanismo, evidencia, documentos, batch de identificación | **documental** |
| comentarios estilo Facebook | avatares (selfies propias, cada una en un lugar distinto) |

## 1 · Documental («el mío»)

Hallazgo de origen (15-ago): de 250 fotos de nativos ganadores **ninguna era foto de producto**;
todas escena doméstica, POV de celular o evidencia. Sin prohibición explícita el modelo se va a stock.

**Constante `STYLE`** concatenada a TODOS los prompts (cambiar solo el país y sus detalles):
```
Candid documentary photograph, shot on a consumer phone camera. Available natural light only, no studio
lighting, no flash. Slightly imperfect framing, mild handheld tilt, ordinary depth of field. Real lived-in
[PAÍS] home, authentic [PAÍS] details. Muted realistic colour, no colour grading, no filter. Absolutely no
text, no captions, no watermarks, no logos, no graphic overlays. Must not look like an advertisement or
stock photography.
```
**Cada prompt, 4 capas**: (1) encuadre · (2) los objetos uno por uno · (3) **el detalle humano**
(el polvo en la esquina, el frasco a tres cuartos, la mano al borde) · (4) la luz. La capa 3 decide.
Ratios: 1:1 escena, 3:4 POV o documento, 3:2 horizontal (hero de advertorial).

Ejemplo real (`scripts/advertorial/_spec.py`, `aparato`): hombre de 63 al borde de la cama con el
manguito puesto, el monitor dice «SYS 158 DIA 96» legible, pastillero semanal y vaso de agua, luz
fría de amanecer, sábanas arrugadas, rosario en la pared, visto desde atrás del hombro + `DOC`.

Scripts: `scripts/fotos_realistas/prompts_documental_uk.py` (prompts reales de los advertoriales
UK), `_fotos_marca4.py` (set base), `_escenas.py` (escena del dolor + iconos del ticker,
métodos separados), `_fotos_mecanismo.py` (macros de activo para el bloque `ingredient`),
`_spec_realista.py` (Marca2 AR). Runner: `runners/batch_fotos_codex.py` (concatena STYLE) o kie.

⚠️ Validado a ojo, no con datos de conversión. El filtro NSFW de gpt_image_2 bloquea macros de
piel (pierna hinchada con el pulgar hundido): reencuadrar vestido y más abierto.

## 2 · UGC imperfecto (reseñas)

**Persona limpia + foto mal tomada.** Los defectos en la CÁMARA, nunca en la persona. Casa
ordenada, ropa limpia, peinada; la foto chueca, con flash, tomada con apuro por otro.

Orden del prompt (probado 19-ago, tres intentos fallidos antes): (1) **abre con el defecto** ·
(2) persona con edad concreta + acción con el producto · (3) el defecto explicado · (4) rasgos,
limpia · (5) la casa · (6) **quién tomó la foto** · (7) coda fija
`low quality smartphone snapshot, not professional, not styled, not staged`.

- Usar los prompts de la guía **literales**, cambiando solo nacionalidad y producto.
- **Un error de cámara distinto por foto** en un lote (chueca, flash, selfie desenfocada, de lejos
  con fluorescente, movida, contraluz). **Nunca el dedo en el lente** («siempre sale mal»).
- Prohibidas (activan modo comercial): professional, cinematic, stunning, studio lighting, model,
  DSLR, 85mm, aesthetic, cozy, golden hour, flat lay, lifestyle, shot on Canon/Fujifilm.
- No funciona: construir la escena primero y añadir defectos al final; enumerar objetos como en
  el documental; el 1:1. **Va vertical 3:4.**
- Técnico: nano-banana en kie a **1K** (más real que 2K y que Pro), envase por URL de referencia,
  y `reproduce the pouch label EXACTLY, do not rewrite pouch text`.
- Para +70 se puede mostrar desgaste real (arrugas profundas, pelo plateado) con casa y ropa dignas.

Ejemplo real (`kie_ugc_guia.json`, G4): «Blurry iPhone photo of a 76-year-old British grandmother
sitting in her armchair holding up the ... pouch shown in the reference image ... harsh ceiling
light from above, tilted framing, deep natural wrinkles ..., silver hair, ... a crochet blanket on
her lap, family photos blurred on the wall behind her, looks like her grandchild took the photo
quickly, low quality smartphone snapshot, not professional, not staged.»

Constante real usada en México (`scripts/advertorial/_spec.py`, `UGC` y `FIN`): ver el archivo;
termina con «It must look like a real photo a customer sent on WhatsApp, not an advertisement.»

Scripts: `scripts/fotos_realistas/_ugc.py` (carrusel PDP Marca4, Higgsfield 1K 3:4),
`_ugc_v2_sube.py` (sube 13 UGC + 3 avatares y los engancha en ticker y reseñas, `--revertir`),
`_spec_ugc_pdp.py` (Marca2 AR), `kie_ugc_guia.json` (lote bueno de referencia).

### UGC que «parece falso»: los 6 errores (28-oct, SAC Arteria, rechazado dos veces)
1. No usar el cuadro de la referencia extranjera como composición: dictar la casa del país objeto por objeto.
2. Cada foto dice QUIÉN graba (selfie con antebrazo en cuadro / la esposa con su celular).
3. Nada de emociones de teatro («surprised», «full of energy»): una acción cotidiana chica.
4. Ficha de cara sin «tired eyes» ni luz de estudio dominante.
5. Estilo en **positivo** (celular Android, gran angular, la luz que hay, ventana quemada, ruido, piel con poros y brillo), no con negaciones.
6. Presentador: envase en UNA mano a tamaño real, inclinado, dedos encima, lugar distinto por toma.
Modelo que ganó: `gpt_image_2` quality high en Higgsfield con cara + envase como `image`.

## 3 · Avatares y reseñas

- Avatar de reseña: **recorte cuadrado centrado en la cara**, con la cara a 0,30-0,40 del alto.
  Recortarlos **de los propios UGC** para que la cara del testimonio sea la misma persona del carrusel
  (`pdp/_sube_fotos_pdp.py`).
- **La misma cara con dos nombres en la misma tienda se nota**: al elegir fotos para el home o el
  advertorial, excluir las que ya son avatar en la PDP. El recorte en `center center`, no `top center`
  (dejaba el techo y cortaba la cara).
- Avatares de comentarios: selfies mirando a cámara, cada una en un lugar distinto (corrección
  09-oct: las de la plantilla miraban de lado y se repetían). Distintas de las fotos de reseña.
- Nombre, edad y ciudad que cuadren con la persona de la foto y con el país.
- Si el público es de un solo género, revisar también reseñas y comentarios (08-nov: «puros
  hombres» → comentaristas mujeres pasaron a hombres; «no salgan mujeres solas»; collage con
  hombres bien distintos entre sí: calvo, abuelo de barba blanca, capataz, taquero, trailero).
- Textos de reseña = **frases reales de compradores** cuando existen (encuesta, reseñas de la PDP).

## Compuerta
Lote completo en un artifact, con el defecto de cada foto anotado, antes de subir a la tienda.
