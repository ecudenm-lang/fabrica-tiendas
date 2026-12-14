# -*- coding: utf-8 -*-
"""13-nov: prueba la REDIRECCIÓN a Mercado Pago del checkout de ejemplo.com (Chrome headless propio).
Llena datos ficticios, aprieta «Pagar ahora» y mira adónde llega. NO paga: se detiene en la pantalla de MP.
  python _prueba_pago_mp.py
"""
import os, sys, time, json, base64
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prueba_checkout as P

REP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports')


def foto(c, nombre):
    png = c.cmd('Page.captureScreenshot', {'format': 'jpeg', 'quality': 70, 'captureBeyondViewport': True})['data']
    dst = os.path.join(REP, nombre); open(dst, 'wb').write(base64.b64decode(png)); print('captura', dst)


c = P.abre()
try:
    P.pon(c, 'input[name="email"],input#email', 'correo@ejemplo.com')
    P.elige(c, 'select[name="countryCode"]', 'AR'); time.sleep(2)
    P.pon(c, 'input[name="firstName"]', 'Prueba'); P.pon(c, 'input[name="lastName"]', 'Checkout')
    P.pon(c, 'input[name="address1"]', 'Avenida Siempre Viva 123')
    P.pon(c, 'input[name="postalCode"]', '1900'); P.pon(c, 'input[name="city"]', 'La Plata')
    P.elige(c, 'select[name="zone"]', 'B')
    P.pon(c, 'input[name="phone"],input#phone,input[type="tel"]', '11 2345 6789')   # ficticio: el teléfono es obligatorio
    time.sleep(10)
    print('antes:', c.js('location.href'))
    r = c.js("""(()=>{const b=[...document.querySelectorAll('button')].find(x=>/Pagar ahora/i.test(x.innerText)); if(!b) return 'no hay botón'; b.click(); return 'click'})()""")
    print('pagar ahora ->', r)
    for i in range(12):
        time.sleep(5)
        u = c.js('location.href')
        print('  t+%ds %s' % ((i + 1) * 5, u[:140]))
        if 'mercadopago' in u or 'mercadolibre' in u:
            time.sleep(8); break
    u = c.js('location.href'); print('FINAL:', u[:200])
    txt = c.js('document.body.innerText') or ''
    print('--- TEXTO ---'); print(txt[:1500])
    vis = c.js("""JSON.stringify([...document.querySelectorAll('[role=alert],[class*=error],[id*=error]')].filter(e=>e.offsetParent!==null&&e.innerText.trim()).map(e=>e.innerText.trim().slice(0,200)))""")
    print('errores VISIBLES:', vis)
    foto(c, '_pago_mp_final.jpg')
finally:
    c.cierra()
