# -*- coding: utf-8 -*-
"""Rehace la giftcard del ajo como Marca4, editando la pieza en vez de regenerarla.

POR QUE EDITAR
  La tarjeta ya esta bien resuelta: el negro con la trama de rayas, el filete dorado, el
  satinado del lazo y la sombra proyectada. Lo unico que no es de esta marca son TRES cosas
  —el color del lazo, el wordmark y la cifra—, y las tres se pueden cambiar de forma exacta.
  Regenerarla es volver a tirar los dados con el filete y el satinado para arreglar eso.

LAS TRES EDICIONES
  1. **El lazo**: misma rotacion de tono que el camion y la caja (`_recolorea_regalos.py`),
     solo sobre el familiar rojo. Conserva V, asi que el brillo del raso sobrevive.
  2. **El wordmark**: la trama del fondo son RAYAS VERTICALES, asi que un parche tomado
     mas abajo en las mismas columnas encaja perfecto — las rayas siguen alineadas. Encima
     va el wordmark blanco de Marca4, escalado al mismo ancho que tenia Marca3.
  3. **La cifra**: se dejan DOS versiones porque la denominacion es decision del usuario —
     `$20` (rebrand a secas) y `$20.000` (el valor real en Chile, que es lo que dice la
     lista de precios). `$20.000` no cabe al tamano original: son 7 caracteres donde habia
     3, y a la izquierda esta el lazo. Se ajusta el cuerpo para que quepa en el mismo hueco.

Las cajas de los dos textos no van a ojo: salen de medir los pixeles blancos dentro de la
tarjeta (`_mide()`), asi que si algun dia cambia la pieza base el script se reubica solo.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(RAIZ, 'assets', 'regalos_ref')
LOGO = os.path.join(RAIZ, 'assets', 'logo', 'marca4_logo_blanco.png')
DEST = os.path.join(RAIZ, 'assets', 'regalos_vp')

VERDE_H = 168.0 / 360.0     # el tono del verde del envase
SAT = 0.88
SAT_MIN = 0.12

FUENTES = [r'C:\Windows\Fonts\segoeuib.ttf', r'C:\Windows\Fonts\arialbd.ttf',
           r'C:\Windows\Fonts\Arialbd.ttf', r'C:\Windows\Fonts\seguisb.ttf']


def recolorea(im):
    """Rota al verde solo el familiar rojo, conservando el sombreado (V)."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255.0
    rgb, alfa = a[..., :3], a[..., 3:]
    mx, mn = rgb.max(-1), rgb.min(-1)
    dif, v = mx - mn, mx
    s = np.where(mx > 0, dif / np.maximum(mx, 1e-6), 0)
    h = np.zeros_like(mx)
    m = dif > 1e-6
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    i = m & (mx == r); h[i] = ((g[i] - b[i]) / dif[i]) % 6
    i = m & (mx == g); h[i] = ((b[i] - r[i]) / dif[i]) + 2
    i = m & (mx == b); h[i] = ((r[i] - g[i]) / dif[i]) + 4
    h = (h * 60) % 360
    rojo = ((h >= 330) | (h <= 25)) & (s >= SAT_MIN)
    hn = np.where(rojo, VERDE_H * 360, h)
    sn = np.where(rojo, np.clip(s * SAT, 0, 1), s)
    hh = hn / 60.0
    c = v * sn
    x = c * (1 - np.abs((hh % 2) - 1))
    mc = v - c
    z = np.zeros_like(c)
    tr = np.floor(hh).astype(int) % 6
    tab = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    out = np.zeros_like(rgb)
    for k, (rr, gg, bb) in enumerate(tab):
        sel = tr == k
        out[..., 0][sel] = rr[sel]; out[..., 1][sel] = gg[sel]; out[..., 2][sel] = bb[sel]
    out = out + mc[..., None]
    fin = np.concatenate([np.clip(out, 0, 1), alfa], -1)
    return Image.fromarray((fin * 255).astype(np.uint8), 'RGBA'), float(rojo.mean())


def _mide(im):
    """Devuelve las cajas del wordmark y de la cifra midiendo el blanco de la tarjeta."""
    a = np.asarray(im.convert('RGB')).astype(int)
    rng = a.max(-1) - a.min(-1)
    blanco = (a.min(-1) > 195) & (rng < 28)
    osc = a.max(-1) < 110
    ys, xs = np.where(osc)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    m = np.zeros_like(blanco)
    m[y0:y1, x0:x1] = blanco[y0:y1, x0:x1]

    def seg(v, minlen):
        out, ini = [], None
        for i, val in enumerate(v):
            if val > 0 and ini is None:
                ini = i
            elif val == 0 and ini is not None:
                if i - ini > minlen:
                    out.append((ini, i))
                ini = None
        if ini is not None:
            out.append((ini, len(v)))
        return out

    bandas = seg(m.sum(1), 6)
    cajas = {}
    for ya, yb in bandas:
        xs2 = seg(m[ya:yb].sum(0), 6)
        if not xs2:
            continue
        xa, xb = xs2[0][0], xs2[-1][1]
        if xb - xa > 250:
            cajas['wordmark'] = (xa, ya, xb, yb)
        elif 40 < xb - xa < 160 and xa > (x0 + x1) * 0.55:
            cajas['cifra'] = (xa, ya, xb, yb)
    cajas['tarjeta'] = (x0, y0, x1, y1)
    return cajas


def parche_vertical(im, caja, dy, ref=None):
    """Tapa `caja` con un trozo de las MISMAS columnas tomado `dy` pixeles mas abajo.

    Las rayas del fondo son verticales, asi que bajar no las desalinea. Lo que SI cambia al
    bajar es el brillo: la tarjeta tiene un degradado vertical medido —media 44,6 arriba
    contra 25,5 abajo— y sin corregirlo el parche se ve como un bloque mas oscuro detras
    del texto. Por eso se iguala la media del parche a la de una ventana de referencia
    tomada en las MISMAS filas (`ref`), que es donde el degradado vale lo mismo.
    """
    x0, y0, x1, y1 = caja
    m = 8
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    a = np.asarray(im.crop((x0, y0 + dy, x1, y1 + dy)).convert('RGBA')).astype(np.float32)

    if ref:
        # Se cose por las DOS COSTURAS. Una correccion con un solo factor no sirve porque
        # el degradado no es solo vertical: medido, en las filas del wordmark la media cae
        # de 40,1 en x=135 a 18,8 en x=700. Copiando en vertical la x no cambia, asi que el
        # degradado horizontal viaja intacto y solo hay que corregir el vertical — y eso se
        # hace con una rampa lineal entre lo que valen las filas justo ENCIMA y justo
        # DEBAJO del hueco, medidas en las mismas columnas.
        d = np.asarray(im.convert('RGB')).astype(np.float32)
        abajo = d[y1 + 3:y1 + 14, x0:x1].mean()
        borde_b = a[-11:, :, :3].mean()
        if ref == 'abajo':
            # El hueco del "$20" toca por arriba el FILETE DORADO: medido, las filas
            # 264-274 en esas columnas llegan a 211 de maximo. Tomar ahi la referencia
            # dispara el factor y deja el bloque claro que ya salio una vez. Ahi el
            # degradado ademas es plano (20,4 arriba contra 19,1 abajo, un 6%), asi que
            # basta un factor constante cosido por la costura de abajo.
            if borde_b > 1:
                a[..., :3] = np.clip(a[..., :3] * (abajo / borde_b), 0, 255)
        else:
            arriba = d[max(0, y0 - 14):y0 - 3, x0:x1].mean()
            borde_a = a[:11, :, :3].mean()
            if borde_a > 1 and borde_b > 1:
                ka, kb = arriba / borde_a, abajo / borde_b
                k = np.linspace(ka, kb, a.shape[0])[:, None, None]
                a[..., :3] = np.clip(a[..., :3] * k, 0, 255)
    im.paste(Image.fromarray(a.astype(np.uint8), 'RGBA'), (x0, y0))
    return (x0, y0, x1, y1)


def fuente(px):
    for f in FUENTES:
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def escribe_centrado(im, caja, texto, color=(248, 248, 248)):
    """Ajusta el cuerpo hasta que el texto quepa en la caja y lo centra."""
    x0, y0, x1, y1 = caja
    ancho, alto = x1 - x0, y1 - y0
    px = alto
    for _ in range(60):
        f = fuente(px)
        bb = ImageDraw.Draw(im).textbbox((0, 0), texto, font=f)
        if (bb[2] - bb[0]) <= ancho and (bb[3] - bb[1]) <= alto:
            break
        px -= 2
    d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), texto, font=f)
    d.text((x0 + (ancho - (bb[2] - bb[0])) / 2 - bb[0],
            y0 + (alto - (bb[3] - bb[1])) / 2 - bb[1]), texto, font=f, fill=color)
    return px


def main():
    os.makedirs(DEST, exist_ok=True)
    base = Image.open(os.path.join(REF, 'gift_card_v2.png')).convert('RGBA')
    cajas = _mide(base)
    print('  cajas medidas: %s' % {k: v for k, v in cajas.items()})

    verde, frac = recolorea(base)
    print('  lazo recoloreado (%.0f%% del lienzo era del familiar rojo)' % (frac * 100))

    # 2 · fuera el wordmark viejo, dentro el nuestro
    wm = cajas['wordmark']
    #  referencia en las MISMAS filas del wordmark, a su derecha y antes del lazo
    zona = parche_vertical(verde, wm, dy=140, ref=True)
    logo = Image.open(LOGO).convert('RGBA')
    bb = logo.getchannel('A').getbbox()
    logo = logo.crop(bb)
    anchura = wm[2] - wm[0]
    k = anchura / float(logo.size[0])
    logo = logo.resize((int(logo.size[0] * k), int(logo.size[1] * k)), Image.LANCZOS)
    px = wm[0]
    py = wm[1] + ((wm[3] - wm[1]) - logo.size[1]) // 2
    verde.paste(logo, (px, py), logo)
    print('  wordmark Marca4 a %dx%d en (%d,%d)' % (logo.size + (px, py)))

    verde.convert('RGB').save(os.path.join(DEST, 'VP_giftcard.png'))
    print('  VP_giftcard.png  (mantiene "$20")')

    # 3 · la variante con el valor chileno
    #
    #   `$20.000` no cabe donde estaba `$20`: son siete caracteres donde habia tres y a la
    #   izquierda arranca el lazo. Ensanchar el hueco hacia alli obliga a tapar lazo, y el
    #   parche se lleva por delante el raso y el filete dorado — se probo y quedaba un
    #   rectangulo con trozos de cinta dentro.
    #
    #   Asi que la cifra se MUEVE abajo a la derecha, dentro del marco, que es donde muchas
    #   tarjetas de regalo ponen el valor y donde hay rayado limpio de sobra (medido:
    #   x 600-890 / y 600-720 tiene maximo 32 y rango 5, o sea negro parejo).
    clp = verde.copy()
    cifra = cajas.get('cifra')
    if cifra:
        #  referencia en las mismas filas del "$20": el negro limpio de la izquierda
        parche_vertical(clp, cifra, dy=290, ref='abajo')
    hueco = (632, 612, 884, 684)   # rayado limpio medido: max 32, rango 5
    cuerpo = escribe_centrado(clp, hueco, '$20.000')
    print('  VP_giftcard_clp.png  ("$20.000" a %d px, abajo a la derecha)' % cuerpo)
    clp.convert('RGB').save(os.path.join(DEST, 'VP_giftcard_clp.png'))

    # control
    a = Image.open(os.path.join(REF, 'gift_card_v2.png')).convert('RGB')
    b = Image.open(os.path.join(DEST, 'VP_giftcard.png'))
    c = Image.open(os.path.join(DEST, 'VP_giftcard_clp.png'))
    for im in (a, b, c):
        im.thumbnail((420, 420), Image.LANCZOS)
    f = Image.new('RGB', (a.size[0] * 3 + 60, a.size[1] + 20), (255, 255, 255))
    for i, im in enumerate((a, b, c)):
        f.paste(im, (15 + i * (a.size[0] + 15), 10))
    f.save(os.path.join(DEST, '_v_giftcard.png'))
    print('control -> _v_giftcard.png')


if __name__ == '__main__':
    main()
