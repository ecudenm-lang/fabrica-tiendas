# -*- coding: utf-8 -*-
"""Abre el checkout de Marca1 en Chrome headless (móvil 390) por permalink de carrito y guarda captura de la zona de pago exprés."""
import sys, os, shutil, time, base64, json
sys.path.insert(0, r'D:\apify\marca4\scripts'); sys.stdout.reconfigure(encoding='utf-8')
import _mide_movil as M
M.PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'vt_cdp_chk'); shutil.rmtree(M.PERFIL, ignore_errors=True)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'checkout.png'
c = M.Chrome()
try:
    c.ve('https://ejemplo.com', espera=18)
    print('url:', c.js('location.href')[:90])
    print(c.js(r"""(()=>{const t=document.body.innerText; const i=t.indexOf('★'); return i<0?'SIN ESTRELLAS: '+t.slice(0,300).replace(/\s+/g,' '):JSON.stringify(t.slice(Math.max(0,i-60),i+160));})()"""))
    c.js(r"""(()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.textContent.includes('★')){n.parentElement.scrollIntoView({block:'center'});return 1}}})()""")
    time.sleep(1.5)
    r = c.cmd('Page.captureScreenshot', {'format': 'png'})
    open(OUT, 'wb').write(base64.b64decode(r['data'])); print('captura', OUT)
finally:
    c.cierra()
