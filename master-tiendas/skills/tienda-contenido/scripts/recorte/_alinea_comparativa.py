# -*- coding: utf-8 -*-
"""Deja los dos recortes de la comparativa a la MISMA escala y sobre la MISMA linea de base.

EL FALLO
  `_quita_fondo.py` normalizaba los dos recortes a la misma altura de CAJA (900 px). Eso no
  es la misma escala: nuestro lado es una caja alta + un frasco pequeno y el otro son tres
  botes de altura pareja, asi que al igualar la caja envolvente nuestro spray sale enano y
  la caja sale gigante. Y ademas los dos PNG tenian ANCHOS distintos (1271 vs 641), asi que
  en dos columnas de igual ancho el navegador los escala distinto: la comparacion miente
  antes de que nadie lea una palabra.

  Encima, dentro del recorte de capsulas los tres botes venian del packshot original con
  bases distintas — MacuHealth flotaba 54 px por encima de los otros dos.

LO QUE HACE
  1. Separa cada objeto por los valles del perfil de columnas.
  2. Escala cada LADO por la altura de su objeto mas alto, no por la caja envolvente, de
     forma que el bote de capsulas y nuestra caja midan lo mismo (que es lo que miden en un
     estante de verdad).
  3. Apoya TODOS los objetos, de los dos lados, sobre una unica linea de base.
  4. Escribe los dos PNG con EXACTAMENTE el mismo lienzo.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'escenas')

LIENZO = (1180, 900)
BASE = 872          # la linea de base comun: donde apoyan todos los productos
ALTO_REF = 800      # altura del objeto mas alto de cada lado
HUECO = 26          # aire entre objetos


def objetos(ruta):
    """Parte la imagen en objetos por los valles del perfil de columnas."""
    im = Image.open(ruta).convert('RGBA')
    a = np.array(im.getchannel('A'))
    cols = (a > 16).sum(axis=0)
    umbral = max(6, cols.max() * 0.16)      # un valle es donde casi no hay pixeles
    dentro = cols > umbral
    trozos, ini = [], None
    for i, v in enumerate(dentro):
        if v and ini is None:
            ini = i
        elif not v and ini is not None:
            if i - ini > 40:
                trozos.append((ini, i))
            ini = None
    if ini is not None:
        trozos.append((ini, len(dentro)))

    piezas = []
    for x0, x1 in trozos:
        p = im.crop((x0, 0, x1, im.size[1]))
        bb = p.getchannel('A').getbbox()
        if bb:
            piezas.append(p.crop(bb))
    return piezas


def compone(piezas, salida):
    alto_max = max(p.size[1] for p in piezas)
    k = ALTO_REF / float(alto_max)
    esc = [p.resize((max(1, int(p.size[0] * k)), max(1, int(p.size[1] * k))), Image.LANCZOS)
           for p in piezas]

    ancho = sum(p.size[0] for p in esc) + HUECO * (len(esc) - 1)
    x = (LIENZO[0] - ancho) // 2
    lienzo = Image.new('RGBA', LIENZO, (0, 0, 0, 0))
    for p in esc:
        lienzo.paste(p, (x, BASE - p.size[1]), p)     # todos apoyados en la misma base
        x += p.size[0] + HUECO
    lienzo.save(salida)
    return [p.size for p in esc]


def main():
    for nombre, origen in (('cmp_producto_limpio.png', 'cmp_producto_limpio.png'),
                           ('cmp_capsulas_limpio.png', 'cmp_capsulas_limpio.png')):
        piezas = objetos(os.path.join(DEST, origen))
        salida = os.path.join(DEST, nombre.replace('_limpio', '_align'))
        tam = compone(piezas, salida)
        print('%-28s %d objetos -> %s' % (nombre, len(piezas), tam))

    # control: los dos sobre el verde de la columna, uno al lado del otro
    a = Image.open(os.path.join(DEST, 'cmp_producto_align.png'))
    b = Image.open(os.path.join(DEST, 'cmp_capsulas_align.png'))
    esc = 420.0 / LIENZO[1]
    a2 = a.resize((int(a.size[0] * esc), int(a.size[1] * esc)), Image.LANCZOS)
    b2 = b.resize((int(b.size[0] * esc), int(b.size[1] * esc)), Image.LANCZOS)
    f = Image.new('RGB', (a2.size[0] + b2.size[0] + 40, a2.size[1] + 40), (14, 83, 72))
    f.paste(a2, (10, 20), a2)
    f.paste(b2, (a2.size[0] + 30, 20), b2)
    # la linea de base, para verla
    y = 20 + int(BASE * esc)
    for x in range(f.size[0]):
        f.putpixel((x, y), (232, 144, 26))
    f.save(os.path.join(DEST, '_v_align_despues.png'))
    print('control -> _v_align_despues.png')


if __name__ == '__main__':
    main()
