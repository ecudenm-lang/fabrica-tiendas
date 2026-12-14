import json, io, collections, datetime as dt, re, sys
sys.stdout.reconfigure(encoding='utf-8')
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt'] and not o.get('test')]
def semana(o):
    d=dt.datetime.fromisoformat(o['createdAt'].replace('Z','+00:00'))-dt.timedelta(hours=6)
    return (d-dt.timedelta(days=d.weekday())).strftime('%Y-%m-%d')
f=lambda o,k: float(o[k]['shopMoney']['amount'])
pais=lambda o:(o['shippingAddress'] or {}).get('countryCodeV2')
# productos por país en total
for c in ['US','MX','ES','CL']:
    T=collections.Counter()
    for o in P:
        if pais(o)==c:
            for l in o['lineItems']['nodes']: T[l['title'][:45]]+=l['quantity']
    print(c, T.most_common(6))
print()
S=collections.defaultdict(list)
for o in P:
    if pais(o)=='MX': S[semana(o)].append(o)
print('MX semana   ped   AOV  bolsas  paquetes(unid ajo)                         top producto  | utm_source last')
for s in sorted(S):
    L=S[s]; n=len(L); v=sum(f(o,'totalPriceSet') for o in L)
    q=lambda o: sum(l['quantity'] for l in o['lineItems']['nodes'])
    pk=collections.Counter(q(o) for o in L)
    tp=collections.Counter(l['title'][:30] for o in L for l in o['lineItems']['nodes'])
    src=collections.Counter(((((o.get('customerJourneySummary') or {}).get('lastVisit') or {}).get('utmParameters') or {}).get('source') or '-') for o in L)
    print('%s %4d %6.1f %5.2f %-40s %s | %s'%(s,n,v/n,sum(q(o) for o in L)/n,dict(sorted(pk.items())[:7]),tp.most_common(2),dict(src.most_common(3))))
