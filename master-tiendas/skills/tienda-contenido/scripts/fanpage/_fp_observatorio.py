# -*- coding: utf-8 -*-
"""Identidad de la pagina de Facebook «Observatorio de Salud Visual».

DOS DECISIONES DE FONDO

1 · NO puede parecer la pagina de Marca4.
    Es una pagina nativa: su trabajo es leerse como divulgacion, no como marca. Si lleva el
    verde del envase, el lector ata las dos cosas en un segundo y se cae el camuflaje —
    Megan Keller RGN no se parece a Marca3, y por eso funciona. Paleta propia:
    **azul petroleo profundo + oro apagado**, que es el registro academico/institucional.

2 · La tipografia se COMPONE, no se genera.
    Hoy mismo pagamos dos veces el precio de la letra inventada («CCULAR» sobrevivio a dos
    tiradas). Aqui todo el valor esta en el texto y en dos formas geometricas, asi que el
    generador no aporta nada y solo puede estropearlo. Se dibuja a 4x y se reduce, que es
    como se consigue el antialiasing sin depender de nadie.

EL EMBLEMA
  Un ojo que es a la vez un objetivo optico: la almendra del parpado, el iris, y tres
  anillos concentricos que en un observatorio son la lente y en una cara son el ojo. Sin
  texto dentro, porque en el feed la foto de perfil se ve a **40 px** y cualquier palabra
  ahi es una mancha.

MEDIDAS
  · perfil  1024x1024 (Facebook lo recorta a circulo: nada importante fuera del circulo)
  · portada 1640x624, con lo importante en la banda central porque en movil recorta a los
    lados y en escritorio por abajo.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'fp_observatorio')

FONDO = (13, 42, 56)          # azul petroleo profundo
FONDO2 = (8, 28, 38)          # el degradado hacia el borde
ORO = (198, 164, 92)          # oro apagado, academico
CREMA = (240, 236, 227)
BLANCO = (255, 255, 255)

SERIF = [r'C:\Windows\Fonts\georgiab.ttf', r'C:\Windows\Fonts\georgia.ttf',
         r'C:\Windows\Fonts\times.ttf']
SANS = [r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arial.ttf']
SANS_B = [r'C:\Windows\Fonts\segoeuisb.ttf', r'C:\Windows\Fonts\segoeuib.ttf',
          r'C:\Windows\Fonts\arialbd.ttf']


def fuente(lista, px):
    for f in lista:
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def espaciado(d, xy, texto, font, fill, tracking):
    """Dibuja con letter-spacing. PIL no lo trae, y sin el las versalitas se apelmazan."""
    x, y = xy
    for ch in texto:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x - tracking


def ancho_espaciado(d, texto, font, tracking):
    return sum(d.textlength(c, font=font) for c in texto) + tracking * (len(texto) - 1)


def degradado(size, c1, c2, radial=True):
    w, h = size
    im = Image.new('RGB', size, c1)
    px = im.load()
    cx, cy = w / 2.0, h / 2.0
    rmax = math.hypot(cx, cy)
    for y in range(h):
        for x in range(0, w, 2):
            t = (math.hypot(x - cx, y - cy) / rmax) if radial else (y / float(h))
            t = min(1.0, t ** 1.15)
            c = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
            px[x, y] = c
            if x + 1 < w:
                px[x + 1, y] = c
    return im


def emblema(lado, grosor=1.0):
    """El ojo-objetivo, dibujado a 4x y reducido."""
    S = lado * 4
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2.0

    # tres anillos concentricos: la lente del observatorio
    for r, w, col in ((S * 0.470, S * 0.012, ORO),
                      (S * 0.408, S * 0.005, (ORO[0], ORO[1], ORO[2], 150)),
                      (S * 0.352, S * 0.004, (ORO[0], ORO[1], ORO[2], 90))):
        d.ellipse([c - r, c - r, c + r, c + r], outline=col, width=int(w * grosor))

    # la almendra del ojo: dos arcos que se encuentran en las comisuras
    aw, ah = S * 0.300, S * 0.150
    d.arc([c - aw, c - ah * 1.35, c + aw, c + ah * 1.55], 180, 360,
          fill=CREMA, width=int(S * 0.017))
    d.arc([c - aw, c - ah * 1.55, c + aw, c + ah * 1.35], 0, 180,
          fill=CREMA, width=int(S * 0.017))

    # el iris y la pupila
    ri = S * 0.088
    d.ellipse([c - ri, c - ri, c + ri, c + ri], outline=CREMA, width=int(S * 0.016))
    rp = S * 0.036
    d.ellipse([c - rp, c - rp, c + rp, c + rp], fill=CREMA)
    # el destello, que es lo que hace que un circulo se lea como un OJO
    rb = S * 0.016
    d.ellipse([c - rp * 0.15 + rb, c - rp - rb * 0.2,
               c - rp * 0.15 + rb * 3, c - rp + rb * 1.8], fill=FONDO)
    return im.resize((lado, lado), Image.LANCZOS)


def perfil():
    L = 1024
    im = degradado((L, L), FONDO, FONDO2)
    e = emblema(int(L * 0.74))
    im.paste(e, ((L - e.size[0]) // 2, (L - e.size[1]) // 2), e)
    return im


def portada():
    W, H = 1640, 624
    im = degradado((W, H), FONDO, FONDO2)
    d = ImageDraw.Draw(im)

    f_nom = fuente(SERIF, 74)
    f_sub = fuente(SANS, 27)
    f_pie = fuente(SANS_B, 21)

    # El conjunto va CENTRADO a proposito: Facebook recorta la portada por los lados en
    # movil, asi que todo lo que este pegado a un borde desaparece en el telefono. Con el
    # emblema y el texto como un bloque unico centrado, sobrevive a cualquier recorte
    # horizontal.
    l1, l2 = 'Observatorio', 'de Salud Visual'
    sub = 'Divulgación e informes sobre el cuidado de la vista'
    anch_txt = max(d.textlength(l1, font=f_nom), d.textlength(l2, font=f_nom),
                   d.textlength(sub, font=f_sub))
    emb = 206
    gap = 62
    total = emb + gap + anch_txt
    x0 = int((W - total) / 2)

    e = emblema(emb)
    im.paste(e, (x0, (H - e.size[1]) // 2 - 6), e)

    x = int(x0 + emb + gap)
    d.text((x, 196), l1, font=f_nom, fill=CREMA)
    d.text((x, 282), l2, font=f_nom, fill=CREMA)
    d.line([(x, 386), (x + 96, 386)], fill=ORO, width=4)
    d.text((x, 414), sub, font=f_sub, fill=(176, 192, 200))
    espaciado(d, (x, 462), 'CHILE · 2026', f_pie, ORO, 4)
    return im


def main():
    os.makedirs(DEST, exist_ok=True)
    p = perfil()
    p.save(os.path.join(DEST, 'OSV_perfil.png'))
    c = portada()
    c.save(os.path.join(DEST, 'OSV_portada.png'))

    # control: el perfil como lo ve Facebook — circulo, y a 40 px en el feed
    prev = Image.new('RGB', (1100, 830), (24, 26, 28))
    m = Image.new('L', p.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, p.size[0] - 1, p.size[1] - 1), fill=255)
    for i, lado in enumerate((320, 128, 40)):
        r = p.resize((lado, lado), Image.LANCZOS)
        mm = m.resize((lado, lado), Image.LANCZOS)
        prev.paste(r, (40 + i * 360, 40), mm)
        ImageDraw.Draw(prev).text((40 + i * 360, 40 + lado + 12),
                                  '%d px' % lado, fill=(200, 200, 200))
    cc = c.resize((1000, int(624 * 1000 / 1640)), Image.LANCZOS)
    prev.paste(cc, (50, 420))
    # la banda que SI se ve en movil: Facebook recorta a los lados
    dd = ImageDraw.Draw(prev)
    seg = int(1000 * 0.78)
    x0 = 50 + (1000 - seg) // 2
    dd.rectangle([x0, 420, x0 + seg, 420 + cc.size[1]], outline=(230, 80, 80), width=2)
    dd.text((x0 + 6, 424), 'zona visible en movil', fill=(230, 80, 80))
    prev.save(os.path.join(DEST, '_v_preview.png'))
    print('  perfil  %s' % (p.size,))
    print('  portada %s' % (c.size,))
    print('  control -> _v_preview.png')


if __name__ == '__main__':
    main()
