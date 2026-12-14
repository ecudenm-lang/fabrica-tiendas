# -*- coding: utf-8 -*-
"""Arregla la ETIQUETA de una pieza de la galeria ya terminada, editandola.

Es la tecnica de `_arregla_pouch.py` del ajo (§6.58): cuando la pieza esta bien de
composicion y solo falla un caracter del envase, re-tirarla vuelve a tirar los dados con
TODO. `nano_banana_2` con DOS referencias — la pieza terminada y el MOCKUP congelado —
y un prompt que prohibe tocar lo demas. 2 creditos por pieza.

Lo que motivo este script: en la tanda del 30-ago G5 salio con «DE LUTEINA» sin tilde y
G8 con «LUTEİNA» (punto turco en vez de acento). El crudo se guarda en `_raw_fix/` antes
de sobreescribir.

USO:  TIRAR=1 python -u _arregla_galeria.py G5_activo G8_comparativa
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'galeria_vp')
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup', 'MOCKUP.png')

PROMPT = (
    "You are given two images. The FIRST is a finished product-page graphic. The SECOND "
    "is the real product bottle, whose label is the master reference. "
    "Return the FIRST image again, completely unchanged in every respect — same layout, "
    "same background, same cards, same headlines, same body text, same colours, same "
    "shadows, same crop — with ONE single exception: the lettering on the bottle's label "
    "is corrected so it matches the second image letter for letter. The label reads "
    "Marca3, then Marca4 as one word, then the woman's eyes, then SPRAY OCULAR DE "
    "LUTEÍNA where the Í carries an ACUTE ACCENT (a small slanted stroke, not a dot), "
    "and the vertical side text reads Luteína de caléndula + Vitamina E with its accents. "
    "Do not re-draw, re-letter, re-word, move, resize or re-compose anything else in the "
    "picture. Do not touch any text outside the bottle label. Do not add anything."
)


def _uno(nombre):
    ruta = os.path.join(DEST, nombre if nombre.endswith('.png') else nombre + '.png')
    crudo = os.path.join(DEST, '_raw_fix', os.path.basename(ruta))
    if not os.path.exists(crudo):
        os.makedirs(os.path.dirname(crudo), exist_ok=True)
        shutil.copy2(ruta, crudo)          # el crudo se guarda ANTES de tocar nada
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', PROMPT,
           '--image', os.path.abspath(crudo), '--image', os.path.abspath(BOTELLA),
           '--aspect_ratio', '1:1', '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=900)
    u = None
    try:
        js = json.loads(r.stdout[r.stdout.index('['):r.stdout.rindex(']') + 1])
        u = (js[0] if isinstance(js, list) and js else js).get('result_url')
    except Exception:
        pass
    if not u:
        urls = re.findall(r'https://\S+?hf_\d+_[0-9a-f-]+\.png', r.stdout)
        u = urls[-1] if urls else None     # la ULTIMA: las primeras son las de entrada
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-160:]
    urllib.request.urlretrieve(u, ruta)
    return nombre, 'ok %d KB' % (os.path.getsize(ruta) // 1024)


if __name__ == '__main__':
    piezas = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not piezas:
        print('uso: TIRAR=1 python -u _arregla_galeria.py G5_activo G8_comparativa')
        sys.exit(1)
    if not os.environ.get('TIRAR'):
        print('ensayo: %s. Para tirarlo: TIRAR=1 ...' % ', '.join(piezas))
        sys.exit(0)
    for p in piezas:
        print('%-18s %s' % _uno(p), flush=True)
