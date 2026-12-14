# -*- coding: utf-8 -*-
"""UGC de Marca4 para el carrusel de la PDP — metodo «persona limpia + foto mal tomada».

EL PRINCIPIO QUE NO SE PUEDE FALLAR
  Los defectos van en la CAMARA, nunca en la persona: casa ordenada, ropa limpia, y la foto
  chueca, con flash innecesario, tomada por otro con apuro. Una persona descuidada da pena;
  una foto mal tomada da verdad.

EL ORDEN DEL PROMPT, y es lo que falla si se cambia
  (1) abre con el DEFECTO · (2) persona con edad concreta + accion con el producto ·
  (3) el defecto explicado · (4) rasgos de la persona, limpia · (5) el ambiente de casa ·
  (6) quien tomo la foto · (7) la coda fija.

RESOLUCION
  **1K, no 2K.** «1K es mejor que 2K y que Pro para realismo documental», probado tres veces
  en la casa: a mas resolucion sale demasiado limpio y se lee como anuncio. Que la etiqueta
  del frasco salga borrosa no es un fallo aqui — es lo que pasa en una foto de telefono.

PROHIBIDO en el prompt, porque activan el modo comercial
  professional, cinematic, studio lighting, model, DSLR, 85mm, aesthetic, golden hour,
  shot on Canon. Y nunca el dedo en el lente, que siempre sale mal.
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
DEST = os.path.join(RAIZ, 'assets', 'ugc')

# (7) la coda fija — cierra TODOS los prompts, palabra por palabra
CODA = (' low quality smartphone snapshot, not professional, not styled, not staged. '
        'No date stamp, no timestamp, no text of any kind anywhere in the picture.')

# el ambiente chileno, que es lo unico que cambia respecto al metodo original
CASA = ('a real lived-in Chilean home, with authentic details — round two-pin 220V sockets, '
        'an electric kettle, a window with metal security bars, tiled floors, a mug of tea. '
        'Chilean people. Muted realistic colour, no colour grading, no filter. '
        'Absolutely no text, no captions, no watermarks, no logos, no graphic overlays.')

PRODUCTO = (' The small object she is holding is the product in the reference image: a tiny '
            '10 mL clear glass spray bottle with a white pump and a dark green label. It is '
            'SMALL — it fits between a thumb and two fingers — and in this photo it is not '
            'sharp: the label is out of focus and unreadable, the way it would be in a real '
            'phone snapshot.')

# (1) defecto · (2) persona + accion · (3) defecto explicado · (4) rasgos · (5) casa · (6) quien
GENTE = {
    'ugc_01': ('Blurry phone photo with unnecessary flash of a 66-year-old Chilean woman '
               'holding a tiny spray bottle up towards the camera in her kitchen. '
               'The flash has blown out her forehead and the background is too dark. '
               'She has short grey hair, a clean navy blouse and reading glasses on a cord. '
               'Her husband took it in a hurry before lunch.'),
    'ugc_02': ('Slightly out-of-focus phone photo of a 71-year-old Chilean man sitting at his '
               'dining table, holding a small spray bottle in one hand and smiling. '
               'The camera moved a little and the edge of the table is cut off oddly. '
               'He has white hair, a checked shirt buttoned to the top and glasses. '
               'His daughter took it from across the table.'),
    'ugc_03': ('Crooked phone photo, tilted a few degrees, of a 64-year-old Chilean woman in '
               'her living room showing a tiny spray bottle to the camera. '
               'The framing leaves too much ceiling and cuts her elbow. '
               'She has dyed brown shoulder-length hair and a clean cream cardigan. '
               'A neighbour took it standing too close.'),
    'ugc_04': ('Phone photo taken against the window so the light is behind her, of a '
               '69-year-old Chilean woman holding a small spray bottle at chest height. '
               'She is slightly underexposed because of the backlight. '
               'She has grey hair tied back and small gold earrings. '
               'Her son took it without thinking about the light.'),
    'ugc_05': ('Grainy indoor phone photo of a 58-year-old Chilean man in a home office, '
               'holding a tiny spray bottle beside his monitor. '
               'The room is dim so the picture is noisy and slightly soft. '
               'He has dark hair going grey at the temples and a plain polo shirt. '
               'He took it himself at arm\'s length after work.'),
    'ugc_06': ('Blurry phone photo with flash of a 74-year-old Chilean woman in her bedroom, '
               'holding a small spray bottle next to the lamp on her bedside table. '
               'The flash has flattened everything and thrown a hard shadow on the wall. '
               'She has white curly hair and a clean quilted dressing gown. '
               'Her granddaughter took it before saying goodnight.'),
    'ugc_07': ('Phone photo taken slightly from below, of a 62-year-old Chilean man standing '
               'in his patio holding a tiny spray bottle up towards the camera. '
               'The angle is unflattering and there is too much sky in the frame. '
               'He has short grey hair, a clean grey t-shirt and a wristwatch. '
               'His wife took it from a chair.'),
    'ugc_08': ('Slightly shaken phone photo of a 67-year-old Chilean woman at her kitchen '
               'counter, one hand on the counter and the other holding a small spray bottle. '
               'The motion blur is visible in her hand. '
               'She has grey bobbed hair and a clean floral apron. '
               'Her sister took it while talking to her.'),
    'ugc_09': ('Phone photo with the flash bouncing off the mirror behind, of a 70-year-old '
               'Chilean man in his bathroom holding a tiny spray bottle. '
               'A bright white blob of flash sits in the middle of the mirror. '
               'He has thinning white hair and a clean pyjama top. '
               'He took it himself to send to his son.'),
    'ugc_10': ('Off-centre phone photo of a 61-year-old Chilean woman sitting on her sofa, '
               'holding a small spray bottle up in one hand, clearly visible against her jumper, '
               'and looking up at the camera. '
               'She is pushed to the left of the frame with empty sofa on the right. '
               'She has short dark hair with grey roots and a clean mustard jumper. '
               'Her husband took it from the doorway.'),
    'ugc_11': ('Dim phone photo of a 73-year-old Chilean woman in her hallway, holding a '
               'tiny spray bottle and a set of house keys in the same hand. '
               'The hallway light is behind her, so the picture is a little flat — but her face is '
               'still clearly lit and readable. '
               'She has white hair pinned up and a clean beige coat, about to go out. '
               'Her daughter took it as she was leaving.'),
    'ugc_12': ('Phone photo with fingerprints smudging the lens, of a 65-year-old Chilean man '
               'in his car with the door open, holding a small spray bottle. '
               'A soft haze covers one corner of the picture from the dirty lens. '
               'He has grey hair and a clean blue shirt with the sleeves rolled up. '
               'His friend took it in the car park.'),
    'ugc_13': ('Overexposed phone photo of a 68-year-old Chilean woman in her garden, holding '
               'a tiny spray bottle up beside her face. '
               'The sky has blown out completely white behind her. '
               'She has grey hair, a sunhat and a clean linen shirt. '
               'Her neighbour took it over the fence.'),
}


def tira(nombre):
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    prompt = GENTE[nombre] + PRODUCTO + ' ' + CASA + CODA
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--image', os.path.abspath(FRASCO),
           '--aspect_ratio', '3:4', '--resolution', '1k',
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
    pedidas = [a for a in sys.argv[1:] if not a.startswith('-')] or list(GENTE)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for n, msg in ex.map(tira, pedidas):
            print('%-8s %s' % (n, msg))
