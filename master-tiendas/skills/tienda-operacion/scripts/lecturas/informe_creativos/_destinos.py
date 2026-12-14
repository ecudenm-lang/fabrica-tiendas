# Agrupa gasto/compras de Meta por pagina de destino (path + ?view / redirect de /discount)
import json,io,collections,urllib.parse
cs=json.load(io.open('_campaigns.json',encoding='utf-8')); AJO={c['id'] for c in cs if c['created_time']>='2026-05-28'}
ads=json.load(io.open('_ads_ajo.json',encoding='utf-8'))
vida=[r for r in json.load(io.open('_ins_vida.json',encoding='utf-8')) if r['campaign_id'] in AJO]
sem=[r for r in json.load(io.open('_ins_semana.json',encoding='utf-8')) if r['campaign_id'] in AJO]
def act(r,k,t='actions'):
    for a in r.get(t) or []:
        if a['action_type']==k: return float(a['value'])
    return 0
def links(c):
    L=[]; o=c.get('object_story_spec') or {}; ld=o.get('link_data') or {}
    if ld.get('link'): L.append(ld['link'])
    for ch in ld.get('child_attachments') or []:
        if ch.get('link'): L.append(ch['link'])
    v=(((o.get('video_data') or {}).get('call_to_action') or {}).get('value') or {}).get('link')
    if v: L.append(v)
    for x in (c.get('asset_feed_spec') or {}).get('link_urls') or []:
        if x.get('website_url'): L.append(x['website_url'])
    return L
def destino(l):
    p=urllib.parse.urlparse(l); q=urllib.parse.parse_qs(p.query); path=p.path
    if path.startswith('/discount/'):
        r=q.get('redirect',['/'])[0]; pr=urllib.parse.urlparse(r); path=pr.path+' (vía '+p.path.split('/')[-1]+')'
        q.update(urllib.parse.parse_qs(pr.query))
    if 'view' in q: path+='?view='+q['view'][0]
    return path
D={}
for k,a in ads.items():
    L=links(a.get('creative') or {})
    D[k]=destino(L[0]) if L else '?'
def tipo(a):
    c=a.get('creative') or {}
    return 'video' if (c.get('video_id') or (c.get('object_story_spec') or {}).get('video_data') or (c.get('asset_feed_spec') or {}).get('videos')) else 'imagen'
agg=collections.defaultdict(lambda:{'spend':0,'compras':0,'valor':0,'clics':0,'lpv':0,'atc':0,'ic':0,'ads':0,'video':0,'imagen':0,'primer':'9','ultimo':'0','top':[]})
for r in vida:
    a=ads.get(r['ad_id'],{}); d=D.get(r['ad_id'],'?'); g=agg[d]
    s=float(r['spend']); g['spend']+=s; g['compras']+=act(r,'purchase'); g['valor']+=act(r,'purchase','action_values')
    g['clics']+=act(r,'link_click'); g['lpv']+=act(r,'landing_page_view'); g['atc']+=act(r,'add_to_cart'); g['ic']+=act(r,'initiate_checkout')
    g['ads']+=1; g[tipo(a)]+=s; g['top'].append((s,act(r,'purchase'),r['ad_name'][:50]))
wk=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))
for r in sem:
    d=D.get(r['ad_id'],'?'); x=wk[d][r['date_start']]; s=float(r['spend'])
    x[0]+=s; x[1]+=act(r,'purchase'); x[2]+=act(r,'purchase','action_values')
    if s>0:
        agg[d]['primer']=min(agg[d]['primer'],r['date_start']); agg[d]['ultimo']=max(agg[d]['ultimo'],r['date_start'])
out=[]
for d,g in agg.items():
    g['top']=sorted(g['top'],reverse=True)[:5]; g['destino']=d; g['semanas']={w:v for w,v in sorted(wk[d].items())}; out.append(g)
out.sort(key=lambda g:-g['spend'])
json.dump(out,io.open('_destinos.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for g in out:
    print('%-58s $%7.0f c%5.0f CPA %6.1f ROAS %.2f | LPV %6.0f compra/LPV %.2f%% ATC/LPV %.1f%% | vid %3.0f%% | %s→%s | ads %d'%(g['destino'][:58],g['spend'],g['compras'],g['spend']/max(g['compras'],1),g['valor']/max(g['spend'],1),g['lpv'],100*g['compras']/max(g['lpv'],1),100*g['atc']/max(g['lpv'],1),100*g['video']/max(g['spend'],1),g['primer'][5:],g['ultimo'][5:],g['ads']))
