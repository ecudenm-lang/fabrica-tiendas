# -*- coding: utf-8 -*-
"""Captura cada bloque de la PDP (original y nuestra) por separado a 390px. uso: _capta_bloques.py <url> <prefijo>"""
import sys,os,json,base64,time
sys.path.insert(0,r'D:\apify\marca4\scripts'); import _mide_movil as M
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import _pdp_mapa as mapa
url,pref=sys.argv[1],sys.argv[2]
M.PUERTO=9380+hash(pref)%9; M.PERFIL=os.path.join(os.environ['TEMP'],'vit_cb_'+pref)
c=M.Chrome(390,844)
try:
    c.cmd('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':2,'mobile':True})
    c.ve(url,9)
    c.js("(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,150))}scrollTo(0,0);await new Promise(r=>setTimeout(r,800))})()")
    time.sleep(2)
    for k in [x for x in mapa.ORDEN if x!='main']:
        r=json.loads(c.js("(()=>{const s=document.querySelector('[id$=\"custom_liquid_%s\"], [id$=\"va3_%s\"]');if(!s)return 'null';const r=s.getBoundingClientRect();return JSON.stringify({y:r.top+scrollY,h:r.height})})()"%(k,k.lower())) or 'null')
        if not r: print(k,'no'); continue
        h=max(2,int(r['h']))
        y=r['y']
        while h>0:
            pass
            break
        shot=c.cmd('Page.captureScreenshot',{'format':'jpeg','quality':80,'captureBeyondViewport':True,'clip':{'x':0,'y':y,'width':390,'height':h,'scale':1}})
        open('%s_%s.jpg'%(pref,k),'wb').write(base64.b64decode(shot['data'])); print(k,h)
finally: c.cierra()
