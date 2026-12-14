# -*- coding: utf-8 -*-
"""plan.py — LA fuente de verdad de un video. Copiar este archivo a la carpeta del video como plan.py y cambiarlo.
Todos los scripts (kf.py, jobs.py, tiempos.py, narrador.py, final.py, revision_keyframes.py) leen de aquí:
si cambias una línea o una escena, cambias solo esto y rehaces ESE plano.

Ejemplo real recortado: VT_LOSARTAN_VILLANO_MX (Marca1 #139, 27-oct-2026), calco de VitalUrge «Soy el alopurinol»:
Pixar de plastilina, 24 planos, una sola voz. P01-P12 habla el villano (la pastilla), P13-P24 el héroe (el pouch).
Un plano de la referencia = una fila de ESCENAS, en el mismo orden y con la misma duración aproximada."""

# --- estilo y personajes (en inglés: los modelos de imagen y video entienden mejor) --------------------------
ESTILO = ("3D animated feature film still in the style of a Pixar movie with a soft handmade clay look: glossy stylized "
          "characters, big expressive eyes, warm cinematic lighting, rich saturated colors, shallow depth of field, highly "
          "detailed miniature environment, vertical 9:16 composition. No text, no letters, no captions anywhere except the "
          "product label when present.")

# foto REAL del envase (ruta local o URL pública). Para Marca1 es SIEMPRE el pouch en inglés «Odorless Aged Garlic Extract».
PRODUCTO = 'https://cdn.shopify.com/s/files/TIENDA/archivo.jpg'

VILLANO = ("a cartoon villain that is an orange pharmacy prescription pill bottle filled with white tablets, white cap on top, "
           "big menacing eyes with thick angry eyebrows, a wide mischievous grin with teeth, thin orange arms and legs, "
           "wearing a small open white doctor's lab coat, NO label and no text on the bottle")
HEROE = ("a cute cartoon mascot that IS the Marca1 supplement pouch: the white stand-up pouch with its label reproduced "
         "EXACTLY (English text 'Odorless Aged Garlic Extract', do not translate, do not invent text), with big friendly "
         "cartoon eyes behind round black glasses on the upper part of the pouch above the label text, a small smiling "
         "mouth, white-gloved cartoon arms and little yellow legs and shoes")
HOMBRE = ("a 55-year-old Mexican man, Pixar-style, short curly black hair graying at the temples, thick black mustache, "
          "slightly heavy build, warm brown skin, wearing a navy blue button shirt and jeans")   # sin «tired eyes»: sale triste en todo

# fichas de personaje: una imagen limpia por personaje que después va como referencia en TODAS sus escenas
# refs: 'producto' · 'ref:P04' (cuadro de la referencia) · nombre de otra ficha · ruta/URL
FICHAS = {
 'villano': dict(refs=['ref:P04'], prompt="Character sheet, full body, standing, looking at the camera with an evil grin, "
                 "plain warm studio background. Use the reference image only for the character design. The character is "
                 + VILLANO + ". " + ESTILO),
 'heroe': dict(refs=['producto'], prompt="Character sheet, full body, standing, waving at the camera with a friendly smile, "
               "plain warm studio background. The product pouch is in the reference image. The character is " + HEROE + ". " + ESTILO),
 'hombre': dict(refs=['ref:P08'], prompt="Character sheet, full body, standing, neutral expression, plain warm studio "
                "background. Use the reference image only as a style guide for the man. The character is " + HOMBRE + ". " + ESTILO),
}

# (id, quién, LÍNEA en español tal como se dice, ESCENA en inglés). Cifras y siglas FONÉTICAS en la línea
# («veinticuatro meses», «ese-alil-cisteína»); el subtítulo las devuelve a número con REEMPLAZOS en Subs.tsx.
# La escena muestra lo que dice NUESTRA línea, no lo que hacía la persona de la referencia.
ESCENAS = [
 ('P01', 'villano', "Soy el losartán.",
  "Cozy bedroom at dawn. The man lies awake in bed under a beige blanket, tired, one hand on his forehead. On the wooden "
  "floor in the foreground the villain stands holding a small prescription paper, grinning at the camera, talking."),
 ('P05', 'villano', "Solo bajo el número de tu aparato.",
  "Kitchen doorway at night. The villain in the foreground holds up a small digital blood pressure monitor with a blank "
  "screen, smirking, talking to the camera. Behind him the man stands in the doorway, worried, hand on the door frame."),
 ('P07', 'villano', "La escalera que ya no subes sin que te falte el aire,",
  "Wooden staircase inside a warm Mexican home. The man stops halfway up, gripping the banister, out of breath, his chest "
  "glowing red. The villain stands on a lower step beside him, grinning, talking to the camera."),
 ('P22', 'heroe', "Marca1 es de las pocas marcas que envejece su ajo veinticuatro meses, verificado en laboratorio. Garantía de sesenta días.",
  "Clean cool laboratory with a tall glass vessel where glossy aged black garlic cloves float in clear liquid, soft blue "
  "light. The hero mascot stands proudly in front of the vessel, talking to the camera."),
]


# --- keyframes: cómo se arma cada imagen (opcional; sin esto kf.py usa la ficha de «quien» + escena + ESTILO) ----
def kf(pid, quien, linea, escena):
    if quien == 'villano':
        refs = ['ref:' + pid, 'villano']
        txt = ('Use the first reference image ONLY for the composition, camera angle, framing and kind of setting; redraw '
               'everything new and do not copy any text, logo or product from it. The talking villain is the character from '
               'the second reference image (same design, same lab coat, no label). ')
        if 'the man' in escena.lower():
            refs.append('hombre'); txt += 'The man is the character from the third reference image (same face, same clothes). '
        return {'prompt': txt + 'Follow this exact scene. ' + escena + ' ' + ESTILO, 'refs': refs, 'res': '1K'}
    # producto en cuadro: 2K, pouch real como referencia, y CHICO (si no, tapa toda la escena)
    txt = ('The talking hero is the pouch character from the first reference image (same glasses, eyes, arms and legs); '
           'its label must match the real pouch in the second reference image EXACTLY, English text '
           "'Odorless Aged Garlic Extract', do not translate, keep the label readable and not covered. "
           'WIDE SHOT: the pouch character is SMALL, its full body only about one third of the image height, standing '
           'in the lower middle of the frame, with lots of the environment visible around and above it. ')
    return {'prompt': txt + 'Follow this exact scene. ' + escena + ' ' + ESTILO, 'refs': ['heroe', 'producto'], 'res': '2K'}


# --- animación con Grok (jobs.py) --------------------------------------------------------------------------------
HABLAN = ['villano', 'heroe']           # quiénes hablan a cámara con la voz de Grok (los demás planos van mudos)
VOZ = ("Voice: a warm, expressive middle-aged Mexican male cartoon narrator, natural Mexico City accent, clear and "
       "energetic, the same voice in every take.")            # descriptor FIJO, idéntico en todas las tomas
ACCION = {
 'villano': ("The orange pill bottle villain talks directly to the camera with clear lip movement, sly mocking grins and "
             "small hand gestures. Any human in the scene moves only slightly and naturally and keeps his mouth closed. "
             "The camera stays still."),
 'heroe': ("The pouch character talks directly to the camera with clear lip movement, friendly expressions and small "
           "gestures of its white gloved hands; its label stays flat, readable and unchanged; flat-topped pouch, ONE small "
           "mouth, it does NOT open. The camera stays still."),
}
FIJO_HABLA = "Only the cartoon character speaks. Normal talking speed. No background music. No captions. No text on screen."
# planos mudos (b-roll): MOV = {'P30': 'Slow push-in through the artery while golden molecules flow…'}, DUR_MUDO = {'P30': 7}
MOV, DUR_MUDO = {}, {}
MOV_DEFECTO = 'Clear continuous action in the scene; the camera makes a slow decisive push-in.'

# --- subtítulos y voz en off -------------------------------------------------------------------------------------
FIX_SUBS = {'Vitaliz': 'Marca1', 'Vitalice': 'Marca1', 'Vitalise': 'Marca1', 'Vitalis': 'Marca1'}   # lo que Scribe escribe mal
# SECCIONES = [('P01', 'P12'), ('P13', 'P24')]   # solo para narrador.py: párrafo (pausa natural) entre secciones
