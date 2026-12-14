# -*- coding: utf-8 -*-
"""Publica la galeria de Codex en la PDP, pieza por pieza y EN EL MISMO ORDEN: sube la nueva en la
posicion de la vieja (Shopify desplaza la vieja una plaza), borra la vieja, y verifica el orden final.
G4 se queda como esta (usuario: no mejoraba). Backup previo: galeria_vp/_backup_images_antes_codex.json."""
import sys, io, json, base64, importlib.util, urllib.request, urllib.error, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image
spec=importlib.util.spec_from_file_location('m','_pdp_v2.py'); m=importlib.util.module_from_spec(spec)
try: spec.loader.exec_module(m)
except SystemExit: pass
shop,token=m.token(); PID='12345678901234'
NUEVAS=r'D:\apify\marca4\assets\galeria_vp_codex'
SALTAR={'G4_uso'}
def req(method,path,body=None):
    r=urllib.request.Request('https://%s/admin/api/2025-07/%s'%(shop,path),data=json.dumps(body).encode() if body else None,method=method,headers={'X-Shopify-Access-Token':token,'Content-Type':'application/json'})
    for k in range(5):
        try: return json.loads(urllib.request.urlopen(r,timeout=120).read() or b'{}')
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(3); continue
            print('HTTP',e.code,e.read().decode()[:300]); raise
imgs=req('GET','products/%s/images.json'%PID)['images']
orden=[(i['position'],i['id'],i['src'].split('/')[-1].split('.')[0].split('?')[0]) for i in sorted(imgs,key=lambda x:x['position'])]
print('orden actual:',[o[2] for o in orden])
for pos,old_id,nombre in orden:
    if nombre in SALTAR: print('  %d %s se queda'%(pos,nombre)); continue
    im=Image.open(r'%s\%s.png'%(NUEVAS,nombre)).convert('RGB').resize((1600,1600),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=92)
    nueva=req('POST','products/%s/images.json'%PID,{'image':{'attachment':base64.b64encode(b.getvalue()).decode(),'filename':nombre+'.jpg','position':pos,'alt':'Marca4 · '+nombre.split('_',1)[1]}})['image']
    req('DELETE','products/%s/images/%s.json'%(PID,old_id))
    print('  %d %s -> nueva %s (borrada %s)'%(pos,nombre,nueva['id'],old_id))
fin=req('GET','products/%s/images.json'%PID)['images']
print('orden final :',[i['src'].split('/')[-1].split('.')[0] for i in sorted(fin,key=lambda x:x['position'])], '· total',len(fin))
