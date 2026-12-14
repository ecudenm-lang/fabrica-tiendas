# -*- coding: utf-8 -*-
"""Compara el gasto por mes guardado en la base (gg_ad_perf) con lo que dice Meta para la cuenta.
Si cuadra al centavo, la sincronización está bien. Necesita el token de Meta en la variable de
entorno META_TOKEN (el mismo que se guardó con «supa.py token»).

    python herramientas/verifica.py
"""
import datetime as dt, json, os, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from supa import C, sql

TOKEN = os.environ.get('META_TOKEN') or (sys.argv[1] if len(sys.argv) > 1 else '')
if not TOKEN:
    raise SystemExit('pon el token de Meta en META_TOKEN (o pásalo como argumento)')
cuenta = str(C['cuenta_meta']).replace('act_', '')
desde, hasta = C['fecha_inicio'], dt.date.today().isoformat()

base = {r['mes']: float(r['gasto'] or 0) for r in sql(
    "select to_char(snapshot_date, 'YYYY-MM') mes, round(sum(spend_clp)::numeric, 2) gasto from gg_ad_perf "
    "where account_id = '%s' and snapshot_date between '%s' and '%s' group by 1 order by 1" % (cuenta, desde, hasta)) or []}
q = urllib.parse.urlencode({'fields': 'spend', 'time_increment': 'monthly', 'level': 'account', 'limit': 100,
                            'time_range': json.dumps({'since': desde, 'until': hasta}), 'access_token': TOKEN})
meta = {}
for r in json.loads(urllib.request.urlopen('https://graph.facebook.com/v21.0/act_%s/insights?%s' % (cuenta, q)).read())['data']:
    meta[r['date_start'][:7]] = float(r['spend'])
ok = True
print('%-8s %14s %14s %10s' % ('mes', 'Meta', 'base', 'dif'))
for mes in sorted(set(meta) | set(base)):
    m, b = meta.get(mes, 0.0), base.get(mes, 0.0)
    ok &= abs(m - b) < 0.5
    print('%-8s %14.2f %14.2f %10.2f' % (mes, m, b, b - m))
print('✓ cuadra con Meta' if ok else '✗ NO cuadra: revisar excluir_campanas / backfill incompleto / gg_status.last_error')
