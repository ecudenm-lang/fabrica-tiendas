import json, io, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
A=json.load(io.open('ads_sem.json',encoding='utf-8'))
def act(a,k):
    for x in a.get('actions') or []:
        if x['action_type']==k: return float(x['value'])
    return 0.
W=collections.defaultdict(lambda: collections.defaultdict(lambda:[0.,0.]))
tot=collections.defaultdict(float)
for a in A:
    w=a['date_start'][5:]; n=(a['ad_name'] or '')[:55]
    W[w][n][0]+=float(a['spend']); W[w][n][1]+=act(a,'offsite_conversion.fb_pixel_purchase'); tot[w]+=float(a['spend'])
for w in sorted(W):
    top=sorted(W[w].items(), key=lambda kv:-kv[1][0])[:4]
    nuevos=len(W[w]); t=tot[w]
    print('%s  $%6.0f  ads con gasto %3d | top4 = %2.0f%% del gasto'%(w,t,nuevos,100*sum(v[0] for _,v in top)/t))
    for n,(s,p) in top: print('      %-55s $%6.0f %3.0f%%  CPA %s'%(n,s,100*s/t,('$%.0f'%(s/p)) if p else '—'))
