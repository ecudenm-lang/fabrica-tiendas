# Agrupa anuncios de imagen por image_hash, suma metricas y baja cada imagen
import sys; sys.argv=['x','none']
exec(open('_inventario.py',encoding='utf-8').read().split("modo =")[0])
import os, collections
os.makedirs('imagenes',exist_ok=True)
cs=json.load(io.open('_campaigns.json',encoding='utf-8'))
AJO={c['id'] for c in cs if c['created_time']>='2026-05-28'}
rows=[r for r in json.load(io.open('_ins_vida.json',encoding='utf-8')) if r['campaign_id'] in AJO]
ads=json.load(io.open('_ads_ajo.json',encoding='utf-8'))
def act(r,k,t='actions'):
    for a in r.get(t) or []:
        if a['action_type']==k: return float(a['value'])
    return 0
def hashes(c):
    h=[]
    ld=(c.get('object_story_spec') or {}).get('link_data') or {}
    if ld.get('image_hash'): h.append(ld['image_hash'])
    for ch in ld.get('child_attachments') or []:
        if ch.get('image_hash'): h.append(ch['image_hash'])
    for x in (c.get('asset_feed_spec') or {}).get('images') or []:
        if x.get('hash'): h.append(x['hash'])
    return h
IM=collections.defaultdict(lambda:{'ads':[],'spend':0,'compras':0,'valor':0,'impr':0,'clics':0,'atc':0})
sinh=[]
for r in rows:
    c=(ads.get(r['ad_id']) or {}).get('creative') or {}
    if c.get('video_id') or (c.get('object_story_spec') or {}).get('video_data') or (c.get('asset_feed_spec') or {}).get('videos'): continue
    hs=hashes(c)
    if not hs: sinh.append((float(r['spend']),r['ad_name'])); continue
    k='+'.join(sorted(set(hs)))
    g=IM[k]; n=1
    ld=(c.get('object_story_spec') or {}).get('link_data') or {}
    g['ads'].append({'ad_id':r['ad_id'],'nombre':r['ad_name'],'adset':r['adset_name'],'campana':r['campaign_name'],'creado':(ads.get(r['ad_id']) or {}).get('created_time'),
        'spend':float(r['spend']),'compras':act(r,'purchase'),'link':ld.get('link') or '', 'body':(c.get('body') or ld.get('message') or '')[:3000],'titulo':c.get('title') or ld.get('name') or ''})
    g['spend']+=float(r['spend']); g['compras']+=act(r,'purchase'); g['valor']+=act(r,'purchase','action_values')
    g['impr']+=int(r.get('impressions') or 0); g['clics']+=int(r.get('clicks') or 0); g['atc']+=act(r,'add_to_cart')
print('grupos imagen',len(IM),'sin hash',len(sinh),'gasto sin hash %.0f'%sum(x[0] for x in sinh))
allh=sorted({h for k in IM for h in k.split('+')})
urls={}
for i in range(0,len(allh),50):
    d=get(ACT+'/adimages',{'hashes':json.dumps(allh[i:i+50]),'fields':'hash,url,width,height,name','limit':100})
    for x in d.get('data',[]): urls[x['hash']]=x
print('urls',len(urls),'de',len(allh))
out=[]
for k,g in IM.items():
    g['hashes']=k.split('+'); g['id']=k[:40]; g['primer']=min((a['creado'] or '9') for a in g['ads'])
    g['archivos']=[]
    for h in g['hashes']:
        u=urls.get(h)
        if not u: continue
        fn='imagenes/%s.jpg'%h
        if not os.path.exists(fn):
            try: urllib.request.urlretrieve(u['url'],fn)
            except Exception as e: print('fallo',h,e); continue
        g['archivos'].append(fn)
    out.append(g)
out.sort(key=lambda g:-g['compras'])
json.dump(out,io.open('_grupos_img.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('con compras',sum(1 for g in out if g['compras']>0),'>=5',sum(1 for g in out if g['compras']>=5))
for g in out[:20]: print('%6.0f %4.0f %s %d %s'%(g['spend'],g['compras'],g['primer'][:10],len(g['hashes']),g['ads'][0]['nombre'][:50]))
