# -*- coding: utf-8 -*-
"""Abre el checkout EN VIVO de Marca2 Chile en un Chrome headless propio (móvil 390 px): agrega 1 frasco
al carrito, entra a /checkout y captura la página entera en trozos. NUNCA paga.
Uso: python _checkout_vivo.py [prefijo] [--clic-prioritario]"""
import sys, os, base64, time, json
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M
M.PUERTO = 9361
M.PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'marca2_cl_checkout_cdp')
PREF = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else r'D:\apify\marca2\chile\checkout_ref\vivo'
VARIANTE = 12345678901234  # MARCA: shopify.variante_id (clave nueva) # frasco principal (marca2-gotas-de-drenaje-linfatico)


def captura(c, pref):
    alto = c.js('document.documentElement.scrollHeight')
    n = 0
    for y in range(0, alto, 2400):
        h = min(2400, alto - y)
        r = c.cmd('Page.captureScreenshot', {'format': 'jpeg', 'quality': 70, 'captureBeyondViewport': True,
                  'clip': {'x': 0, 'y': y, 'width': 390, 'height': h, 'scale': 1}})
        open('%s_%02d.jpg' % (pref, n), 'wb').write(base64.b64decode(r['data'])); n += 1
    return alto, n


c = M.Chrome(390, 844)
try:
    c.ve('https://ejemplo.com', 4)
    c.js("fetch('/cart/add.js',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[{id:%d,quantity:1}]})}).then(r=>r.status)" % VARIANTE)
    time.sleep(2)
    c.ve('https://ejemplo.com', 14)
    print('url', c.js('location.href'))
    print('alto/trozos', captura(c, PREF))
    print(c.js("JSON.stringify([...document.querySelectorAll('[role=row], tr')].map(e=>e.innerText.replace(/\\s+/g,' ')).filter(t=>/\\$/.test(t)).slice(0,12))"))
finally:
    c.cierra()
