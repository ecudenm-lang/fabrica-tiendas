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
M = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
a = q("FROM sessions SHOW %s WHERE referrer_source = 'social' TIMESERIES week SINCE 2026-05-25 UNTIL today" % M)
b = q("FROM sales SHOW orders, gross_sales, net_sales, average_order_value TIMESERIES week SINCE 2026-05-25 UNTIL today")
c = q("FROM sessions SHOW %s WHERE referrer_source = 'social' TIMESERIES day SINCE 2026-07-25 UNTIL 2026-09-20" % M)
json.dump({'sem': a, 'ventas': b, 'dia': c}, io.open('_embudo_sitio.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('semana     ses   ATC%  chk%  compra%  chk->compra')
for r in a:
    s = int(r['sessions']) or 1
    print(r['week'], '%6s %5.1f %5.1f %6.2f %6.1f' % (r['sessions'], 100*int(r['sessions_with_cart_additions'])/s, 100*int(r['sessions_that_reached_checkout'])/s, 100*int(r['sessions_that_completed_checkout'])/s, 100*int(r['sessions_that_completed_checkout'])/max(int(r['sessions_that_reached_checkout']),1)))
print(b[:3])
for r in b: print(r)
