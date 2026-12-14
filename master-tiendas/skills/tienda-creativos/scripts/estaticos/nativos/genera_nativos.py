# -*- coding: utf-8 -*-
"""Las 15 fotos de los nativos: 5 sub-avatares x 3 arquetipos.

Los arquetipos NO son un invento: salen de medir que corre en GB (gethookd, score
100 y 60-110 dias). El de Cardiovascular Support Group es un Omron marcando 146/92,
foto de telefono, sin una letra encima. El de British Heart son paramedicos sobre un
hombre tirado en su cocina. El de Zentherinc, 109 dias, es un desmontaje de etiqueta
maquetado como documento en papel envejecido.

Y al reves: los que SI parecen anuncio son los que peor puntuan — fondo degradado
con busto griego (92), pack con badge de FLASH SALE, gotas con $50 tachado (91).
Por eso aqui no hay ni un gradiente, ni un badge, ni un producto sobre color plano.

  N = EL NUMERO     el tensiometro con SU lectura. Cero texto anadido.
  C = EL CUERPO     la evidencia fisica. Cero texto anadido.
  D = EL DOCUMENTO  etiqueta / analisis / recibos. Letra real, legible, del mundo.

  python genera_nativos.py            -> lanza (por olas de 8)
  python genera_nativos.py --check    -> baja las que ya estan
"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
HF = r'C:\Users\<usuario>\AppData\Roaming\npm\higgsfield.cmd'
OUT = os.path.join(HERE, 'imgs_nativos')
JOBS = os.path.join(HERE, '_jobs_nativos.json')

# La constante que mata el look de stock. Es la misma que valido las 10 del
# advertorial, no se toca.
STYLE = (
 "Candid documentary photograph, shot on a consumer phone camera. "
 "Available natural light only, no studio lighting, no flash. "
 "Slightly imperfect framing, mild handheld tilt, ordinary depth of field. "
 "Real lived-in British home, authentic UK details: UK three-pin sockets, "
 "electric kettle, uPVC or sash window, mugs of tea. White British people. "
 "Muted realistic colour, no colour grading, no filter. "
 "Must not look like an advertisement or stock photography."
)
SIN_TEXTO = (" Absolutely no text, no captions, no watermarks, no logos, "
             "no graphic overlays, no added typography.")
# En las de documento el texto ES el sujeto, asi que solo se prohibe lo anadido.
CON_IMPRESO = (" The only text visible is what is really printed or handwritten on "
               "the objects themselves, in sharp focus and readable. "
               "No added captions, no watermarks, no logos, no graphic overlays.")

FOTOS = {
 # ================================================== A · Martin, el que ya paga
 'A_N': dict(ratio='1:1', texto=False, prompt=(
   "Close view of a home blood pressure monitor on a kitchen worktop, its screen "
   "clearly showing 128 over 80 and a pulse of 71. Beside it, three separate "
   "blister strips of tablets with that morning's pills already punched out, and a "
   "half-drunk mug of tea going cold. Early morning, dark outside the window, one "
   "under-cabinet light on. "
   "Shot from where a man would be sitting, slightly above the monitor.")),
 'A_C': dict(ratio='3:2', texto=False, prompt=(
   # El macro de piel lo bloqueo el filtro NSFW. Mismo dato, encuadre vestido y
   # mas abierto: el anillo del calcetin sigue siendo el sujeto.
   "A man in his late fifties sitting on the edge of a bath in a small British "
   "bathroom, photographed from the side. He is fully dressed in work trousers with "
   "one leg rolled up to the knee, looking down at his own ankle. A clear indented "
   "ring left by sock elastic is visible across the swollen ankle, the flesh puffed "
   "above and below it. His grey work sock lies stretched out of shape on the vinyl "
   "floor beside his shoe. "
   "His face is not in frame. Hard bare overhead bulb, ordinary tired bathroom, "
   "the posture of a man who has just noticed something and is deciding whether to "
   "mention it.")),
 'A_D': dict(ratio='3:4', texto=True, prompt=(
   "Overhead view of a repeat prescription slip on a kitchen table with four boxes "
   "of blood pressure tablets fanned out on it: ramipril, amlodipine, bisoprolol "
   "and a fourth box still sealed in its pharmacy bag. The printed drug names and "
   "doses on the boxes are sharp and readable. A biro lies across the slip. "
   "A man's hand at the edge of frame, resting, not pointing.")),

 # ================================================== B · Adam, el que hace todo bien
 'B_N': dict(ratio='1:1', texto=False, prompt=(
   "A blood pressure monitor on a kitchen table showing 151 over 94, photographed "
   "from above by the man wearing the cuff: his own forearm still strapped in, "
   "sweat on the skin, a running watch on the wrist, the tube trailing across the "
   "wood. A pair of muddy running shoes just visible on the floor behind. "
   "Late morning light through a window, ordinary kitchen clutter.")),
 'B_C': dict(ratio='3:2', texto=False, prompt=(
   "The legs of a lean forty-one-year-old man in running shorts, sitting on his own "
   "doorstep after a long run, calves defined and flecked with mud, one hand "
   "hanging with a phone in it. A blood pressure cuff sits on the step beside him, "
   "out of place next to the trainers. "
   "Grey British morning, wet pavement, nobody's face in frame.")),
 'B_D': dict(ratio='3:4', texto=True, prompt=(
   "Overhead view of a page torn from a squared engineering notebook, lying on a "
   "kitchen table. Eight items written down the page in neat block capitals in "
   "biro, each one ticked: SALT, WEIGHT, ALCOHOL, SLEEP, CAFFEINE, BEETROOT, "
   "MAGNESIUM, MEDITATION. At the bottom, written larger and underlined twice: "
   "151/94. The handwriting is sharp and readable. "
   "A mechanical pencil and a mug ring on the paper.")),

 # ================================================== C · Gillian, el organo
 'C_N': dict(ratio='3:4', texto=True, prompt=(
   "Overhead view of a printed laboratory results sheet on a desk, a renal panel "
   "with rows for CREATININE, eGFR, UREA and ALBUMIN. The eGFR row is circled hard "
   "in blue biro and the numbers 91 and 78 are written in the margin with an arrow "
   "between them. The printed row labels are sharp and readable. "
   "A pair of reading glasses folded on the corner of the sheet.")),
 'C_C': dict(ratio='1:1', texto=False, prompt=(
   "Close view of a rack of gold-topped blood sample tubes on a laboratory bench, "
   "each tube full of dark blood, the rack half loaded. A gloved hand at the edge "
   "of frame reaching for one. Behind, out of focus, the beige plastic of an "
   "analyser. Cold overhead fluorescent light, scuffed bench surface. "
   "No faces, no institutional logos of any kind.")),
 'C_D': dict(ratio='3:2', texto=True, prompt=(
   "A woman in her fifties at a kitchen table at night, seen from behind over her "
   "shoulder, holding up two printed lab sheets side by side and comparing them. "
   "The eGFR line is visible and readable on both. Only her hands and the back of "
   "her head are in frame. A single lamp, the rest of the room dark, a cold mug of "
   "tea. The posture of somebody who has just found something.")),

 # ================================================== D · Dawn, el cajon
 'D_N': dict(ratio='1:1', texto=True, prompt=(
   "Overhead view of a phone lying on a kitchen table, its screen showing a long "
   "list of blood pressure readings with dates and times, dozens of rows, the "
   "numbers readable and all in the 140s over 80s. Beside the phone, a blood "
   "pressure monitor and a bulldog clip holding a thick wad of till receipts. "
   "Late afternoon light, a woman's hand resting beside the phone.")),
 'D_C': dict(ratio='3:2', texto=False, prompt=(
   "A kitchen drawer yanked open too far, photographed from above at an angle. "
   "Six supplement bottles of different sizes tipped over on their sides, several "
   "with their lids off or loose, one leaking a few capsules into the drawer. "
   "Crumpled receipts, an old rubber band, a dead battery, breadcrumbs and a "
   "takeaway menu shoved to the back. Nothing arranged, everything where it fell. "
   "A woman's hand gripping the drawer front, knuckles tight. "
   "Dated laminate drawer front with a chipped edge, unflattering daylight from one "
   "side. Real domestic mess, not a styled flat lay.")),
 'D_D': dict(ratio='3:4', texto=True, prompt=(
   "Overhead view of a kitchen table covered with till receipts held down by a "
   "bulldog clip, fanned out so several are readable. The shop names printed on "
   "them are invented British-sounding health shops such as BRIGHTLEAF HEALTH, "
   "KELVIN & SON CHEMIST and THE WHOLEFOOD ROOM, with prices like 8.99, 34.00 and "
   "12.49 and dates going back two years. No real shop names or logos of any kind. "
   "On top of the receipts, one supplement bottle turned to show its back label, "
   "its small ingredients print sharp and readable, the brand invented. "
   "A pair of reading glasses and a biro. Cold north-facing daylight.")),

 # ================================================== E · Angela, el silencio
 'E_N': dict(ratio='3:4', texto=True, prompt=(
   "Overhead view of a printed blood test result sheet on a kitchen windowsill, "
   "the cholesterol line reading 5.9 mmol/L, sharp and readable. Resting on top of "
   "it, an unopened white pharmacy box of statins with the pharmacy label still on "
   "it, dust visible along its top edge. Grey light through the window, a jar of "
   "instant coffee just in frame.")),
 'E_C': dict(ratio='1:1', texto=False, prompt=(
   "A kitchen windowsill in grey light. An unopened white pharmacy box pushed in "
   "behind a jar of instant coffee and a half-dead plant, only partly visible, dust "
   "along its top edge showing it has been there for months. "
   "Shot at windowsill height, slightly tilted, as if taken quickly. "
   "Nobody in frame. The plain white box carries a small printed pharmacy label.")),
 'E_D': dict(ratio='3:2', texto=True, prompt=(
   "Close view of a cheap garlic supplement tub held in a woman's hands over a "
   "kitchen table, turned so the back label faces the camera. The label's small "
   "print is sharp and readable: an ingredients list of rice flour and magnesium "
   "stearate, and a large equivalence figure on the front edge. A second identical "
   "tub stands unopened beside it. Warm kitchen light, her hands lined and real.")),
}


def cli(args, t=300):
    r = subprocess.run([HF] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=t)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def lanza(nombre, d):
    p = d['prompt'] + ' ' + STYLE + (CON_IMPRESO if d['texto'] else SIN_TEXTO)
    code, out = cli(['generate', 'create', 'gpt_image_2', '--prompt', p,
                     '--aspect_ratio', d['ratio'], '--quality', 'high',
                     '--resolution', '2k', '--json'])
    m = re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', out)
    if m:
        print('  %-5s %-4s %s' % (nombre, d['ratio'], m.group(0)))
        return m.group(0)
    if 'rate_limit' in out or 'concurrent' in out:
        print('  %-5s ESPERA (limite de 8 concurrentes)' % nombre)
    else:
        print('  %-5s FALLO %s' % (nombre, out.strip()[:130]))
    return None


def baja(nombre, jid):
    dst = os.path.join(OUT, nombre + '.png')
    if os.path.exists(dst):
        return 'ya'
    code, out = cli(['generate', 'get', jid, '--json'])
    if 'completed' not in out:
        return 'pendiente'
    u = re.search(r'https://[^"\s]+\.(?:png|jpe?g)', out)
    if not u:
        return 'sin url'
    import urllib.request
    urllib.request.urlretrieve(u.group(0), dst)
    return 'bajada'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    jobs = json.load(open(JOBS, encoding='utf-8')) if os.path.exists(JOBS) else {}

    if '--check' in sys.argv:
        for n, jid in jobs.items():
            print('  %-5s %s' % (n, baja(n, jid)))
        sys.exit()

    pend = [n for n in FOTOS if n not in jobs]
    for n in pend[:8]:
        jid = lanza(n, FOTOS[n])
        if jid:
            jobs[n] = jid
    json.dump(jobs, open(JOBS, 'w', encoding='utf-8'), indent=1)
    falta = [n for n in FOTOS if n not in jobs]
    print('\nlanzadas %d de %d.%s' % (len(jobs), len(FOTOS),
                                      ' Faltan: ' + ', '.join(falta) if falta else ''))
