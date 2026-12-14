# Pedidos desde el arranque: precio pagado, moneda, unidades, codigos, para ver cambios de oferta
import sys, json, io, time
sys.path.insert(0, r'D:\apify\marca1\pdp_v3'); sys.stdout.reconfigure(encoding='utf-8')
import _vs
sh, t = _vs.token()
Q = '''query($c:String){ orders(first:200, after:$c, query:"created_at:>=2026-05-25", sortKey:CREATED_AT){
 pageInfo{hasNextPage endCursor}
 nodes{ name createdAt presentmentCurrencyCode
  totalPriceSet{shopMoney{amount} presentmentMoney{amount}}
  subtotalPriceSet{presentmentMoney{amount}}
  totalDiscountsSet{presentmentMoney{amount}}
  discountCodes
  shippingAddress{countryCodeV2}
  lineItems(first:15){nodes{title quantity variantTitle originalUnitPriceSet{presentmentMoney{amount}} discountedTotalSet{presentmentMoney{amount}}}}
 }}}'''
out = []; c = None
while True:
    for i in range(6):
        r = _vs.gql(sh, t, Q, {'c': c})
        if 'THROTTLED' in json.dumps(r.get('errors') or ''): time.sleep(20); continue
        break
    d = r['data']['orders']; out += d['nodes']
    print(len(out), flush=True)
    if not d['pageInfo']['hasNextPage']: break
    c = d['pageInfo']['endCursor']
json.dump(out, io.open('_pedidos.json', 'w', encoding='utf-8'), ensure_ascii=False)
