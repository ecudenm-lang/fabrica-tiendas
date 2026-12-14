# -*- coding: utf-8 -*-
"""Backfill del gasto por campaña: de a UNA cuenta y UN mes por llamada (el edge corta a los 150 s),
sin buscar tiendas; al final llama solo_tiendas hasta que no queden campañas pendientes.

python -u _backfill_campanas.py 2026-01-01 [id_cuenta ...]
"""
import datetime as dt, json, sys, urllib.request
from _llama import llama
from _sb import q

desde0 = dt.date.fromisoformat(sys.argv[1])
cuentas = sys.argv[2:] or [r['id'] for r in q("select id from conta_cuentas where not excluida order by nombre")]
hoy = dt.date.today()
malas = []
for c in cuentas:
    d = desde0
    while d <= hoy:
        fin = min((d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1), hoy)
        for intento in range(3):
            r = llama({'desde': d.isoformat(), 'hasta': fin.isoformat(), 'cuentas': [c], 'sin_tiendas': True})
            v = list(r.get('cuentas', {}).values())
            err = r.get('error') or r.get('cuerpo') or (v and v[0].get('error'))
            if not err:
                break
        print(c, d, fin, v[0] if v and not err else 'ERROR %s' % str(err)[:150])
        if err:
            malas.append((c, d.isoformat(), fin.isoformat()))
        d = fin + dt.timedelta(days=1)

for i in range(30):
    r = llama({'solo_tiendas': True})
    print('tiendas', r.get('campanas_pendientes'), 'miradas', r.get('campanas_miradas'), r.get('error') or r.get('cuerpo') or '')
    if not r.get('campanas_pendientes') or r.get('campanas_pendientes') == r.get('campanas_miradas'):
        break
print('MALAS', malas)
