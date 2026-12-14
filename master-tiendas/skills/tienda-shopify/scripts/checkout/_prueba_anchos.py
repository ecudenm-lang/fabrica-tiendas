# -*- coding: utf-8 -*-
"""Inyecta textos candidatos en el separador del checkout (solo en el navegador, no toca la tienda) y mide cómo parte las líneas a 360/390/430."""
import sys, os, shutil, time, json, base64
sys.path.insert(0, r'D:\apify\marca4\scripts'); sys.stdout.reconfigure(encoding='utf-8')
import _mide_movil as M
NB = '\u00a0'
def g(s): return s.replace(' ', NB)
def pad(t, k): return NB * k + g(t) + NB * k
CANDS = {
 'D20': pad('★★★★★', 20) + ' ' + g('"Mi presión ya no se dispara y cero olor a ajo"') + ' ' + pad('– Cliente Verificado', 12),
 'D28': pad('★★★★★', 28) + ' ' + g('"Mi presión ya no se dispara y cero olor a ajo"') + ' ' + pad('– Cliente Verificado', 18),
}
CANDS_OLD = {
 'A': '★★★★★ ' + g('"Mi presión ya no se dispara y cero olor a ajo"') + ' ' + g('– Cliente Verificado'),
 'B': '★★★★★ ' + g('"Mi presión ya no se dispara y sin olor a ajo"') + ' ' + g('– Cliente Verificado'),
 'C': '★★★★★ ' + g('"Mi presión por fin está controlada"') + ' ' + g('– Cliente Verificado'),
}
SP = os.environ['SP']
for ancho in (360, 390, 430, 1280):
    M.PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'vt_cdp_w%d' % ancho); shutil.rmtree(M.PERFIL, ignore_errors=True)
    c = M.Chrome(ancho=ancho)
    try:
        c.ve('https://ejemplo.com', espera=16)
        for k, t in CANDS.items():
            r = c.js(r"""(()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.textContent.includes('★')||n.parentElement.dataset.vt){const e=n.parentElement;e.dataset.vt=1;e.textContent=%s;
              const rg=document.createRange();rg.selectNodeContents(e);const rs=[...rg.getClientRects()];const p=e.parentElement.getBoundingClientRect();
              e.scrollIntoView({block:'center'});
              return JSON.stringify({pw:Math.round(p.width), lineas:rs.length, lefts:rs.map(x=>Math.round(x.left-p.left)), rights:rs.map(x=>Math.round(p.right-x.right)), sw:document.documentElement.scrollWidth})}}})()""" % json.dumps(t))
            print(ancho, k, r)
            if ancho in (390, 1280):
                time.sleep(0.5); open(os.path.join(SP, 'cand_%s_%d.png' % (k, ancho)), 'wb').write(base64.b64decode(c.cmd('Page.captureScreenshot', {'format': 'png'})['data']))
    finally:
        c.cierra()
