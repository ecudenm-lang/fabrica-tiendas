# -*- coding: utf-8 -*-
"""MOCKUP MAESTRO de Marca3 Marca4 — spray ocular de luteina, Chile.

POR QUE ASI
  El frasco es un envase generico chino que varios operadores re-marcan (uno de los
  anuncios en vivo lo ensena como PEMIERA). O sea que la FORMA del envase es real y
  reusable, y lo unico nuestro es la ETIQUETA. Asi que se le pasa el frasco original
  por referencia y se le pide cambiar SOLO la etiqueta — la misma tecnica de
  `_arregla_pouch.py`, que ya esta validada: conserva el objeto y cambia el papel.

LAS DOS REGLAS QUE SE APLICAN AQUI, Y LAS DOS ESTAN PAGADAS
  1. **2K, no 1K.** «1K es mejor que 2K para realismo documental» vale para FOTOS, no
     para letra chica dentro de una ilustracion. El pouch del ajo a 1K salio con la
     banda garabateada 9 de 15 veces y a 2K limpia de una.
  2. **Los deletreos exactos van escritos en el prompt.** La regla de oro sola
     («reproduce the label exactly») falla una de cada dos piezas y siempre por UN
     caracter. Hay que nombrar las palabras que el modelo tiende a torcer.

SALIDA
  assets/mockup/VP_<variante>.png  (crudo en assets/mockup/_raw/)
"""
import io
import json
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRASCO = os.path.join(RAIZ, 'assets', 'ref_original', '_frasco_crudo.png')
DEST = os.path.join(RAIZ, 'assets', 'mockup')

# --- LOS DELETREOS EXACTOS -------------------------------------------------------
# Cada palabra que el modelo tiende a torcer, escrita tal cual debe salir.
DELETREOS = (
    "SPELLING IS CRITICAL. Reproduce this text on the label letter by letter, exactly, "
    "with these exact accents and capitals and nothing else: "
    "the brand line reads B-i-o-Z-e-n-t-r-a (one word, capital B, capital Z, no space). "
    "The product name reads V-i-s-i-o-n-P-u-r-e (one word, capital V, capital P, no space, "
    "no accent). "
    "The descriptor reads SPRAY OCULAR DE LUTEINA with an acute accent on the I, "
    "so it reads LUTEÍNA. "
    "The small side line reads: Luteína de caléndula + Vitamina E (accents on the i of "
    "Luteína and on the e of caléndula). "
    "The volume reads 10 mL — lowercase m, capital L. "
    "Do NOT write any English word anywhere on the label. Do NOT write 'EYES PROTECTION "
    "SPRAY', 'Food Supplement', 'Contact lens friendly' or any other English text. "
    "Do NOT invent extra words, seals, logos, barcodes or certification badges. "
    "Do NOT replace the brand name with a letter, a leaf or a symbol."
)

BASE = (
    "You are given a photograph of a real 10 mL clear glass pump-spray bottle with a white "
    "pump head and a brushed silver collar. "
    "Produce a clean studio product photograph of THAT SAME BOTTLE — same glass, same "
    "white pump, same silver collar, same proportions, same 10 mL size — standing upright, "
    "centred, on a plain soft off-white seamless background with a soft natural shadow "
    "under it. Product photography, sharp focus, the label perfectly legible and squarely "
    "facing the camera, no perspective distortion on the text. "
    "The ONLY thing that changes is the LABEL wrapped around the glass. "
)

VARIANTES = {
    # Fiel al original: teal oscuro con el rostro de ojos verdes, solo que en espanol
    # y con la marca de la casa. Es la apuesta segura — el mercado ingles ya la valida.
    'teal_rostro':
        "The label is a dark teal (deep blue-green) rectangle wrapping the lower two "
        "thirds of the glass. Layout from top to bottom: a small line reading Marca3; "
        "under it, large and centred, Marca4; under that, a softly lit close-up of a "
        "mature woman's eyes looking at the camera, her irises green, blended into the "
        "teal; at the bottom, in small spaced capitals across two lines, SPRAY OCULAR DE "
        "LUTEINA. Down the left edge, rotated, the small line Luteína de caléndula + "
        "Vitamina E. Down the right edge, rotated, 10 mL. White type on the teal. ",

    # Farmacia limpia: sin rostro. Para el mercado hispano, donde la referencia mental es
    # la clinica y no el suplemento, un envase que parece de farmacia gana credibilidad.
    'farmacia_limpia':
        "The label is a clean pharmaceutical-looking rectangle wrapping the lower two "
        "thirds of the glass: a deep teal band across the top third and warm off-white "
        "below it. Layout: on the teal band, small and centred in white, Marca3; below "
        "it on the off-white, large in deep teal, Marca4; under that, a small simple "
        "line-drawn eye icon in teal; below the icon, in small spaced teal capitals across "
        "two lines, SPRAY OCULAR DE LUTEINA. Down the left edge, rotated and small, "
        "Luteína de caléndula + Vitamina E. Bottom right corner, small, 10 mL. Generous "
        "white space, no ornament, no gradient. ",

    # Botanico: la calendula es el origen real de la luteina y es un activo visual que
    # nadie del nicho usa. Diferencia el frasco de un vistazo en el feed.
    'botanico':
        "The label wraps the lower two thirds of the glass: deep teal ground with a "
        "delicate botanical illustration of orange marigold (calendula) flowers and leaves "
        "drawn in fine line work along the bottom edge. Layout: small white line at the "
        "top reading Marca3; below it, large in white, Marca4; below that, in small "
        "spaced white capitals across two lines, SPRAY OCULAR DE LUTEINA; the marigold "
        "illustration occupies the lower strip. Down the left edge, rotated and small, "
        "Luteína de caléndula + Vitamina E. Down the right edge, rotated, 10 mL. ",
}


def tira(nombre, cuerpo, res='2k'):
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, 'VP_%s.png' % nombre)
    prompt = BASE + cuerpo + DELETREOS
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--image', os.path.abspath(FRASCO),
           '--aspect_ratio', '3:4', '--resolution', res,
           '--wait', '--wait-timeout', '12m', '--json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
        if '{' not in r.stdout:
            return nombre, 'SIN JSON: %s' % (r.stderr or r.stdout)[-200:]
        js = json.loads(r.stdout[r.stdout.index('{'):r.stdout.rindex('}') + 1])
    except Exception as e:
        return nombre, 'FALLO %s' % str(e)[:80]
    if isinstance(js, list):
        js = js[0] if js else {}
    u = js.get('result_url')
    if not u:
        return nombre, 'SIN IMAGEN (%s)' % js.get('status')
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB -> %s' % (os.path.getsize(salida) // 1024, salida)


if __name__ == '__main__':
    pedidas = [a for a in sys.argv[1:] if not a.startswith('-')] or list(VARIANTES)
    with ThreadPoolExecutor(max_workers=3) as ex:
        for n, msg in ex.map(lambda k: tira(k, VARIANTES[k]), pedidas):
            print('%-18s %s' % (n, msg))
