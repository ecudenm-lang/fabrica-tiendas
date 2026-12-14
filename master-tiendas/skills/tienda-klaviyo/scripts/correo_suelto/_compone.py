# -*- coding: utf-8 -*-
"""Imágenes del correo «nuevo envase» (Marca2 CL) a 2x (1200 px de ancho) desde los PNG transparentes del empaque."""
from PIL import Image, ImageFilter, ImageDraw
import os
F = 'fotos'


def recorta(n):
    im = Image.open(os.path.join(F, n)).convert('RGBA'); return im.crop(im.getbbox())


def alto(im, h):
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def sombra(lienzo, im, x, y, blur=28, op=95, dy=18):
    a = im.split()[3].point(lambda v: op if v > 10 else 0)
    s = Image.new('RGBA', im.size, (10, 40, 30, 0)); s.putalpha(a)
    pad = blur * 3; base = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); base.paste(s, (pad, pad), s)
    base = base.filter(ImageFilter.GaussianBlur(blur)); lienzo.alpha_composite(base, (x - pad + 6, y - pad + dy))
    lienzo.alpha_composite(im, (x, y))


def fondo(w, h, c1, c2):
    g = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(g)
    for yy in range(h):
        t = yy / h; d.line([(0, yy), (w, yy)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    return g


bot1, bot2 = recorta('drenaje.png'), recorta('clorofila.png')
caja_v, caja_c = recorta('f2a.png'), recorta('f1b.png')     # verde (N°2) y café (N°1), vista con frente
print('frascos', bot1.size, bot2.size, 'cajas', caja_v.size, caja_c.size)

# ---------- HERO 1200x1000 ----------
W, H = 1200, 1000
L = fondo(W, H, (246, 241, 230), (226, 236, 222))
d = ImageDraw.Draw(L); d.ellipse((150, 120, 1050, 1020), fill=(214, 230, 210, 255))
cv, cc = alto(caja_v, 700), alto(caja_c, 700)
b1, b2 = alto(bot1, 560), alto(bot2, 560)
suelo = 930
sombra(L, cc, 190, suelo - cc.height - 40); sombra(L, cv, W - 190 - cv.width, suelo - cv.height - 40)
sombra(L, b1, W // 2 - b1.width - 10, suelo - b1.height, blur=22, op=120, dy=12)
sombra(L, b2, W // 2 + 10, suelo - b2.height, blur=22, op=120, dy=12)
L.convert('RGB').save('hero_nuevo_envase.jpg', quality=88)


# ---------- tarjetas por ritual 1200x900 ----------
def tarjeta(caja, bot, c1, c2, nombre):
    T = fondo(1200, 900, c1, c2)
    cj, bt = alto(caja, 760), alto(bot, 620)
    x0 = (1200 - cj.width - bt.width + 40) // 2
    sombra(T, cj, x0, 860 - cj.height - 20); sombra(T, bt, x0 + cj.width - 40, 860 - bt.height, blur=22, op=120, dy=12)
    T.convert('RGB').save(nombre, quality=88)


tarjeta(caja_c, bot1, (247, 240, 228), (236, 224, 205), 'ritual1.jpg')
tarjeta(caja_v, bot2, (242, 247, 236), (222, 238, 214), 'ritual2.jpg')
print('ok')
