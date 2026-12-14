# -*- coding: utf-8 -*-
"""Imágenes NUEVAS del advertorial puente del #72 «monos» (20-oct). Regla del usuario: nada reusado de adv-monos ni de
adv-pared. Dos estilos que no se mezclan: el MONO en el mismo dibujo del video (referencias = cuadros del video en ref/fr)
y FOTOS reales nuevas para la gente (autor, cansancio, familia, UGC del collage, avatares de comentarios) y el producto.
Bolsa = la de siempre en INGLÉS (ref 'pouch'). Todo con nano-banana-2-1 en kie."""

POUCH = ("The Marca1 stand-up pouch from the reference image: white top fading to deep burgundy at the bottom, light "
         "pink garlic line drawings; 'Marca1' logo, big burgundy title 'Odorless Aged Garlic Extract', burgundy pill "
         "'7500mg Equivalent', small notes 'Natural Daily Immune Support', '24-Month Aged Fermentation Process', "
         "'Cardiovascular Health Support', white strip with 'Gluten Free | GMO Free | LAB Tested | High Potency', bottom "
         "line 'Dietary Supplement • 30 SOFTGELS'. Reproduce the pouch label EXACTLY as in the reference image, do not "
         "rewrite or translate any label text. Real pouch size, about 15 x 22 cm.")
POUCH_USADA = ("The pouch is the Marca1 pouch from the reference image (white top fading to burgundy, 'Marca1' logo, "
               "'Odorless Aged Garlic Extract'), already opened and used: top zipper open and slightly folded, a little "
               "wrinkled, real size about 15 x 22 cm, label readable but not perfectly facing the camera. Reproduce the "
               "label text exactly as the reference, do not rewrite it. ")
CARTOON = ("Same 2D cartoon style as the reference frames from the video: thick dark outlines, flat warm colours with soft "
           "shading, expressive big eyes, simple clean backgrounds. ")
FIN = ("Normal tidy Mexican home or place, nothing staged. Low quality smartphone snapshot, not professional, not styled, "
       "not staged, no studio light, no bokeh. No text anywhere except the pouch label. It must look like a real photo a "
       "customer sent on WhatsApp, not an advertisement.")
REAL = ('Looks like a real unedited smartphone photo: natural exposure, true-to-life muted colors, real shadows, mild noise, '
        'no HDR, no glow, no beauty retouching, no oversaturation, not glossy.')
DOC = ("Candid documentary photograph shot on a consumer phone camera, available natural light, slightly imperfect framing, "
       "real lived-in middle-class Mexican home. Must not look like an advertisement or stock photography. " + REAL)
PRODUCTO = ("High-end product photograph with real depth: textured surfaces, low warm directional light, natural shadow under "
            "every object, shallow depth of field with gentle bokeh. No text anywhere except the pouch label.")
AVATAR = ("Facebook profile picture: a casual phone selfie or a photo a relative took, square crop, face and shoulders, "
          "looking straight at the camera with a natural expression, real skin texture, age lines and pores, clean and well "
          "dressed. " + REAL + " No text, no product.")

PIEZAS = {
 # ---- el mono, en el dibujo del video ----
 'hero': dict(ratio='4:3', res='2K', refs=['f157', 'f151', 'f3'], prompt=(
  CARTOON + "Inside a dark, quiet underground cellar with stone walls and wooden shelves full of dark glass jars of aged "
  "black garlic, lit by warm wall lanterns. On the right, the wise strong monkey from the second reference (straw hat, "
  "fit muscular body, calm confident smile) holds out an open glass jar full of glossy black garlic bulbs. On the left, the "
  "tired older monkey from the third reference (same straw hat, gray beard, belly, worried face) leans in, eyes wide with "
  "surprise and hope, one hand reaching toward the jar. Warm golden glow coming from the jar. No text, no letters, no "
  "numbers, no subtitles anywhere.")),
 'arteria': dict(ratio='16:9', res='2K', refs=['f37'], prompt=(
  CARTOON + "Light gray-white background. Two arteries drawn side by side, each cut open lengthwise to show the inside, "
  "same drawing style as the reference. LEFT: young healthy artery, smooth thin pink-red wall, wide open channel, red "
  "blood cells flowing freely. RIGHT: old clogged artery, thick wall covered by lumpy yellow cholesterol plaque with gray "
  "jagged calcium crystals stuck in it, channel narrowed to a small gap, red blood cells jammed behind the blockage. "
  "Under the left artery one small clean dark label 'Arteria joven'; under the right artery one small clean dark label "
  "'Arteria tapada'. Those two labels are the only text.")),
 # ---- fotos de gente ----
 'autor': dict(ratio='1:1', res='1K', refs=[], prompt=(
  "Portrait of a retired Mexican internal medicine doctor about 71: white hair neatly combed, short white beard, reading "
  "glasses hanging on his shirt, light blue button shirt with a gray cardigan, no lab coat. He sits in the study of his "
  "home, bookshelves full of old medical books and framed diplomas behind him, a window with afternoon light. He looks "
  "straight at the camera, serious but kind, slight knowing smile. Face in the upper middle of the frame. " + DOC)),
 'cansancio': dict(ratio='4:3', res='1K', refs=[], prompt=(
  "After a Sunday family lunch at a Mexican dining table: a Mexican man about 56, gray temples, a bit of belly, plain "
  "polo shirt, has fallen asleep sitting at the table, head tilted, arms crossed, looking exhausted. In front of him a "
  "half-finished plate and a cup of coffee gone cold, and a digital blood pressure monitor with its cuff lying on the "
  "table. In the soft-focus background his family keeps talking and laughing, one teenager glancing at him. Afternoon "
  "light through a window, flowered tablecloth. " + DOC)),
 'familia': dict(ratio='1:1', res='1K', refs=['pouch'], prompt=(
  "Blurry iPhone photo, slightly tilted, taken by his daughter in the backyard on a sunny afternoon. A Mexican man about "
  "60, gray hair and gray mustache, clean short-sleeve shirt, laughing with his mouth open while carrying his grandson "
  "(about 5) on his shoulders, full of energy. On a plastic patio table in the corner of the frame, slightly out of focus, "
  "stands the pouch next to a glass of water. " + POUCH_USADA + FIN)),
 # ---- producto ----
 'bodega': dict(ratio='16:9', res='2K', refs=['pouch'], prompt=(
  "Wide product photograph in a real underground aging cellar: rough stone walls, old wooden shelves full of dark amber "
  "glass jars of aged black garlic fading into darkness in the background. In front, on an old wooden barrel lid: " + POUCH +
  " The pouch stands upright front-facing on the right third; on the left an aged BLACK garlic bulb cut in half showing "
  "glossy jet-black soft cloves, a few loose black cloves and a small clay dish with golden amber softgel capsules. One "
  "warm lantern light from the left, deep shadows. " + PRODUCTO)),
 'pack': dict(ratio='1:1', res='2K', refs=['pouch'], prompt=(
  "Two identical pouches standing side by side with a small gap between them, NOT overlapping, both completely visible "
  "from edge to edge, front-facing, on a dark rustic wooden table. " + POUCH + " Both labels fully visible and sharp. In "
  "front of them one aged black garlic bulb cut in half and a few golden amber softgel capsules. Behind them, out of "
  "focus, dark shelves with glass jars like a cellar, warm low light. " + PRODUCTO)),
 # ---- 6 UGC del collage: hombres (los que compran), una esposa; UN error de cámara distinto cada una ----
 'ugc1': dict(ratio='3:4', res='1K', refs=['pouch'], prompt=(
  "Blurry iPhone photo with tilted framing, his wife took it quickly. A Mexican man about 63, bald with a neat gray "
  "mustache, clean guayabera shirt, natural skin with age lines, standing at the door of his house with a bougainvillea "
  "behind. He holds the pouch at chest height with one hand and smiles proudly. " + POUCH_USADA + FIN)),
 'ugc2': dict(ratio='3:4', res='1K', refs=['pouch'], prompt=(
  "Photo taken too close with the phone flash on at night, harsh white reflection on the pouch. A Mexican man about 57, "
  "black hair with gray, thick eyebrows, clean dark t-shirt, sitting on a sofa in his living room with the TV on in the "
  "background, holding the pouch up next to his face with a half smile. Looks like his son took it. " + POUCH_USADA + FIN)),
 'ugc3': dict(ratio='3:4', res='1K', refs=['pouch'], prompt=(
  "Slightly out of focus selfie taken by the man himself, arm extended, awkward low angle. A Mexican man about 54, "
  "construction foreman, clean work shirt with reflective stripes, hard hat in his other hand, standing at a building "
  "site with rebar and a cement mixer behind. The pouch is held close to the lens, partly cut off by the frame edge. "
  + POUCH_USADA + FIN)),
 'ugc4': dict(ratio='3:4', res='1K', refs=['pouch'], prompt=(
  "Photo taken from too far, he looks small, harsh fluorescent light of a small auto repair shop with tools on the "
  "wall. A Mexican mechanic about 61, gray hair, clean navy work shirt, wiping his hands with a rag, the pouch on the "
  "workbench next to his coffee. He smiles at the camera. Looks like a coworker took it. " + POUCH_USADA + FIN)),
 'ugc5': dict(ratio='3:4', res='1K', refs=['pouch'], prompt=(
  "Slight motion blur from a shaky hand, off-center. A Mexican woman about 58, short dyed brown hair, clean blouse, in "
  "her kitchen, holding the pouch and pointing with her other hand at her husband (about 62, gray mustache) who sits at "
  "the table behind her laughing. Looks like their daughter took it. " + POUCH_USADA + FIN)),
 'ugc6': dict(ratio='3:4', res='1K', refs=['pouch'], prompt=(
  "Backlit photo against the afternoon sun, his face slightly dark, crooked angle. A Mexican man about 67 with white "
  "hair, glasses and a cap, clean polo shirt, standing next to his bicycle on a dirt road in a small town, holding the "
  "pouch with one hand and smiling. Looks like his grandson took it. " + POUCH_USADA + FIN)),
 # ---- avatares de los comentarios (6 personas; Raúl comenta dos veces) ----
 'av1': dict(ratio='1:1', res='1K', refs=[], prompt="A Mexican man about 58, short gray hair, mustache, polo shirt, selfie inside his car. " + AVATAR),
 'av2': dict(ratio='1:1', res='1K', refs=[], prompt="A Mexican woman about 55, shoulder-length dark hair with highlights, light makeup, blouse, photo in a garden with plants. " + AVATAR),
 'av3': dict(ratio='1:1', res='1K', refs=[], prompt="A Mexican man about 62, bald, white goatee, checked shirt, photo at a family party with papel picado blurred behind. " + AVATAR),
 'av4': dict(ratio='1:1', res='1K', refs=[], prompt="A Mexican man about 60, salt-and-pepper hair, glasses, plain shirt, selfie at the beach with the sea behind. " + AVATAR),
 'av5': dict(ratio='1:1', res='1K', refs=[], prompt="A Mexican man about 54, dark hair with gray, serious skeptical face, baseball cap, selfie in front of a taco stand at night. " + AVATAR),
 'av6': dict(ratio='1:1', res='1K', refs=[], prompt="A Mexican man about 66, white hair, white mustache, straw sombrero, photo in a town plaza with a kiosk behind. " + AVATAR),
}

# v2 20-oct (usuario: «nada de monos»): hero y arteria sin el dibujo del video
PIEZAS['hero'] = dict(ratio='4:3', res='2K', refs=[], prompt=(
 "Night, a dim Mexican bedroom lit only by a bedside lamp. A Mexican man about 57, gray temples, a bit of belly, plain "
 "white undershirt and pajama pants, sits on the edge of the bed with his back half turned to his wife, elbows on his "
 "knees, rubbing his cold hands together, staring at the floor, tired and worried. Behind him, out of focus, his wife "
 "(about 54) lies on her side facing away under the blanket, awake, eyes open, quiet. On the nightstand next to him: a "
 "digital blood pressure monitor showing SYS 152 and DIA 95, a weekly pill organizer and a glass of water. Heavy, intimate, "
 "honest mood, nothing sexual shown, both fully dressed. " + DOC))
PIEZAS['arteria'] = dict(ratio='16:9', res='2K', refs=[], prompt=(
 "Realistic medical 3D illustration on a clean light gray background, like a premium health magazine. Two human arteries "
 "side by side, each cut open lengthwise to show the inside. LEFT: healthy artery, smooth glossy pink-red elastic wall, "
 "wide open channel, red blood cells flowing freely. RIGHT: clogged artery, thick wall covered with lumpy yellow "
 "cholesterol plaque and hard white calcium deposits, channel narrowed to a small gap, red blood cells piled up behind the "
 "blockage. Under the left artery one small clean dark label 'Arteria sana'; under the right artery one small clean dark "
 "label 'Arteria tapada'. Those two labels are the only text. Natural, slightly muted colors, soft studio light, no neon, "
 "no glow, no cartoon."))
