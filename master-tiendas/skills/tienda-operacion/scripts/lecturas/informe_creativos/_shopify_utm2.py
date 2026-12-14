import sys, json, io
sys.path.insert(0, r'D:\apify\marca1\pdp_v3'); sys.stdout.reconfigure(encoding='utf-8')
import _vs
sh, t = _vs.token()
import time
def q(s):
  for i in range(8):
    r = _vs.gql(sh, t, '{ shopifyqlQuery(query: %s) { tableData { columns { name } rows } parseErrors } }' % json.dumps(s))
    d = (r.get('data') or {}).get('shopifyqlQuery')
    if not d and 'THROTTLED' in json.dumps(r): time.sleep(30); continue
    if not d or d.get('parseErrors'): print(json.dumps(r, ensure_ascii=False)[:800]); raise SystemExit
    return d['tableData']['rows']
cs = json.load(io.open('_campaigns.json', encoding='utf-8'))
ids = [c['id'] for c in cs if c['created_time'] >= '2026-05-28']
M = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
lst = ", ".join("'%s'" % i for i in ids)
out = []
for c in ids:
    rows = q("FROM sessions SHOW %s WHERE utm_campaign = '%s' GROUP BY utm_content, landing_page_path SINCE 2026-05-25 UNTIL today ORDER BY sessions DESC LIMIT 1000" % (M, c))
    for r in rows: r['utm_campaign'] = c
    out += rows; print(c, len(rows), flush=True)
json.dump(out, io.open('_shop_utm_ajo.json', 'w', encoding='utf-8'), ensure_ascii=False)
# también: otras campañas (no PANDA 7) que mandan trafico
otros = q("FROM sessions SHOW %s WHERE referrer_source = 'social' GROUP BY utm_campaign SINCE 2026-05-25 UNTIL today ORDER BY sessions DESC LIMIT 100" % M)
json.dump(otros, io.open('_shop_utm_campanas.json', 'w', encoding='utf-8'), ensure_ascii=False)
for r in otros[:25]: print(r['utm_campaign'], r['sessions'], r['sessions_that_completed_checkout'])
