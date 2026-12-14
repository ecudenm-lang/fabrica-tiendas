# -*- coding: utf-8 -*-
"""Cambia la «C» sobrante de «PROTECCIÓN CCULAR» por una «O», en pixeles.

POR QUE EN PIXELES Y NO OTRA TIRADA
  La portada salio bien de una y el arreglo de envase corrigio DOS de los tres fallos de la
  etiqueta —«ALIIVIO» y «lontss»— pero **«CCULAR» sobrevivio a dos pasadas**, incluida una
  que nombraba el error letra por letra. Eso ya es el patron conocido: re-tirar la misma
  pieza por el mismo caracter no lo arregla, y cada tirada vuelve a jugarse el titulo, el
  bodegon y la perspectiva.

  Aqui hay una salida exacta que no existe en un anuncio cualquiera: **la letra correcta ya
  esta en la imagen**. «PROTECCIÓN» tiene una O, en la misma cara de la caja, la misma
  fuente, el mismo cuerpo y —lo que importa— el mismo angulo, porque las dos lineas estan
  sobre el mismo plano. Asi que no hay que dibujar una O: hay que trasplantarla.

COMO
  1. Los glifos se localizan por **componentes conexas** sobre la mascara de blanco, y las
     lineas se separan corrigiendo la inclinacion (medida, no supuesta: 0,34 de pendiente,
     unos 19 grados). De ahi salen las cajas exactas de la O y de la C.
  2. La C se **borra por interpolacion horizontal** entre el verde limpio de su izquierda y
     el de su derecha. La cara de la caja es un degradado suave, asi que una rampa lineal
     por fila la reconstruye sin costura — es la misma idea que resolvio el parche de la
     giftcard.
  3. La O se compone encima con **alfa por luminancia**, no pegando un rectangulo: asi
     viaja solo el trazo blanco con su antialiasing y no el fondo verde de su recorte.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIEZA = os.path.join(RAIZ, 'assets', 'regalos_vp', 'VP_ebook_portada.png')

# medidos con componentes conexas sobre la mascara de blanco
O_CAJA = (447, 1031, 465, 1051)      # la O de PROTECCION
C_CAJA = (451, 1059, 467, 1079)      # la primera C de CCULAR, la que sobra
MARGEN = 3


def borra(a, caja, margen=MARGEN):
    """Rellena la caja interpolando en horizontal entre el verde limpio de los dos lados.

    El relleno se aplica con un borde DIFUMINADO. Con un rectangulo duro se ve el canto del
    parche —paso en la primera pasada—, porque la interpolacion no reproduce el grano ni la
    vineta de la cara de la caja hasta el ultimo pixel. Difuminando los 3 px del borde, el
    parche se funde con lo que ya habia.
    """
    x0, y0, x1, y1 = caja
    x0, y0, x1, y1 = x0 - margen, y0 - margen, x1 + margen, y1 + margen
    izq = a[y0:y1, x0 - 7:x0 - 2].mean(axis=1)          # (alto, 3)
    der = a[y0:y1, x1 + 2:x1 + 7].mean(axis=1)
    ancho, alto = x1 - x0, y1 - y0
    t = np.linspace(0, 1, ancho)[None, :, None]
    relleno = izq[:, None, :] * (1 - t) + der[:, None, :] * t

    borde = 3
    mx = np.clip(np.minimum(np.arange(ancho), ancho - 1 - np.arange(ancho)) / float(borde),
                 0, 1)
    my = np.clip(np.minimum(np.arange(alto), alto - 1 - np.arange(alto)) / float(borde),
                 0, 1)
    peso = (my[:, None] * mx[None, :])[..., None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - peso) + relleno * peso
    return (x0, y0, x1, y1)


def main():
    im = Image.open(PIEZA).convert('RGB')
    a = np.asarray(im).astype(np.float32).copy()

    # 1 · el trazo de la O, con su alfa
    ox0, oy0, ox1, oy1 = O_CAJA
    o = a[oy0 - 2:oy1 + 2, ox0 - 2:ox1 + 2].copy()
    lum = o.mean(axis=-1)
    # el umbral alto deja fuera el verde del recorte: con 95 entraba y dejaba halo
    alfa = np.clip((lum - 130.0) / (235.0 - 130.0), 0, 1)

    # 2 · fuera la C
    zona = borra(a, C_CAJA)
    print('  C borrada en x %d-%d, y %d-%d' % (zona[0], zona[2], zona[1], zona[3]))

    # 3 · la O encima, escalada al hueco de la C y apoyada en su misma linea
    cx0, cy0, cx1, cy1 = C_CAJA
    alto = (cy1 - cy0) + 4
    ancho = int(round((o.shape[1]) * alto / float(o.shape[0])))
    im_o = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
    im_al = Image.fromarray((alfa * 255).astype(np.uint8))
    im_o = im_o.resize((ancho, alto), Image.LANCZOS)
    im_al = im_al.resize((ancho, alto), Image.LANCZOS)
    o = np.asarray(im_o).astype(np.float32)
    al = (np.asarray(im_al).astype(np.float32) / 255.0)[..., None]

    px, py = cx0 - 2, cy0 - 2
    fondo = a[py:py + alto, px:px + ancho]
    a[py:py + alto, px:px + ancho] = fondo * (1 - al) + o * al
    print('  O trasplantada a %dx%d en (%d,%d)' % (ancho, alto, px, py))

    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(PIEZA)

    # control
    Image.open(PIEZA).crop((396, 990, 620, 1100)).resize((896, 440),
                                                         Image.LANCZOS).save(
        os.path.join(RAIZ, 'assets', 'regalos_vp', '_v_ocular.png'))
    print('control -> _v_ocular.png')


if __name__ == '__main__':
    main()
