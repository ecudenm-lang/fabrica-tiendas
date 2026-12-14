# -*- coding: utf-8 -*-
"""Portada del Observatorio, tercera direccion: FOTOGRAFIA medica, registro editorial.

LAS DOS ANTERIORES Y POR QUE FALLARON
  · **oro sobre azul oscuro** -> cartel de cine. El error fue mio al escribir el prompt:
    pedi «institucional» y describi laton grabado, luz rasante y polvo en el haz.
  · **lamina anatomica en linea** -> correcta de registro pero seguia siendo un dibujo, y
    con el mismo ojo esquematico. El usuario lo corto: mas editorial, y sin ese ojo.

  La tercera va por donde deberia haber ido desde el principio: **una foto**. Una
  publicacion medica de verdad no ilustra su cabecera, la fotografia.

LAS DOS OPCIONES, y son distintas a proposito
  · `instrumento` — la consulta oftalmologica: el aparato, luz de dia, sin nadie mirando a
    camara. Dice «medicina» sin volver a dibujar un ojo.
  · `escritorio`  — la mesa de trabajo: informes impresos, una tomografia sobre el papel.
    Dice «informe» mas que «clinica», que es literalmente lo que la pagina es.

LO QUE COMPARTEN
  Encuadre con el sujeto a la DERECHA y los dos tercios de la izquierda limpios, porque el
  titulo se compone encima. Y cero texto dentro de la imagen: eso sigue yendo en codigo.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'fp_observatorio')

COMUN = {
    "medium": "a real photograph, taken on a full-frame camera with a fast prime lens. "
              "Editorial photography for a medical publication",
    "light": "cool, even daylight from a large window, soft and clean, the light of a "
             "modern consulting room at ten in the morning",
    "palette": "desaturated and cool — white, pale grey, the soft blue-grey of clinical "
               "equipment, one small area of warm neutral. Muted, printed, calm",
    "register": "EDITORIAL AND MEDICAL. The opening photograph of a feature in a medical "
                "journal or a serious health magazine. Documentary, restrained, real"
}

FORBIDDEN = [
    "any letter, word, number, sign, label, screen text or caption anywhere in the image",
    "any logo or brand name of a real company",
    "a face looking at the camera, a recognisable portrait, a smiling model",
    "a patient in distress, blood, surgery, a wound or anything graphic",
    "green — the colour of the product brand must not appear",
    "gold, brass, warm rim light, lens flare, glow, haze or volumetric light",
    "anything cinematic, dramatic or moody — this is documentary, not a film still",
    "a stock-photo look: no thumbs up, no folded arms, no staged handshake",
    "heavy colour grading, teal-and-orange, vignetting or an instagram filter",
    "clutter, busy shelves or anything distracting in the left two thirds of the frame",
]

PIEZAS = {
    'OSV_foto_instrumento': {
        "task": "Photograph the corner of a modern ophthalmology consulting room for the "
                "header of a medical publication.",
        "canvas": {"aspect": "21:9"},
        "subject": {
            "what": "an ophthalmic slit lamp — the examination microscope on its table — "
                    "standing in the RIGHT THIRD of the frame, seen slightly from the side",
            "construction": [
                "row one — the instrument is clean, pale grey and precise, in sharp focus, "
                "with its chin rest and joystick visible",
                "row two — behind it a plain white wall and the soft blur of a window",
                "row three — the LEFT TWO THIRDS of the frame are almost empty: pale wall "
                "and a bare stretch of the room, softly out of focus",
                "row four — no person is present in the room"
            ],
            "finish": "shallow depth of field, natural colour, no grading. It should look "
                      "like a real room someone photographed, not a rendering"
        },
        "composition": "the left two thirds stay pale, empty and quiet enough that dark "
                       "text placed on them would be perfectly legible",
        "forbidden": FORBIDDEN,
        "medium": COMUN["medium"], "light": COMUN["light"],
        "palette": COMUN["palette"], "register": COMUN["register"],
        "aspect": "21:9"
    },
    'OSV_foto_escritorio': {
        "task": "Photograph a working desk at a medical research institute, from directly "
                "above, for the header of a publication about eye health.",
        "canvas": {"aspect": "21:9"},
        "subject": {
            "what": "a flat lay on a pale desk, with everything gathered in the RIGHT "
                    "THIRD of the frame",
            "construction": [
                "row one — a printed retinal tomography scan, greyscale, lying at a slight "
                "angle, its concentric layers visible",
                "row two — beneath it a stapled report on plain paper, only its edge showing",
                "row three — a fine black pen and a pair of clean steel calipers resting "
                "across the papers",
                "row four — the LEFT TWO THIRDS are bare desk: pale, even, unoccupied"
            ],
            "finish": "shot straight down, soft even light, faint natural shadows under "
                      "the paper edges. Real paper texture, real desk"
        },
        "composition": "the left two thirds stay bare and pale enough that dark text "
                       "placed on them would be perfectly legible",
        "forbidden": FORBIDDEN + ["any readable text or numbers on the printed scan or "
                                  "the report — the pages read as texture only",
                                  "a laptop, a phone, a coffee cup or a plant"],
        "medium": COMUN["medium"], "light": COMUN["light"],
        "palette": COMUN["palette"], "register": COMUN["register"],
        "aspect": "21:9"
    }
}


def tira(nombre, espec):
    os.makedirs(DEST, exist_ok=True)
    espec = dict(espec)
    aspecto = espec.pop('aspect')
    cuerpo = json.dumps(espec, ensure_ascii=False, separators=(', ', ': '))
    prompt = 'Follow this image specification exactly: ' + cuerpo
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--aspect_ratio', aspecto, '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    print('    %s · %d caracteres' % (aspecto, len(prompt)), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=900)
    u = None
    try:
        js = json.loads(r.stdout[r.stdout.index('['):r.stdout.rindex(']') + 1])
        u = (js[0] if isinstance(js, list) and js else js).get('result_url')
    except Exception:
        pass
    if not u:
        urls = re.findall(r'https://\S+?/hf_[\w-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-200:]
    urllib.request.urlretrieve(u, salida)
    return 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(PIEZAS)):
        print('  %-24s %s' % (n, tira(n, PIEZAS[n])))
