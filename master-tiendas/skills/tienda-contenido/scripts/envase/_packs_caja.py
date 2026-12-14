# -*- coding: utf-8 -*-
"""Los tres packshots de la oferta —1, 3 y 5 cajas— compuestos desde la foto real.

POR QUE COMPONER Y NO GENERAR, Y ESTA VEZ SI ESTA JUSTIFICADO
  La regla de la casa dice que la composicion en codigo solo se justifica cuando el
  generador falla de forma **sistematica y cara**. Aqui esta medido hoy mismo: la etiqueta
  de esta caja se rompio por un caracter en dos piezas seguidas —«CCULAR» sobrevivio a dos
  pasadas de correccion— y hubo que trasplantar una letra a mano.

  `MX_caja.png` es la caja REAL con la etiqueta correcta. Duplicandola, la etiqueta sale
  perfecta por construccion en las tres piezas y no hay nada que verificar con lupa.

QUE HACE QUE NO PAREZCA COPIAR Y PEGAR
  Tres cajas identicas en fila leen como un montaje. Lo que da profundidad son cuatro cosas
  concretas, las mismas que hacen premium a una infografia:
    · **escala decreciente** hacia los lados — las de atras estan mas lejos;
    · un **giro minimo** por caja (1,6 grados por anillo, alternando el sentido): sin el,
      cinco copias del mismo fotograma en fila se leen como calcos estampados;
    · **solape**, para que se vea que hay unas delante de otras;
    · **una sombra de grupo** apoyada en la linea del suelo;
    · un **velo muy leve** sobre las de atras, que es como se lee la distancia.

  Lo que NO funciona, probado: subir las de atras. Suena a perspectiva pero la foto de la
  caja esta tomada casi de frente, asi que subirlas no las aleja — las deja FLOTANDO, y con
  cinco cajas la pieza parecia un montaje de pegatinas. Todas apoyan en la MISMA linea.
  Se dibuja de atras hacia delante, con la del centro al frente: es la forma simetrica que
  escala igual con 3 y con 5.

LA ESCALA ENTRE LAS TRES PIEZAS
  La caja delantera NO mide lo mismo en las tres. Si midiera lo mismo, el lienzo cuadrado
  obligaria al pack de 5 a salirse; y si cada pieza llenara su lienzo por igual, la de 1
  caja se veria como un producto mas grande, que es mentir sobre el tamano. Se baja el
  frente de forma moderada (100% / 88% / 78%): asi las tres estan bien llenas, la cantidad
  se lee de un vistazo y ninguna aparenta otro tamano de producto.

SIN FONDO
  `rembg` sobre la foto original, que es lo que manda para una imagen que ya existe.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAJA = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_caja.png')
DEST = os.path.join(RAIZ, 'assets', 'packs_vp')

LIENZO = 1600
BASE = int(LIENZO * 0.90)        # la linea donde apoya la caja delantera
FRENTE = {1: 0.82, 3: 0.74, 5: 0.66}   # alto de la caja delantera respecto al lienzo
PASO_ESCALA = 0.955              # apenas un 4,5% por anillo: quedan casi a la par
SOLAPE = 0.58                    # cuanto avanza en x de una caja a la siguiente
GIRO = 1.6                       # grados por anillo; suficiente para romper el calco


def recorta():
    """La caja sin fondo. rembg, que es el metodo de la casa para lo que ya existe."""
    cache = os.path.join(DEST, '_caja_sin_fondo.png')
    if os.path.exists(cache):
        return Image.open(cache).convert('RGBA')
    from rembg import remove
    im = remove(Image.open(CAJA).convert('RGB'))
    bb = im.getchannel('A').getbbox()
    if bb:
        im = im.crop(bb)
    os.makedirs(DEST, exist_ok=True)
    im.save(cache)
    return im


def sombra(lienzo, cx, base, ancho, fuerza):
    """Sombra de contacto elíptica bajo una caja. Va en el alfa, asi que funciona sobre
    fondo claro y desaparece sobre fondo oscuro, que es lo que se quiere."""
    capa = Image.new('L', lienzo.size, 0)
    d = ImageDraw.Draw(capa)
    rx, ry = int(ancho * 0.62), max(4, int(ancho * 0.11))
    d.ellipse([cx - rx, base - ry, cx + rx, base + ry], fill=int(255 * fuerza))
    capa = capa.filter(ImageFilter.GaussianBlur(ancho * 0.075))
    tinta = Image.new('RGBA', lienzo.size, (14, 40, 34, 0))
    tinta.putalpha(capa)
    return Image.alpha_composite(lienzo, tinta)


def velo(im, k):
    """Oscurece y desatura muy poco lo que esta detras: asi se lee la distancia."""
    if k <= 0:
        return im
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= (1.0 - k)
    a[..., :3] += 255 * k * 0.10          # un pelo de bruma, no negro puro
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def compone(caja, n):
    lienzo = Image.new('RGBA', (LIENZO, LIENZO), (0, 0, 0, 0))
    alto_frente = int(LIENZO * FRENTE[n])
    k = alto_frente / float(caja.size[1])
    ancho_frente = int(caja.size[0] * k)

    # posiciones: 0 = centro (al frente), luego pares hacia los lados
    anillos = []
    for i in range(n):
        paso = (i + 1) // 2                       # 0,1,1,2,2,...
        lado = 1 if i % 2 == 1 else -1
        anillos.append((paso, 0 if paso == 0 else lado))
    # de atras hacia delante
    anillos.sort(key=lambda t: -t[0])

    for paso, lado in anillos:
        esc = k * (PASO_ESCALA ** paso)
        w = max(1, int(caja.size[0] * esc))
        h = max(1, int(caja.size[1] * esc))
        cx = LIENZO // 2 + int(lado * paso * ancho_frente * SOLAPE)
        base = BASE                     # todas apoyan en la misma linea

        lienzo = sombra(lienzo, cx, base, w, 0.34 if paso == 0 else 0.24)
        pieza = velo(caja.resize((w, h), Image.LANCZOS), 0.06 * paso)
        ang = -GIRO * paso * (lado or 1)
        if ang:
            pieza = pieza.rotate(ang, resample=Image.BICUBIC, expand=True)
        lienzo.paste(pieza, (cx - pieza.size[0] // 2, base - pieza.size[1]), pieza)

    bb = lienzo.getchannel('A').getbbox()
    return lienzo.crop(bb) if bb else lienzo


def cuadra(im, lado=500, ocupa=0.90):
    k = (lado * ocupa) / float(max(im.size))
    m = im.resize((max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))), Image.LANCZOS)
    out = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    out.paste(m, ((lado - m.size[0]) // 2, (lado - m.size[1]) // 2), m)
    return out


def main():
    os.makedirs(DEST, exist_ok=True)
    caja = recorta()
    print('  caja sin fondo %s' % (caja.size,))

    hechas = []
    for n in (1, 3, 5):
        im = compone(caja, n)
        f = os.path.join(DEST, 'VP_pack_%d.png' % n)
        im.save(f)
        cuadra(im).save(os.path.join(DEST, 'VP_pack_%d_500.png' % n))
        print('  pack de %d  ->  %s  (y su 500x500)' % (n, im.size))
        hechas.append(f)

    # control sobre los dos fondos en los que se va a ver
    tiras = []
    for fondo in ((255, 255, 255), (14, 83, 72)):
        anchos = 0
        ims = []
        for f in hechas:
            im = Image.open(f)
            im.thumbnail((380, 380), Image.LANCZOS)
            ims.append(im)
            anchos += im.size[0] + 20
        t = Image.new('RGB', (anchos + 20, 400), fondo)
        x = 20
        for im in ims:
            t.paste(im, (x, 400 - im.size[1] - 10), im)
            x += im.size[0] + 20
        tiras.append(t)
    W = max(t.size[0] for t in tiras)
    f = Image.new('RGB', (W, sum(t.size[1] for t in tiras)), (0, 0, 0))
    y = 0
    for t in tiras:
        f.paste(t, (0, y))
        y += t.size[1]
    f.save(os.path.join(DEST, '_v_packs.png'))
    print('control -> _v_packs.png')


if __name__ == '__main__':
    main()
