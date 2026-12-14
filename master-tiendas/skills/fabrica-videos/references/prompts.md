# Prompts: keyframes, UGC y movimiento

Contenido: 1 · Reglas de todo prompt de imagen · 2 · Fichas · 3 · Keyframes por tipo de plano · 4 · UGC realista ·
5 · Movimiento con Grok · 6 · Wan (drama de dos) · 7 · Revisión de clips

Casi toda la calidad está aquí, no en el modelo. Cada regla salió de una corrección del usuario.

## 1 · Reglas de todo prompt de imagen

- Empieza con «Follow this image specification exactly:» y luego «Follow this exact scene.» (kf.py lo pone).
- En inglés. La línea en español solo va en el prompt de Grok cuando el personaje habla.
- **Dicta lo que va, no lo que no va.** «Prohibir un hueco no lo vacía.» Enumera objetos uno por uno con su estado.
- Una instrucción en MAYÚSCULAS con dos puntos a veces se IMPRIME en la imagen. Nada de «CTA», «headline», «button» ni
  listas de palabras de ejemplo: el modelo las escribe.
- Cuadro de la referencia como composición: «Use the first reference image ONLY for the composition, camera angle, framing
  and kind of subject; redraw everything new and do not copy any text, logo or product from it.» **Nunca** en planos de
  producto (trae el frasco de ellos) ni en UGC (calca la casa gringa).
- Planos sin personas: «There are NO people, no face, no hands entering the frame» (Grok metió una cara en un plano vacío).
- Nunca «camera on a tripod»: dibuja el trípode. Nada de cámaras ni celulares dibujados en cuadro.
- Personas mayores: canas y arrugas EXPLÍCITAS (si no, «una de 60» sale de 40). Nombra la nacionalidad (Mexican, Chilean).
- «Panza hinchada» sale embarazada aunque digas «NOT pregnant» → usar el POV del jean que no cierra.

## 2 · Fichas de personaje

Una imagen limpia por personaje (cuerpo entero o pecho arriba, fondo liso) que se pasa como referencia en TODAS sus
escenas: así la cara es la misma en todo el video.
- No pongas «tired eyes» ni emociones en la ficha: sale triste en todas las tomas. La expresión se pide por escena.
- En las escenas di «this same man / the character from the second reference image» y describe SOLO la escena. Si repites
  rasgos («pelo mojado oscuro») los cambia.
- Mascota de producto: la mascota ES el envase (lentes, guantes, piernitas) con la etiqueta intacta. El villano NO lleva
  etiqueta ni texto.

## 3 · Keyframes por tipo de plano

| plano | modelo | cómo |
|---|---|---|
| Pixar / plastilina / 3D médico / documental | nano-banana-2-1 1K | ficha + cuadro de la ref como composición |
| con el envase en cuadro | nano-banana-2-1 **2K** | ficha + foto real del envase; «label reproduced EXACTLY … do not translate» |
| UGC / persona real | gpt_image_2 en Higgsfield si hay; si no, GPT 2.5 en kie (`kf.py --modelo gpt`) | receta del §4 |

- Envase junto a un personaje Pixar: «WIDE SHOT … the pouch takes about one third of the image height». Si no, tapa todo.
- Nada encima del envase: Grok lo funde y le sale un «pico» o una tapa.
- **La toma con producto es una EDICIÓN de la toma sin producto** (misma imagen como referencia + «now he holds the pouch…»),
  no una generación nueva: así el fondo no cambia entre planos.
- Set maestro para videos en un mismo lugar (consultorio): primero la foto del lugar VACÍO con sus zonas descritas, después
  todas las tomas con `refs=[personaje, set]` diciendo dónde está la cámara y qué se ve al fondo.
- Revisa tú antes de mostrar: caras iguales entre planos · etiqueta con zoom (texto exacto) · nada de texto inventado en el
  fondo · manos con 5 dedos · lo que dice la LÍNEA, se ve.

## 4 · UGC realista (lección del 28-oct: «los UGC siguen estando muy falsos»)

Lo falso venía de seis errores de prompt:
1. **Casa del país dictada objeto por objeto** (México clase media de Guadalajara): herrería en las ventanas, piso de loseta,
   garrafón en su base, mantel de plástico floreado, la Virgen de Guadalupe, escalera de concreto con loseta terracota y
   barandal de fierro, azotea con tinaco. Nunca el cuadro de una ref gringa como composición.
2. **Quién graba**, variando: selfie con el antebrazo entrando por abajo · selfie con el brazo fuera de cuadro · «filmed
   casually by his wife on her phone from a few meters away, he is not posing». Brazo visible en máx. ~4 de 16 planos.
3. **Expresión chica:** «small relieved half-smile», «calm, eyes half closed». Nada de «surprised», «full of energy».
4. **Estilo en positivo:** «real frame from a video recorded on an ordinary Android phone, not a photo shoot and not an AI
   image. Only the light that is really there, a little uneven, window highlights slightly blown out. Phone wide-angle lens
   with slight edge distortion, a touch of softness and light compression noise in the shadows. Real skin with pores, uneven
   tone and shine on the forehead, no retouching. Ordinary careless framing, horizon slightly tilted. Muted true colors, no
   color grading. Must not look like an advertisement or stock footage.»
5. **Producto en UNA mano**, a tamaño real (~altura de la cara), inclinado, dedos sobre un borde, «No capsules, no pills».
   Cada toma en un lugar distinto (cocina, patio, carro).
6. **La escena muestra la LÍNEA:** «la nuca» = mano en la nuca al despertar; «subes la escalera» = arriba de la escalera con
   la mano en el barandal; «el aparato marca menos» = baumanómetro en la mesa de la cocina.

## 5 · Movimiento con Grok (jobs.py)

**Toma hablada:** `<ACCIÓN> <VOZ fija> It says in Mexican Spanish: "<línea>" Only the character speaks. Normal talking
speed. No background music. No captions. No text on screen.`
- Descriptor de voz FIJO de 12-20 palabras, idéntico en todas las tomas.
- Duración = palabras/2,6 + 1,3 s (6-15). Si sobra, Grok repite la frase; el montaje corta 0,3 s tras la última palabra.
  Si la línea no cabe en 15 s, partirla en dos planos.
- Villano: «talks directly to the camera with clear lip movement, sly mocking grins and small hand gestures. Any human in
  the scene moves only slightly and keeps his mouth closed. The camera stays still.»
- Envase que habla: «its label stays flat, readable and unchanged; flat-topped pouch, ONE small mouth; it does NOT open».

**Clip mudo 3D / producto / campo:** acción CLARA y continua (las moléculas fluyen, la placa se afloja, push-in decidido).
Nada de «subtle», «gentle». Personas que no hablan: «mouth closed, no yawn, no smoke, no breath».

**UGC / personas:** UNA acción cotidiana chica a velocidad real («He slowly rubs the back of his neck once and lowers his
hand, then gives a small relieved smile») + cierre fijo: «Real-life speed, small natural movements, one simple everyday
action only. Handheld phone footage with slight natural shake and a small auto-exposure shift. The person stays in the same
place. Mouth closed, nobody talks, no dialogue, no music. No new people or objects appear. No text on screen.»
NUNCA «clear continuous motion, not subtle» en UGC: Grok sobreactúa. Nada de caminar: la actuación va en la cara.

**Producto:** «holds the bag, does NOT open it, NO capsules visible, the bag stays in his right hand the entire shot».
Si se abre, el modelo inventa el interior. Una acción con producto va en su PROPIA toma.

**B-roll:** pedirlo 1 s más largo que su plano (mínimo 6 s). Nunca más corto: nunca se congela un cuadro.

## 6 · Wan 3.0 (drama de dos personas con diálogo) — `wan3.mjs`

`node <skill>/scripts/wan3.mjs job.json` con `{out, input:{prompt, first_frame_url | reference_image_urls, duration,
resolution:"480P", aspect_ratio:"9:16", audio:true}}` (las rutas locales se suben solas).
- UNA escena = un lugar y dos personas, bloqueo y miradas dictadas, todo en diálogos de a dos.
- Audio limpio en el prompt: «clean studio-quality dialogue, lavalier, no hiss, no static, no room tone, silence between
  the lines». Nunca pedir ruido de fondo. Después, aislador de voz de ElevenLabs.
- Wan inventa una voz nueva por toma → aislador → Scribe para cortar por hablante → STS de cada frase a una voz FIJA.
- Al montar, no cortar a menos de 0,5 s de un corte interno del clip (si no, «imágenes que se mezclan»).

## 7 · Revisión de cada clip antes de montar

`python <skill>/scripts/tiras.py tomas/ --fps 2` y MIRAR las hojas:
caras que cambian, objetos o gente que aparece, fundidos dentro de la toma, envase deformado, escena que salta de lugar,
clip horizontal. Lo malo va a `tomas/_malas/` o `tomas/_vN/`; nunca se borra. Se muestra todo al usuario y se regenera
solo lo que él apruebe rehacer.
