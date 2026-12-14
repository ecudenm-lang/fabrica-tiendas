# -*- coding: utf-8 -*-
"""Llama a conta-sync a mano.

python _llama.py                          últimos 3 días
python _llama.py '{"dias": 10}'
python _llama.py --backfill 2026-01-01    de a un mes, desde esa fecha hasta hoy (resumible: re-correr pisa igual)
"""
import datetime as dt, io, json, sys, urllib.request
from _sb import SEC, REF

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SECRET = io.open(SEC + r'\conta-sync-secret.txt', encoding='utf-8').read().strip()
URL = 'https://%s.supabase.co/functions/v1/conta-sync' % REF


def llama(body):
    r = urllib.request.Request(URL, data=json.dumps(body).encode(), method='POST',
                               headers={'Content-Type': 'application/json', 'x-sync-secret': SECRET})
    try:
        with urllib.request.urlopen(r, timeout=400) as f:
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        return {'HTTP': e.code, 'cuerpo': e.read().decode()[:1000]}


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--backfill':
        d = dt.date.fromisoformat(sys.argv[2])
        hoy = dt.date.today()
        while d <= hoy:
            fin = min((d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1), hoy)
            res = llama({'desde': d.isoformat(), 'hasta': fin.isoformat()})
            malas = {k: v for k, v in res.get('cuentas', {}).items() if 'error' in v}
            tot = sum(v.get('dias', 0) for v in res.get('cuentas', {}).values())
            print(d, fin, 'dias-cuenta', tot, malas or res.get('error') or res.get('cuerpo') or '')
            d = fin + dt.timedelta(days=1)
    else:
        print(json.dumps(llama(json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}), ensure_ascii=False, indent=1))
