# -*- coding: utf-8 -*-
"""Imágenes del advertorial «la pared» en formato AR (18-oct). Una por cada hueco del calco argentino:
hero (va animado), doctora, arteria, aparato, cliente con la bolsa, ajo, 6 UGC para el collage, pack 1+1.
Bolsa = la de siempre en INGLÉS (ref-pouch). Doctora = la MISMA del video #101 (ref-doctora).
motor: gpt25 (gpt-image-2-5-flare en kie) para ilustración y documental · nb2 (nano-banana-2-1) para lo que lleva bolsa."""

POUCH = ("The Marca1 stand-up pouch from the reference image: white top fading to deep burgundy at the bottom, light "
         "pink garlic line drawings; 'Marca1' logo, big burgundy title 'Odorless Aged Garlic Extract', burgundy pill "
         "'7500mg Equivalent', small notes 'Natural Daily Immune Support', '24-Month Aged Fermentation Process', "
         "'Cardiovascular Health Support', white strip with 'Gluten Free | GMO Free | LAB Tested | High Potency', bottom "
         "line 'Dietary Supplement • 30 SOFTGELS'. Reproduce the pouch label EXACTLY as in the reference image, do not "
         "rewrite or translate any label text. Real pouch size, about 15 x 22 cm.")

UGC = ("Blurry iPhone photo, slightly off-center framing, taken by a family member with available natural light only, no "
       "flash. Real lived-in Mexican home or place. Mexican person with real skin texture, wrinkles and gray hair that "
       "match the age, clean and well dressed. Looks straight at the camera with a natural relaxed smile, holding the pouch "
       "with ONE hand at chest height, label facing the camera. Low quality smartphone snapshot, not professional, not "
       "styled, not staged. No text anywhere except the pouch label.")

DOC = ("Candid documentary photograph shot on a consumer phone camera, available natural light, slightly imperfect framing, "
       "muted realistic colour, no colour grading, real lived-in Mexican home. Must not look like an advertisement or stock "
       "photography.")

PRODUCTO = ("High-end product photograph with real depth: textured surfaces, soft directional window light, natural shadow "
            "under every object, shallow depth of field with gentle bokeh. Warm wood, stone and deep burgundy palette. No "
            "text anywhere except the pouch label.")

P = ['ref-pouch']

POUCH_USADA = ("The pouch is the Marca1 pouch from the reference image (white top fading to burgundy, 'Marca1' logo, "
               "'Odorless Aged Garlic Extract'), already opened and used: the top zipper is open and slightly folded, "
               "the pouch is a little wrinkled and soft, not new, real size about 15 x 22 cm, label readable but not "
               "perfectly facing the camera. Reproduce the label text exactly as the reference, do not rewrite it. ")
FIN = ("Normal tidy Mexican home or place, nothing staged. Low quality smartphone snapshot, not professional, not styled, "
       "not staged, no studio light, no bokeh. No text anywhere except the pouch label. It must look like a real photo a "
       "customer sent on WhatsApp, not an advertisement.")

PIEZAS = {
 # hero: ilustración partida villano/héroe como la argentina (después se anima con Grok)
 'hero': dict(motor='nb2', ratio='4:3', res='2K', refs=[], prompt=(
  "Split-screen editorial health illustration, semi-realistic digital painting, divided vertically in the exact middle. "
  "LEFT HALF, background in deep crimson and dark red tones: a Mexican man about 62 with gray hair and a gray mustache, "
  "sitting, tired and stressed, rubbing the back of his neck. Floating beside him, two round magnifying-glass circles "
  "show a close-up of a stiff blood vessel with a thick, rigid, yellowish wall. "
  "RIGHT HALF, background in warm golden light: the SAME man standing tall, relaxed and smiling, healthy colour in his face, "
  "with soft glowing golden lines along his arms like a gentle energy flow. Floating beside him, two round magnifying-glass "
  "circles show a close-up of a healthy flexible blood vessel with a smooth glossy red wall and red cells flowing freely. "
  "Same light blue short-sleeve button shirt on both sides. Cinematic, warm, hopeful, high detail. No text, no letters, "
  "no numbers anywhere.")),
 # autora: la doctora del video, en su consultorio, para el avatar redondo
 'doctora': dict(motor='gpt25', ratio='1:1', res='2K', refs=['advar-ref-doctora'], prompt=(
  "The SAME woman doctor from the reference image (same face, same vitiligo patches on her face and hands, same gray-"
  "streaked hair, same age about 55), wearing the same white coat over navy scrubs with a stethoscope. Portrait photo, "
  "she sits at her desk in her Mexican cardiology office, hands folded on the desk, looking straight at the camera with a "
  "calm, confident, warm expression. Behind her: anatomical heart poster, framed diplomas, bookshelf, window light. Her "
  "face is in the upper middle of the frame and fully visible. Natural photo, real skin texture, no text.")),
 # «la pared»: ilustración médica, va donde la argentina tenía el sistema linfático
 'arteria': dict(motor='gpt25', ratio='16:9', res='2K', refs=['advar-ref-arteria-elastica', 'advar-ref-arteria-dura'], prompt=(
  "Medical 3D illustration on a dark navy blue background, two arteries side by side, each cut open lengthwise to show "
  "its wall. LEFT artery: healthy, thin smooth glossy red elastic wall, wide open, red blood cells flowing freely, like the "
  "first reference image. RIGHT artery: stiff, thick rigid wall with yellowish hardened cracked layers, narrower channel, "
  "blood cells crowding, like the second reference image. Under the left artery a small clean white label 'Pared "
  "elástica', under the right artery a small clean white label 'Pared dura'. Those two labels are the only text. Clean, "
  "premium, scientific, high detail.")),
 # el aparato que no baja, va donde la argentina tenía el espejo
 'aparato': dict(motor='gpt25', ratio='4:3', res='2K', refs=['advar-ref-aparato'], prompt=(
  "A Mexican man about 63 with gray hair and mustache, in a plain white undershirt, sitting on the edge of his bed early "
  "in the morning, a digital blood pressure cuff on his left arm. He looks at the monitor on the bedside table with a "
  "tired, frustrated face, the other hand rubbing the back of his neck. The monitor screen reads SYS 158 and DIA 96, "
  "clearly legible, like the device in the reference image. Next to it a weekly pill organizer and a glass of water. "
  "Cool dawn window light, wrinkled bedsheets, rosary on the wall. Seen from slightly behind his shoulder so we see both "
  "his face in profile and the monitor. " + DOC)),
 # cliente con la bolsa (la argentina: mujer con el frasco), hombre porque compran ellos
 'cliente': dict(motor='nb2', ratio='1:1', res='1K', refs=P, prompt=(
  "Blurry iPhone photo, slightly tilted, taken in the morning by his wife across the kitchen table, harsh light from the "
  "window overexposes part of the table. A Mexican man about 64, gray hair neatly combed, gray mustache, clean checked "
  "short-sleeve shirt, natural skin texture with age lines and pores, sitting at his kitchen table having breakfast. He "
  "holds the pouch casually in one hand resting on the table and looks at the camera with a small natural smile, "
  "mid-conversation. On the table: a clay mug of café de olla, a half-eaten concha on a plate, a digital blood pressure "
  "monitor with its cuff tangled, a newspaper. " + POUCH_USADA + FIN)),
 # el ajo (la argentina: frasco con hierbas)
 'ajo': dict(motor='nb2', ratio='16:9', res='2K', refs=P + ['advar-ref-ajo-negro'], prompt=(
  "Wide product photograph on a rustic dark wooden table. " + POUCH + " The pouch stands upright, front-facing, on the right "
  "third. On the left and center: a shallow Japanese bamboo tray with aged BLACK garlic bulbs like the second reference "
  "image, one bulb cut in half showing glossy jet-black soft cloves; one fresh white garlic bulb for contrast; a few loose "
  "black cloves; a small ceramic dish with golden amber softgel capsules. Soft window light from the left. " + PRODUCTO)),
 # pack 1+1 (la argentina: 3 frascos)
 'pack': dict(motor='nb2', ratio='1:1', res='2K', refs=P, prompt=(
  "Two identical pouches standing side by side with a small gap between them, NOT overlapping, both completely visible from edge to edge, front-facing, on a light travertine stone pedestal. "
  + POUCH + " Both labels fully visible and sharp. At their base: one aged black garlic bulb cut in half and a few golden "
  "amber softgel capsules. Warm cream background with soft shadow. " + PRODUCTO)),
 # 6 UGC para el collage (18-oct v2: guía de reviews realistas; persona limpia + foto mal tomada, UN error de cámara distinto c/u)
 'ugc1': dict(motor='nb2', ratio='3:4', res='1K', refs=P, prompt=(
  "Blurry iPhone photo with tilted framing, looks like his wife took it quickly without checking. A Mexican man about "
  "66, bald with a neat white mustache, clean short-sleeve polo shirt, natural skin texture with visible age lines and "
  "pores, standing in his tiled patio with potted plants and a plastic chair. He holds the pouch loosely at his side at "
  "waist height, a bit tilted, half turned to the camera, smiling naturally. " + POUCH_USADA + FIN)),
 'ugc2': dict(motor='nb2', ratio='3:4', res='1K', refs=P, prompt=(
  "Photo taken at night with the phone flash on, the flash creates a harsh white reflection on the pouch and flat light "
  "on her face, looks like her grandson took it. A Mexican woman about 61, short gray hair neatly styled, light makeup, "
  "clean floral blouse, sitting on her living room sofa with a crocheted blanket and family photos on the wall behind. "
  "She holds the pouch on her lap with both hands and smiles. " + POUCH_USADA + FIN)),
 'ugc3': dict(motor='nb2', ratio='3:4', res='1K', refs=P, prompt=(
  "Slightly out of focus selfie taken by the man himself with his arm extended, the camera focused on the background "
  "instead of him, awkward low angle from below the chin. A Mexican man about 58 with salt-and-pepper hair, clean work "
  "shirt, sitting in the driver seat of his old pickup truck, daylight through the windshield. He holds the pouch next to "
  "his face, partly cut off by the edge of the frame. " + POUCH_USADA + FIN)),
 'ugc4': dict(motor='nb2', ratio='3:4', res='1K', refs=P, prompt=(
  "Photo taken too far away so he looks small with empty space above him, harsh fluorescent overhead light of a small "
  "neighborhood grocery store (abarrotes) with crowded shelves of chips and sodas. A Mexican man about 70 with silver "
  "hair, deep wrinkles, clean button shirt, standing behind his counter, holding up the pouch with one hand, kind "
  "neutral expression. Looks like his daughter took it with her phone. " + POUCH_USADA + FIN)),
 'ugc5': dict(motor='nb2', ratio='3:4', res='1K', refs=P, prompt=(
  "Slight motion blur from a shaky hand, off-center composition, harsh yellow ceiling light in a small Mexican kitchen. "
  "A Mexican woman about 57, long dark hair with gray roots tied back neatly, clean cardigan, standing next to the stove "
  "with a clay pot. The pouch sits open on the counter next to a glass of water and a small plate with two golden "
  "softgels, she points at it and laughs at the camera. Looks like her husband took it. " + POUCH_USADA + FIN)),
 'ugc6': dict(motor='nb2', ratio='3:4', res='1K', refs=P, prompt=(
  "Backlit photo against the afternoon sun that overexposes the sky and leaves his face a bit dark, crooked angle. A "
  "Mexican man about 62 with gray hair and glasses, clean sweater, sitting on an iron bench in a town plaza with trees "
  "behind him. He holds the pouch on his knee and smiles shyly. Looks like his son took it. " + POUCH_USADA + FIN)),
}
