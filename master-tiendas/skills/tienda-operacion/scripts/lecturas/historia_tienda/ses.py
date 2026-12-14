from q import *
print('== tienda MX (sesiones desde México) por semana')
r=q("FROM sessions SHOW %s WHERE session_country = 'Mexico' GROUP BY week SINCE 2026-05-01 UNTIL today ORDER BY week ASC LIMIT 100" % M)
if r is None:
    r=q("FROM sessions SHOW %s WHERE session_country_code = 'MX' GROUP BY week SINCE 2026-05-01 UNTIL today ORDER BY week ASC LIMIT 100" % M)
for x in r or []:
    ch=int(x['sessions_that_reached_checkout']) or 1
    fila(x['week'][:10]+'  chk→compra %3.0f%%'%(100*int(x['sessions_that_completed_checkout'])/ch), x)
