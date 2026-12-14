# -*- coding: utf-8 -*-
r"""Mide el bloque de Kaching ya renderizado (estilos calculados de cada pieza + qué cambia en la página al elegir
cada pack), para calcarlo. Sin tocar el carrito (no se pulsa el botón de compra).
  python _estilos_kaching.py <handle> [ancho]   -> _kaching_vivo\<handle>_<ancho>\estilos.json
"""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _captura_kaching as K
M = K.M

SONDA = r"""
(async () => {
  for (let i = 0; i < 40 && !document.querySelector('.kaching-bundles__bar'); i++) await new Promise(r => setTimeout(r, 250));
  await new Promise(r => setTimeout(r, 1200));
  const P = ['display','position','width','height','padding','margin','border','border-radius','background-color','color',
    'font-family','font-size','font-weight','line-height','letter-spacing','text-transform','text-align','gap','grid-template-columns',
    'flex-direction','align-items','justify-content','box-shadow','top','right','left','bottom','text-decoration','opacity','z-index','object-fit'];
  const est = (el) => { const c = getComputedStyle(el); const o = {}; P.forEach(p => { const v = c.getPropertyValue(p); if (v && v !== 'normal' && v !== 'none' && v !== 'auto' && v !== '0px') o[p] = v; }); return o; };
  const mide = (sel, n = 2) => [...document.querySelectorAll(sel)].slice(0, n).map(el => ({ cls: el.className.toString().slice(0, 120), txt: (el.textContent || '').trim().slice(0, 50), rect: (r => [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)])(el.getBoundingClientRect()), s: est(el) }));
  const cls = new Set(); document.querySelectorAll('.kaching-bundles *').forEach(e => (e.className || '').toString().split(/\s+/).forEach(c => c && cls.add(c)));
  const piezas = {};
  for (const c of cls) piezas[c] = mide('.' + CSS.escape(c), 2);
  // pseudo-elementos de la insignia
  const badge = document.querySelector('[class*="most-popular"], [class*="bar-label"]');
  const pseudo = badge ? { before: est2(badge, '::before'), after: est2(badge, '::after') } : null;
  function est2(el, ps) { const c = getComputedStyle(el, ps); return { content: c.content, bg: c.backgroundColor, w: c.width, h: c.height, pos: c.position, top: c.top, left: c.left, right: c.right, border: c.border, clip: c.clipPath, bt: c.borderTop, bl: c.borderLeft, br: c.borderRight }; }
  // qué cambia en la página al elegir cada pack
  const precioNativo = () => [...document.querySelectorAll('[class*="price"]')].filter(e => e.offsetParent && !e.closest('.kaching-bundles') && /\$/.test(e.textContent)).slice(0, 6).map(e => (e.className.toString().slice(0, 60) + ' => ' + e.textContent.trim().replace(/\s+/g, ' ').slice(0, 60)));
  const form = document.querySelector('form[action*="/cart/add"]');
  const estado = () => ({ precio: precioNativo(), qty: form && form.querySelector('[name="quantity"]') ? form.querySelector('[name="quantity"]').value : null,
    boton: [...document.querySelectorAll('button[type="submit"], [name="add"]')].filter(b => b.offsetParent).map(b => b.textContent.trim().replace(/\s+/g, ' ')).slice(0, 3),
    regalos: [...document.querySelectorAll('[class*="gift"]')].filter(e => /locked|unlocked|selected/.test(e.className)).map(e => e.className.toString().slice(0, 80)).slice(0, 8) });
  const porPack = { inicial: estado() };
  const bars = [...document.querySelectorAll('.kaching-bundles__bar input[type=radio]')];
  for (let i = 0; i < bars.length; i++) { bars[i].click(); await new Promise(r => setTimeout(r, 500)); porPack['pack' + (i + 1)] = estado(); }
  bars[1] && bars[1].click();
  const forms = [...document.querySelectorAll('form[action*="/cart/add"]')].map(f => ({ id: f.id, cls: f.className.toString().slice(0, 60), campos: [...f.elements].map(e => e.name + '=' + (e.type === 'hidden' || e.type === 'number' ? e.value : e.type)).slice(0, 20) }));
  return JSON.stringify({ piezas, pseudo, porPack, forms, fuenteBody: getComputedStyle(document.body).fontFamily });
})()
"""


def main():
    handle = sys.argv[1] if len(sys.argv) > 1 else 'aceite-de-oregano'
    ancho = int(sys.argv[2]) if len(sys.argv) > 2 else 390
    dest = os.path.join(r'D:\CarpetaAnterior\bundles-propio\_kaching_vivo', '%s_%d' % (handle, ancho))
    os.makedirs(dest, exist_ok=True)
    c = M.Chrome(ancho=ancho, alto=900)
    try:
        c.cmd('Network.enable')
        c.cmd('Network.setUserAgentOverride', {'userAgent': K.UA if ancho < 700 else K.UA_PC})
        if ancho >= 700:
            c.cmd('Emulation.setDeviceMetricsOverride', {'width': ancho, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
        c.ve('https://ejemplo.com' % (handle, int(time.time())), espera=8)
        d = json.loads(c.js(SONDA))
        io.open(os.path.join(dest, 'estilos.json'), 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
        print('piezas', len(d['piezas']), '| fuente', d['fuenteBody'])
        print(json.dumps(d['porPack'], ensure_ascii=False, indent=1))
        print(json.dumps(d['forms'], ensure_ascii=False)[:1500])
    finally:
        c.cierra()


if __name__ == '__main__':
    main()
