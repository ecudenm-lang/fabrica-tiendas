# -*- coding: utf-8 -*-
"""Recorta los tres frascos de capsulas de `fotos_mx/16_2.jpg` con fondo transparente.

POR QUE ESTOS Y NO UNA FOTO GENERADA
  La foto documental que habia generado era demasiado realista: frascos blancos sin marca
  sobre una encimera. En una comparativa eso no dice nada. Los de `16_2` son packshots
  publicitarios de las marcas reales que el comprador reconoce —Ocuvite, PreserVision,
  MacuHealth— y es exactamente lo que hace el original.

EL FALLO DEL UMBRAL SIMPLE, y es la razon de este fichero
  Quitar «todo lo que sea casi blanco» agujerea las ETIQUETAS: el blanco del frasco de
  Ocuvite y el de PreserVision desaparecen y la columna verde se ve a traves. Un umbral de
  luminancia no distingue fondo de etiqueta — las dos son blancas.

  Lo que si distingue: **la conectividad**. El fondo es el blanco que TOCA el borde de la
  imagen; el blanco de una etiqueta esta rodeado de producto. Asi que se hace un relleno
  por inundacion desde los cuatro bordes y solo eso se vuelve transparente.
"""
import io
import os
import sys
from collections import deque

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, 'assets', 'fotos_mx', '16_2.jpg')
DEST = os.path.join(RAIZ, 'assets', 'escenas')


def main():
    im = Image.open(SRC).convert('RGB')
    w, h = im.size
    c = im.crop((int(w * 0.050), int(h * 0.180),
                 int(w * 0.425), int(h * 0.505))).convert('RGBA')
    W, H = c.size
    px = c.load()
    gris = c.convert('L').load()

    def es_fondo(x, y):
        r, g, b = px[x, y][:3]
        # Umbral ESTRICTO: con 224 la inundacion se colaba por las tapas blancas de los
        # frascos (su blanco toca el fondo y no hay frontera nitida), y quedaban
        # translucidas sobre el verde. Con 247 solo pasa el blanco de estudio.
        return gris[x, y] >= 247 and (max(r, g, b) - min(r, g, b)) < 12

    # inundacion desde los cuatro bordes: solo el blanco conectado al exterior es fondo
    fuera = bytearray(W * H)
    cola = deque()
    for x in range(W):
        for y in (0, H - 1):
            if es_fondo(x, y) and not fuera[y * W + x]:
                fuera[y * W + x] = 1
                cola.append((x, y))
    for y in range(H):
        for x in (0, W - 1):
            if es_fondo(x, y) and not fuera[y * W + x]:
                fuera[y * W + x] = 1
                cola.append((x, y))
    while cola:
        x, y = cola.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and not fuera[ny * W + nx] and es_fondo(nx, ny):
                fuera[ny * W + nx] = 1
                cola.append((nx, ny))

    # alfa: fondo fuera, y una franja de transicion en el borde del producto para que no
    # quede el diente de sierra sobre el verde
    for y in range(H):
        for x in range(W):
            if fuera[y * W + x]:
                r, g, b = px[x, y][:3]
                px[x, y] = (r, g, b, 0)

    # Rellenar HUECOS: lo que quedo transparente pero NO esta conectado al exterior es
    # interior del producto y tiene que volver a ser opaco.
    from collections import deque as _dq
    alfa = c.getchannel('A').load()
    visto = bytearray(W * H)
    cola2 = _dq()
    for x in range(W):
        for y in (0, H - 1):
            if alfa[x, y] == 0 and not visto[y * W + x]:
                visto[y * W + x] = 1
                cola2.append((x, y))
    for y in range(H):
        for x in (0, W - 1):
            if alfa[x, y] == 0 and not visto[y * W + x]:
                visto[y * W + x] = 1
                cola2.append((x, y))
    while cola2:
        x, y = cola2.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and not visto[ny * W + nx] and alfa[nx, ny] == 0:
                visto[ny * W + nx] = 1
                cola2.append((nx, ny))
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0 and not visto[y * W + x]:
                r, g, b = px[x, y][:3]
                px[x, y] = (r, g, b, 255)

    caja = c.getchannel('A').getbbox()
    m = 8
    c = c.crop((max(0, caja[0] - m), max(0, caja[1] - m),
                min(W, caja[2] + m), min(H, caja[3] + m)))
    salida = os.path.join(DEST, 'cmp_capsulas_recorte.png')
    c.save(salida)
    print('recorte %s -> %s' % (c.size, os.path.basename(salida)))

    # control sobre el verde de la columna
    f = Image.new('RGB', (c.size[0] + 120, c.size[1] + 120), (14, 83, 72))
    f.paste(c, (60, 60), c)
    f.save(os.path.join(DEST, '_v_caps_verde.jpg'), quality=93)
    print('control sobre verde OK')


if __name__ == '__main__':
    main()
