# -*- coding: utf-8 -*-
r"""Captura el bloque de Kaching de una PDP con Chrome headless (CDP): config, productos, HTML renderizado,
CSS que lo pinta y una captura del bloque. Sin tocar el carrito ni el Chrome del usuario.
  python _captura_kaching.py <handle> [ancho]     -> _kaching_vivo\<handle>_<ancho>\
"""
import base64, io, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca4\scripts')
import _mide_movil as M

M.PUERTO = 9344
M.PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'bb_cdp_kaching')
UA = 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
UA_PC = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

SONDA = r"""
(async () => {
  for (let i = 0; i < 40 && !document.querySelector('kaching-bundles-block .kaching-bundles, kaching-bundles-block *'); i++)
    await new Promise(r => setTimeout(r, 250));
  await new Promise(r => setTimeout(r, 1500));
  // cerrar popups que tapen
  document.querySelectorAll('[class*="popup"],[class*="modal"],[id*="popup"]').forEach(e => { if (getComputedStyle(e).position === 'fixed') e.style.display = 'none'; });
  const blk = document.querySelector('kaching-bundles-block');
  const root = blk && (blk.shadowRoot || blk);
  const deal = document.querySelector('script.kaching-bundles-deal-block-settings');
  const prods = [...document.querySelectorAll('script.kaching-bundles-product')].map(x => JSON.parse(x.textContent));
  const reglas = [];
  for (const s of document.styleSheets) {
    let rs; try { rs = [...s.cssRules]; } catch (e) { continue; }
    const txt = rs.map(r => r.cssText).filter(t => /kaching/i.test(t) || /kaching/i.test(s.href || ''));
    if (txt.length) reglas.push('/* ' + (s.href || 'inline') + ' */\n' + txt.join('\n'));
  }
  if (blk && blk.shadowRoot) {
    for (const s of blk.shadowRoot.adoptedStyleSheets || []) reglas.push('/* adopted */\n' + [...s.cssRules].map(r => r.cssText).join('\n'));
    blk.shadowRoot.querySelectorAll('style').forEach(s => reglas.push('/* shadow style */\n' + s.textContent));
  }
  const links = [...document.querySelectorAll('link[href*="kaching"],script[src*="kaching"]')].map(l => l.href || l.src);
  if (blk) blk.scrollIntoView({ block: 'start' });
  await new Promise(r => setTimeout(r, 600));
  const rc = blk ? blk.getBoundingClientRect() : null;
  return JSON.stringify({
    deal: deal ? JSON.parse(deal.textContent) : null, prods,
    html: root ? (blk.shadowRoot ? blk.shadowRoot.innerHTML : blk.innerHTML) : '',
    shadow: !!(blk && blk.shadowRoot), css: reglas.join('\n\n'), links,
    rect: rc ? { x: rc.x, y: rc.y + scrollY, w: rc.width, h: rc.height } : null,
    fuentes: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight)
  });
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
        c.cmd('Network.setUserAgentOverride', {'userAgent': UA if ancho < 700 else UA_PC})
        if ancho >= 700:
            c.cmd("Emulation.setDeviceMetricsOverride", {"width": ancho, "height": 900, "deviceScaleFactor": 1, "mobile": False})
        c.ve('https://ejemplo.com' % (handle, int(time.time())), espera=8)
        d = json.loads(c.js(SONDA))
        io.open(os.path.join(dest, 'deal.json'), 'w', encoding='utf-8').write(json.dumps(d['deal'], ensure_ascii=False, indent=1))
        io.open(os.path.join(dest, 'productos.json'), 'w', encoding='utf-8').write(json.dumps(d['prods'], ensure_ascii=False, indent=1))
        io.open(os.path.join(dest, 'bloque.html'), 'w', encoding='utf-8').write(d['html'])
        io.open(os.path.join(dest, 'kaching.css'), 'w', encoding='utf-8').write(d['css'])
        io.open(os.path.join(dest, 'meta.json'), 'w', encoding='utf-8').write(json.dumps(
            {k: d[k] for k in ('shadow', 'links', 'rect', 'fuentes')}, ensure_ascii=False, indent=1))
        if d['rect']:
            r = d['rect']
            # captura del bloque completo (fuera del viewport incluido)
            shot = c.cmd('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': True,
                                                    'clip': {'x': 0, 'y': max(0, r['y'] - 10), 'width': ancho, 'height': r['h'] + 20, 'scale': 1}})
            open(os.path.join(dest, 'bloque.png'), 'wb').write(base64.b64decode(shot['data']))
        print('shadow', d['shadow'], '· html', len(d['html']), '· css', len(d['css']), '· deal', bool(d['deal']),
              '· productos', len(d['prods']), '· rect', d['rect'])
        print('links', d['links'])
        print('->', dest)
    finally:
        c.cierra()


if __name__ == '__main__':
    main()
