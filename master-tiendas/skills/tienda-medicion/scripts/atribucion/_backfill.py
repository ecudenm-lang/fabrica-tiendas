# -*- coding: utf-8 -*-
"""Carga pedidos día por día llamando a la edge vt-orders. Uso: python _backfill.py 2026-09-01 [2026-10-07]"""
import datetime as dt, json, sys, time, urllib.request
sys.path.insert(0, r'D:\CarpetaAnterior\growth-marca2\scripts')
from _pg import q
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SEC = q('vt', "select value from vt_secrets where key='sync_secret'")[0]['value']
d0 = dt.date.fromisoformat(sys.argv[1]); d1 = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.date.today()
d = d0
while d <= d1:
    for intento in range(3):
        req = urllib.request.Request('https://PROYECTO.supabase.co/functions/v1/vt-orders', method='POST',
                                     data=json.dumps({'desde': d.isoformat()}).encode(),
                                     headers={'Content-Type': 'application/json', 'x-sync-secret': SEC})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=170).read())
            print(d, r, flush=True); break
        except Exception as e:
            print(d, 'error', e, flush=True); time.sleep(10)
    d += dt.timedelta(days=1)
