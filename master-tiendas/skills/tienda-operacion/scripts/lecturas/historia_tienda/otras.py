import meta, json, sys
for acc in ['act_<ID_CUENTA>','act_<ID_CUENTA>','act_<ID_CUENTA>','act_<ID_CUENTA>','act_<ID_CUENTA>','act_<ID_CUENTA>','act_<ID_CUENTA>','act_<ID_CUENTA>']:
    try:
        r=meta.todas(acc+'/insights',{'time_range':json.dumps({'since':'2026-04-15','until':'2026-10-23'}),'time_increment':'monthly','level':'campaign','fields':'campaign_name,spend','limit':500})
    except SystemExit as e: print(acc,'ERR'); continue
    agg={}
    for x in r:
        n=x['campaign_name']
        if any(k in n.lower() for k in ['vital','ajo','garlic','vt','mx','panda']) or acc in ('act_<ID_CUENTA>',):
            agg.setdefault(n,{})[x['date_start'][:7]]=round(float(x['spend']))
    print('==',acc, 'campañas con gasto:',len({x['campaign_name'] for x in r}))
    for n,v in sorted(agg.items(), key=lambda kv:-sum(kv[1].values()))[:12]: print('   ',n[:60],v)
