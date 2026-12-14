from q import *
import _vs
r=_vs.gql(sh,t,'''{ themes(first:50){nodes{id name role createdAt updatedAt}}
 products(first:60, sortKey:CREATED_AT){nodes{id title handle status createdAt updatedAt totalInventory templateSuffix priceRangeV2{minVariantPrice{amount}} compareAtPriceRange{maxVariantCompareAtPrice{amount}}}}
 scriptTags(first:50){nodes{src createdAt updatedAt}} }''')
d=r.get('data') or {}; print(json.dumps(r.get('errors'),ensure_ascii=False)[:300])
for x in sorted(d.get('themes',{}).get('nodes',[]), key=lambda x:x['createdAt']): print('TEMA', x['createdAt'][:10], x['updatedAt'][:10], x['role'], x['name'])
for x in d.get('products',{}).get('nodes',[]): print('PROD', x['createdAt'][:10], x['status'], x['handle'][:40], x['templateSuffix'], x['priceRangeV2']['minVariantPrice']['amount'], ((x['compareAtPriceRange'] or {}).get('maxVariantCompareAtPrice') or {}).get('amount'))
for x in d.get('scriptTags',{}).get('nodes',[]): print('ST', x['createdAt'][:10], x['src'][:90])
