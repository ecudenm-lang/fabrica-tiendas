# -*- coding: utf-8 -*-
"""Quita el fondo con `rembg` (U2Net) — el metodo bueno, y el que no habia probado.

POR QUE ESTE Y NO LO QUE HICE ANTES
  Probe dos caminos y los dos salieron mal:
    · **umbral de luminancia** — agujerea las etiquetas blancas;
    · **inundacion desde los bordes** — arregla eso, pero se cuela por las tapas blancas y
      deja el recorte con mordiscos. Ademas mi recorte por coordenadas cortaba los frascos.

  `rembg` no mira el color: usa un modelo de segmentacion (U2Net) que entiende QUE es el
  objeto. Con eso da igual que el frasco sea blanco sobre blanco. Es lo que corresponde
  usar aqui y me obstine en resolverlo a mano.

ESCALA
  El recorte de las capsulas y el nuestro se ven enfrentados en la comparativa, asi que se
  normalizan a la **misma altura**: si uno sale mas grande, la comparacion visual miente
  antes de que nadie lea una palabra.
"""
import io
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'escenas')
ALTO = 900          # altura comun de los dos recortes de la comparativa


def recorta(origen, salida, caja=None):
    from rembg import remove
    im = Image.open(origen).convert('RGB')
    if caja:
        w, h = im.size
        im = im.crop((int(w * caja[0]), int(h * caja[1]),
                      int(w * caja[2]), int(h * caja[3])))
    sin_fondo = remove(im)
    bb = sin_fondo.getchannel('A').getbbox()
    if bb:
        sin_fondo = sin_fondo.crop(bb)
    # normalizar altura para que los dos lados de la comparativa esten a la misma escala
    k = ALTO / float(sin_fondo.size[1])
    sin_fondo = sin_fondo.resize((max(1, int(sin_fondo.size[0] * k)), ALTO), Image.LANCZOS)
    sin_fondo.save(salida)
    return sin_fondo.size


def main():
    # 1 · las capsulas: la zona de los tres frascos, generosa para no cortarlos
    tam = recorta(os.path.join(RAIZ, 'assets', 'fotos_mx', '16_2.jpg'),
                  os.path.join(DEST, 'cmp_capsulas_limpio.png'),
                  caja=(0.035, 0.145, 0.44, 0.56))
    print('capsulas  %s' % (tam,))

    # 2 · nuestro pack, con el mismo metodo y la misma altura
    tam = recorta(os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_duo.png'),
                  os.path.join(DEST, 'cmp_producto_limpio.png'))
    print('producto  %s' % (tam,))

    # 3 · control: los dos enfrentados sobre el verde de la columna
    a = Image.open(os.path.join(DEST, 'cmp_producto_limpio.png'))
    b = Image.open(os.path.join(DEST, 'cmp_capsulas_limpio.png'))
    esc = 430.0 / ALTO
    a2 = a.resize((int(a.size[0] * esc), int(a.size[1] * esc)), Image.LANCZOS)
    b2 = b.resize((int(b.size[0] * esc), int(b.size[1] * esc)), Image.LANCZOS)
    f = Image.new('RGB', (a2.size[0] + b2.size[0] + 180, 500), (14, 83, 72))
    f.paste(a2, (60, 40), a2)
    f.paste(b2, (a2.size[0] + 120, 40), b2)
    f.save(os.path.join(DEST, '_v_cmp.jpg'), quality=93)
    print('control -> _v_cmp.jpg')


if __name__ == '__main__':
    main()
