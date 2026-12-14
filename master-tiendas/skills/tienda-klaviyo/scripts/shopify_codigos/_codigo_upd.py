import sys, json, importlib.util, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
spec=importlib.util.spec_from_file_location('m',r'D:\apify\marca4\scripts\_pdp_v2.py'); m=importlib.util.module_from_spec(spec)
try: spec.loader.exec_module(m)
except SystemExit: pass
shop,token=m.token()
def gql(q,v=None):
    r=urllib.request.Request('https://%s/admin/api/2025-07/graphql.json'%shop,data=json.dumps({'query':q,'variables':v or {}}).encode(),headers={'X-Shopify-Access-Token':token,'Content-Type':'application/json'})
    return json.loads(urllib.request.urlopen(r,timeout=60).read())
d=json.loads(sys.argv[1])
q='''mutation($id:ID!,$d:DiscountCodeBasicInput!){ discountCodeBasicUpdate(id:$id, basicCodeDiscount:$d){ codeDiscountNode{ codeDiscount{ ... on DiscountCodeBasic{ status appliesOncePerCustomer customerGets{ items{ __typename } } } } } userErrors{ message } } }'''
# MARCA: node del código (propuesta: shopify.codigos.<CODIGO>.node)
print(gql(q,{'id':'gid://shopify/DiscountCodeNode/1234567890','d':d})['data'])
