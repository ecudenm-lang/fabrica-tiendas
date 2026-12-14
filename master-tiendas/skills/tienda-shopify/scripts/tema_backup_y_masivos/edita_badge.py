# -*- coding: utf-8 -*-
# Foto principal Marca2 CL: en el círculo verde, «EN / 24/48 HRS» → «A TODO / CHILE». «Envio», el círculo y el resto
# de la foto quedan idénticos (solo se repinta el interior verde donde estaban las letras blancas).
#   python edita_badge.py <entrada> <salida>
import sys
import numpy as np
import scipy.ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

FONT = r'C:\Users\<usuario>\AppData\Local\Temp\claude\2fb303917bd77393\a6c1ce8f-702b-4dfc-9d72-cf758c17bee3\scratchpad\fonts\Outfit.ttf'
ent, sal = sys.argv[1], sys.argv[2]
im = Image.open(ent).convert('RGB'); W, H = im.size; a = np.asarray(im).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
k = W / 1080
yy, xx = np.mgrid[0:H, 0:W]
# 1) interior verde oscuro del círculo: la mancha oscura conectada alrededor de (885, 545)@1080 (el anillo menta la aísla)
oscuro = (g < 120) & (r < 80) & (b < 100) & (g > r + 10)
cerca = np.hypot(yy - 545 * k, xx - 885 * k) < 130 * k
lab, _ = ndi.label(oscuro & cerca)
caja = lab[int(505 * k):int(585 * k), int(845 * k):int(925 * k)]
interior = lab == np.bincount(caja[caja > 0]).argmax()
lleno = ndi.binary_fill_holes(interior)            # incluye las letras (agujeros)
ys, xs = np.where(lleno)
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
R = ((xs.max() - xs.min()) + (ys.max() - ys.min())) / 4
# 2) letras blancas puras debajo de «Envio» (la menta tiene mucho más verde que rojo: queda fuera)
mx, mn = a.max(-1), a.min(-1)
blanco = lleno & (g > 185) & (r > 140)   # letras claras: «Envio» y «EN» en menta, «24/48 HRS» en blanco
filas = np.where(blanco.any(1))[0]
grupos, cur = [], [filas[0]]
for f in filas[1:]:
    if f - cur[-1] > max(2, int(2 * k)):
        grupos.append(cur); cur = [f]
    else:
        cur.append(f)
grupos.append(cur)
grupos = [x for x in grupos if len(x) >= 6 * k]
assert len(grupos) == 3, ('renglones', [(x[0], x[-1]) for x in grupos])
(e0, e1), (n0, n1) = (grupos[1][0], grupos[1][-1]), (grupos[2][0], grupos[2][-1])
reg = a[e0:e1 + 1][blanco[e0:e1 + 1]]
MENTA = tuple(int(v) for v in reg[np.argsort(-reg.sum(1))[:max(5, len(reg) // 3)]].mean(0))
print('menta', MENTA)
# centro y radio del círculo: alto del verde (la franja de la caja no cambia el alto) y centro x de «Envio»
g0 = grupos[0]; xs_env = np.where(blanco[g0[0]:g0[-1] + 1].any(0))[0]
cx = (xs_env.min() + xs_env.max()) / 2
cy = (ys.min() + ys.max()) / 2; R = (ys.max() - ys.min()) / 2
lleno = lleno & (np.hypot(yy - cy, xx - cx) < R * 0.96); interior = interior & lleno
print('circulo c=(%.0f,%.0f) R=%.0f | EN y %d-%d | 24/48 y %d-%d' % (cx, cy, R, e0, e1, n0, n1))
# 3) repintar: en esas filas (con margen), todo lo que está dentro del verde lleno, con el verde de esa fila
out = a.copy()
pad = max(3, int(4 * k))
lleno_d = ndi.binary_erosion(lleno, iterations=max(1, int(2 * k)))
for y0, y1 in ((e0 - pad, e1 + pad), (n0 - pad, n1 + pad)):
    for y in range(max(0, y0), min(H, y1 + 1)):
        fila = lleno_d[y]
        if not fila.any():
            continue
        verde = interior[y] & ~ndi.binary_dilation(blanco[y], iterations=pad)
        col = np.median(a[y][verde], axis=0) if verde.sum() > 5 else np.median(a[interior], axis=0)
        out[y][fila] = col
img = Image.fromarray(out.astype(np.uint8)); dr = ImageDraw.Draw(img)


def fnt(s, peso):
    f = ImageFont.truetype(FONT, s); f.set_variation_by_name(peso); return f


def pon(texto, y_a, y_b, peso, ancho_max, color=(255, 255, 255)):
    alto = y_b - y_a + 1
    s = 8
    while fnt(s + 1, peso).getbbox('H')[3] - fnt(s + 1, peso).getbbox('H')[1] <= alto:
        s += 1
    f = fnt(s, peso)
    while dr.textbbox((0, 0), texto, font=f)[2] > ancho_max:
        s -= 1; f = fnt(s, peso)
    bb = dr.textbbox((0, 0), texto, font=f); hb = f.getbbox('H')
    dr.text((cx - (bb[2] - bb[0]) / 2 - bb[0], (y_a + y_b) / 2 - (hb[1] + hb[3]) / 2), texto, font=f, fill=color)


pon('A TODO', e0, e1, 'Bold', R * 1.0, MENTA)
pon('CHILE', n0, n1, 'Bold', R * 1.6)
if sal.lower().endswith(('.jpg', '.jpeg')):
    img.save(sal, quality=95)
else:
    img.save(sal, quality=95, method=6)
print('listo', sal)
