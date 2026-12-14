# -*- coding: utf-8 -*-
import io, json, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _vs
shop, tok = _vs.token()
th = 123456789012
liq = _vs.rest(shop, tok, 'themes/%s/assets.json?asset[key]=sections/shop-product-details.liquid' % th)['asset']['value']
io.open(r'D:\CarpetaAnterior\bundles-propio\_kaching_vivo\shop-product-details.liquid', 'w', encoding='utf-8').write(liq)
sch = json.loads(liq.split('{% schema %}')[1].split('{% endschema %}')[0])
print('tipos de bloque:', [b['type'] for b in sch.get('blocks', [])])
t = json.load(io.open(r'D:\CarpetaAnterior\bundles-propio\_kaching_vivo\product.oregano-v3.json', encoding='utf-8'))
m = t['sections']['main']
print('orden main:', m['block_order'])
for gid in ['12345678901234', '12345678901234', '12345678901234', '1234567890123']:
    r = _vs.gql(shop, tok, '{ product(id:"gid://shopify/Product/%s"){ title handle status isGiftCard productType tags templateSuffix variants(first:3){ nodes{ id price sku inventoryItem{ requiresShipping tracked } } } } }' % gid)
    print(gid, json.dumps(r['data']['product'], ensure_ascii=False))
r = _vs.gql(shop, tok, '''{ discountNodes(first:50, query:"status:active"){ nodes{ id discount{ __typename
  ... on DiscountAutomaticBasic{ title combinesWith{ productDiscounts orderDiscounts shippingDiscounts } }
  ... on DiscountAutomaticBxgy{ title } ... on DiscountAutomaticApp{ title appDiscountType{ title app{ title } } combinesWith{ productDiscounts orderDiscounts shippingDiscounts } }
  ... on DiscountAutomaticFreeShipping{ title }
  ... on DiscountCodeBasic{ title combinesWith{ productDiscounts orderDiscounts shippingDiscounts } } ... on DiscountCodeApp{ title } } } } }''')
for n in r['data']['discountNodes']['nodes']:
    print(' DESC', json.dumps(n['discount'], ensure_ascii=False))
