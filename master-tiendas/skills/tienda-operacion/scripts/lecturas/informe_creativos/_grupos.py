# Agrupa videos que comparten anuncio (variantes de placement) y suma metricas por grupo
import json,io,collections
cs=json.load(io.open('_campaigns.json',encoding='utf-8'))
AJO={c['id'] for c in cs if c['created_time']>='2026-05-28'}
rows=[r for r in json.load(io.open('_ins_vida.json',encoding='utf-8')) if r['campaign_id'] in AJO]
ads=json.load(io.open('_ads_ajo.json',encoding='utf-8'))
def act(r,k,t='actions'):
    for a in r.get(t) or []:
        if a['action_type']==k: return float(a['value'])
    return 0
def vids(a):
    c=a.get('creative') or {}; v=set()
    if c.get('video_id'): v.add(c['video_id'])
    vd=(c.get('object_story_spec') or {}).get('video_data') or {}
    if vd.get('video_id'): v.add(vd['video_id'])
    for x in (c.get('asset_feed_spec') or {}).get('videos') or []: v.add(x['video_id'])
    return v
par={}
def f(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
for a in ads.values():
    vs=list(vids(a))
    for v in vs[1:]: par[f(v)]=f(vs[0])
    for v in vs: f(v)
G=collections.defaultdict(lambda:{'videos':set(),'ads':[],'spend':0,'compras':0,'valor':0,'impr':0,'clics':0,'atc':0,'ic':0,'thru':0,'p25':0})
for r in rows:
    a=ads.get(r['ad_id'],{}); vs=vids(a)
    if not vs: continue
    g=G[f(next(iter(vs)))]; g['videos']|=vs
    g['ads'].append({'ad_id':r['ad_id'],'nombre':r['ad_name'],'adset':r['adset_name'],'campana':r['campaign_name'],'creado':a.get('created_time'),'spend':float(r['spend']),'compras':act(r,'purchase'),
                     'body':((a.get('creative') or {}).get('body') or '')[:3000]})
    g['spend']+=float(r['spend']); g['compras']+=act(r,'purchase'); g['valor']+=act(r,'purchase','action_values')
    g['impr']+=int(r.get('impressions') or 0); g['clics']+=int(r.get('clicks') or 0)
    g['atc']+=act(r,'add_to_cart'); g['ic']+=act(r,'initiate_checkout')
    g['thru']+=act(r,'video_view','video_thruplay_watched_actions'); g['p25']+=act(r,'video_view','video_p25_watched_actions')
out=[]
for k,g in G.items():
    g['videos']=sorted(g['videos']); g['id']=k; g['primer']=min((x['creado'] or '9') for x in g['ads'])
    out.append(g)
out.sort(key=lambda g:-g['compras'])
json.dump(out,io.open('_grupos.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('grupos',len(out),'con gasto>0',sum(1 for g in out if g['spend']>0),'con compras',sum(1 for g in out if g['compras']>0))
for g in out[:15]: print('%7.0f %4.0f %s %s'%(g['spend'],g['compras'],g['primer'][:10],g['ads'][0]['nombre'][:60]))
