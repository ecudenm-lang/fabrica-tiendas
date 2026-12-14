# -*- coding: utf-8 -*-
"""Compositor de las imagenes de correo de MARCA4 CHILE (hereda el del ajo).
Paleta del envase y de la tienda: verde #0E5348 / hover #177A69 / acento naranja #E8901A.
Fondo crema #F4F7F5 (verdoso, no el crema calido del ajo)."""
import os
from PIL import Image, ImageDraw, ImageFont

FUENTES = 'D:/CarpetaAnterior/assets/fonts'
BLACK = os.path.join(FUENTES, 'Montserrat-Black.ttf')
EXTRA = os.path.join(FUENTES, 'Montserrat-ExtraBold.ttf')
BOLD = os.path.join(FUENTES, 'Montserrat-Bold.ttf')
VERDE = '#0E5348'; VERDE_OSC = '#0B3F37'; VERDE_HOVER = '#177A69'
NARANJA = '#E8901A'; CREMA = '#F4F7F5'; BLANCO = '#FFFFFF'; TINTA = '#1E2A27'; CLARO = '#DDEDE7'
DEST = 'D:/CarpetaAnterior/KLAVIYO_VP/finales'  # MARCA: tiendas/<slug>/klaviyo/finales


def fuente(r, px):
    return ImageFont.truetype(r, px)


def ancho(d, t, f, esp=0):
    if not esp:
        return d.textlength(t, font=f)
    return sum(d.textlength(c, font=f) for c in t) + esp * (len(t) - 1)


def escribe(d, xy, t, f, color, esp=0, anc='la'):
    x, y = xy
    if anc == 'ma':
        x -= ancho(d, t, f, esp) / 2
    if not esp:
        d.text((x, y), t, font=f, fill=color)
        return
    for c in t:
        d.text((x, y), c, font=f, fill=color)
        x += d.textlength(c, font=f) + esp


def parte(d, t, f, mx, esp=0):
    pals, lin, act = t.split(), [], ''
    for p in pals:
        pr = (act + ' ' + p).strip()
        if act and ancho(d, pr, f, esp) > mx:
            lin.append(act)
            act = p
        else:
            act = pr
    if act:
        lin.append(act)
    return lin


def bloque(d, t, f, color, cx, y, mx, inter=1.06, esp=0, centrado=True):
    lin = parte(d, t, f, mx, esp)
    alto = f.size * inter
    for i, l in enumerate(lin):
        escribe(d, (cx, y + i * alto), l, f, color, esp, 'ma' if centrado else 'la')
    return y + len(lin) * alto


def lienzo(w, h, fondo=CREMA):
    return Image.new('RGB', (w, h), fondo)


def degradado_vertical(w, h, arriba, abajo):
    img = Image.new('RGB', (1, h))
    d = ImageDraw.Draw(img)
    ra, ga, ba = Image.new('RGB', (1, 1), arriba).getpixel((0, 0))
    rb, gb, bb = Image.new('RGB', (1, 1), abajo).getpixel((0, 0))
    for y in range(h):
        t = y / max(1, h - 1)
        d.point((0, y), fill=(int(ra + (rb - ra) * t), int(ga + (gb - ga) * t), int(ba + (bb - ba) * t)))
    return img.resize((w, h))


def velo_inferior(img, color=VERDE, desde=0.42, opacidad=235):
    w, h = img.size
    capa = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    r, g, b = Image.new('RGB', (1, 1), color).getpixel((0, 0))
    y0 = int(h * desde)
    for y in range(y0, h):
        t = (y - y0) / max(1, h - y0)
        d.line([(0, y), (w, y)], fill=(r, g, b, int(opacidad * t)))
    return Image.alpha_composite(img.convert('RGBA'), capa).convert('RGB')


def pastilla(d, cx, y, t, f, relleno, color_texto, pad_x=48, pad_y=22, radio=None):
    w = d.textlength(t, font=f)
    h = f.size
    x0, y0, x1, y1 = cx - w / 2 - pad_x, y, cx + w / 2 + pad_x, y + h + pad_y * 2
    d.rounded_rectangle([x0, y0, x1, y1], radius=radio if radio is not None else (y1 - y0) / 2, fill=relleno)
    d.text((cx, y0 + (y1 - y0) / 2), t, font=f, fill=color_texto, anchor='mm')
    return y1


def guarda(img, nombre, calidad=88):
    os.makedirs(DEST, exist_ok=True)
    if img.width > 1400:
        img = img.resize((1400, int(img.height * 1400 / img.width)), Image.LANCZOS)
    r = os.path.join(DEST, nombre)
    if nombre.endswith('.png'):
        img.save(r, 'PNG', optimize=True)
    else:
        img.save(r, 'JPEG', quality=calidad, optimize=True)
    print('  %-30s %dx%d  %d KB' % (nombre, img.width, img.height, os.path.getsize(r) // 1024))
    return r
