# -*- coding: utf-8 -*-
"""Genera el logo de Marca4 — tres direcciones para elegir.

DE DONDE SALE LA IDENTIDAD
  Del envase, que ya esta congelado y es lo que ve el comprador en los 53 videos: verde
  esmeralda profundo, y una cara de perfil con un ojo verde luminoso. El logo tiene que
  vivir al lado de eso sin pelearse.

TRES DIRECCIONES, NO TRES ADORNOS
  · `wordmark`  — solo tipografia. Es lo que hacen las marcas de farmacia que quieren
                  parecer serias, y lo que mejor aguanta a 240 px en un header.
  · `ojo`       — simbolo + palabra. El ojo es el nicho; dicho una vez, en linea fina.
  · `iris`      — la contra: el simbolo es un iris con anillos concentricos, mas cerca de
                  optica que de farmacia.

COMO SE USA
  Se genera sobre BLANCO puro y despues se hace transparente por umbral, porque el modelo
  no devuelve alfa. Eso obliga a que el logo no lleve blanco DENTRO (si lo lleva, se agujerea).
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
DEST = os.path.join(RAIZ, 'assets', 'logo')

BASE = {
    "task": "Design a horizontal brand logo lockup, delivered as flat vector-style artwork "
            "centred on a pure white field with generous margin on all four sides.",
    "brand": {
        "name": "Marca4",
        "sector": "eye-care spray sold direct to consumers in Chile",
        "personality": "clinical but warm; a pharmacy brand people over sixty trust, not a "
                       "tech startup and not a herbal apothecary",
    },
    "wordmark": {
        "text": "Marca4",
        "spelling": "one word, capital V, capital P, no space, no accent, no tagline",
        "type": "a confident modern sans with slightly open counters and tight spacing, "
                "drawn as clean vector letterforms",
    },
    "colour": {
        "ink": "deep emerald green, the same green as the product carton",
        "field": "pure white",
        "rule": "TWO colours only — the green artwork on white. No gradients, no shadows, "
                "no third colour, no white shapes inside the artwork itself",
    },
    "forbidden": [
        "any tagline, slogan, descriptor or second line of text",
        "a photograph, a face, a realistic eye or any raster texture",
        "gradients, drop shadows, bevels, glows or 3D",
        "a registered or trademark symbol",
        "a background panel, frame, border or coloured field behind the logo",
        "misspelling: it reads Marca4 and nothing else",
    ],
}

DIRECCIONES = {
    # La segura. A 240 px en un header una palabra bien dibujada gana a cualquier simbolo.
    'wordmark': {
        "concept": "type only, no symbol",
        "detail": "the word Marca4 set once, large and centred, in deep emerald green. "
                  "'Vision' in a lighter weight and 'Pure' in a heavier one, so the join "
                  "reads without a space or a colour change.",
    },
    # El nicho dicho una vez.
    'ojo': {
        "concept": "a symbol to the left of the word, on the same baseline",
        "detail": "the symbol is a single continuous fine line drawing of an eye — one "
                  "almond outline with a small solid circle for the pupil, nothing else. "
                  "To its right, the word Marca4 in deep emerald green.",
    },
    # La contra: optica en vez de farmacia.
    'iris': {
        "concept": "a symbol above the word, both centred",
        "detail": "the symbol is an iris drawn as three concentric rings of fine radiating "
                  "lines around a solid centre, geometric and precise, like a lens diagram. "
                  "Below it, the word Marca4 in deep emerald green.",
    },
}


def tira(nombre):
    d = dict(BASE)
    d["direction"] = DIRECCIONES[nombre]
    prompt = ('Follow this logo specification exactly: '
              + json.dumps(d, ensure_ascii=False, separators=(', ', ': ')))
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, 'logo_%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--aspect_ratio', '16:9', '--resolution', '2k',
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
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-140:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(DIRECCIONES)):
        print('%-10s %s' % tira(n))
