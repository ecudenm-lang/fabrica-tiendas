import sys, json, io, time
sys.path.insert(0, r'D:\apify\marca1\pdp_v3'); sys.stdout.reconfigure(encoding='utf-8')
import _vs
sh, t = _vs.token()
def q(s, quiet=False):
  for i in range(8):
    r = _vs.gql(sh, t, '{ shopifyqlQuery(query: %s) { tableData { columns { name } rows } parseErrors } }' % json.dumps(s))
    d = (r.get('data') or {}).get('shopifyqlQuery')
    if not d and 'THROTTLED' in json.dumps(r): time.sleep(30); continue
    if not d or d.get('parseErrors'):
      if not quiet: print('ERR', s); print(json.dumps(r, ensure_ascii=False)[:500])
      return None
    return d['tableData']['rows']
M = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
def fila(lab, r):
  s=int(r['sessions']) or 1; a=int(r['sessions_with_cart_additions']); ch=int(r['sessions_that_reached_checkout']); co=int(r['sessions_that_completed_checkout'])
  print('%-48s %6d  ATC %5.1f%%  chk %5.1f%%  compra %5.2f%%  (%d atc, %d chk, %d co)' % (str(lab)[:48], int(r['sessions']), 100*a/s, 100*ch/s, 100*co/s, a, ch, co))
