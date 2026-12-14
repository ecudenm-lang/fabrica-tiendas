# -*- coding: utf-8 -*-
"""Deja las cuatro piezas de regalo listas para Kaching: cuadradas, sin fondo y a la misma
escala aparente.

POR QUE HAY QUE PREPARARLAS
  En el widget de packs las cuatro se ven UNA AL LADO DE OTRA en filas del mismo alto. Si
  una lleva fondo blanco y las otras no, la del fondo se ve como un recorte pegado; y si
  una ocupa el 95% de su lienzo y otra el 60%, la fila se ve descuadrada aunque las
  imagenes midan lo mismo. Es el mismo fallo que descuadraba la tabla comparativa de la
  PDP, y se arregla igual: **mismo lienzo y misma proporcion de ocupacion**.

  El original ya tenia este paso hecho a mano — en la tienda hay un
  `Kaching-Bundles-gift_card_v2-removebg-preview.png` de 500x500 junto al `gift_card_v2`
  de 1024. Aqui se hace con el metodo de la casa y de una vez para las cuatro.

QUITAR EL FONDO
  `rembg` (U2Net), que es lo que manda para una imagen que YA EXISTE. Los trucos de color
  —umbral de luminancia, inundacion desde los bordes— agujerean las etiquetas blancas y se
  cuelan por las tapas: ya se probaron los dos y los dos salieron mal.

  El camion y la caja YA vienen con alfa (son PNG recortados), asi que a esos no se les
  pasa `rembg`: se les respeta el alfa que traen. `rembg` solo hace falta donde hay fondo
  plano — la giftcard y la portada del libro.
"""
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, 'assets', 'regalos_vp')
DEST = os.path.join(SRC, 'kaching')

LADO = 500          # el lienzo cuadrado que usa el widget
OCUPA = 0.88        # cuanto del lado ocupa el lado mayor de la pieza, igual en las cuatro


def sin_fondo(im):
    from rembg import remove
    return remove(im.convert('RGB'))


def prepara(origen, salida, quitar):
    im = Image.open(origen)
    if quitar:
        im = sin_fondo(im)
    else:
        im = im.convert('RGBA')

    bb = im.getchannel('A').getbbox()
    if bb:
        im = im.crop(bb)

    # misma ocupacion en las cuatro: se escala por el lado MAYOR
    k = (LADO * OCUPA) / float(max(im.size))
    im = im.resize((max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))),
                   Image.LANCZOS)

    lienzo = Image.new('RGBA', (LADO, LADO), (0, 0, 0, 0))
    lienzo.paste(im, ((LADO - im.size[0]) // 2, (LADO - im.size[1]) // 2), im)
    lienzo.save(salida)
    return im.size


def main():
    os.makedirs(DEST, exist_ok=True)
    piezas = [
        # (fichero, quitar fondo con rembg)
        ('VP_envio.png', False),          # ya trae alfa
        ('VP_regalo.png', False),         # ya trae alfa
        ('VP_giftcard.png', True),        # fondo blanco de estudio
        ('VP_giftcard_clp.png', True),
        ('VP_ebook_portada.png', True),   # fondo negro
    ]
    hechas = []
    for nombre, quitar in piezas:
        p = os.path.join(SRC, nombre)
        if not os.path.exists(p):
            print('  falta %s' % nombre)
            continue
        tam = prepara(p, os.path.join(DEST, nombre), quitar)
        print('  %-26s -> %dx%d dentro de %dx%d%s'
              % (nombre, tam[0], tam[1], LADO, LADO, '  (rembg)' if quitar else ''))
        hechas.append(nombre)

    # control: las cinco en fila sobre el verde del widget
    ims = [Image.open(os.path.join(DEST, n)) for n in hechas]
    f = Image.new('RGB', (LADO * len(ims) // 2 + 20, LADO // 2 + 20), (14, 83, 72))
    for i, im in enumerate(ims):
        m = im.resize((LADO // 2, LADO // 2), Image.LANCZOS)
        f.paste(m, (10 + i * (LADO // 2), 10), m)
    f.save(os.path.join(DEST, '_v_fila.png'))
    print('control -> kaching/_v_fila.png')


if __name__ == '__main__':
    main()
