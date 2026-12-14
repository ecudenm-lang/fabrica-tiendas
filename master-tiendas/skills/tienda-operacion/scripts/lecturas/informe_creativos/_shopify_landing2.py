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
top = q("FROM sessions SHOW %s GROUP BY landing_page_path SINCE 2026-05-25 UNTIL today ORDER BY sessions DESC LIMIT 60" % M)
for r in top: print('%7s %5s %5s %4s %s' % (r['sessions'], r['sessions_with_cart_additions'], r['sessions_that_reached_checkout'], r['sessions_that_completed_checkout'], r['landing_page_path']))
paths = [r['landing_page_path'] for r in top if int(r['sessions']) >= 150]
lst = ", ".join("'%s'" % p for p in paths)
sem = q("FROM sessions SHOW %s WHERE landing_page_path IN (%s) GROUP BY landing_page_path TIMESERIES week SINCE 2026-05-25 UNTIL today" % (M, lst))
ref = q("FROM sessions SHOW %s WHERE landing_page_path IN (%s) GROUP BY landing_page_path, referrer_source SINCE 2026-05-25 UNTIL today" % (M, lst))
json.dump({'top': top, 'sem': sem, 'ref': ref}, io.open('_shop_landing.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(sem), len(ref))
