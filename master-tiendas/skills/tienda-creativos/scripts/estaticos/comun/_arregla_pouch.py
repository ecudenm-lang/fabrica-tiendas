# -*- coding: utf-8 -*-
"""Arregla el POUCH de una pieza ya terminada, editandola en vez de re-generarla.

POR QUE ASI, Y ES IDEA DEL USUARIO
  Cuando una pieza sale bien de mensaje y solo falla el envase, re-tirarla entera vuelve a
  tirar los dados con TODO: la composicion, el dibujo, la letra. Ya me paso — re-tire
  ED_C4 por un sello y volvio con el cuerpo del texto roto («and it is not what thet we is
  not what»). Editar solo el envase conserva lo que ya estaba bien.

COMO
  `nano_banana_2` acepta `input_images` como ARRAY, asi que se le pasan DOS referencias:
    1. la pieza terminada — lo que hay que conservar
    2. el pouch real — lo que hay que poner
  y el prompt dice explicitamente que no se toca nada mas. El crudo se guarda en `_raw/`
  antes de sobreescribir, que es la regla de produccion de §6.6: el crudo y el retocado
  viven en rutas distintas, y tener el crudo es lo que permite deshacer sin gastar credito.

USO
  python -u _arregla_pouch.py assets_codex/pizarra_C_v4/PIZ_CA_no_te_lo_inventas.png ...
  TIRAR=1 para que ademas lo ejecute.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, 'D:/videos')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from _ensambla import bloque  # noqa: E402
from _pouch_block import HF, POUCH_ID, SLOTS  # noqa: E402

PROMPT = (
 "You are given two images. The FIRST is a finished advert. The SECOND is a photo of the "
 "real Marca3 pouch. "
 "Return the FIRST image again, completely unchanged in every respect — same layout, same "
 "background, same drawing, same handwriting, same wording, same colours, same hand, same "
 "crop — with ONE single exception: the pouch that appears in it is replaced by the real "
 "pouch from the second image, at exactly the same position, the same size and the same "
 "angle as the pouch it replaces. "
 "Do not re-draw, re-letter, re-word, re-colour, move, resize or re-compose anything else. "
 "Do not change the headline, the labels, the closing line, the diagram or the arrows. Do "
 "not add anything. "
 + bloque('pouch') + ' ' + bloque('deletreos')
)


def _uno(ruta):
    nombre = os.path.basename(ruta)
    crudo = os.path.join(os.path.dirname(ruta), '_raw', nombre)
    if not os.path.exists(crudo):
        os.makedirs(os.path.dirname(crudo), exist_ok=True)
        shutil.copy2(ruta, crudo)          # el crudo se guarda ANTES de tocar nada
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', PROMPT,
           '--image', os.path.abspath(crudo), '--image', POUCH_ID,
           '--aspect_ratio', '1:1', '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
        if '{' not in r.stdout:
            return nombre, 'SIN JSON: %s' % (r.stderr or r.stdout)[-160:]
        js = json.loads(r.stdout[r.stdout.index('{'):r.stdout.rindex('}') + 1])
    except Exception as e:
        return nombre, 'FALLO %s' % str(e)[:60]
    if isinstance(js, list):
        js = js[0] if js else {}
    u = js.get('result_url')
    if not u or POUCH_ID in u:
        return nombre, 'SIN IMAGEN (%s)' % js.get('status')
    urllib.request.urlretrieve(u, ruta)
    return nombre, 'ok %d KB' % (os.path.getsize(ruta) // 1024)


if __name__ == '__main__':
    rutas = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not rutas:
        print('uso: python -u _arregla_pouch.py <pieza.png> [pieza.png ...]')
        sys.exit(1)
    print('ARREGLO DE POUCH por edicion · %d piezas · 2 cr cada una' % len(rutas))
    for r in rutas:
        print('  %s' % os.path.basename(r))
    if not os.environ.get('TIRAR'):
        print('\nensayo. Para tirarlo:  TIRAR=1 python -u _arregla_pouch.py ...')
        sys.exit(0)
    with ThreadPoolExecutor(max_workers=min(SLOTS, len(rutas))) as pool:
        for n, e in pool.map(_uno, rutas):
            print('  %-38s %s' % (n, e), flush=True)
