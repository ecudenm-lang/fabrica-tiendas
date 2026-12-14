# -*- coding: utf-8 -*-
import io, json, os, sys, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
c = json.load(io.open(os.path.expanduser('~/shopify_data/creds.json'), encoding='utf-8'))
d = urllib.parse.urlencode({'client_id': c['client_id'], 'client_secret': c['client_secret'], 'grant_type': 'client_credentials'}).encode()
tok = json.loads(urllib.request.urlopen(urllib.request.Request('https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30).read())['access_token']
shop = c['shop']
def gql(q, api='2025-01'):
    req = urllib.request.Request('https://%s/admin/api/%s/graphql.json' % (shop, api), data=json.dumps({'query': q}).encode('utf-8'),
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try: return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e: return {'http': e.code, 'body': e.read().decode('utf-8', 'replace')[:800]}
r = gql('{ __type(name: "ShopifyqlTableData") { fields { name type { name kind ofType { name } } } } t2: __type(name: "ShopifyqlResponse") { fields { name } } }')
print(json.dumps(r, ensure_ascii=False)[:1200])
def ql(q):
    r = gql('{ shopifyqlQuery(query: %s) { tableData { columns { name } rows } parseErrors } }' % json.dumps(q))
    if not r.get('data') or not r['data'].get('shopifyqlQuery'): print(json.dumps(r, ensure_ascii=False)[:600]); return
    t = r['data']['shopifyqlQuery']
    if t.get('parseErrors'): print('parseErrors', t['parseErrors'])
    td = t.get('tableData') or {}
    print(' | '.join(c['name'] for c in td.get('columns', [])))
    for row in td.get("rows", []): print(" | ".join(str(row[c["name"]]) if isinstance(row, dict) else str(row) for c in td.get("columns", [])))
print('== SESIONES por dia'); ql("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout TIMESERIES day SINCE -4d UNTIL today")
print('== por landing'); ql("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY landing_page_path SINCE -4d UNTIL today ORDER BY sessions DESC LIMIT 12")
print('== por dispositivo'); ql("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY session_device_type SINCE -4d UNTIL today")
