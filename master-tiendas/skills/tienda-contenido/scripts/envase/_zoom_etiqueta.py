# -*- coding: utf-8 -*-
"""Recorta la zona del frasco de cada foto para revisar la etiqueta con zoom.

Por que existe: la regla de oro del envase falla una de cada dos piezas y SIEMPRE por un
solo caracter. A tamano de hoja de contacto no se ve. Un lote «verificado a la ligera» se
lleva ese error a produccion.
"""
import os
import sys
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, 'assets', 'fotos')
DST = os.path.join(SRC, '_zoom')

# nombre: (x0, y0, x1, y1) como fraccion de la imagen — donde esta el frasco
ZONAS = {
    'VP01_palma':      (0.30, 0.28, 0.68, 0.68),
    'VP02_mesita':     (0.36, 0.36, 0.68, 0.78),
    'VP03_aplicacion': (0.36, 0.06, 0.62, 0.38),
    'VP04_auto':       (0.44, 0.36, 0.68, 0.72),
    'VP05_letra_chica':(0.02, 0.60, 0.22, 0.98),
    'VP06_calendula':  (0.34, 0.34, 0.66, 0.80),
    'VP07_cartera':    (0.22, 0.40, 0.58, 0.80),
}

os.makedirs(DST, exist_ok=True)
for nombre, (a, b, c, d) in ZONAS.items():
    f = os.path.join(SRC, nombre + '.png')
    if not os.path.exists(f):
        print('falta', nombre)
        continue
    im = Image.open(f).convert('RGB')
    w, h = im.size
    z = im.crop((int(w * a), int(h * b), int(w * c), int(h * d)))
    # ampliar si el recorte es chico, para poder leer la letra
    if z.size[0] < 900:
        k = 900.0 / z.size[0]
        z = z.resize((int(z.size[0] * k), int(z.size[1] * k)), Image.LANCZOS)
    z.save(os.path.join(DST, nombre + '_zoom.jpg'), quality=93)
    print('%-18s %s -> %s' % (nombre, im.size, z.size))
