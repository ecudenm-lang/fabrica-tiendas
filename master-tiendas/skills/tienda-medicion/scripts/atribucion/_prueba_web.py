# -*- coding: utf-8 -*-
"""Abre la web en Chrome headless con la clave, captura escritorio y celular, y revisa errores y desborde."""
import base64, io, json, os, sys, time
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
CL = os.environ['ATRIB_CLAVE_WEB']  # SECRETO: clave de la web de atribución
OUT = r'D:\CarpetaAnterior\atribucion-marca2\_prueba'
for nombre, (w, h, mob) in {'escritorio': (1366, 900, False), 'celular': (390, 844, True)}.items():
    c = M.Chrome(w, h)
    try:
        c.cmd('Emulation.setDeviceMetricsOverride', {'width': w, 'height': h, 'deviceScaleFactor': 1 if not mob else 2, 'mobile': mob})
        c.ve('https://ejemplo.com', 3)
        c.js("localStorage.setItem('attr_clave', %s); localStorage.setItem('attr_rango','7'); location.reload()" % json.dumps(CL))
        time.sleep(9)
        print(nombre, c.js("JSON.stringify({kpis: document.querySelectorAll('.kpi').length, batches: document.querySelectorAll('#tbatch tr').length, camp: document.querySelectorAll('#tcamp tr').length, err: (document.querySelector('.err')||{}).textContent||'', sync: document.querySelector('#sync').textContent, hero: (document.querySelector('.kpi.hero .v')||{}).textContent})"))
        print('  desborde:', json.loads(c.js(M.SONDA))['scrollW'], 'vs', w)
        alto = c.js('document.documentElement.scrollHeight')
        c.cmd('Emulation.setDeviceMetricsOverride', {'width': w, 'height': min(alto, 4000), 'deviceScaleFactor': 1, 'mobile': mob})
        time.sleep(1.5)
        img = c.cmd('Page.captureScreenshot', {'format': 'png'})['data']
        io.open(os.path.join(OUT, nombre + '.png'), 'wb').write(base64.b64decode(img))
    finally:
        c.cierra(); time.sleep(2)
