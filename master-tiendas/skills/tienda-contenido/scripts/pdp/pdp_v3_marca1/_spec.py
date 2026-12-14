# -*- coding: utf-8 -*-
"""Fotos nuevas de la PDP v3 del ajo (14-oct). Pouch = el de siempre, en INGLÉS («Odorless Aged Garlic Extract»),
referencia vt-pdp3-ref-pouch (recorte limpio del Kaching-Bundles-oferta_2_envases). Modelo: nano-banana-2-1 en kie.
Dos estilos que NO se mezclan: UGC (foto de celular de un cliente) y PRODUCTO/DOCUMENTAL."""

POUCH = ("The Marca1 stand-up pouch from the reference image: white top fading to deep burgundy at the bottom, light "
         "pink garlic line drawings; 'Marca1' logo, big burgundy title 'Odorless Aged Garlic Extract', burgundy pill "
         "'7500mg Equivalent', small notes 'Natural Daily Immune Support', '24-Month Aged Fermentation Process', "
         "'Cardiovascular Health Support', garlic bulbs, golden softgels and parsley illustrated, white strip with "
         "'Gluten Free | GMO Free | LAB Tested | High Potency', bottom line 'Dietary Supplement • 30 SOFTGELS'. "
         "Reproduce the pouch label EXACTLY as in the reference image, do not rewrite or translate any label text. "
         "The pouch must be the same size proportion as a real 30-softgel pouch (about 15 x 22 cm).")

UGC = ("Candid photo taken on a phone by a family member, available natural light only, no flash, one small camera "
       "imperfection (slightly off-center framing or a touch of motion blur). Real lived-in Mexican home details. "
       "Mexican person with real skin texture, wrinkles and gray hair that match the age. The person looks straight at "
       "the camera with a natural smile. Low quality smartphone snapshot, not professional, not styled, not staged. "
       "No text anywhere except the pouch label. Must not look like an advertisement or stock photography.")

DOC = ("Candid documentary photograph shot on a consumer phone camera, available natural light, slightly imperfect "
       "framing, muted realistic colour, no colour grading. Real Mexican home. No text anywhere except the pouch label. "
       "Must not look like an advertisement or stock photography.")

PRODUCTO = ("High-end product photograph with real depth: textured surfaces, soft directional window light, natural "
            "shadow under every object, shallow depth of field with gentle bokeh. Rich deep burgundy and warm wood "
            "palette. No text anywhere except the pouch label, no props with writing.")

R = ['ref-pouch']          # referencia del pouch
RN = ['ref-pouch', 'FILE:VT_P3_ajo_fresco_vs_envejecido.webp']   # + cómo se ve el ajo negro

PIEZAS = {
 # ---------------- «Siente tu presión»: ajo negro + pouch (pedido del usuario)
 'hero-movil': dict(ratio='4:3', res='2K', refs=RN, prompt=(
  "Product hero. " + POUCH + " The pouch stands upright, front-facing, slightly left of center on a dark walnut wooden "
  "board. Beside it two whole aged BLACK garlic bulbs (like the black garlic in the second reference image), one cut "
  "in half showing glossy jet-black soft cloves, three loose black cloves and four golden amber softgel capsules in "
  "the foreground. Background: warm deep burgundy wall with soft light from the left. The pouch is completely inside "
  "the frame, sharp and fully legible. The bottom 12% of the image fades smoothly into solid deep burgundy #5a1a1e. "
  + PRODUCTO)),
 'hero-desk': dict(ratio='21:9', res='2K', refs=RN, prompt=(
  "Wide product banner. " + POUCH + " All objects sit in the LEFT THIRD of the frame: the pouch upright and "
  "front-facing on a dark walnut wooden board, two whole aged BLACK garlic bulbs beside it (one cut in half showing "
  "glossy jet-black cloves, like the second reference image), a few black cloves and golden amber softgels in front. "
  "The RIGHT TWO THIRDS of the frame are completely empty: a smooth deep burgundy (#5a1a1e) wall with a soft light "
  "falloff, nothing else there, reserved for text. " + PRODUCTO)),
 # ---------------- variantes MÁS POTENTES de la foto de «Siente tu presión» (pedido del usuario 14-oct)
 'hero-explosion': dict(ratio='4:3', res='2K', refs=RN, prompt=(
  "Explosive high-speed product shot. " + POUCH + " The pouch stands upright, front-facing, in the center, sharp and "
  "fully legible. Around it, frozen mid-air as if bursting outward: cracked aged BLACK garlic bulbs (like the second "
  "reference image) splitting apart, glossy jet-black cloves and golden amber softgel capsules flying in every "
  "direction, fine dark garlic skin flakes in the air. Deep burgundy backdrop with dramatic red rim light behind the "
  "pouch, wisps of burgundy smoke, strong contrast, cinematic energy and power. The bottom 12% fades into solid deep "
  "burgundy #5a1a1e. " + PRODUCTO)),
 'hero-corazon': dict(ratio='4:3', res='2K', refs=RN, prompt=(
  "Powerful product shot. " + POUCH + " The pouch stands upright, front-facing, slightly left of center on a dark "
  "polished surface, sharp and fully legible, with two cracked aged BLACK garlic bulbs at its base (like the second "
  "reference image). Behind the pouch, large and slightly out of focus, a glowing anatomical 3D human heart with its "
  "arteries lit from inside in bright red, with thin energy light lines pulsing along the arteries toward the pouch. "
  "Deep burgundy and black atmosphere, strong red back light, cinematic. The bottom 12% fades into solid deep burgundy "
  "#5a1a1e. " + PRODUCTO)),
 'hero-corazon-desk': dict(ratio='21:9', res='2K', refs=RN, prompt=(
  "Wide powerful product banner. " + POUCH + " Everything sits in the LEFT THIRD of the frame: the pouch upright, "
  "front-facing, sharp and fully legible on a dark polished surface, two cracked aged BLACK garlic bulbs at its base "
  "(like the second reference image), and a glowing anatomical 3D human heart standing BEHIND the pouch and slightly to its right, further back in depth, NEVER overlapping or covering any part of the pouch (the whole pouch label stays fully visible, including the 'High Potency' badge), with its "
  "arteries lit from inside in bright red, thin energy light lines along the arteries. The RIGHT TWO THIRDS of the "
  "frame are completely empty: a smooth deep burgundy (#5a1a1e) to near-black background with a soft red glow fading "
  "out, nothing else there, reserved for text. Cinematic, strong red back light. " + PRODUCTO)),
 'hero-lujo': dict(ratio='4:3', res='2K', refs=RN, prompt=(
  "Luxury dark product shot. " + POUCH + " The pouch stands upright, front-facing, on a slab of rough black volcanic "
  "stone, sharp and fully legible. A cracked aged BLACK garlic bulb split open beside it showing glossy jet-black "
  "cloves (like the second reference image), two black cloves and three golden amber softgels glowing in the light. "
  "Hard single key light from the upper left, deep sharp shadows, fine golden dust particles floating in the light "
  "beam, near-black burgundy background. Premium, intense, powerful. The bottom 12% fades into solid deep burgundy "
  "#5a1a1e. " + PRODUCTO)),
 'hero-resultado': dict(ratio='4:3', res='2K', refs=RN, prompt=(
  "Bold product shot. " + POUCH + " The pouch stands upright, front-facing, center-left on a dark walnut board, sharp "
  "and fully legible, surrounded by a semicircle of whole aged BLACK garlic bulbs (like the second reference image), "
  "one split open. To the right, a modern digital blood pressure monitor whose screen clearly reads 118 over 76 with a "
  "green heart icon, golden softgels in front of it. Dramatic warm side light, deep burgundy background, strong "
  "contrast, confident and powerful. The bottom 12% fades into solid deep burgundy #5a1a1e. " + PRODUCTO)),
 # ---------------- testimonios con foto (3:2), una persona por testimonio
 'testi-patricia': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Patricia, a 62-year-old Mexican woman with short curly gray hair, sitting at her dining table with an embroidered "
  "tablecloth, a digital blood pressure monitor cuff on her left arm, the monitor on the table. She holds " + POUCH +
  " up next to her face with her right hand. " + UGC)),
 'testi-marta': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Marta, a 58-year-old Mexican woman with brown hair with gray roots and reading glasses, at a breakfast table with a "
  "plate of chilaquiles and a clay mug of café de olla, holding " + POUCH + " in both hands in front of her chest. "
  + UGC)),
 'testi-roberto': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Roberto, a 63-year-old Mexican man with a white mustache and gray hair, sitting relaxed in a living-room armchair "
  "in soft morning light, holding " + POUCH + " in one hand and one golden softgel between two fingers of the other. "
  + UGC)),
 'testi-jorge': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Jorge, a 54-year-old Mexican man with salt-and-pepper hair and a short beard, wearing a polo shirt, on his patio "
  "with potted plants, holding " + POUCH + " up beside his face and a glass of water in the other hand. " + UGC)),
 # ---------------- 4 claves (1:1): las dos que faltaban
 'clave-sac': dict(ratio='1:1', res='1K', refs=[], prompt=(
  "Clean 3D medical illustration: cross-section of a human artery wall in warm red and pink tissue tones, red blood "
  "cells flowing through the lumen, and tiny golden glowing particles passing from the blood into the layers of the "
  "artery wall. Dark charcoal background, soft rim light, scientific and elegant, no text, no labels.")),
 'clave-estomago': dict(ratio='4:3', res='2K', refs=R, prompt=(
  "A 60-year-old Mexican man with gray hair at his kitchen table, happily eating a plate of spicy chilaquiles verdes "
  "with a fork, mid-laugh, a clay mug of coffee and one golden softgel next to his plate, and " + POUCH +
  " standing on the table beside the plate, clearly visible. " + DOC)),
 # ---------------- el problema (1:1): arteria rígida vs flexible
 'problema-arteria': dict(ratio='1:1', res='2K', refs=[], prompt=(
  "Split-screen 3D medical illustration on a light warm-gray background, a thin vertical white divider in the middle. "
  "LEFT HALF: a stiff, thick-walled, narrowed artery seen in cross-section, pale yellowish calcified plaque lining the "
  "wall, few blood cells squeezing through. RIGHT HALF: the same artery healthy, elastic and wide open, smooth pink "
  "wall, red blood cells flowing freely. At the bottom of each half a small rounded label pill: the left one gray with "
  "the white text 'Arteria rígida', the right one deep burgundy with the white text 'Arteria flexible'. Exactly those "
  "two labels and no other text.")),
 # ---------------- 5 razones (3:2): las que faltaban
 'razon-capsula': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Close-up of a 60-year-old man's hand holding one golden amber softgel above a glass of water on a wooden breakfast "
  "table, a plain clear plastic pill organizer with NO letters or day names on it, " + POUCH + " standing slightly out "
  "of focus behind, morning window light. " + DOC)),
 'razon-olor': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "A Mexican couple in their early 60s at the breakfast table, she leans in and gives him a kiss on the cheek while he "
  "laughs, coffee in clay mugs and pan dulce on the table, " + POUCH + " standing on the table in the foreground, "
  "clearly visible. " + DOC)),
 'razon-estomago': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "A 61-year-old Mexican woman with gray hair tied back, at her kitchen table enjoying a plate of enchiladas with red "
  "salsa, relaxed and smiling, a glass of agua de jamaica beside the plate and " + POUCH + " standing on the table "
  "next to her plate, clearly visible. " + DOC)),
 'razon-cuaderno': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Top-down view of a wooden kitchen table: a digital blood pressure monitor whose screen reads 126 over 81, an open "
  "spiral notebook with handwritten daily readings going down from 158/96 to 126/81 with the last one circled, a "
  "ballpoint pen, a clay mug of coffee, and " + POUCH + " lying beside the notebook. Morning light. " + DOC)),
 # ---------------- 24-oct: PDP alineada al ángulo arterias tapadas (hombre 50-60), sin cuaderno
 'razon-tensiometro': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Top-down view of a wooden kitchen table in morning light: a digital blood pressure monitor with its cuff, the "
  "screen clearly reads 126 over 81, a clay mug of café de olla, a few golden softgels on a small plate, and "
  + POUCH + " lying beside the monitor, label fully visible. No notebook, no paper, no pen. " + DOC)),
 'timeline-pareja': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "A Mexican couple around 58 years old sitting side by side on their living-room sofa in the afternoon, both "
  "laughing, he has gray hair and a gray mustache; " + POUCH + " stands on the coffee table in front of them, "
  "clearly visible. " + DOC)),
 'testi-ernesto': dict(ratio='3:2', res='2K', refs=R, prompt=(
  "Ernesto, a 58-year-old Mexican taxi driver with gray hair and a gray mustache, sitting in the driver's seat of "
  "his parked taxi in Mexico City, window down, holding " + POUCH + " up next to his face with one hand. " + UGC)),
 # ---------------- garantía (1:1)
 'garantia': dict(ratio='1:1', res='2K', refs=R, prompt=(
  "A confident 60-year-old Mexican man with gray hair and glasses standing in his bright kitchen, holding " + POUCH +
  " at chest height with one hand, warm genuine smile. " + UGC)),
 # ---------------- carrusel de clientes (1:1), cuatro personas distintas
 'cliente-1': dict(ratio='1:1', res='2K', refs=R, prompt=(
  "A 70-year-old Mexican grandmother with white hair in a bun in her backyard garden with bougainvillea, holding "
  + POUCH + " with both hands. " + UGC)),
 'cliente-2': dict(ratio='1:1', res='2K', refs=R, prompt=(
  "Selfie of a 58-year-old Mexican man with a gray goatee sitting in the driver's seat of his parked car, holding "
  + POUCH + " up to the camera. " + UGC)),
 'cliente-3': dict(ratio='1:1', res='2K', refs=R, prompt=(
  "A Mexican couple in their mid-60s sitting together on their sofa, both smiling at the camera, she holds " + POUCH +
  ". " + UGC)),
 'cliente-4': dict(ratio='1:1', res='2K', refs=R, prompt=(
  "A 67-year-old Mexican man with a cowboy-style straw hat at the door of his small corner store, holding " + POUCH +
  " and giving a thumbs up. " + UGC)),
}
