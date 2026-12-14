# -*- coding: utf-8 -*-
"""Compone las opciones de portada sobre la FOTO medica, y dos perfiles de monograma.

POR QUE EL PERFIL YA NO LLEVA UN OJO
  Lo pidio el usuario y ademas es lo correcto: una publicacion medica no pone un dibujo de
  un ojo en su avatar, pone su **monograma**. Es lo que hacen las revistas — dos o tres
  letras bien puestas sobre un color plano. Y tiene una ventaja practica que el dibujo no
  tenia: a **40 px**, que es como se ve en el feed, tres letras siguen siendo tres letras,
  mientras que las marcas de graduacion del emblema anterior desaparecian.

  Las letras van compuestas, no generadas. Es lo unico que el modelo rompe.

DOS FONDOS DE AVATAR, y no es indiferente
  · **tinta** (letras claras sobre azul pizarra): recorta contra el fondo blanco del feed,
    asi que el avatar se ve como un circulo definido incluso a 40 px;
  · **papel** (letras oscuras sobre hueso): mas editorial y hace juego con la portada, pero
    a 40 px sobre un feed blanco casi no tiene borde y se difumina.
  Se generan las dos para poder compararlas al tamano real, que es la unica forma honesta
  de elegir.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'fp_observatorio')

W, H = 1640, 624
INK = (58, 74, 88)
PAPEL = (243, 241, 236)

SERIF = [r'C:\Windows\Fonts\georgiab.ttf', r'C:\Windows\Fonts\georgia.ttf']
SANS = [r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arial.ttf']
SANS_B = [r'C:\Windows\Fonts\segoeuisb.ttf', r'C:\Windows\Fonts\segoeuib.ttf']


def fuente(lista, px):
    for f in lista:
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def espaciado(d, xy, texto, font, fill, tracking, medir=False):
    x, y = xy
    for ch in texto:
        if not medir:
            d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x - tracking - xy[0]


def portada(foto):
    im = Image.open(os.path.join(DEST, foto)).convert('RGB')
    fw, fh = im.size
    alto = int(fw / (W / float(H)))
    y0 = (fh - alto) // 2
    im = im.crop((0, y0, fw, y0 + alto)).resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)

    f_nom = fuente(SERIF, 72)
    f_sub = fuente(SANS, 25)
    f_pie = fuente(SANS_B, 19)
    SUAVE = tuple(min(255, int(c + (255 - c) * 0.35)) for c in INK)

    x = int(W * 0.10)
    d.text((x, 168), 'Observatorio', font=f_nom, fill=INK)
    d.text((x, 252), 'de Salud Visual', font=f_nom, fill=INK)
    d.line([(x, 358), (x + 88, 358)], fill=INK, width=3)
    d.text((x, 386), 'Divulgación e informes sobre el cuidado de la vista',
           font=f_sub, fill=SUAVE)
    espaciado(d, (x, 432), 'CHILE · 2026', f_pie, SUAVE, 4)
    return im


def monograma(fondo, tinta, borde=None):
    """OSV compuesto a 4x y reducido: asi el trazo queda limpio a cualquier tamano."""
    L, S = 1024, 4096
    im = Image.new('RGB', (S, S), fondo)
    d = ImageDraw.Draw(im)
    if borde:
        w = int(S * 0.018)
        d.ellipse([w, w, S - w, S - w], outline=borde, width=w)

    f = fuente(SERIF, int(S * 0.30))
    txt = 'OSV'
    tr = int(S * 0.022)
    anch = espaciado(d, (0, 0), txt, f, tinta, tr, medir=True)
    bb = d.textbbox((0, 0), txt, font=f)
    x = (S - anch) / 2.0
    y = S / 2.0 - (bb[3] + bb[1]) / 2.0 - S * 0.035
    espaciado(d, (x, y), txt, f, tinta, tr)

    # la regla fina bajo el monograma, que es lo que lo hace cabecera y no inicial suelta
    rw = int(S * 0.16)
    ry = int(y + (bb[3] - bb[1]) + S * 0.085)
    d.line([(S / 2 - rw / 2, ry), (S / 2 + rw / 2, ry)], fill=tinta, width=int(S * 0.008))
    return im.resize((L, L), Image.LANCZOS)


def main():
    fotos = [('instrumento', 'OSV_foto_instrumento.png'),
             ('escritorio', 'OSV_foto_escritorio.png')]
    perfiles = [('tinta', monograma(INK, PAPEL)),
                ('papel', monograma(PAPEL, INK, borde=INK))]

    for n, p in perfiles:
        p.save(os.path.join(DEST, 'OSV_perfil_%s.png' % n))
    portadas = []
    for n, f in fotos:
        c = portada(f)
        c.save(os.path.join(DEST, 'OSV_portada_%s.png' % n))
        portadas.append((n, c))

    # ── control: los avatares a tamano real sobre el blanco del feed ──────────
    prev = Image.new('RGB', (1140, 1080), (255, 255, 255))
    dd = ImageDraw.Draw(prev)
    m = Image.new('L', (1024, 1024), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 1023, 1023), fill=255)
    y = 30
    for n, p in perfiles:
        dd.text((40, y), 'perfil «%s»' % n, fill=(60, 60, 60))
        for i, lado in enumerate((150, 90, 40)):
            r = p.resize((lado, lado), Image.LANCZOS)
            prev.paste(r, (200 + i * 200, y - 8), m.resize((lado, lado), Image.LANCZOS))
            dd.text((200 + i * 200, y + 160), '%d px' % lado, fill=(120, 120, 120))
        y += 210
    y += 10
    for n, c in portadas:
        cc = c.resize((1040, int(H * 1040 / W)), Image.LANCZOS)
        prev.paste(cc, (50, y))
        dd.text((56, y + 6), 'portada «%s»' % n, fill=(200, 60, 60))
        y += cc.size[1] + 24
    prev.save(os.path.join(DEST, '_v_opciones.png'))
    print('  2 perfiles · 2 portadas · control -> _v_opciones.png')


if __name__ == '__main__':
    main()
