# -*- coding: utf-8 -*-
"""Carga el histórico llamando a la MISMA función gg-sync por semanas (mismo código que el cron).

    python -u herramientas/backfill.py [desde] [hasta]     por defecto: fecha_inicio de config.json → hoy

Resumible: guarda cada semana terminada en salida/_backfill_hecho.txt y la salta al re-correr.
Si Meta limita (códigos 4 / 17 / 80004 / 613) espera y reintenta la misma semana.
"""
import datetime as dt, io, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from supa import C, OUT, edge_llama

HECHO = os.path.join(OUT, '_backfill_hecho.txt')
desde = dt.date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else C['fecha_inicio'])
hasta = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.date.today()
hecho = set(io.open(HECHO, encoding='utf-8').read().split()) if os.path.exists(HECHO) else set()
d = desde
while d <= hasta:
    fin = min(d + dt.timedelta(days=6), hasta)
    clave = d.isoformat()
    if clave in hecho:
        d = fin + dt.timedelta(days=1)
        continue
    for intento in range(6):
        t = time.time()
        res = edge_llama({'since': d.isoformat(), 'until': fin.isoformat()})
        err = res.get('meta_error') or res.get('error') or res.get('upsert_error') or res.get('cuerpo')
        if not err:
            print('%s → %s  filas %5s  ads %4s  batches %3s  excl %4s  %4.0fs %s' % (
                d, fin, res.get('rows'), res.get('ads'), res.get('batches_nuevos'), res.get('excluidas'),
                time.time() - t, res.get('avisos') or ''), flush=True)
            io.open(HECHO, 'a', encoding='utf-8').write(clave + '\n')
            break
        code = (res.get('meta_error') or {}).get('code') if isinstance(res.get('meta_error'), dict) else None
        espera = 120 * (intento + 1) if code in (4, 17, 80004, 613) else 20
        print('%s → %s  ERROR (intento %d): %s — espero %ss' % (d, fin, intento + 1, str(err)[:200], espera), flush=True)
        time.sleep(espera)
    else:
        raise SystemExit('se rindió en %s' % d)
    d = fin + dt.timedelta(days=1)
print('LISTO', desde, '→', hasta, flush=True)
