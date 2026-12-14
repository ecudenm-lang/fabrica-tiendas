# Sesiones y conversion por landing page (ShopifyQL) desde el arranque del ajo
import sys, json, io
sys.path.insert(0, r'D:\apify\marca1\pdp_v3'); sys.stdout.reconfigure(encoding='utf-8')
import _vs
sh, t = _vs.token()
def q(s):
    r = _vs.gql(sh, t, '{ shopifyqlQuery(query: %s) { tableData { columns { name } rows } parseErrors } }' % json.dumps(s))
    d = (r.get('data') or {}).get('shopifyqlQuery')
    if not d or d.get('parseErrors'): print(json.dumps(r, ensure_ascii=False)[:800]); raise SystemExit
    return [c['name'] for c in d['tableData']['columns']], d['tableData']['rows']
M = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
cols, rows = q("FROM sessions SHOW %s GROUP BY landing_page_path TIMESERIES week SINCE 2026-05-25 UNTIL today" % M)
print(cols, len(rows)); print(rows[:3])
json.dump({'cols': cols, 'rows': rows}, io.open('_shop_landing_sem.json', 'w', encoding='utf-8'), ensure_ascii=False)
cols, rows = q("FROM sessions SHOW %s GROUP BY landing_page_path, referrer_source SINCE 2026-05-25 UNTIL today" % M)
json.dump({'cols': cols, 'rows': rows}, io.open('_shop_landing_ref.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(cols, len(rows))
