# -*- coding: utf-8 -*-
r"""Agrega el pack preseleccionado con el botón real en Kaching (original) y en el nuestro (copia), en un Chrome
headless con carrito PROPIO, y captura la pantalla con el carrito lateral abierto. -> _verificacion\drawer_*.png"""
import base64, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _captura_kaching as K
M = K.M; M.PUERTO = 9377; M.PERFIL = os.path.join(os.environ['TEMP'], 'bb_cdp_drawer')
J = r"""(async()=>{await fetch('/cart/clear.js',{method:'POST'});
for(let i=0;i<40&&!document.querySelector('.bbk__bar,.kaching-bundles__bar');i++)await new Promise(r=>setTimeout(r,250));
await new Promise(r=>setTimeout(r,1200));
document.querySelectorAll('[class*="popup"],[class*="modal"],[id*="popup"]').forEach(e=>{if(getComputedStyle(e).position==='fixed'&&!e.closest('cart-drawer'))e.style.display='none'});
const f=[...document.querySelectorAll('form[action*="/cart/add"]')].find(f=>!f.classList.contains('shipping-protection-form')&&f.querySelector('[type=submit],[name=add]'));
(f.querySelector('[type=submit]')||f.querySelector('[name=add]')).click();
for(let k=0;k<30;k++){await new Promise(r=>setTimeout(r,300));const c=await(await fetch('/cart.js')).json();if(c.item_count)break;}
await new Promise(r=>setTimeout(r,2500));
const c=await(await fetch('/cart.js')).json();
return JSON.stringify({total:c.total_price/100,lineas:c.items.map(i=>i.quantity+'x '+i.title+' = '+i.final_line_price/100)})})()"""
c = M.Chrome(ancho=390, alto=844)
try:
    c.cmd('Network.enable'); c.cmd('Network.setUserAgentOverride', {'userAgent': K.UA})
    for h in (sys.argv[1:] or ['aceite-de-oregano', 'aceite-de-oregano-bb']):
        c.ve('https://ejemplo.com' % (h, time.time()), espera=7)
        print(h, json.loads(c.js(J)))
        shot = c.cmd('Page.captureScreenshot', {'format': 'png'})
        open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_verificacion', 'drawer_%s.png' % h), 'wb').write(base64.b64decode(shot['data']))
    c.js("fetch('/cart/clear.js',{method:'POST'}).then(()=>1)")
finally:
    c.cierra()
