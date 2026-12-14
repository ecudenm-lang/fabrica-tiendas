from q import *
for a,b in [('2026-08-06','2026-08-12'),('2026-08-13','2026-08-19'),('2026-09-03','2026-09-09'),('2026-09-10','2026-09-16')]:
    print('==',a,b)
    r=q("FROM sessions SHOW %s WHERE session_country = 'Mexico' GROUP BY landing_page_path SINCE %s UNTIL %s ORDER BY sessions DESC LIMIT 8" % (M,a,b))
    for x in r or []: fila(x['landing_page_path'], x)
