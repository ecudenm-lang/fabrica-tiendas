# -*- coding: utf-8 -*-
"""Enciende (o apaga con --draft) los 5 flows de Marca4 Chile. Verifica con GET despues.
    python enciende_vp.py --live     -> los 5 a live
    python enciende_vp.py --draft    -> los 5 a draft
"""
import io
import os
import json
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
K = os.environ['KLAVIYO_API_KEY']  # SECRETO: antes se leía de D:/CarpetaAnterior/tools/klaviyo_key.txt
# MARCA: klaviyo.flows (mapa nombre -> id de los flows nuevos)
FLOWS = json.load(io.open('D:/CarpetaAnterior/KLAVIYO_VP/mapa_flows.json', encoding='utf-8'))
estado = 'live' if '--live' in sys.argv else 'draft' if '--draft' in sys.argv else None
if not estado:
    raise SystemExit('usa --live o --draft')


def api(metodo, ruta, cuerpo=None):
    cmd = ['curl', '-sSg', '-X', metodo, 'https://a.klaviyo.com/api' + ruta,
           '-H', 'Authorization: Klaviyo-API-Key %s' % K, '-H', 'revision: 2025-07-15',
           '-H', 'accept: application/vnd.api+json']
    if cuerpo is not None:
        cmd += ['-H', 'content-type: application/vnd.api+json', '--data-binary', json.dumps(cuerpo)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    return json.loads(p.stdout) if p.stdout.strip() else {}


for nombre, fid in FLOWS.items():
    api('PATCH', '/flows/%s' % fid, {'data': {'type': 'flow', 'id': fid, 'attributes': {'status': estado}}})
    g = api('GET', '/flows/%s' % fid)
    real = ((g.get('data') or {}).get('attributes') or {}).get('status')
    print('%s %-42s -> %s %s' % (fid, nombre, real, '' if real == estado else '!!! NO CAMBIO'))
