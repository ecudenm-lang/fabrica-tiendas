# -*- coding: utf-8 -*-
"""Las escenas documentales de la PDP y los iconos del ticker.

DOS METODOS DISTINTOS, y no se mezclan
  · **Documental** para la escena del dolor: la constante STYLE mas un prompt de CUATRO
    capas — encuadre / los objetos uno por uno / EL DETALLE HUMANO / la luz. La capa 3 es la
    que decide: es el show-don't-tell de la foto. Sin ella sale foto de banco de imagenes.
  · **Iconos**: arte plano, sin fotografia. Van sobre el ticker, a tamano de sello.

QUE SUSTITUYE CADA UNA
  `problem_statement` mostraba `presion_alta.png` — una mujer con un TENSIOMETRO en el
  brazo. Es del ajo y no tiene nada que ver: el dolor de este avatar es estirar el brazo
  para leer, no vigilar una lectura.
  El ticker mostraba los iconos `bz_ico_gmo`, `bz_ico_gluten` y `bz_ico_aditivos`, que son
  sellos de un suplemento oral.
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
DEST = os.path.join(RAIZ, 'assets', 'escenas')

STYLE = (' Candid documentary photograph, shot on a consumer phone camera. Available '
         'natural light only, no studio lighting, no flash. Slightly imperfect framing, '
         'mild handheld tilt, ordinary depth of field. A real lived-in Chilean home with '
         'authentic details that BELONG TO THE ROOM being photographed — round two-pin 220V '
         'sockets, a window with metal security bars, tiled floors. Never put a kitchen '
         'object such as an electric kettle in a bathroom. Chilean people. Muted realistic colour, no '
         'colour grading, no filter. Absolutely no text, no captions, no watermarks, no '
         'logos, no graphic overlays. Must not look like an advertisement or stock '
         'photography.')

# nombre: (aspecto, resolucion, las CUATRO capas)
ESCENAS = {
    # el dolor: estirar el brazo para leer. Sustituye a la mujer con el tensiometro.
    'dolor_letra_chica': ('3:2', '1k',
        # (1) encuadre
        'A 66-year-old Chilean woman sitting at her kitchen table in the late afternoon, '
        'holding a small medicine box out at arm\'s length and squinting to read the small '
        'print on the back. '
        # (2) los objetos, uno por uno
        'On the table: the medicine box held away from her, a folded newspaper, a pen, a '
        'blister strip, a mug of tea gone cold, and her reading glasses lying closed. '
        # (3) EL DETALLE HUMANO — la capa que decide
        'Her chin is lifted and her eyes are narrowed to slits. A second pair of glasses is '
        'pushed up on top of her head, forgotten. The newspaper is folded to a half-finished '
        'crossword and the pen has no cap. '
        # (4) la luz
        'Hard late-afternoon light coming in low from the window on the right, which makes '
        'the small print harder to read, not easier.'),

    # la respuesta: el gesto de uso, sin dramatismo
    'uso_parpado': ('3:2', '1k',
        # ENCUADRE: la version anterior la puso lejos, de lado, con el lavamanos comiendose
        # medio cuadro. Aqui se pide plano medio corto y de FRENTE.
        'Head-and-shoulders close view of a 64-year-old Chilean woman standing in her '
        'bathroom, facing the camera, both eyes gently CLOSED, holding a tiny spray bottle '
        'up in front of her face with the nozzle pointing at her closed eyelid, mid '
        'application. She fills most of the frame. '
        # OBJETOS
        'Her closed eyelids, her raised hand with the small bottle, a soft blurred bathroom '
        'behind her with a folded towel and a mirror edge. '
        # EL DETALLE HUMANO
        'Her eyebrows are lifted the way people lift them when they close their eyes on '
        'purpose, and there is the faintest smile — this is a pleasant ten seconds, not a '
        'medical procedure. Her hair is clipped back out of the way. '
        # LUZ
        'Soft flat morning light on her face through a frosted window, background gently '
        'out of focus.'),
}

# los iconos del ticker: los tres del ajo no valen para un spray ocular
ICONOS = {
    'ico_esteroides': 'a syringe with a diagonal line struck through it',
    'ico_parabenos': 'a laboratory flask with a diagonal line struck through it',
    'ico_conservantes': 'a single droplet with a diagonal line struck through it',
    'ico_lentes': 'a pair of spectacles seen from the front',
    'ico_topico': 'a human eye with a closed eyelid',
}

ICONO_BASE = (
    'Follow this icon specification exactly: '
    '{"task": "a single flat vector icon, centred on a pure white square with generous '
    'margin", "style": "one continuous fine line drawing, uniform stroke weight, geometric '
    'and precise, in deep emerald green — no fill, no shading, no gradient, no shadow, no '
    '3D, no colour other than the green", "subject": "%s", "forbidden": ["any text, letter '
    'or number", "a frame, border, circle or background panel around the icon", "a '
    'photograph or any raster texture", "more than one object in the picture"]}')


def _lanza(cmd):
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
    return u, (r.stderr or r.stdout)[-130:]


def escena(nombre):
    aspect, res, cuerpo = ESCENAS[nombre]
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', cuerpo + STYLE,
           '--image', os.path.abspath(FRASCO),
           '--aspect_ratio', aspect, '--resolution', res,
           '--wait', '--wait-timeout', '12m', '--json']
    u, err = _lanza(cmd)
    if not u:
        return nombre, 'SIN IMAGEN: %s' % err
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


def icono(nombre):
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2',
           '--prompt', ICONO_BASE % ICONOS[nombre],
           '--aspect_ratio', '1:1', '--resolution', '1k',
           '--wait', '--wait-timeout', '10m', '--json']
    u, err = _lanza(cmd)
    if not u:
        return nombre, 'SIN IMAGEN: %s' % err
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    trabajos = [(escena, n) for n in (args or ESCENAS) if n in ESCENAS] + \
               [(icono, n) for n in (args or ICONOS) if n in ICONOS]
    with ThreadPoolExecutor(max_workers=4) as ex:
        for n, msg in ex.map(lambda t: t[0](t[1]), trabajos):
            print('%-20s %s' % (n, msg))
