import sys, json, io
sys.path.insert(0, r'D:\apify\marca1\pdp_v3'); sys.stdout.reconfigure(encoding='utf-8')
import _vs
sh, t = _vs.token()
def q(s):
    r = _vs.gql(sh, t, '{ shopifyqlQuery(query: %s) { tableData { columns { name } rows } parseErrors } }' % json.dumps(s))
    d = (r.get('data') or {}).get('shopifyqlQuery')
    if not d or d.get('parseErrors'): print(json.dumps(r, ensure_ascii=False)[:800]); raise SystemExit
    return d['tableData']['rows']
M = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
a = q("FROM sessions SHOW %s WHERE referrer_source = 'social' GROUP BY utm_campaign, utm_content SINCE 2026-05-25 UNTIL today ORDER BY sessions DESC LIMIT 400" % M)
json.dump(a, io.open('_shop_utm.json', 'w', encoding='utf-8'), ensure_ascii=False)
for r in a[:40]: print('%7s %4s | %s | %s' % (r['sessions'], r['sessions_that_completed_checkout'], r['utm_campaign'], r['utm_content']))
tot = sum(int(r['sessions']) for r in a); sinutm = sum(int(r['sessions']) for r in a if not r['utm_content'])
print('total', tot, 'sin utm_content', sinutm)
