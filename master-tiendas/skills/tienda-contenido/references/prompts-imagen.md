# Prompts de imagen: las reglas, con prompts que funcionaron

El resumen corto está en `../../../conocimiento/reglas-casa.md` (§ Imágenes). Aquí va el porqué y
el texto real que salió bien, para copiar el patrón. Anexos completos:
`anexos/SISTEMA_PROMPTS_MAESTROS_MARCA3.md` (6 bloques, matriz estilo × ángulo, iteración) y
`anexos/BANCO_ESTILOS_MARCA3.md` (34 direcciones de arte E1-E34 con receta).

## 1 · Forma del prompt

**Piezas con layout (galería, infografía, comparativa): JSON de una línea.** Idea del usuario
(30-ago). En un párrafo de 4.000 caracteres todo pesa igual y el modelo se come instrucciones
enteras; en JSON cada cosa tiene su campo y las prohibiciones van en un array al final, que es lo
que queda fresco. Medido: `G7_ficha` pasó de tabla desalineada + mano fantasma a correcta de una.

- Orden: `task → canvas → brand → product → layout → typography → finish → forbidden`.
- **No puede empezar por `{`** (HTTP 500 siempre, también con 1.132 caracteres). Prefijo fijo:
  `Follow this image specification exactly: ` (los runners ya lo ponen).
- **Sin `indent`**: un salto de línea crudo lo rompe al pasar por argv en Windows.
- Fragmento real (`scripts/galeria/_galeria_json.py`, `BASE`):

```json
{"task":"Rebuild the FIRST reference image as a premium e-commerce product-gallery panel, keeping its layout and grid, replacing its product with ours and its text with the Spanish given below.",
 "canvas":{"aspect":"1:1","background":"clean white with the faintest paper texture and a soft vignette","rule":"the background is ONE continuous colour behind everything — never a coloured rectangle or panel sitting behind the product and cutting the picture in half"},
 "product":{"scale_in_packshots":"THE HERO — fills roughly 55 to 60 percent of the picture height","scale_with_people":"true size — small enough to sit between a thumb and two fingers, never bigger than the hand holding it"},
 "finish":["a soft mirror reflection of the pack on the surface below it, fading out","real photographic calendula blooms ... in the extreme foreground, overlapping the base of the pack and breaking its outline — in front, not behind","a soft grounded contact shadow under the pack"]}
```

**Fotos (escena, UGC, documental): prosa en capas** con una constante de estilo concatenada
(ver `fotos-realistas.md`). **Estáticos de anuncio**: plantilla de 6 bloques del sistema de
prompts maestros (B1 formato · B2 estilo E## · B3 producto literal · B4 mensaje · B5 marca · B6 negativos).

## 2 · El envase (lo que más se rompe)

1. **Siempre desde la referencia limpia** (`marca.json → producto.envase_ref`), nunca desde un
   mockup generado: los mockups IA traen la etiqueta rota y la contagian («ARORE MCT», «antioodante»).
2. **Frase literal**: `Reproduce the pouch label EXACTLY as in the reference image, do not rewrite or translate any label text.`
3. **Describir la etiqueta campo por campo** y **deletrear** lo que el modelo tuerce. La regla
   sola falla una de cada dos piezas y siempre por UN carácter. Real (`scripts/envase/_arregla_envase.py`):
   > the second word is O-C-U-L-A-R, beginning with the letter O, never CCULAR and never OCCULAR. ... A-L-I-V-I-O, with one single letter I after the L, never ALIIVIO.
4. **2K cuando hay letra.** Medido el 30-ago en los dos sentidos: deletreos + 2K = 5 de 5
   envases perfectos; las escenas tiradas a 1K salieron con `LUTEINA` sin tilde y etiqueta garabateada.
   (Excepción: UGC va a 1K a propósito; ahí la etiqueta borrosa es realismo.)
5. **La tilde se exige en cada sitio**: «LUTEÍNA en la etiqueta, en la caja, en los titulares y en
   el cuerpo». Pedirla una vez la pone en el titular y la pierde en el envase.
6. **Declarar la escala**: el frasco de 10 mL «se sostiene entre dos dedos» y salía del tamaño de
   un bote de suplemento. Real (`scripts/advertorial/_spec.py`): `Real pouch size, about 15 x 22 cm.`
7. **Envase + caja = dos referencias separadas.** Con una sola, el frasco sale bien y la caja
   conserva la etiqueta vieja. `nano_banana_2` acepta tres imágenes: pieza + frasco + caja.
8. **Nada puede solapar texto**: «que la botella solape un poco la caja» tapó la V de Marca4
   y el 10 mL. La prohibición va en el bloque común.
9. Envase usado para UGC (real, `_spec.py`):
   > The pouch is ... already opened and used: the top zipper is open and slightly folded, the pouch is a little wrinkled and soft, not new, real size about 15 x 22 cm, label readable but not perfectly facing the camera. Reproduce the label text exactly as the reference, do not rewrite it.

## 3 · Lo que el modelo imprime aunque no se lo pidas

- **Una instrucción en MAYÚSCULAS con dos puntos se imprime**: «The label must read EXACTLY:
  Marca3…» salió con «EXACTLY: Marca3» dibujado. Reformular sin la palabra.
- **Palabras de instrucción**: «CTA», «button», «headline», «pill», «placeholder» salen como
  texto. Decir «a rounded button that says X». Bloque real (`scripts/prompts_maestros/gen_matrix.py`, `ANTITYPO`):
  > never render the literal words 'CTA', 'button', 'headline', 'pill', 'placeholder', 'insert', 'label' as visible text on the image; only render the exact quoted Spanish phrases given. Do not repeat/duplicate any headline, badge or bar twice.
- **Listas de palabras de ejemplo** en el prompt aparecen flotando en la imagen. Nunca listar ejemplos.
- **Listas con `;`** salen con los punto y coma dibujados: enumerar «row one — … row two — …».
- **Los textos fuente sin tildes ni ñ** salen sin tildes (DAÑO→DANO). Escribir el español correcto
  en el prompt; ÚLTIMAS con la tilde en la U.
- Nano mete **palabras en inglés** en dibujos a mano («cell», «bloodstream»): fijar las etiquetas
  exactas en español y prohibir texto en inglés.
- **Logos de organismos reales** (FDA, NHS) no se reproducen: quedan en el veto.

## 4 · Prohibir un hueco no lo vacía: se dicta lo que va

Pasó tres veces seguidas (30-ago): quitar la fila de sellos de `G3` la devolvió con **diez**
(«Fórmula probada», «Resultados rápidos»); quitar el banner del e-book lo devolvió en inglés.
Lo que funciona es dictar la estructura. Real (`scripts/galeria/_galeria_vp.py`):
> ...five round seals and no others, with exactly these words: SIN PARABENOS / SIN ESTEROIDES / COMPATIBLE CON LENTES / USO TÓPICO / 10 mL.

Y con la referencia vieja: **los iconos del producto anterior sobreviven** (el GMO del ajo junto a
«SIN ESTEROIDES», una señora llevándose una cápsula a la boca en un spray). Lo que la referencia
no arregla hay que nombrarlo.

## 5 · Premium = profundidad, no «minimal»

Corrección del usuario (30-ago, «sigue estando muy plano»). Siete cosas que se piden una por una:
textura y viñeta en el fondo · tarjetas con textura y sombra proyectada · **el producto rompiendo
el marco** de su panel · elementos en **bokeh** en el primer plano · luz de estudio con brillo en
el vidrio, sombra de contacto y reflejo · **ticks y sellos en círculos rellenos** · tipografía
pesada y apretada. Pedir «moderno, minimal, mucho aire» da una infografía plana. Y el ingrediente
va **de acento en una esquina, o nada** («menos flores, más cosas modernas»).

Constante real de producto (`_spec.py`):
> High-end product photograph with real depth: textured surfaces, soft directional window light, natural shadow under every object, shallow depth of field with gentle bokeh. Warm wood, stone and deep burgundy palette. No text anywhere except the pouch label.

## 6 · Personas

- «Mujer de sesenta» sale de 40: nombrar canas, arrugas, poros. Real: `natural skin texture with visible age lines and pores`.
- Persona del país dictada objeto por objeto (casa mexicana: herrería, loseta, garrafón, mantel
  de plástico, Virgen). Con la ref gringa como composición, calca la casa beige.
- Una sola mano con el producto (la otra sostiene el teléfono) y diga **quién toma la foto**.
- Para UK/FR con fotos latinas de origen: «the person/hands must be WHITE/Caucasian, fair skin, European».
- La misma cara no puede llevar dos nombres en la misma tienda; la autora del advertorial =
  la misma cara del video (se pasa como referencia).

## 7 · Edición en vez de re-tirar

Cuando la pieza está bien salvo una cosa, se **edita** con la pieza como referencia 1. Real
(`scripts/advertorial/_pack3.py`, pasar de 2 a 3 bolsas):
> Edit image 1: keep EXACTLY the same scene, background, surface, light, camera angle, the cut black garlic bulb and the loose amber softgels, but show THREE identical product pouches standing side by side instead of two ... Every pouch is the exact pouch from image 2 ... No people, no hands, no extra text, no price tags.

Si un carácter sobrevive a dos pasadas, se para de gastar y se arregla **en píxeles**
(`envase-y-packaging.md` § trasplante de glifos).

## 8 · Protocolo de iteración

Tirar 3-4 y elegir en piezas «hero»; 1-2 en plantillas de texto. Si ninguna sirve, cambiar **un
bloque a la vez** (texto roto → reforzar producto/negativos o bajar texto; composición → otro
estilo o posiciones dictadas; mensaje → acortar). Guardar el prompt que funcionó junto al estilo.
Detalle en `anexos/SISTEMA_PROMPTS_MAESTROS_MARCA3.md` §4.

## 9 · Qué modelo para qué (medido)

- Letra chica legible y etiqueta fiel en foto realista: **gpt_image** (Codex o Higgsfield `gpt_image_2`).
  Nano inventa la letra chica del envase pequeño o ladeado.
- Infografía con texto libre, escenas, mecanismo, Pixar, volumen: **nano-banana** en kie.
- UGC: nano-banana a 1K (más real que 2K y que Pro); en personas con envase en mano ganó
  `gpt_image_2` en Higgsfield (28-oct). Ver `fotos-realistas.md`.
- Traducción de piezas con texto: **solo gpt_image** (nano deja títulos sin traducir).
