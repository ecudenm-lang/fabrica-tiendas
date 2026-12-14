import json, io, collections, datetime as dt, re, sys
sys.stdout.reconfigure(encoding='utf-8')
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt'] and not o.get('test')]
def semana(o):
    d=dt.datetime.fromisoformat(o['createdAt'].replace('Z','+00:00'))-dt.timedelta(hours=6)
    return (d-dt.timedelta(days=d.weekday())).strftime('%Y-%m-%d')
S=collections.defaultdict(list)
for o in P: S[semana(o)].append(o)
f=lambda o,k: float(o[k]['shopMoney']['amount'])
print('semana      ped  /día   venta USD   AOV  bolsas/ped  desc%  pais!=MX  pagos')
for s in sorted(S):
    L=S[s]; n=len(L); v=sum(f(o,'totalPriceSet') for o in L); sub=sum(f(o,'subtotalPriceSet') for o in L); de=sum(f(o,'totalDiscountsSet') for o in L)
    q=sum(sum(l['quantity'] for l in o['lineItems']['nodes']) for o in L)
    pg=collections.Counter(','.join(o['paymentGatewayNames']) for o in L)
    pais=collections.Counter((o['shippingAddress'] or {}).get('countryCodeV2') for o in L)
    print('%s %5d %5.1f %10.0f %6.1f %6.2f %6.1f%% %s | %s'%(s,n,n/7,v,v/n,q/n,100*de/max(sub+de,1),dict(pais.most_common(3)),dict(pg.most_common(4))))
