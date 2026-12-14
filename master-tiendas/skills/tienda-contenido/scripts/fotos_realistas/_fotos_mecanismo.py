# -*- coding: utf-8 -*-
"""Las fotos que faltaban en la PDP: mecanismo, comparativa y el recorte del producto.

QUE GENERA, Y PARA QUE HUECO
  · `mec_luteina / mec_vitamina_e / mec_mentol` — una por tarjeta de ingrediente en
    `science-behind`. El schema del bloque `ingredient` SI admite `image`; estaba sin setear
    y por eso la seccion era una pared de texto. Son macros premium de ingrediente, no UGC:
    van sobre tarjeta clara en la seccion del mecanismo.
  · `cmp_capsulas` — la columna «Capsulas» de la comparativa. Sustituye a
    `bz_cmp_meds_v3.png`, que era la foto de MEDICAMENTOS del ajo y la inyecta un script
    del accent_fix. Documental neutra: frascos grandes de capsulas, nada de marcas.
  · `cmp_producto_magenta` — el producto sobre magenta #FF00FF para recortarlo por croma
    (regla de la casa: sobre negro queda halo; el croma lleva supresion de spill). El
    `own_image` actual es un JPG con fondo y se ve sucio en la columna verde.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRASCO = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_frasco.png')
DUO = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_duo.png')
DEST = os.path.join(RAIZ, 'assets', 'escenas')

# Macros de ingrediente: limpias y premium, con la paleta de la marca de fondo.
MACRO = (' Premium macro photograph for an ingredient card: shallow depth of field, soft '
         'studio-quality daylight, rich natural texture, gentle bokeh. Clean and appetising, '
         'the way a high-end skincare brand shoots its actives. No text, no labels, no '
         'watermarks, no hands, no packaging.')

PIEZAS = {
    'mec_luteina': ('4:3', '1k', None,
        'A close macro of fresh orange calendula flowers, two open blooms with slim layered '
        'petals catching the light and one bud, on a deep emerald green cloth background. '
        'A few loose petals scattered in the blurred foreground.' + MACRO),
    'mec_vitamina_e': ('4:3', '1k', None,
        'A close macro of golden oil — one large clear drop falling into a small glass dish '
        'of amber vitamin oil, with smooth golden ripples, on a deep emerald green '
        'background.' + MACRO),
    'mec_mentol': ('4:3', '1k', None,
        'A close macro of fresh mint leaves covered in fine cold water droplets, crisp and '
        'cool, one leaf sharp in focus against a deep emerald green background with a faint '
        'icy mist.' + MACRO),
    # La columna de las capsulas: documental neutra, sin marcas.
    'cmp_capsulas': ('3:4', '1k', None,
        'Candid documentary photograph, shot on a consumer phone camera, of three large '
        'plain white plastic supplement bottles without labels standing on a kitchen '
        'counter, with a dozen large yellowish softgel capsules spilled in front of them '
        'and a glass of water beside. Available natural light, slightly imperfect framing. '
        'The bottles are bulky and dull. Muted realistic colour. No text, no labels, no '
        'logos anywhere. Must not look like an advertisement.'),
    # El producto sobre magenta para el croma.
    'cmp_producto_magenta': ('3:4', '2k', DUO,
        'The two products from the reference image — the small clear glass spray bottle '
        'standing in front and its tall dark green carton behind — reproduced EXACTLY, same '
        'labels letter by letter, standing on a COMPLETELY FLAT, PURE MAGENTA background, '
        'hex FF00FF, with the same magenta covering the floor and the backdrop with no '
        'gradient, no shadow and no reflection. Even studio light on the products only. '
        'Do not rewrite or re-letter the labels.'),
}


def tira(nombre):
    aspect, res, ref, prompt = PIEZAS[nombre]
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt]
    if ref:
        cmd += ['--image', os.path.abspath(ref)]
    cmd += ['--aspect_ratio', aspect, '--resolution', res,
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
        urls = re.findall(r'https://\S+?/hf_[\w-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-130:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    pedidas = [a for a in sys.argv[1:] if not a.startswith('-')] or list(PIEZAS)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for n, msg in ex.map(tira, pedidas):
            print('%-22s %s' % (n, msg))
