from q import *
import _vs
import meta
# 1) todos los pedidos de la tienda
out=[]; cur=None
while True:
    after = ', after:"%s"' % cur if cur else ''
    r = _vs.gql(sh, t, '''{ orders(first:100%s, sortKey:CREATED_AT) { pageInfo{hasNextPage endCursor} nodes { name createdAt cancelledAt test sourceName paymentGatewayNames displayFinancialStatus
      totalPriceSet{shopMoney{amount}} subtotalPriceSet{shopMoney{amount}} totalDiscountsSet{shopMoney{amount}} totalShippingPriceSet{shopMoney{amount}} discountCodes
      shippingAddress{countryCodeV2 province} customer{ id numberOfOrders }
      lineItems(first:15){nodes{title variantTitle sku quantity originalUnitPriceSet{shopMoney{amount}} discountedTotalSet{shopMoney{amount}}}}
      customerJourneySummary{ firstVisit{ landingPage source utmParameters{source content campaign} } lastVisit{ landingPage source referrerUrl utmParameters{source content campaign} } } } } }''' % after)
    if 'data' not in r or not r['data']: print(json.dumps(r)[:500]); time.sleep(20); continue
    d = r['data']['orders']; out += d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur = d['pageInfo']['endCursor']
json.dump(out, io.open('pedidos.json','w',encoding='utf-8'), ensure_ascii=False)
print('pedidos', len(out), out[0]['createdAt'], out[-1]['createdAt'])
