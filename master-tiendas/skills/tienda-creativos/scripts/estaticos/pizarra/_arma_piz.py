# -*- coding: utf-8 -*-
"""PIZARRAS Marca4 CL: los 6 hooks de BATCH15/16 (heroe/villano) como estatico 1:1 sobre el molde
17.1/A de la casa (pizarra real en pared, diagrama anatomico a marcador, titular = pregunta con el nicho y el
villano dentro, DOS etiquetas que SENALAN un sitio, cierre = puente, mano con el frasco real).
Genera _piz_tomas.json para kf_gpt25.mjs (GPT Image 2.5 en kie, image-to-image con el frasco MX como referencia)."""
import json, io, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B = "D:/apify/marca4/assets/mockup_mx/MX_frasco.png"

CASCARON = (
 "A photograph of a REAL whiteboard hanging on a plain painted wall of a home or a small consulting room, shot straight on "
 "so the board fills almost the whole square frame. The board has a thin aluminium frame and a marker tray along the bottom "
 "with three or four real marker pens lying in it. Everything on the board is HAND-DRAWN and HAND-LETTERED with marker pens "
 "in dark teal green and black, with the slight wobble of a real hand: it is a drawing somebody made to explain something, "
 "not a printed graphic. Natural indoor daylight, a soft reflection on the board surface, no studio lighting. "
 "%s "
 "At the lower right of the board a real human hand of an older person comes in from the edge and holds the exact Marca4 "
 "spray bottle from the reference image flat against the board, the way you would hold up a bottle while explaining: a small "
 "clear glass bottle with a white pump spray and a teal label that reads Marca4 and SPRAY DE PROTECCION OCULAR. The "
 "bottle is a photograph held against the drawing, not drawn in marker; reproduce its label exactly, do not rewrite it. "
 "All board text is in Spanish, hand-lettered, correctly spelled with accents exactly as written here, every word legible, "
 "normal single spaces. Nothing else is written or drawn on the board beyond what is described. No printed text, no typed "
 "fonts, no countdown, no discount, no guarantee rosette, no star rating, no logos, no milligram or microgram figures."
)

OJO = ("a large side-view cross-section of a human eye drawn in marker: the cornea and the iris at the front, the lens (cristalino) "
       "just behind the iris drawn as a small clear oval, and the curved back wall (the retina) with a small circle at its centre "
       "marked as the macula. ")

TABLEROS = [
 # ── BATCH17 · Es la edad (hambruna macular) ──
 dict(n='PIZ17_borrosa', p=(
  'TOP OF THE BOARD, hand-lettered in large teal capitals across two lines, with the word BORROSO underlined: '
  '"¿POR QUÉ VES MÁS BORROSO CADA AÑO SI TUS LENTES ESTÁN AL DÍA?" '
  'MIDDLE OF THE BOARD, drawn in marker: ' + OJO + 'A pair of eyeglasses is drawn in front of the eye with a short arrow '
  'from the glasses to the FRONT of the eye. A second, longer arrow runs from the glasses all the way to the macula at the '
  'back and is crossed out with a big teal X; the macula circle is shaded and cracked. '
  'TWO hand-written labels with small pointing arrows: by the front of the eye, "aquí corrigen tus lentes: el enfoque"; '
  'by the macula, "aquí se gasta la mácula, y nadie la alimenta". '
  'AT THE BOTTOM, hand-lettered in black across two lines: "No es la edad. Es hambruna macular." ')),

 dict(n='PIZ17_luces', p=(
  'TOP OF THE BOARD, hand-lettered in large teal capitals across two lines, with the word ESTRELLAS underlined: '
  '"¿POR QUÉ LOS FOCOS DE NOCHE SE TE ABREN EN ESTRELLAS?" '
  'MIDDLE OF THE BOARD, drawn in marker: ' + OJO + 'On the left a small drawn car headlight sends a straight beam of light '
  'into the eye; the beam passes cleanly through the lens and, when it reaches the shaded macula at the back, it breaks into '
  'a spiky star-shaped scatter drawn with many short radiating lines. '
  'TWO hand-written labels with small pointing arrows: at the lens, "hasta aquí la luz llega bien"; '
  'at the macula, "aquí, con la mácula gastada, se abre en estrella". '
  'AT THE BOTTOM, hand-lettered in black across two lines: "No son los focos nuevos. Es hambruna macular." ')),

 dict(n='PIZ17_celular', p=(
  'TOP OF THE BOARD, hand-lettered in large teal capitals across two lines, with the word CELULAR underlined: '
  '"¿POR QUÉ ALEJAS EL CELULAR CADA AÑO AUNQUE CAMBIES DE LENTES?" '
  'MIDDLE OF THE BOARD, drawn in marker: on the left a simple drawn arm stretched out holding a small phone far away, and on '
  'the right ' + OJO + 'A short arrow goes from a small drawn pair of glasses to the lens at the front of the eye. A second '
  'arrow goes from the phone to the macula at the back, which is shaded and cracked, and ends in a drawn question mark. '
  'TWO hand-written labels with small pointing arrows: at the lens, "los lentes mueven el foco"; '
  'at the macula, "la letra se dibuja aquí, y lleva años sin luteína". '
  'AT THE BOTTOM, hand-lettered in black across two lines: "El brazo no es el problema. La mácula sí." ')),

 # ── BATCH18 · Quirofano (la catarata) ──
 dict(n='PIZ18_fecha', p=(
  'TOP OF THE BOARD, hand-lettered in large teal capitals across two lines, with the word SACAR underlined: '
  '"¿TIENES FECHA PARA OPERARTE? MIRA LO QUE TE VAN A SACAR" '
  'MIDDLE OF THE BOARD, drawn in marker: ' + OJO + 'The lens is drawn cloudy, filled with small scribbled clumps. On the '
  'left a small drawn scalpel with an arrow to the whole lens; on the right a small drawn spray bottle with an arrow to the '
  'clumps inside the lens. '
  'TWO hand-written labels with small pointing arrows: by the scalpel arrow, "la cirugía te saca el cristalino entero"; '
  'by the spray arrow, "la luteína separa los cúmulos de proteína". '
  'AT THE BOTTOM, hand-lettered in black across two lines: "Uno lo reemplaza. La otra lo limpia." ')),

 dict(n='PIZ18_ojoseco', p=(
  'TOP OF THE BOARD, hand-lettered in large teal capitals across two lines, with the number 42% underlined: '
  '"¿POR QUÉ EL 42% SALE DEL PABELLÓN CON OJOS SECOS PARA SIEMPRE?" '
  'MIDDLE OF THE BOARD, drawn in marker: ' + OJO + 'Around the front of the eye, several thin branching lines are drawn '
  'as tiny nerves reaching the cornea, and a drawn scalpel line cuts across them with a big teal X. Inside the lens, small '
  'scribbled clumps with a short arrow pointing at them. '
  'TWO hand-written labels with small pointing arrows: by the cut nerves, "estos nervios mantenían tu ojo húmedo: la '
  'cirugía los corta"; by the clumps, "esto es lo único que te nubla: proteína amontonada". '
  'AT THE BOTTOM, hand-lettered in black across two lines: "Deshaz los cúmulos antes de que te saquen el cristalino." ')),

 dict(n='PIZ18_madure', p=(
  'TOP OF THE BOARD, hand-lettered in large teal capitals across two lines, with the word MADURE underlined: '
  '"¿\'HAY QUE ESPERAR A QUE MADURE\'? MIRA QUÉ PASA MIENTRAS ESPERAS" '
  'MIDDLE OF THE BOARD, drawn in marker: three small drawn lenses (small ovals) in a row from left to right joined by a '
  'timeline arrow, labelled underneath in small hand-writing "mes 1", "mes 6", "mes 12": the first almost clear, the second '
  'half filled with scribbled clumps, the third almost fully clouded. Below the row, a small drawn spray bottle with an '
  'arrow pointing back at the FIRST lens. '
  'TWO hand-written labels with small pointing arrows: at the third lens, "cada mes, más proteína apretada"; '
  'at the spray arrow, "esto lo puedes empezar hoy". '
  'AT THE BOTTOM, hand-lettered in black across two lines: "Esperar solo le sirve a la catarata." ')),
]
tomas = [{"n": t['n'], "ar": "1:1", "refs": [B], "prompt": CASCARON % t['p']} for t in TABLEROS]
io.open('_piz_tomas.json', 'w', encoding='utf-8').write(json.dumps(tomas, ensure_ascii=False, indent=1))
print(len(tomas), 'pizarras')
