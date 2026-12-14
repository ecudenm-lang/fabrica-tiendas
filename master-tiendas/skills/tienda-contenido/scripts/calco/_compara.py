# -*- coding: utf-8 -*-
"""Compara ORIGINAL vs NUESTRA elemento por elemento (estilos calculados). uso: _compara.py [ancho]"""
import sys,os,json,time
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'D:\apify\marca4\scripts'); import _mide_movil as M
ancho=int(sys.argv[1]) if len(sys.argv)>1 else 1400
JS="""(()=>{const root=document.querySelector('#root');const o=[];root.querySelectorAll('*').forEach(e=>{if(e.closest('[role=region]')&&e.getAttribute('role')!=='region')return;if(['SCRIPT','STYLE','PATH','CIRCLE','LINE','POLYLINE','RECT'].includes(e.tagName.toUpperCase()))return;const s=getComputedStyle(e);const r=e.getBoundingClientRect();o.push([e.tagName.toLowerCase(),Math.round(r.width),s.display,s.fontFamily.slice(0,12),s.fontSize,s.fontWeight,s.color,s.backgroundColor,s.borderRadius,s.padding,s.margin,s.textAlign,s.lineHeight,s.position,s.borderColor,s.boxShadow.slice(0,30),s.textTransform,s.letterSpacing,s.fontStyle].join('|'))});return JSON.stringify(o)})()"""
CAMPOS='tag ancho display fuente tamaño peso color fondo radio padding margin align interlineado position borde sombra transform tracking estilo'.split()
def saca(url,puerto):
    M.PUERTO=puerto; M.PERFIL=os.path.join(os.environ['TEMP'],'vit_cmp_%d'%puerto)
    c=M.Chrome(ancho,900)
    try:
        c.cmd('Emulation.setDeviceMetricsOverride',{'width':ancho,'height':900,'deviceScaleFactor':1,'mobile':ancho<700})
        c.ve(url,9); return json.loads(c.js(JS))
    finally: c.cierra()
a=saca('https://ejemplo.com',9361)
b=saca('https://ejemplo.com'%time.time(),9362)
print('ancho',ancho,'| elementos original',len(a),'| nuestra',len(b))
dif={}
for i,(x,y) in enumerate(zip(a,b)):
    if x==y: continue
    X,Y=x.split('|'),y.split('|')
    for k,(p,q) in enumerate(zip(X,Y)):
        if p!=q and CAMPOS[k]!='ancho': dif.setdefault((CAMPOS[k],p,q),[]).append((i,X[0]))
print('diferencias de estilo (sin contar ancho):',sum(len(v) for v in dif.values()))
for (k,p,q),v in sorted(dif.items(),key=lambda t:-len(t[1]))[:25]: print('  %-12s original=%-38s nuestra=%-38s x%d  ej:%s'%(k,p[:38],q[:38],len(v),v[:3]))
anch=[(i,x.split('|')[0],x.split('|')[1],y.split('|')[1]) for i,(x,y) in enumerate(zip(a,b)) if x.split('|')[1]!=y.split('|')[1]]
print('elementos con ancho distinto:',len(anch),anch[:12])
