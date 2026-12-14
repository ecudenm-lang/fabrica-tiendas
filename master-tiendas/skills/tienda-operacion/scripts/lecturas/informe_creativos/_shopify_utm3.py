import sys, json, io, time
sys.path.insert(0, r'D:\apify\marca1\pdp_v3'); sys.stdout.reconfigure(encoding='utf-8')
import _vs
sh, t = _vs.token()
def q(s):
  for i in range(8):
    r = _vs.gql(sh, t, '{ shopifyqlQuery(query: %s) { tableData { columns { name } rows } parseErrors } }' % json.dumps(s))
    d = (r.get('data') or {}).get('shopifyqlQuery')
    if not d and 'THROTTLED' in json.dumps(r): time.sleep(30); continue
    if not d or d.get('parseErrors'): print(json.dumps(r, ensure_ascii=False)[:800]); raise SystemExit
    return d['tableData']['rows']
otros = json.load(io.open('_shop_utm_campanas.json', encoding='utf-8'))
nom = [r['utm_campaign'] for r in otros if r['utm_campaign'] and not r['utm_campaign'].isdigit()]
M = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
out = []
for c in nom:
    rows = q("FROM sessions SHOW %s WHERE utm_campaign = '%s' GROUP BY utm_content, landing_page_path SINCE 2026-05-25 UNTIL today ORDER BY sessions DESC LIMIT 1000" % (M, c))
    for r in rows: r['utm_campaign'] = c
    out += rows; print(c, len(rows), flush=True)
json.dump(out, io.open('_shop_utm_nombres.json', 'w', encoding='utf-8'), ensure_ascii=False)
