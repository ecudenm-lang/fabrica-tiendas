# -*- coding: utf-8 -*-
"""Prueba del enlace de descuento + Kaching: entra por /discount/' + COD + '?redirect=PDP, pulsa COMPRA 1
en Kaching y lee /cart.js: codigo aplicable? total? Se apoya en la sonda _atc_live (Chrome headless por CDP)."""
import sys, json, time, os, shutil, urllib.parse
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M
M.PERFIL = os.path.join(os.environ.get('TEMP','.'), 'vp_cdp_cod'); shutil.rmtree(M.PERFIL, ignore_errors=True)
pack = sys.argv[1] if len(sys.argv) > 1 else 'COMPRA 1'
COD = sys.argv[2] if len(sys.argv) > 2 else 'VISION10'
# MARCA: shopify.handle + marca.dominio (abajo)
red = '/products/marca4-spray-ocular-de-luteina?utm_campaign=vp_cl_batch8'
url = 'https://ejemplo.com' + COD + '?redirect=' + urllib.parse.quote(red, safe='')
c = M.Chrome()
try:
    c.ve(url, espera=14)
    print('url final:', c.js('location.href'))
    r = c.js(r"""(() => {
      const cands=[...document.querySelectorAll('[class*="kaching-bundles__bar"]')].filter(b=>b.textContent.replace(/\s+/g,' ').trim().startsWith(%s)&&b.textContent.includes('$'));
      cands.sort((a,b)=>a.textContent.length-b.textContent.length);
      const bar0=cands[0]; if(!bar0) return 'NO BAR'; const bar=bar0.closest('.kaching-bundles__bar')||bar0;
      const inp=bar.querySelector('input[type=radio]')||bar.closest('label')||bar; inp.click(); bar.click(); return 'bar ok';})()""" % json.dumps(pack))
    print(r); time.sleep(1.5)
    r = c.js(r"""(() => { const bs=[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null && /agregar al carrito|add to cart/i.test(b.textContent));
      const b=document.querySelector('button.shop-add-to-cart-button, button.product-form__submit') || bs[0]; if(!b) return 'NO BTN'; b.click(); return 'atc clicked';})()""")
    print(r); time.sleep(6)
    cart = c.js(r"""(async()=>{const r=await fetch('/cart.js',{cache:'no-store'}); const j=await r.json();
      return JSON.stringify({total:j.total_price, orig:j.original_total_price, discount_codes:j.discount_codes, cart_level:j.cart_level_discount_applications,
        items:j.items.map(i=>({t:i.title.slice(0,30), q:i.quantity, orig:i.original_price, final:i.final_price, line:i.final_line_price, disc:(i.line_level_discount_allocations||[]).map(d=>[d.amount,(d.discount_application||{}).title||(d.discount_application||{}).type])}))});})()""", awaitp=True) if 'awaitp' in M.Chrome.js.__code__.co_varnames else None
    if cart is None:
        c.js(r"""fetch('/cart.js',{cache:'no-store'}).then(r=>r.json()).then(j=>{window.__cart=JSON.stringify({total:j.total_price, orig:j.original_total_price, discount_codes:j.discount_codes, items:j.items.map(i=>({t:i.title.slice(0,30), q:i.quantity, orig:i.original_price, final:i.final_price, line:i.final_line_price, disc:(i.line_level_discount_allocations||[]).map(d=>[d.amount,(d.discount_application||{}).title||(d.discount_application||{}).type])}))})})""")
        time.sleep(3); cart = c.js('window.__cart')
    print('CART:', cart)
    # el checkout es donde el codigo se hace efectivo: mirar el total ahi
    c.ve('https://ejemplo.com', espera=14)
    print('checkout url:', c.js('location.href'))
    print('checkout texto:', c.js(r"""(()=>{const t=document.body.innerText.replace(/\s+/g,' '); const i=t.search(/VISION10|Descuento|Discount|Subtotal/i); return t.slice(Math.max(0,i-100), i+400);})()"""))
finally:
    c.cierra() if hasattr(c,'cierra') else None
