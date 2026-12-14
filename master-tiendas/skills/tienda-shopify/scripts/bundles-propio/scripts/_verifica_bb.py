# -*- coding: utf-8 -*-
r"""Verifica el bundle propio en una PDP con Chrome headless (perfil y carrito PROPIOS, no los del usuario):
captura del bloque y, por cada pack, agrega al carrito con el botón real y lee /cart.js (precio, descuentos, regalos).
  python _verifica_bb.py [handle] [ancho]   -> _verificacion\<handle>_<ancho>\
"""
import base64, io, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _captura_kaching as K
M = K.M
M.PUERTO = 9355
M.PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'bb_cdp_verifica')

PREP = r"""
(async () => {
  for (let i = 0; i < 40 && !document.querySelector('.bbk__bar'); i++) await new Promise(r => setTimeout(r, 250));
  await new Promise(r => setTimeout(r, 800));
  document.querySelectorAll('[class*="popup"],[class*="modal"],[id*="popup"]').forEach(e => { if (getComputedStyle(e).position === 'fixed') e.style.display = 'none'; });
  const b = document.querySelector('.bbk');
  if (!b) return JSON.stringify({ error: 'no hay .bbk', kaching: !!document.querySelector('kaching-bundles-block') });
  b.scrollIntoView({ block: 'start' }); scrollBy(0, -70);
  await new Promise(r => setTimeout(r, 400));
  const rc = b.getBoundingClientRect();
  return JSON.stringify({ rect: { x: rc.x, y: rc.y + scrollY, w: rc.width, h: rc.height }, kaching: !!document.querySelector('kaching-bundles-block .kaching-bundles__bar') });
})()
"""

PACK = r"""
(async (i) => {
  await fetch('/cart/clear.js', { method: 'POST' });
  const bar = document.querySelectorAll('.bbk__bar')[i];
  bar.click();
  await new Promise(r => setTimeout(r, 300));
  const f = [...document.querySelectorAll('form[action*="/cart/add"]')].find(f => f.querySelector('[data-bbk]'));
  const campos = f ? [...new FormData(f).entries()].map(([k, v]) => k + '=' + v) : [];
  const btn = f && (f.querySelector('[type="submit"]') || f.querySelector('button[name="add"]'));
  btn && btn.click();
  for (let k = 0; k < 30; k++) { await new Promise(r => setTimeout(r, 300)); const c = await (await fetch('/cart.js')).json(); if (c.item_count) break; }
  await new Promise(r => setTimeout(r, 800));
  const c = await (await fetch('/cart.js')).json();
  return JSON.stringify({
    pack: bar.querySelector('.bbk__t').textContent, mostrado: bar.querySelector('.bbk__p').textContent,
    regalos_ui: [...document.querySelectorAll('.bbk__gift:not(.is-lock) .bbk__gift-tt')].map(x => x.textContent),
    campos, total: c.total_price / 100, original: c.original_total_price / 100,
    descuentos: (c.cart_level_discount_applications || []).map(d => d.title).concat((c.items || []).flatMap(it => (it.line_level_discount_allocations || []).map(a => a.discount_application.title + ' −' + a.amount / 100))),
    lineas: c.items.map(it => ({ t: it.product_title + (it.variant_title ? ' / ' + it.variant_title : ''), q: it.quantity, precio: it.final_line_price / 100, padre: it.parent_relationship ? it.parent_relationship.parent_key.slice(0, 8) : null, props: it.properties }))
  });
})
"""


def main():
    handle = sys.argv[1] if len(sys.argv) > 1 else 'aceite-de-oregano-bb'
    ancho = int(sys.argv[2]) if len(sys.argv) > 2 else 390
    dest = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_verificacion', '%s_%d' % (handle, ancho))
    os.makedirs(dest, exist_ok=True)
    c = M.Chrome(ancho=ancho, alto=900)
    try:
        c.cmd('Network.enable')
        c.cmd('Network.setUserAgentOverride', {'userAgent': K.UA if ancho < 700 else K.UA_PC})
        c.ve('https://ejemplo.com' % (handle, int(time.time())), espera=8)
        d = json.loads(c.js(PREP))
        print('bloque:', d)
        if d.get('rect'):
            r = d['rect']
            shot = c.cmd('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': True,
                                                    'clip': {'x': 0, 'y': max(0, r['y'] - 10), 'width': ancho, 'height': r['h'] + 20, 'scale': 1}})
            open(os.path.join(dest, 'bloque.png'), 'wb').write(base64.b64decode(shot['data']))
        res = []
        if '--sin-carrito' not in sys.argv:
            for i in range(3):
                x = json.loads(c.js(PACK + '(%d)' % i))
                res.append(x)
                print('\n== %s (bloque dice %s) · regalos UI %s' % (x['pack'], x['mostrado'], x['regalos_ui']))
                print('   carrito: total %s (sin descuento %s) · descuentos %s' % (x['total'], x['original'], x['descuentos']))
                for l in x['lineas']:
                    print('   ·', l['q'], 'x', l['t'], '=', l['precio'], '| hija de' if l['padre'] else '', l['padre'] or '', '|', l['props'])
            c.js("fetch('/cart/clear.js',{method:'POST'}).then(()=>1)")
        io.open(os.path.join(dest, 'carrito.json'), 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1))
        print('->', dest)
    finally:
        c.cierra()


if __name__ == '__main__':
    main()
