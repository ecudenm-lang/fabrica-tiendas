# -*- coding: utf-8 -*-
"""Transforma el tool-result MX 7 dias al formato que espera el builder (_mx_ads.json)."""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
import bz_knowledge as K

BASE=os.path.dirname(os.path.abspath(__file__))
SRC=r"C:\Users\<usuario>\.claude\projects\D--CarpetaAnterior\511297fb-1bb5-4e92-9092-362e881bc284\tool-results\mcp-meta-ads-local-ads_get_ad_entities-1783727756292.txt"
OUT=os.path.join(BASE,'_mx_ads_7d.json')

raw=json.load(open(SRC,encoding='utf-8'))
ents=json.loads(raw['ad_entities'])
print("Ads en tool-result:", len(ents))
if isinstance(raw.get('summary'),str):
    print("summary:", raw['summary'][:300])

NA={'Not available',None,''}
def norm_num(v):
    if v in NA: return 'Not available'
    return ('%.2f'%K.Num(v))
def norm_int(v):
    if v in NA: return '0'
    return str(int(round(K.Num(v))))

out=[]
for e in ents:
    omni=e.get('actions:omni_purchase')
    val='0' if omni in NA else str(int(round(K.Num(omni))))
    roas=e.get('purchase_roas')
    roas_out='Not available' if roas in NA else ('%.2f'%K.Num(roas))
    p25=e.get('video_p25_watched_actions'); thru=e.get('video_thruplay_watched_actions')
    d={
        'name': e.get('name'),
        'id': e.get('id'),
        'amount_spent': norm_num(e.get('amount_spent')),
        'cpc': norm_num(e.get('cpc')),
        'cpm': norm_num(e.get('cpm')),
        'ctr': norm_num(e.get('ctr')),
        'frequency': norm_num(e.get('frequency')),
        'impressions': norm_int(e.get('impressions')),
        'clicks': norm_int(e.get('clicks')),
        'results': {'value': val},
        'purchase_roas': roas_out,
        'video_p25_watched_actions': ('Not available' if p25 in NA else norm_int(p25)),
        'video_thruplay_watched_actions': ('Not available' if thru in NA else norm_int(thru)),
        'date_start': e.get('date_start'),
        'date_stop': e.get('date_stop'),
    }
    out.append(d)

json.dump(out, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, indent=0)
print("Guardado ->", OUT, "| ads:", len(out))

# ---- resumen de verificacion ----
tot_sp=sum(K.Num(a['amount_spent']) for a in out)
tot_rev=0.0; tot_p=0
for a in out:
    r=K.roas_of(a); sp=K.Num(a['amount_spent']); p=K.purch(a)
    tot_p+=p
    if r is not None: tot_rev+=r*sp
blended=tot_rev/tot_sp if tot_sp else 0
cpa=tot_sp/tot_p if tot_p else 0
win=[a for a in out if K.purch(a)>0 and (K.roas_of(a) or 0)>=1.8]
los=[a for a in out if not (K.purch(a)>0 and (K.roas_of(a) or 0)>=1.8)]
print("\n=== RESUMEN MX 7d ===")
print("Gasto total: $%.2f"%tot_sp)
print("Revenue (Sigma roas*spend): $%.2f"%tot_rev)
print("ROAS blended: %.2f"%blended)
print("Compras total: %d"%tot_p)
print("CPA blended: $%.2f"%cpa)
print("Winners (>0 compras y ROAS>=1.8): %d | Losers: %d"%(len(win),len(los)))

esc=sorted([a for a in out if (K.roas_of(a) or 0)>=3], key=lambda a:-K.Num(a['amount_spent']))
print("\nTOP ESCALAR (ROAS>=3, orden por gasto):")
for a in esc[:6]:
    print("  %-40s gasto $%7.2f  ROAS %5.2f  compras %d"%(a['name'][:40],K.Num(a['amount_spent']),K.roas_of(a) or 0,K.purch(a)))

def roas_lt1(a):
    r=K.roas_of(a)
    return (r is None) or (r<1)
mat=sorted([a for a in out if roas_lt1(a)], key=lambda a:-K.Num(a['amount_spent']))
print("\nTOP MATAR (ROAS<1 o sin ventas, orden por gasto):")
for a in mat[:6]:
    r=K.roas_of(a)
    print("  %-40s gasto $%7.2f  ROAS %s  compras %d"%(a['name'][:40],K.Num(a['amount_spent']),('s/v' if r is None else '%.2f'%r),K.purch(a)))
