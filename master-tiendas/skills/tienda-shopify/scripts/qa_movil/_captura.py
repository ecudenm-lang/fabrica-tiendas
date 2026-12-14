# -*- coding: utf-8 -*-
"""Captura de pagina completa a movil real (CDP). uso: _captura.py <url> <prefijo> [trozo_px]"""
import sys, os, base64, time, io
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M
from PIL import Image
M.PUERTO = 9347
M.PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'vit_ar_cdp')
url, pref = sys.argv[1], sys.argv[2]
trozo = int(sys.argv[3]) if len(sys.argv) > 3 else 2600
c = M.Chrome(390, 844)
try:
    c.ve(url, 8)
    # despierta lazy y scroll-trigger
    c.js("(async()=>{const h=()=>document.documentElement.scrollHeight;for(let y=0;y<h();y+=600){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,180));}window.scrollTo(0,0);await new Promise(r=>setTimeout(r,800));return h();})()")
    alto = c.js('document.documentElement.scrollHeight')
    print('alto', alto)
    n = 0
    for y in range(0, alto, trozo):
        h = min(trozo, alto - y)
        r = c.cmd('Page.captureScreenshot', {'format': 'jpeg', 'quality': 70, 'captureBeyondViewport': True,
                  'clip': {'x': 0, 'y': y, 'width': 390, 'height': h, 'scale': 1}})
        open('%s_%02d.jpg' % (pref, n), 'wb').write(base64.b64decode(r['data'])); n += 1
    print('trozos', n)
finally:
    c.cierra()
