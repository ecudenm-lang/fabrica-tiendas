# -*- coding: utf-8 -*-
"""Compara cada bloque de la PDP original contra el nuestro (estilos calculados). uso: _compara_pdp.py [ancho] [vista]"""
import sys,os,json,time
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'D:\apify\marca4\scripts'); import _mide_movil as M
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import _pdp_mapa as mapa
ancho=int(sys.argv[1]) if len(sys.argv)>1 else 390
vista=sys.argv[2] if len(sys.argv)>2 else 'gotas-ar-v3'
CLAVES=[c for c in mapa.ORDEN if c!='main']
JS="""(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}scrollTo(0,0);await new Promise(r=>setTimeout(r,600));
const K=%s;const out={};for(const k of K){const s=document.querySelector('[id$="custom_liquid_'+k+'"], [id$="va3_'+k.toLowerCase()+'"]');if(!s){out[k]=null;continue}
const root=s.querySelector('.va3')||s;const els=[];root.querySelectorAll('*').forEach(e=>{const t=e.tagName.toUpperCase();if(['SCRIPT','STYLE','LINK','PATH','CIRCLE','LINE','POLYLINE','RECT','POLYGON','G','DEFS','STOP','LINEARGRADIENT'].includes(t))return;const c=getComputedStyle(e);const r=e.getBoundingClientRect();
els.push([t.toLowerCase(),c.display,c.fontFamily.slice(0,10),c.fontSize,c.fontWeight,c.lineHeight,c.letterSpacing,c.color,c.backgroundColor,c.borderRadius,c.padding,c.margin,c.textAlign,c.textTransform,c.position,c.objectFit,c.opacity,(t==='IMG'?Math.round(r.width)+'x'+Math.round(r.height):'')].join('|'))});
out[k]={h:Math.round(s.getBoundingClientRect().height),els}}return JSON.stringify(out)})()"""%json.dumps(CLAVES)
CAMPOS='tag display fuente tamaño peso interlineado tracking color fondo radio padding margin align transform position objectfit opacidad imgtam'.split()
def saca(url,pu):
    M.PUERTO=pu; M.PERFIL=os.path.join(os.environ['TEMP'],'vit_cp_%d'%pu)
    c=M.Chrome(ancho,844)
    try:
        c.cmd('Emulation.setDeviceMetricsOverride',{'width':ancho,'height':844,'deviceScaleFactor':2,'mobile':ancho<700})
        c.ve(url,10); return json.loads(c.js(JS))
    finally: c.cierra()
A=saca('https://ejemplo.com',9371)
B=saca('https://ejemplo.com'%(vista,time.time()),9372)
for k in CLAVES:
    a,b=A.get(k),B.get(k)
    if not a or not b: print('%-8s FALTA original=%s nuestra=%s'%(k,bool(a),bool(b))); continue
    dif={}
    for i,(x,y) in enumerate(zip(a['els'],b['els'])):
        if x!=y:
            for n,(p,q) in enumerate(zip(x.split('|'),y.split('|'))):
                if p!=q: dif.setdefault((CAMPOS[n],p,q),[]).append(x.split('|')[0])
    print('%-8s alto %5d vs %5d | elementos %3d vs %3d | difs %d'%(k,a['h'],b['h'],len(a['els']),len(b['els']),sum(len(v) for v in dif.values())))
    for (c_,p,q),v in sorted(dif.items(),key=lambda t:-len(t[1]))[:6]: print('      %-12s orig=%-30s nuestra=%-30s x%d %s'%(c_,p[:30],q[:30],len(v),sorted(set(v))[:4]))
