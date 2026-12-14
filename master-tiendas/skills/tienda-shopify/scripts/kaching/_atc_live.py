# -*- coding: utf-8 -*-
"""Prueba en vivo: pulsa el ATC de Kaching en la PDP (movil headless) y registra que eventos salen."""
import sys, json, time, re
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M

class Chrome2(M.Chrome):
    def __init__(self, *a, **k):
        self.ev = []
        M.Chrome.__init__(self, *a, **k)
    def cmd(self, metodo, params=None):
        self.id += 1; mio = self.id
        self.ws.envia(json.dumps({'id': mio, 'method': metodo, 'params': params or {}}))
        while True:
            m = json.loads(self.ws.recibe())
            if m.get('id') == mio: return m.get('result', {})
            if 'method' in m: self.ev.append(m)
    def drena(self, seg):
        fin = time.time() + seg
        self.ws.s.settimeout(1.0)
        while time.time() < fin:
            try:
                m = json.loads(self.ws.recibe())
                if 'method' in m: self.ev.append(m)
            except Exception:
                pass
        self.ws.s.settimeout(30)

import os, shutil
M.PERFIL = os.path.join(os.environ.get('TEMP','.'), 'vp_cdp_atc'); shutil.rmtree(M.PERFIL, ignore_errors=True)
pack = sys.argv[1] if len(sys.argv) > 1 else 'COMPRA 2'
c = Chrome2()
try:
    c.cmd('Network.enable', {'maxPostDataSize': 65536}); c.cmd('Log.enable')
    c.ve('https://ejemplo.com' + str(int(time.time())), espera=12)
    c.drena(3)
    print('kaching init:', c.js('String(window.kachingBundlesInitialized)'))
    info = c.js(r"""(() => {
      const bars=[...document.querySelectorAll('.kaching-bundles__bar, [class*="kaching-bundles__bar"]')].map(b=>b.textContent.replace(/\s+/g,' ').trim().slice(0,60));
      const btns=[...document.querySelectorAll('button, [role=button]')].filter(b=>/carrito|cart|comprar|agregar/i.test(b.textContent)).map(b=>[b.className.toString().slice(0,60), b.textContent.replace(/\s+/g,' ').trim().slice(0,40), b.offsetParent!==null]);
      return JSON.stringify({bars, btns});})()""")
    print('bars/btns:', info)
    # elegir el pack y pulsar el ATC de Kaching
    r = c.js(r"""(() => {
      const cands=[...document.querySelectorAll('[class*="kaching-bundles__bar"]')].filter(b=>b.textContent.replace(/\s+/g,' ').trim().startsWith(%s)&&b.textContent.includes('$'));
      cands.sort((a,b)=>a.textContent.length-b.textContent.length);
      const bar0=cands[0]; if(!bar0) return 'NO BAR'; const bar=bar0.closest('.kaching-bundles__bar')||bar0;
      const inp=bar.querySelector('input[type=radio]')||bar.closest('label')||bar; inp.click(); bar.click();
      return 'bar clicked: '+bar.className.toString().slice(0,50)+' | '+bar.textContent.replace(/\s+/g,' ').trim().slice(0,50);})()""" % json.dumps(pack))
    print(r); time.sleep(1.5); c.drena(1)
    print('seleccionada:', c.js(r"""(()=>{const s=[...document.querySelectorAll('.kaching-bundles__bar')].find(b=>/selected|active|checked/i.test(b.className)||b.getAttribute('aria-checked')==='true'||b.querySelector('input:checked')); return s? (s.className+' :: ')+s.textContent.replace(/\s+/g,' ').trim().slice(0,60) : 'ninguna marcada';})()"""))
    if len(sys.argv)>2 and sys.argv[2]=='sub':
        print('suscripcion:', c.js(r"""(()=>{const r=[...document.querySelectorAll('input[type=radio], label, [class*="kaching-subscriptions"] [role=radio], [class*="kaching-subscriptions__option"]')].filter(e=>e.offsetParent!==null && /mensual|suscri|subscri/i.test((e.textContent||'')+(e.getAttribute('aria-label')||'')+(e.value||''))); if(!r.length) return 'NO RADIO'; r[0].click(); const sp=document.querySelector('input[name="selling_plan"]'); return 'clicked '+r[0].tagName+' '+r[0].className.toString().slice(0,50)+' | selling_plan input='+(sp?sp.value:'none')+' checked='+(document.querySelector('input[name="selling_plan"]:checked')||{}).value;})()"""))
        time.sleep(1.5); c.drena(1)
    c.ev = []
    r = c.js(r"""(() => {
      const bs=[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null && /agregar al carrito|add to cart/i.test(b.textContent));
      const b=document.querySelector('button.shop-add-to-cart-button, button.product-form__submit') || bs[0];
      if(!b) return 'NO BTN';
      b.click(); return 'clicked: '+b.className.toString().slice(0,80)+' | '+b.textContent.trim().slice(0,40);})()""")
    print(r)
    c.drena(8)
    print('url ahora:', c.js('location.href'))
    # volcado crudo de cart/add y monorail
    import collections
    reqs={}
    for m in c.ev:
        p=m.get('params',{})
        if m['method']=='Network.requestWillBeSent': reqs[p['requestId']]=p['request']
        if m['method']=='Network.loadingFinished' and p['requestId'] in reqs and 'cart/add' in reqs[p['requestId']]['url']:
            try:
                body=c.cmd('Network.getResponseBody',{'requestId':p['requestId']}).get('body','')
                print('CART/ADD RESPONSE:', body[:1500])
            except Exception as e: print('resp err', e)
    for rid,r in reqs.items():
        u=r['url']; pd=r.get('postData') or ''
        if 'cart/add' in u:
            import re as _re
            print('CART/ADD BODY:', pd.replace(chr(13),'').replace(chr(10),' ')[:1800])
        if 'produce_batch' in u:
            import re as _r; print('MONORAIL:', ' ; '.join('%s/%s/%s' % (m2.group(1), m2.group(2) or '', m2.group(3) or '') for m2 in _r.finditer(r'"schema_id":"([^"]+)".{0,400}?(?:"api_client_id":(\d+))?.{0,600}?"event_name":"([a-z_]+)"', pd)))
    # analizar eventos
    for m in c.ev:
        p = m.get('params', {})
        if m['method'] == 'Network.requestWillBeSent':
            u = p['request']['url']
            if re.search(r'cart/add|cart/update|facebook\.com/tr|produce_batch|/checkout|clarity\.ms/collect', u):
                pd = p['request'].get('postData') or ''
                tag = ''
                if 'produce_batch' in u:
                    evs = re.findall(r'"event_name":"([a-z_]+)"', pd) or re.findall(r'"schema_id":"([a-z_/0-9]+)"', pd)
                    tag = ' EVENTS=' + ','.join(sorted(set(evs)))[:300]
                    if 'product_added_to_cart' in pd: tag += ' <<< product_added_to_cart'
                if 'facebook.com/tr' in u: tag = ' ' + (re.search(r'ev=([A-Za-z]+)', u) or [None, '?'])[1]
                print('REQ', p['request']['method'], u[:110], tag, ('| body:' + pd[:160].replace('\n', ' ')) if 'cart/' in u else '')
        elif m['method'] in ('Runtime.consoleAPICalled', 'Runtime.exceptionThrown', 'Log.entryAdded'):
            txt = json.dumps(p, ensure_ascii=False)
            if re.search(r'Payload body|different number|product_added|shop_events|kaching|error', txt, re.I):
                print('CONSOLE', m['method'], txt[:400])
finally:
    c.cierra()
