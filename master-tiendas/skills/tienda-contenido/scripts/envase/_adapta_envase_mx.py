# -*- coding: utf-8 -*-
"""Cambia el ENVASE de las piezas de Mexico por el nuestro, sin tocar nada mas.

EL PROBLEMA
  Las 40 fotos y los 53 videos que corrieron en MX ensenan un frasco cuya etiqueta dice
  «SPRAY DE PROTECCION OCULAR · Alivio rapido y duradero» y **no lleva Marca3**. El
  envase que congelamos dice «Marca3 · Marca4 · SPRAY OCULAR DE LUTEINA». Son dos
  productos distintos en la misma tienda si se mezclan.

LA TECNICA, Y YA ESTA VALIDADA
  La de `_arregla_pouch.py`: `nano_banana_2` acepta `input_images` como ARRAY, asi que se
  le pasan DOS referencias —la pieza terminada y nuestro envase— y el prompt dice que
  **no se toca nada mas**. Re-generar la pieza entera volveria a tirar los dados con el
  titular, el layout y la letra chica, que aqui ya estan bien.

  El crudo se copia a `_raw_mx/` ANTES de sobreescribir, que es la regla de produccion:
  el crudo y el retocado viven en rutas distintas, y tener el crudo es lo que permite
  deshacer sin gastar un credito.

LO QUE ESTE PASO NO HACE
  No toca el precio ($499 MXN), ni «envio gratis a todo Mexico», ni la garantia de 30 dias,
  ni la oferta 2+2. Eso es otra pasada y hay que decidir antes los numeros de Chile.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, 'assets', 'fotos_mx')
CRUDO = os.path.join(SRC, '_raw_mx')
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup', 'MOCKUP.png')

PROMPT = (
    "You are given two images. The FIRST is a finished advert. The SECOND is a photograph "
    "of our real product bottle. "
    "Return the FIRST image again, completely unchanged in every respect — same layout, "
    "same background, same photographs, same people, same headline, same wording, same "
    "colours, same icons, same crop, same composition — with ONE single exception: every "
    "product bottle and every product box that appears in it is replaced by OUR product "
    "from the second image, at exactly the same position, the same size and the same angle "
    "as the one it replaces. If several bottles appear, replace every one of them. "
    "Do not re-draw, re-letter, re-word, re-colour, move, resize or re-compose anything "
    "else. Do not change the headline, the labels, the prices, the buttons or the badges. "
    "Do not add anything. "
    # La regla de oro del envase mas los deletreos: la regla sola falla una de cada dos, y
    # siempre por UN caracter.
    "Reproduce our label EXACTLY as in the second image, do not rewrite or re-letter it. "
    "It is dark teal and reads, from top to bottom: Marca3, then Marca4 written as "
    "one word with a capital V and a capital P, then a close-up of a mature woman's green "
    "eyes, then SPRAY OCULAR DE LUTEÍNA with an acute accent on the I of LUTEÍNA. Down one "
    "side, small, Luteína de caléndula + Vitamina E; down the other, 10 mL. "
    "The old label said SPRAY DE PROTECCIÓN OCULAR — those words must NOT survive anywhere. "
    "Never any English on the label. Never cream, beige or green: the label is dark teal. "
    "Never replace the brand name with a letter, a leaf or a symbol."
)


def a_png(ruta):
    """El CLI de Higgsfield NO sabe subir .jpg: la subida a S3 muere con
    `SignatureDoesNotMatch` y el comando no genera nada. Con PNG va a la primera. Las 40
    piezas de MX son .jpg, asi que hay que convertirlas antes de mandarlas."""
    if not ruta.lower().endswith(('.jpg', '.jpeg')):
        return ruta
    from PIL import Image
    cache = os.path.join(os.path.dirname(ruta), '_png')
    os.makedirs(cache, exist_ok=True)
    destino = os.path.join(cache, os.path.splitext(os.path.basename(ruta))[0] + '.png')
    if not os.path.exists(destino):
        Image.open(ruta).convert('RGB').save(destino)
    return destino


def una(nombre):
    ruta = os.path.join(SRC, nombre)
    os.makedirs(CRUDO, exist_ok=True)
    crudo = os.path.join(CRUDO, nombre)
    if not os.path.exists(crudo):
        shutil.copy2(ruta, crudo)          # el crudo se guarda ANTES de tocar nada

    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', PROMPT,
           '--image', a_png(os.path.abspath(crudo)),
           '--image', os.path.abspath(BOTELLA),
           '--aspect_ratio', '1:1', '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
    except Exception as e:
        return nombre, 'FALLO %s' % str(e)[:70]
    u = None
    try:
        js = json.loads(r.stdout[r.stdout.index('['):r.stdout.rindex(']') + 1])
        u = (js[0] if isinstance(js, list) and js else js).get('result_url')
    except Exception:
        pass
    if not u:
        # la ULTIMA, nunca la primera: las primeras son las URLs de ENTRADA
        urls = re.findall(r'https://\S+?hf_\d+_[0-9a-f-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-140:]
    salida = os.path.splitext(ruta)[0] + '.png'
    urllib.request.urlretrieve(u, salida)
    if salida != ruta and os.path.exists(ruta):
        os.remove(ruta)                    # la pieza vieja se va: el crudo ya esta a salvo
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


def pendientes():
    return sorted(f for f in os.listdir(SRC)
                  if f.lower().endswith(('.jpg', '.png'))
                  and not f.startswith('_'))


if __name__ == '__main__':
    pedidas = [a for a in sys.argv[1:] if not a.startswith('-')] or pendientes()
    with ThreadPoolExecutor(max_workers=3) as ex:
        for n, msg in ex.map(una, pedidas):
            print('%-14s %s' % (n, msg))
