import json,io,collections
cs=json.load(io.open('_campaigns.json',encoding='utf-8')); CN={c['id']:c['name'] for c in cs}
W=json.load(io.open('_ins_semana.json',encoding='utf-8'))
GV=json.load(io.open('_grupos.json',encoding='utf-8')); GI=json.load(io.open('_grupos_img.json',encoding='utf-8'))
ad2={}
for g in GV:
    for a in g['ads']: ad2[a['ad_id']]=('video',g['id'],g['ads'][0]['nombre'])
for g in GI:
    nat=any('NATIVO' in (x['adset']+x['campana']).upper() for x in g['ads'])
    for a in g['ads']: ad2[a['ad_id']]=('nativo' if nat else 'imagen',g['id'],g['ads'][0]['nombre'])
def act(r,k,t='actions'):
    for a in r.get(t) or []:
        if a['action_type']==k: return float(a['value'])
    return 0
def pais(c):
    n=CN.get(c,'')
    for p in ('MX','CL','PR','USA','ESP','ALL'):
        if n.endswith(p) or ('| '+p) in n: return p
    return '?'
sem=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))
top=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
for r in W:
    if r['campaign_id'] not in CN or CN and r['campaign_id'] not in {c['id'] for c in cs if c['created_time']>='2026-05-28'}: continue
    w=r['date_start']; t,gid,nom=ad2.get(r['ad_id'],('?','?','?'))
    s=float(r['spend']); p=act(r,'purchase'); v=act(r,'purchase','action_values')
    for k in (t,'pais_'+pais(r['campaign_id']),'TOTAL'):
        x=sem[w][k]; x[0]+=s; x[1]+=p; x[2]+=v
    y=top[w][(t,nom,gid)]; y[0]+=s; y[1]+=p
res={'semanas':{w:{k:v for k,v in d.items()} for w,d in sorted(sem.items())},
     'top':{w:sorted([[k[0],k[1],k[2],v[0],v[1]] for k,v in d.items()],key=lambda x:-x[4])[:8] for w,d in sorted(top.items())}}
json.dump(res,io.open('_tiempo.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for w,d in sorted(sem.items()):
    T=d['TOTAL']
    def f(k): x=d.get(k,[0,0,0]); return '%5.0f/%3.0f'%(x[0],x[1])
    print(w,'TOT %6.0f %4.0f roas %.2f'%(T[0],T[1],T[2]/max(T[0],1)),'| vid',f('video'),'img',f('imagen'),'nat',f('nativo'),'| MX',f('pais_MX'),'CL',f('pais_CL'),'otros %.0f'%sum(d[k][0] for k in d if k.startswith('pais_') and k not in('pais_MX','pais_CL')))
    print('    top:',' ; '.join('%s %s %.0f'%(x[0][0],x[1][:22],x[4]) for x in res['top'][w][:4]))
