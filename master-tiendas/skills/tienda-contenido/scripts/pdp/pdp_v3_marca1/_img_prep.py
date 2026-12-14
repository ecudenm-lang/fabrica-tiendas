# -*- coding: utf-8 -*-
"""Prepara las imágenes que la plantilla argentina tiene y Marca1 no: fondos verdes → burdeos,
y fuentes para los recortes sin fondo de la comparativa."""
import io, json, re, glob, time, urllib.request, urllib.error
import numpy as np
from PIL import Image
F = json.load(io.open('ref/files_marca1.json', encoding='utf-8'))


def baja(u):
    for i in range(6):
        try:
            return Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=90).read()))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print('  red, reintento', str(e)[:60], flush=True); time.sleep(10)
    raise SystemExit('sin red')


ar = {}
for f in glob.glob('ref/ar/*.liquid'):
    for u in re.findall(r'https://ejemplo.com\.shopify\.com/[^"\'\s)]+', io.open(f, encoding='utf-8').read()):
        m = re.search(r'marca2-ar-(bg-hojas|bg-cmp)', u)
        if m: ar[m.group(1)] = u.replace('&amp;', '&').split('?')[0]
for k in ('bg-hojas', 'bg-cmp'):
    im = baja(ar[k]).convert('RGB')
    hsv = np.array(im.convert('HSV')).astype(np.int32)
    hsv[..., 0] = (hsv[..., 0] + 153) % 256          # verde (~141°) → burdeos (~357°)
    hsv[..., 1] = (hsv[..., 1] * 0.85).astype(np.int32)
    Image.fromarray(hsv.astype(np.uint8), 'HSV').convert('RGB').save('img/vt-pdp3-%s.jpg' % k, quality=88)
    print(k, im.size, flush=True)
for n in ('Kaching-Bundles-MARCA1_ENVASE_ESPANOL_LIVIANO.png', 'VT_P3_ajo_fresco_vs_envejecido.webp',
          'VT_P3_envases_a_medio_usar.webp', 'marca1-logo-negro.png'):
    im = baja(F[n]['url']); im.save('img/_' + n.rsplit('.', 1)[0] + '.png')
    print('ok', n, im.mode, im.size, flush=True)
