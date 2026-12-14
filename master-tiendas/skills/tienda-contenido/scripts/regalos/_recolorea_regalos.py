# -*- coding: utf-8 -*-
"""Pasa el camion de envio y la caja de regalo del granate del ajo al verde de Marca4.

POR QUE RECOLOREAR Y NO REGENERAR
  Lo pidio el usuario asi, y tiene razon: las dos piezas ya funcionan —el dibujo, la pose,
  el sombreado y el brillo del lazo estan bien— y lo unico que no pertenece a esta marca es
  el color. Regenerarlas es volver a tirar los dados con la composicion entera para
  arreglar una cosa que se puede cambiar de forma exacta.

COMO
  Rotacion de TONO en HSV, no reemplazo de color. Se toca solo el pixel que es del
  FAMILIAR ROJO (tono por encima de 330 o por debajo de 25 grados) y que tiene saturacion
  suficiente; a ese se le fija el tono del verde del envase y se le conserva **V**, que es
  donde vive todo el sombreado. Asi el volumen, las luces del lazo y el contorno oscuro
  sobreviven intactos, y solo cambia el matiz.

  Los grises, los blancos y el contorno negro tienen saturacion baja: quedan fuera del
  filtro solos, sin mascara a mano.

  Y la saturacion se **comprime un poco** (0,88) porque el verde del envase es mas apagado
  que el granate: copiar la saturacion tal cual daba un verde de rotulador.
"""
import colorsys
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(RAIZ, 'assets', 'regalos_ref')
DEST = os.path.join(RAIZ, 'assets', 'regalos_vp')

VERDE = '#0E5348'          # el verde del carton de Marca4
SAT = 0.88                 # el granate es mas saturado que nuestro verde
SAT_MIN = 0.12             # por debajo de esto es gris/blanco/negro: no se toca


def tono_de(hexa):
    r, g, b = (int(hexa[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)[0]


def recolorea(origen, salida, destino=VERDE):
    im = Image.open(origen).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255.0
    rgb, alfa = a[..., :3], a[..., 3:]

    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    dif = mx - mn
    v = mx
    s = np.where(mx > 0, dif / np.maximum(mx, 1e-6), 0)

    # tono en grados, con la formula estandar
    h = np.zeros_like(mx)
    m = (dif > 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    idx = m & (mx == r)
    h[idx] = ((g[idx] - b[idx]) / dif[idx]) % 6
    idx = m & (mx == g)
    h[idx] = ((b[idx] - r[idx]) / dif[idx]) + 2
    idx = m & (mx == b)
    h[idx] = ((r[idx] - g[idx]) / dif[idx]) + 4
    h = (h * 60.0) % 360.0

    # el familiar ROJO: el granate del cuerpo y el rosa del lazo caen los dos aqui
    rojo = ((h >= 330) | (h <= 25)) & (s >= SAT_MIN)
    h_nuevo = np.where(rojo, tono_de(destino) * 360.0, h)
    s_nuevo = np.where(rojo, np.clip(s * SAT, 0, 1), s)

    # de vuelta a RGB conservando V, que es donde esta el sombreado
    hh = h_nuevo / 60.0
    c = v * s_nuevo
    x = c * (1 - np.abs((hh % 2) - 1))
    mcomp = v - c
    z = np.zeros_like(c)
    tramo = np.floor(hh).astype(int) % 6
    tablas = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    out = np.zeros_like(rgb)
    for i, (rr, gg, bb) in enumerate(tablas):
        sel = (tramo == i)
        out[..., 0][sel] = rr[sel]
        out[..., 1][sel] = gg[sel]
        out[..., 2][sel] = bb[sel]
    out = out + mcomp[..., None]

    fin = np.concatenate([np.clip(out, 0, 1), alfa], axis=-1)
    Image.fromarray((fin * 255).astype(np.uint8), 'RGBA').save(salida)
    return im.size, float(rojo.mean())


def main():
    os.makedirs(DEST, exist_ok=True)
    piezas = [('bz_regalo_envio_v2.png', 'VP_envio.png'),
              ('bz_regalo_misterio_v2.png', 'VP_regalo.png'),
              ('bz_regalo_envio.png', 'VP_envio_grande.png'),
              ('bz_regalo_misterio.png', 'VP_regalo_grande.png')]
    hechas = []
    for src, dst in piezas:
        p = os.path.join(REF, src)
        if not os.path.exists(p):
            print('  falta %s' % src)
            continue
        tam, frac = recolorea(p, os.path.join(DEST, dst))
        print('  %-28s -> %-22s %s  %.0f%% del lienzo recoloreado'
              % (src, dst, tam, frac * 100))
        hechas.append(dst)

    # control: antes y despues, uno encima del otro
    filas = []
    for src, dst in piezas[:2]:
        a = Image.open(os.path.join(REF, src)).convert('RGBA')
        b = Image.open(os.path.join(DEST, dst)).convert('RGBA')
        for im in (a, b):
            im.thumbnail((380, 380), Image.LANCZOS)
        filas.append((a, b))
    W = sum(f[0].size[0] + f[1].size[0] for f in filas) + 100
    H = max(max(f[0].size[1], f[1].size[1]) for f in filas) + 40
    f = Image.new('RGB', (W, H), (250, 250, 250))
    x = 20
    for a, b in filas:
        f.paste(a, (x, 20), a)
        x += a.size[0] + 10
        f.paste(b, (x, 20), b)
        x += b.size[0] + 40
    f.save(os.path.join(DEST, '_v_antes_despues.png'))
    print('control -> _v_antes_despues.png')


if __name__ == '__main__':
    main()
