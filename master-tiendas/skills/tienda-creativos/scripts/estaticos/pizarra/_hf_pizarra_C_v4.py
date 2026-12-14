# -*- coding: utf-8 -*-
"""PIZARRA v4 para C — rehecha sobre el molde de 17.1/A, la pizarra de canela.

POR QUE SE REHACE
  Las pizarras v2 no comunicaban. Miradas las cuatro, el fallo no era el estilo:
   1. **Ninguna decia de que iba.** Cero tensiometros, cero lecturas, cero veces las
      palabras «blood pressure». Un lector frio ve «I asked four times — just anxiety» y
      no sabe si es salud mental, tiroides o que. Y esto YA se habia corregido una vez
      en `_hf_e7_C.py`; volvio.
   2. **Vocabulario nuestro, no suyo.** «the wall», «the vessel wall», «the measurable
      part», «instrument». «The wall» es la metafora de nuestra pagina — en el VoC nadie
      escribe *my vessel wall*. Ella dice *machine*, *monitor*, *inside of the artery*.
   3. **El remate era abstracto**: «nobody wrote the fifth one down» — el quinto que.
   4. **Y el fallo de fondo: eran pizarras de TEXTO.** Bocadillos y casillas. No habia
      cuerpo dibujado en ninguna.

EL MOLDE, Y DE DONDE SALE
  `17.1/A` del banco de canela. Es una pizarra real en pared con un DIAGRAMA ANATOMICO a
  marcador, y su argumento vive en la GEOMETRIA, no en las frases:

      titular   = una PREGUNTA que el lector ya se hace, con el nicho y el farmaco
                  dentro: «por que tu azucar sigue alta si tomas metformina?»
      dibujo    = el cuerpo. Higado, intestino, y una FLECHA que sube desde donde actua
                  la pastilla hasta donde nace el problema. Una llave goteando, tachada.
      etiquetas = DOS, y cada una SENALA UN SITIO: «aqui actua la metformina» /
                  «aqui nace tu azucar de noche». El contraste espacial ES el argumento.
      cierre    = el puente: «llega donde la pastilla no llega».
      + pizarra real, bandeja con rotuladores, y una mano sosteniendo el pouch.

POR QUE ENCAJA CON C MEJOR QUE CON LA CANELA
  Los seis angulos de C dicen lo mismo: MIRAN DONDE NO ES. Eso es exactamente un diagrama
  de dos sitios con una flecha. El formato no se le impone al angulo: es su forma natural.

REGLAS QUE SE MANTIENEN
  · Nada de cifras de mmHg como RESULTADO. Las lecturas que aparecen son de ella
    tomandose la tension, y se usan **148/92 y 152/94**: altas pero reconocibles. El C5
    que corre muestra 190/95, casi una urgencia, y con eso ella piensa «ese no es mi caso».
  · Nunca se ataca al farmaco: la via que SI cierra se dibuja cerrada, y se dice.
  · «Cubre 1 de 7» sigue prohibido como proporcion. Se cuentan vias.
  · Techo de nueve bloques de texto: aqui van seis.
"""
import os
import sys

sys.path.insert(0, 'D:/videos')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from _ensambla import arma, bloque, comprueba  # noqa: E402
from _pouch_block import mapea  # noqa: E402

DEST = r'D:\videos\assets_codex\pizarra_C_v4'

VASO = bloque('vaso')


# ── el cascaron, calcado de 17.1/A ─────────────────────────────────────────────────
CASCARON = (
 "A photograph of a REAL whiteboard hanging on a plain painted wall of a home or a small "
 "consulting room, shot straight on so the board fills almost the whole square. The board "
 "has a thin aluminium frame and a marker tray along the bottom with three or four real "
 "marker pens lying in it. Everything on the board is HAND-DRAWN and HAND-LETTERED with "
 "marker pens in deep maroon and black, with the slight wobble of a real hand — it is a "
 "drawing somebody made to explain something, not a printed graphic. Natural indoor "
 "daylight, a soft reflection on the board surface, no studio lighting. "
 "%s"
 "At the lower right of the board a real human hand comes in from the edge and holds the "
 "Marca3 pouch flat against the board, the way you would hold up a packet while "
 "explaining. The pouch is a photograph held against the drawing, not drawn in marker. "
 "British English, hand-lettered, correctly spelled, every word legible, normal single "
 "spaces. Nothing else is written or drawn on the board beyond what is described. No "
 "printed text, no typed fonts, no countdown, no discount, no percentage, no guarantee "
 "rosette, no star rating, no logos of real health organisations, no milligram figures. "
 "Do not mention MCT."
)

# ── el contenido de cada tablero ───────────────────────────────────────────────────
# titular = pregunta con el nicho dentro · dibujo = dos sitios y una flecha ·
# dos etiquetas manuscritas que SENALAN · una linea de cierre que hace de puente.
TABLEROS = [

 dict(n='PIZ_C6_una_puerta_de_siete', p=(
  "TOP OF THE BOARD, hand-lettered in large maroon capitals across two lines, with the "
  "word TABLET underlined: \"IF THE TABLET IS WORKING, WHY IS THE ARTERY STILL "
  "CHANGING?\" "
  "MIDDLE OF THE BOARD, drawn in marker: " + VASO + "Seven short arrows come in towards "
  "the tube from around it, each ending at a small drawn gate set into the tube wall. ONE "
  "of those gates is drawn CLOSED and shaded solid, with a small drawn tablet beside it "
  "and an arrow from the tablet to that closed gate. The other six gates are drawn OPEN "
  "and their arrows pass through the wall into the tube. Do not draw the artery as a ring "
  "of separated segments and do not let it look like a camera shutter or a cogwheel. "
  "TWO hand-written labels with small pointing arrows: beside the closed gate, \"this is "
  "the one your tablet shuts — and it shuts it properly\"; beside the open gates, \"these "
  "ways arrive anyway\". "
  "AT THE BOTTOM, hand-lettered in black across two lines: \"Your tablet closes one door. "
  "Your blood has seven.\" ")),

 dict(n='PIZ_CA_no_te_lo_inventas', p=(
  "TOP OF THE BOARD, hand-lettered in large maroon capitals across two lines, with the "
  "word HERE underlined once: \"WHY DO THEY KEEP LOOKING HERE, WHEN BLOOD PRESSURE DOES "
  "ITS WORK HERE?\" "
  "MIDDLE OF THE BOARD, drawn in marker, two things side by side: on the LEFT a simple "
  "drawn profile of a woman's head, with a thick arrow pointing at it that is crossed out "
  "with a big maroon X; on the RIGHT " + VASO + "with a thick arrow pointing straight at "
  "that maroon lining. A long curved arrow sweeps from the head across to the artery. "
  "TWO hand-written labels with small pointing arrows: by the head, \"this is where they "
  "keep looking\"; by the artery, \"this is where the pressure is working\". "
  "AT THE BOTTOM, hand-lettered in black across two lines: \"It was never anxiety. It was "
  "a question nobody answered.\" ")),

 dict(n='PIZ_C1_riesgo_sin_instrumento', p=(
  "TOP OF THE BOARD, hand-lettered in large maroon capitals across two lines, with the "
  "word NUMBER underlined: \"HOW CAN A CUFF GIVE YOU THE NUMBER AND NOT THE DAMAGE?\" "
  "MIDDLE OF THE BOARD, drawn in marker: a length of artery drawn from the side as a "
  "thick tube cut open at one end so both the hollow inside and the thick wall are "
  "visible. A drawn home blood-pressure monitor with its arm cuff sits to the left, with "
  "a small screen showing the hand-written reading 148/92. One arrow runs from the cuff "
  "into the HOLLOW INSIDE of the tube. A second arrow runs from the cuff towards the WALL "
  "of the tube and is crossed out with a maroon X. "
  "TWO hand-written labels with small pointing arrows: at the hollow, \"the cuff reads the "
  "pressure inside the pipe\"; at the wall, \"the damage happens on the pipe itself\". "
  "AT THE BOTTOM, hand-lettered in black across two lines: \"Watching the number was not "
  "neurosis. It was the only machine you were given.\" ")),

 dict(n='PIZ_C3_todo_normal', p=(
  "TOP OF THE BOARD, hand-lettered in large maroon capitals across two lines, with the "
  "word MEASURE underlined: \"IF EVERY TEST CAME BACK NORMAL, WHAT DID THEY MEASURE?\" "
  "MIDDLE OF THE BOARD, drawn in marker: a large cross-section of an artery drawn as a "
  "thick ring seen from the end, with small drawn blood cells floating in the hollow "
  "centre and the thin innermost lining traced in maroon. FOUR short arrows come from four "
  "small hand-drawn report slips on the left and all four point INTO the hollow centre, "
  "at the floating cells. A FIFTH arrow points at the maroon lining and ends in a large "
  "hand-drawn question mark. "
  "TWO hand-written labels with small pointing arrows: at the hollow centre, \"the four "
  "tests measured what flows through\"; at the lining, \"nothing measured the surface it "
  "flows against\". "
  "AT THE BOTTOM, hand-lettered in black across two lines: \"Normal is not the same word "
  "as somebody looked.\" ")),

 dict(n='PIZ_C4_dos_medicos', p=(
  "TOP OF THE BOARD, hand-lettered in large maroon capitals across two lines, with the "
  "word NEITHER underlined: \"SAME NUMBERS, TWO ANSWERS. WHAT DID NEITHER OF THEM "
  "MEASURE?\" "
  "MIDDLE OF THE BOARD, drawn in marker: in the centre a small drawn box of tablets with "
  "the hand-written reading 152/94 written above it. From the left and from the right, two "
  "arrows point at that box of tablets, one labelled in small hand-writing \"wait\" and "
  "the other \"start now\". BELOW them, drawn larger and clearly separate, " + VASO + "and "
  "NO arrow of any kind reaches it. "
  "TWO hand-written labels with small pointing arrows: at the tablets, \"both of them were "
  "talking about the dose\"; at the artery, \"neither of them looked here\". "
  "AT THE BOTTOM, hand-lettered in black across two lines: \"They disagreed about the "
  "dose. Not about the artery.\" ")),

 dict(n='PIZ_C2_no_es_la_ansiedad', p=(
  "TOP OF THE BOARD, hand-lettered in large maroon capitals across two lines, with the "
  "word MATCH underlined: \"IF IT IS YOUR NERVES, WHY DO THE BAD DAYS AND THE HIGH "
  "READINGS NEVER MATCH?\" "
  "MIDDLE OF THE BOARD, drawn in marker: on the LEFT a simple drawn profile of a woman's "
  "head with a small storm cloud over it and an arrow running from the head towards the "
  "right, crossed out with a big maroon X. On the RIGHT " + VASO + "with a small drawn "
  "clock face resting against it. Above the artery, hand-written, the reading 148/92. "
  "TWO hand-written labels with small pointing arrows: by the head, \"this is what you "
  "were told was driving it\"; by the artery and its clock, \"this keeps its own "
  "schedule\". "
  "AT THE BOTTOM, hand-lettered in black across two lines: \"The cuff is not tracking your "
  "mood. It is tracking the artery.\" ")),
]


def jobs():
    return [dict(prompt=arma(CASCARON % t['p']),
                 dest=os.path.join(DEST, t['n'] + '.png'), ratio='1:1', res='2k')
            for t in TABLEROS]


solo = sys.argv[1:]
js = jobs()
if solo:
    js = [j for j in js if any(s in j['dest'] for s in solo)]
print('PIZARRA C v4 · molde 17.1/A · diagrama anatomico · 1:1 · %d piezas' % len(js))
for j in js:
    print('  %s' % os.path.basename(j['dest']))
if os.environ.get('TIRAR'):
    mapea(js)
else:
    print('')
    print('ensayo. Para tirarlas:  TIRAR=1 python -u _hf_pizarra_C_v4.py')
