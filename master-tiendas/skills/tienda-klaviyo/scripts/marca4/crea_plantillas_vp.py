# -*- coding: utf-8 -*-
"""Crea las 22 plantillas de Marca4 a partir de las 22 en espanol de canela.
Primero transforma y COMPRUEBA las 22; solo si las 22 dan cero fallos se crea alguna
(al crear un flow Klaviyo copia las plantillas y las deja read-only). `--crear` escribe."""
import glob
import io
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, 'D:/CarpetaAnterior/KLAVIYO_VP')
import transforma_vp as T

K = os.environ['KLAVIYO_API_KEY']  # SECRETO: antes se leía de D:/CarpetaAnterior/tools/klaviyo_key.txt
REV = '2025-07-15'
CREAR = '--crear' in sys.argv
BASE = 'D:/CarpetaAnterior/KLAVIYO_VP'  # MARCA: tiendas/<slug>/klaviyo/
MAPA = json.load(io.open(BASE + '/mapa_imgs.json', encoding='utf-8'))['mapa']
VALIDOS = {u.split('/')[-1].split('.')[0][:8] for u in MAPA.values()}


def api(metodo, ruta, cuerpo=None):
    cmd = ['curl', '-sSg', '-X', metodo, 'https://a.klaviyo.com/api' + ruta,
           '-H', 'Authorization: Klaviyo-API-Key %s' % K, '-H', 'revision: %s' % REV,
           '-H', 'accept: application/vnd.api+json']
    if cuerpo is not None:
        tmp = BASE + '/_body.json'
        io.open(tmp, 'w', encoding='utf-8', newline='\n').write(json.dumps(cuerpo, ensure_ascii=False))
        cmd += ['-H', 'content-type: application/vnd.api+json', '--data-binary', '@' + tmp]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    t = (p.stdout or '').strip()
    try:
        return json.loads(t) if t else {}
    except Exception:
        return {'_raw': t[:300]}


ORDEN = ['WELCOME', 'CART', 'BROWSE', 'POSTPURCHASE', 'WINBACK']
tpl = []
for f in glob.glob(BASE + '/tpl/*.html'):
    etq, tid = os.path.basename(f)[:-5].split('__')
    tpl.append({'etq': etq, 'tid': tid, 'ruta': f})
tpl.sort(key=lambda t: (ORDEN.index(t['etq'].split('-')[0]), int(t['etq'].split('-E')[1])))

listas, con_fallos = [], []
os.makedirs(BASE + '/tpl_vp', exist_ok=True)
for t in tpl:
    h = io.open(t['ruta'], encoding='utf-8').read()
    h2, inf = T.aplica(h, MAPA)
    fallos = T.comprueba(h2, VALIDOS)
    t['html'] = h2
    io.open(BASE + '/tpl_vp/%s.html' % t['etq'], 'w', encoding='utf-8').write(h2)
    (con_fallos if fallos else listas).append((t, fallos))
    print('  %s %-16s imgs=%-2d enlaces=%-2d colores=%-2d copy=%-2d %s' % (
        'x ' if fallos else 'OK', t['etq'], len(inf['imagenes']), len(inf['enlaces']),
        len(inf['paleta']), len(inf['copy']), '' if not fallos else '<-- ' + fallos[0][:70]))

print('\nlistas: %d · con fallos: %d' % (len(listas), len(con_fallos)))
if con_fallos:
    for t, fs in con_fallos:
        for f in fs:
            print('  %-16s %s' % (t['etq'], f))
    raise SystemExit(1)
if not CREAR:
    print('todo limpio. Para escribirlas: python crea_plantillas_vp.py --crear')
    raise SystemExit(0)

nuevas = {}
for t, _ in listas:
    d = api('POST', '/templates/', {'data': {'type': 'template', 'attributes': {
        'name': 'VP CL %s' % t['etq'], 'editor_type': 'CODE', 'html': t['html']}}})
    if 'data' not in d:
        print('  %-16s ERROR %s' % (t['etq'], json.dumps(d)[:200]))
        continue
    nuevas[t['etq']] = d['data']['id']
    print('  %-16s -> %s' % (t['etq'], d['data']['id']))
io.open(BASE + '/mapa_plantillas.json', 'w', encoding='utf-8').write(json.dumps(
    {'nuevas': nuevas, 'viejas': {t['etq']: t['tid'] for t in tpl}}, ensure_ascii=False, indent=1))
print('\ncreadas %d de %d' % (len(nuevas), len(listas)))
