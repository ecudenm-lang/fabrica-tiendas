# -*- coding: utf-8 -*-
"""LA CAJA de Marca3 Marca4 — Chile.

Misma tecnica que el mockup de la botella: se le pasan DOS referencias y se le pide
cambiar solo lo escrito.
  1. la caja original — de ahi salen la FORMA, el troquel, la proporcion y el layout
  2. nuestro mockup de botella — de ahi sale la IDENTIDAD (el teal exacto, el rostro,
     la tipografia y la jerarquia Marca3 / Marca4)

Asi la caja y la botella no pueden salir de dos marcas distintas, que es lo que pasa
cuando cada pieza se describe con palabras por separado.

2K siempre: la caja lleva mas letra chica que la botella, incluida la franja del pie.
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
DEST = os.path.join(RAIZ, 'assets', 'mockup')

# IDs de subida en Higgsfield, para no re-subir en cada tirada. Pasar la ruta local
# tambien funciona (el CLI la sube solo), pero entonces imprime el progreso de la subida
# ANTES del JSON y, con varias tiradas en paralelo, ese ruido rompe el parseo. Con ID el
# stdout es JSON limpio.
CAJA_REF = '0b7c0a9c-55cc-45e8-8fb0-414235dd0228'   # assets/ref_original/_caja_cruda.png
BOTELLA = '82a22ad6-4009-4b6d-baf1-baf3c79bfbf7'    # assets/mockup/MOCKUP.png

DELETREOS = (
    " SPELLING IS CRITICAL — reproduce this text letter by letter, with these exact "
    "accents and capitals, and write NOTHING else on the box: "
    "B-i-o-Z-e-n-t-r-a (one word, capital B, capital Z). "
    "V-i-s-i-o-n-P-u-r-e (one word, capital V, capital P, no accent). "
    "SPRAY OCULAR DE LUTEÍNA — with an acute accent on the I of LUTEÍNA. "
    "Luteína de caléndula + Vitamina E — accents on the i of Luteína and the e of caléndula. "
    "Apto con lentes de contacto. "
    "10 mL — lowercase m, capital L. "
    "Contenido neto. "
    "Do NOT write any English anywhere on the box. Do NOT write 'EYES PROTECTION SPRAY', "
    "'FAST AND LONG LASTING RELIEF', 'Refreshing&Protecting', 'Contact lens friendly' or "
    "'Net content'. Do NOT invent extra words, seals, certification badges, barcodes or "
    "logos. Do NOT replace the brand name with a letter, a leaf or a symbol. "
    "Do NOT change the teal to cream, beige or green."
)

BASE = (
    "You are given two images. The FIRST is a photograph of a tall narrow cardboard "
    "product box. The SECOND is our own product bottle, which carries our brand identity: "
    "its exact dark teal colour, its typeface, the close-up of a mature woman's green eyes, "
    "and the hierarchy Marca3 above Marca4. "
    "Produce a clean studio product photograph of a box of THE SAME SHAPE, SAME PROPORTIONS "
    "and SAME SLIGHT THREE-QUARTER ANGLE as the first image, standing upright on a plain "
    "soft off-white seamless background with a soft natural shadow. Sharp focus, the front "
    "face squarely readable, no perspective distortion on the text. "
    "The box must match the SECOND image exactly in colour, typeface and identity, so that "
    "box and bottle unmistakably belong to the same product. "
)

VARIANTES = {
    # Fiel al original: descriptor arriba, rostro al centro, marca abajo. Es el layout que
    # ya vende en ingles; lo unico que cambia es el idioma y la marca de la casa.
    'CAJA_fiel':
        "The whole box front is dark teal. Layout from top to bottom: a small line reading "
        "Marca3; under it, large and centred across two lines, SPRAY OCULAR DE LUTEÍNA; "
        "under that, smaller, Luteína de caléndula + Vitamina E; in the middle, the close-up "
        "of the woman's green eyes blended into the teal exactly as on the bottle; below it, "
        "large, Marca4; under that, smaller, Apto con lentes de contacto; and across the "
        "very bottom a thin divided strip reading 10 mL on the left and Contenido neto on "
        "the right. White type on teal throughout. ",

    # Marca arriba: jerarquia de marca, no de categoria. Aguanta mejor una linea de
    # producto futura y se reconoce antes en un estante o en una foto de unboxing.
    'CAJA_marca_arriba':
        "The whole box front is dark teal. Layout from top to bottom: a small line reading "
        "Marca3; under it, large and centred, Marca4; under that, in smaller spaced "
        "capitals across two lines, SPRAY OCULAR DE LUTEÍNA; in the middle, the close-up of "
        "the woman's green eyes blended into the teal exactly as on the bottle; below it, "
        "smaller, Luteína de caléndula + Vitamina E; under that, smaller still, Apto con "
        "lentes de contacto; and across the very bottom a thin divided strip reading 10 mL "
        "on the left and Contenido neto on the right. White type on teal throughout. ",
}


def tira(nombre):
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, 'VP_%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2',
           '--prompt', BASE + VARIANTES[nombre] + DELETREOS,
           '--image', CAJA_REF,
           '--image', BOTELLA,
           '--aspect_ratio', '3:4', '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
        js = None
        try:
            js = json.loads(r.stdout[r.stdout.index('['):r.stdout.rindex(']') + 1])
        except Exception:
            pass
        u = None
        if js:
            if isinstance(js, list):
                js = js[0] if js else {}
            u = js.get('result_url')
        if not u:
            # Respaldo: si el stdout trae ruido de subida y no parsea, el result_url
            # sigue estando ahi. Se coge el ULTIMO, nunca el primero: los primeros son
            # las URLs de ENTRADA, y bajarse la referencia en vez del resultado es un
            # fallo que ya esta documentado en el metodo de fotos.
            urls = re.findall(r'https://\S+?hf_\d+_[0-9a-f-]+\.png', r.stdout)
            u = urls[-1] if urls else None
    except Exception as e:
        return nombre, 'FALLO %s' % str(e)[:80]
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-150:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    pedidas = [a for a in sys.argv[1:] if not a.startswith('-')] or list(VARIANTES)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for n, msg in ex.map(tira, pedidas):
            print('%-20s %s' % (n, msg))
