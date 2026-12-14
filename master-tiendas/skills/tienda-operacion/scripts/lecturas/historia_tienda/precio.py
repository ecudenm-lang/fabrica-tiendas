import json, io, collections, datetime as dt, sys
sys.stdout.reconfigure(encoding='utf-8')
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt'] and not o.get('test')]
def semana(o):
    d=dt.datetime.fromisoformat(o['createdAt'].replace('Z','+00:00'))-dt.timedelta(hours=6)
    return (d-dt.timedelta(days=d.weekday())).strftime('%Y-%m-%d')
pais=lambda o:(o['shippingAddress'] or {}).get('countryCodeV2')
aj=lambda l: 'ajo' in l['title'].lower() or 'garlic' in l['title'].lower()
for c in ['MX']:
  S=collections.defaultdict(list)
  for o in P:
    if pais(o)==c: S[semana(o)].append(o)
  for s in sorted(S):
    L=S[s]; combos=collections.Counter(); unit=collections.Counter()
    for o in L:
        ls=[l for l in o['lineItems']['nodes'] if aj(l)]
        n=sum(l['quantity'] for l in ls); paid=sum(float(l['discountedTotalSet']['shopMoney']['amount']) for l in ls)
        combos[(n, round(float(o['totalPriceSet']['shopMoney']['amount'])))]+=1
        for l in ls: unit[(l['title'][:22], l['variantTitle'], l['originalUnitPriceSet']['shopMoney']['amount'])]+=l['quantity']
    print(s, 'bolsas,total$:', combos.most_common(5))
    print('        ', unit.most_common(4))
