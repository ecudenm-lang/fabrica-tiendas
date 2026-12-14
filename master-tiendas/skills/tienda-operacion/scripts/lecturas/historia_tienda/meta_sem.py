import meta, json, io, sys
rows = meta.todas(meta.ACT+'/insights', {'time_range':json.dumps({'since':'2026-04-20','until':'2026-10-23'}),'time_increment':1,'level':'account','breakdowns':'country',
   'fields':'spend,impressions,reach,frequency,cpm,inline_link_clicks,actions,action_values','limit':500})
json.dump(rows, io.open('meta_dia_pais.json','w',encoding='utf-8'))
print(len(rows))
r2 = meta.get('me/adaccounts', {'fields':'name,account_id,amount_spent,currency,account_status','limit':200})
for a in r2.get('data',[]): print(a)
