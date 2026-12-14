# -*- coding: utf-8 -*-
import io, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _vs
shop, tok = _vs.token()
q = '''{ productByHandle(handle:"aceite-de-oregano"){ id title handle status templateSuffix tags
  variants(first:10){ nodes{ id title price compareAtPrice sku inventoryItem{ tracked } } }
  collections(first:10){ nodes{ handle } } metafields(first:30){ nodes{ namespace key type value } } } }'''
print(json.dumps(_vs.gql(shop, tok, q)['data'], ensure_ascii=False, indent=1)[:4000])
th = [t for t in _vs.rest(shop, tok, 'themes.json')['themes'] if t['role'] == 'main'][0]['id']
print('tema', th)
t = json.loads(_vs.rest(shop, tok, 'themes/%s/assets.json?asset[key]=templates/product.oregano-v3.json' % th)['asset']['value'])
out = r'D:\CarpetaAnterior\bundles-propio\_kaching_vivo\product.oregano-v3.json'
io.open(out, 'w', encoding='utf-8').write(json.dumps(t, ensure_ascii=False, indent=1))
for k in t['order']:
    s = t['sections'][k]
    bl = [(b, v['type']) for b, v in (s.get('blocks') or {}).items()]
    print(k, s['type'], [x for x in bl if 'shopify://apps' in x[1] or 'kaching' in x[1].lower()] or len(bl))
