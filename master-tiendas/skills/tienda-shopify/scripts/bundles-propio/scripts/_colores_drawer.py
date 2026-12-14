# -*- coding: utf-8 -*-
r"""Lista las piezas del carrito lateral que llevan COLOR (no gris/negro/blanco), con su selector y propiedad, y los
colores verdes de la PDP. Chrome headless con carrito propio.  python _colores_drawer.py [handle]"""
import base64, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _captura_kaching as K
M = K.M; M.PUERTO = 9388; M.PERFIL = os.path.join(os.environ['TEMP'], 'bb_cdp_colores')
J = r"""(async()=>{await fetch('/cart/clear.js',{method:'POST'});
for(let i=0;i<40&&!document.querySelector('.bbk__bar,.kaching-bundles__bar');i++)await new Promise(r=>setTimeout(r,250));
await new Promise(r=>setTimeout(r,1200));
document.querySelectorAll('[class*="popup"],[class*="modal"],[id*="popup"]').forEach(e=>{if(getComputedStyle(e).position==='fixed'&&!e.closest('cart-drawer'))e.style.display='none'});
const f=[...document.querySelectorAll('form[action*="/cart/add"]')].find(f=>!f.classList.contains('shipping-protection-form')&&f.querySelector('[type=submit],[name=add]'));
(f.querySelector('[type=submit]')||f.querySelector('[name=add]')).click();
for(let k=0;k<30;k++){await new Promise(r=>setTimeout(r,300));const c=await(await fetch('/cart.js')).json();if(c.item_count)break;}
await new Promise(r=>setTimeout(r,2500));
const color=(v)=>{const m=v.match(/rgba?\(([^)]+)\)/g);if(!m)return null;for(const x of m){const n=x.match(/[\d.]+/g).map(Number);const [r,g,b,a=1]=n;if(a<0.05)continue;const mx=Math.max(r,g,b),mn=Math.min(r,g,b);if(mx-mn>40)return x;}return null};
const dw=document.querySelector('cart-drawer')||document.querySelector('[id*="CartDrawer"]');
const out={};
const sel=(e)=>{let s=e.tagName.toLowerCase();if(e.id)s+='#'+e.id;const c=(e.className||'').toString().trim().split(/\s+/).filter(Boolean).slice(0,3);if(c.length)s+='.'+c.join('.');return s};
dw.querySelectorAll('*').forEach(e=>{if(!e.offsetParent&&getComputedStyle(e).position!=='fixed')return;const cs=getComputedStyle(e);
 for(const p of ['color','background-color','background-image','border-top-color','fill','box-shadow']){const c=color(cs.getPropertyValue(p));if(c){const k=sel(e)+' | '+p;if(!out[k])out[k]=c+' | '+(e.textContent||'').trim().slice(0,30)}}
 for(const ps of ['::before','::after']){const c2=getComputedStyle(e,ps);if(c2.content&&c2.content!=='none'){for(const p of ['color','background-color']){const c=color(c2.getPropertyValue(p));if(c)out[sel(e)+ps+' | '+p]=c}}}});
const pdp={};document.querySelectorAll('body *').forEach(e=>{if(e.closest('cart-drawer')||!e.offsetParent)return;const cs=getComputedStyle(e);for(const p of ['color','background-color']){const c=color(cs.getPropertyValue(p));if(c)pdp[c]=(pdp[c]||0)+1}});
return JSON.stringify({drawer:out,pdp:Object.entries(pdp).sort((a,b)=>b[1]-a[1]).slice(0,15)})})()"""
h = sys.argv[1] if len(sys.argv) > 1 else 'aceite-de-oregano-bb'
c = M.Chrome(ancho=390, alto=844)
try:
    c.cmd('Network.enable'); c.cmd('Network.setUserAgentOverride', {'userAgent': K.UA})
    c.ve('https://ejemplo.com' % (h, time.time()), espera=7)
    d = json.loads(c.js(J))
    for k, v in d['drawer'].items(): print(k, '=>', v)
    print('\nPDP colores más usados:', d['pdp'])
    shot = c.cmd('Page.captureScreenshot', {'format': 'png'})
    open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_verificacion', 'drawer_colores_%s.png' % h), 'wb').write(base64.b64decode(shot['data']))
    c.js("fetch('/cart/clear.js',{method:'POST'}).then(()=>1)")
finally:
    c.cierra()
