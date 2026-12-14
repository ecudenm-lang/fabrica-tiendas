# -*- coding: utf-8 -*-
"""Captura a 390 px (móvil) cada sección de la PDP v3 por separado. uso: _capturas.py [url] [prefijo]"""
import sys, os, json, base64, time
sys.path.insert(0, r'D:\apify\marca4\scripts'); import _mide_movil as M
url = sys.argv[1] if len(sys.argv) > 1 else 'https://ejemplo.com'
pref = sys.argv[2] if len(sys.argv) > 2 else 'capturas/v3'
M.PUERTO = 9391; M.PERFIL = os.path.join(os.environ['TEMP'], 'vs_pdp3_cap')
c = M.Chrome(390, 844)
try:
    c.cmd('Emulation.setDeviceMetricsOverride', {'width': 390, 'height': 844, 'deviceScaleFactor': 2, 'mobile': True})
    c.ve(url, 10)
    alto = int(c.js("document.documentElement.scrollHeight"))
    for y in range(0, alto, 500):   # despierta las imágenes lazy y los scroll-trigger
        c.js("scrollTo(0,%d)" % y); time.sleep(0.25)
    c.js("scrollTo(0,0)"); time.sleep(3)
    secs = json.loads(c.js("JSON.stringify([...document.querySelectorAll('.shopify-section')].map(s=>{const r=s.getBoundingClientRect();return {id:s.id,y:r.top+scrollY,h:r.height}}).filter(s=>s.h>2))"))
    ancho = c.js("document.documentElement.scrollWidth")
    print('ancho de página', ancho)
    for s in secs:
        k = s['id'].split('__')[-1]
        if not (k.startswith('vs3_') or k in ('main', 'faq_accordion_jH7tny')): continue
        y, h = s['y'], int(s['h']); n = 0
        while h > 0:   # trozos de 1600 px
            t = min(h, 1600)
            shot = c.cmd('Page.captureScreenshot', {'format': 'jpeg', 'quality': 78, 'captureBeyondViewport': True,
                                                    'clip': {'x': 0, 'y': y, 'width': 390, 'height': t, 'scale': 1}})
            open('%s_%s_%d.jpg' % (pref, k, n), 'wb').write(base64.b64decode(shot['data']))
            y += t; h -= t; n += 1
        print(k, int(s['h']), n)
finally:
    c.cierra()
