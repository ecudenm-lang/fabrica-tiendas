# -*- coding: utf-8 -*-
"""PACKSHOT: la botella y la caja juntas — Marca3 Marca4, Chile.

Se le pasan las DOS piezas ya congeladas como referencia, no una descripcion: la botella
(`MOCKUP.png`) y la caja (`CAJA.png`). Describir cada una con palabras otra vez seria
volver a tirar los dados con la etiqueta, y la etiqueta ya esta bien.

2K, porque las dos piezas llevan la letra chica que costo acertar.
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
DEST = os.path.join(RAIZ, 'assets', 'mockup')
BOTELLA = os.path.join(DEST, 'MOCKUP.png')
CAJA = os.path.join(DEST, 'CAJA.png')

FIEL = (
    " Both objects must be reproduced EXACTLY as in the reference images: same dark teal, "
    "same typeface, same eyes photograph, same layout, same wording. Reproduce every word "
    "letter by letter — Marca3, Marca4, SPRAY OCULAR DE LUTEÍNA with the accent on "
    "the I, Luteína de caléndula + Vitamina E, Apto con lentes de contacto, 10 mL, "
    "Contenido neto. Do not rewrite, re-letter, translate or add any text. No English "
    "anywhere. No extra seals, badges, barcodes or logos."
)

TOMAS = {
    # El packshot de PDP: caja de pie detras, botella delante. Es la foto principal.
    # OJO: la primera version pedia que la botella solapara la caja «un poco» y tapo la V
    # de Marca4 y el 10 mL de la franja. En un packshot NO puede haber solape: cada
    # pieza tiene que leerse entera.
    'PACK_duo': ('1:1',
        "You are given two images: our product bottle and our product box. "
        "Produce one clean studio product photograph containing BOTH, standing side by "
        "side and NOT touching: the box upright on the right, the small glass spray bottle "
        "upright on the left, with a clear gap of background between them. The bottle must "
        "NOT overlap, cover or obscure any part of the box or of its text — every word on "
        "the box front, including Marca4 and the bottom strip reading 10 mL and "
        "Contenido neto, must be fully visible. Plain soft off-white seamless background, "
        "soft natural shadow beneath both, even diffused light, sharp focus, both front "
        "faces squarely readable, shot straight on at product height."),

    # Tres cuartos: la que se usa cuando hace falta volumen, en anuncio o en cabecera.
    'PACK_duo_3q': ('4:3',
        "You are given two images: our product bottle and our product box. "
        "Produce one clean studio product photograph containing BOTH, seen from a gentle "
        "three-quarter angle so the box shows a sliver of its side panel: the box standing "
        "upright on the right, the small glass spray bottle standing on the left, a little "
        "closer to camera. Plain soft off-white seamless background, soft natural shadow, "
        "even diffused light, sharp focus, both front faces still fully readable."),
}


def tira(nombre):
    aspect, cuerpo = TOMAS[nombre]
    salida = os.path.join(DEST, 'VP_%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', cuerpo + FIEL,
           '--image', os.path.abspath(BOTELLA),
           '--image', os.path.abspath(CAJA),
           '--aspect_ratio', aspect, '--resolution', '2k',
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
        # El ULTIMO, nunca el primero: los primeros son las URLs de entrada.
        urls = re.findall(r'https://\S+?hf_\d+_[0-9a-f-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-150:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    # En serie a proposito: dos subidas locales en paralelo mezclan el progreso de subida
    # con el JSON en stdout, que es lo que rompio la primera tanda de cajas.
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(TOMAS)):
        print('%-14s %s' % tira(n))
