# -*- coding: utf-8 -*-
"""Prueba del checkout real de ejemplo.com con un Chrome headless propio (no toca el Chrome del usuario).
Agrega 1 frasco, llena una dirección de PRUEBA ficticia y lee los métodos de envío que ofrece el checkout.
NUNCA paga ni aprieta «Pagar».

  python _prueba_checkout.py campos                 -> lista los campos del checkout
  python _prueba_checkout.py envio <prov> <cp> <ciudad> [calle]  -> llena y lee métodos de envío
"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M

VAR = 12345678901234  # MARCA: shopify.variante_id (clave nueva)
TIENDA = 'https://ejemplo.com'  # MARCA: marca.dominio

CAMPOS = r"""JSON.stringify([...document.querySelectorAll('input,select')].filter(e=>e.offsetParent!==null).map(e=>({
 tag:e.tagName.toLowerCase(), name:e.name, id:e.id, ac:e.autocomplete, req:e.required||e.getAttribute('aria-required'),
 lab:(e.labels&&e.labels[0]?e.labels[0].innerText:'')||e.getAttribute('aria-label')||e.placeholder, val:e.value,
 opts:e.tagName==='SELECT'?[...e.options].slice(0,40).map(o=>o.value+'='+o.text):undefined})))"""


def pon(c, sel, texto):
    """Enfoca un input y escribe como un usuario (Input.insertText dispara los eventos de React)."""
    ok = c.js("(()=>{const e=document.querySelector(%s); if(!e) return false; e.focus(); e.select&&e.select(); return true})()" % json.dumps(sel))
    if not ok: print('   no encontré', sel); return False
    c.cmd('Input.dispatchKeyEvent', {'type': 'keyDown', 'key': 'Backspace', 'code': 'Backspace', 'windowsVirtualKeyCode': 8})
    c.cmd('Input.dispatchKeyEvent', {'type': 'keyUp', 'key': 'Backspace', 'code': 'Backspace', 'windowsVirtualKeyCode': 8})
    c.cmd('Input.insertText', {'text': texto}); time.sleep(0.4)
    c.js("document.querySelector(%s).blur()" % json.dumps(sel))
    return True


def elige(c, sel, valor):
    return c.js("""(()=>{const e=document.querySelector(%s); if(!e) return 'no hay';
      const set=Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set; set.call(e,%s);
      e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true})); return e.value})()""" % (json.dumps(sel), json.dumps(valor)))


def abre():
    c = M.Chrome(ancho=1280, alto=1600)
    c.ve(TIENDA + '/products/gotas-marca2', 6)
    r = c.js("fetch('/cart/add.js',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[{id:%d,quantity:1}]})}).then(r=>r.status)" % VAR)
    print('cart/add ->', r)
    c.ve(TIENDA + '/checkout', 14)
    print('checkout url:', c.js('location.href'))
    return c


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'campos'
    c = abre()
    try:
        if modo == 'campos':
            for f in json.loads(c.js(CAMPOS)): print(f)
            return
        prov, cp, ciudad = sys.argv[2], sys.argv[3], sys.argv[4]
        calle = sys.argv[5] if len(sys.argv) > 5 else 'Avenida Siempre Viva 123'
        pon(c, 'input[name="email"],input#email', 'correo@ejemplo.com')
        elige(c, 'select[name="countryCode"]', 'AR'); time.sleep(2)
        pon(c, 'input[name="firstName"]', 'Prueba'); pon(c, 'input[name="lastName"]', 'Checkout')
        pon(c, 'input[name="address1"]', calle)
        pon(c, 'input[name="postalCode"]', cp); pon(c, 'input[name="city"]', ciudad)
        print('provincia ->', elige(c, 'select[name="zone"]', prov))
        time.sleep(10)
        txt = c.js("document.body.innerText")
        i = txt.find('Método de envío'); i = i if i >= 0 else txt.find('Envío')
        print('--- CHECKOUT (texto desde «envío») ---'); print(txt[i:i + 2500] if i >= 0 else txt[:2500])
        radios = c.js(r"""JSON.stringify([...document.querySelectorAll('input[type=radio]')].map(e=>{const l=e.closest('label')||document.querySelector('label[for="'+e.id+'"]'); const box=e.closest('[role=row],li,div'); return {name:e.name, checked:e.checked, txt:((box&&box.innerText)||(l&&l.innerText)||'').replace(/\s+/g,' ').slice(0,200)}}))""")
        print('--- RADIOS ---')
        for r in json.loads(radios): print(('[x] ' if r['checked'] else '[ ] ') + r['name'] + ' | ' + r['txt'])
        import base64
        png = c.cmd('Page.captureScreenshot', {'format': 'jpeg', 'quality': 70, 'captureBeyondViewport': True})['data']
        dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports', '_checkout_%s.jpg' % prov)
        open(dst, 'wb').write(base64.b64decode(png)); print('captura', dst)
        err = c.js("JSON.stringify([...document.querySelectorAll('[id*=error],[class*=error],[role=alert]')].map(e=>e.innerText).filter(Boolean))")
        print('errores visibles:', err)
    finally:
        c.cierra()


if __name__ == '__main__':
    main()
