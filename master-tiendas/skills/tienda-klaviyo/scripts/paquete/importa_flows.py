# -*- coding: utf-8 -*-
"""Recrea en una cuenta Klaviyo los flows exportados con exporta_flows.py.

    python importa_flows.py --key KEY_DESTINO.txt --export CARPETA_EXPORT [opciones]          (ENSAYO, no escribe)
    python importa_flows.py --key KEY_DESTINO.txt --export CARPETA_EXPORT [opciones] --crear  (escribe)

Opciones:
    --html CARPETA        HTML ya transformados para la marca nueva, con la MISMA estructura que
                          CARPETA_EXPORT/templates (<flow_id>/E<n>__<tpl>.html). Sin esto usa los originales.
    --textos textos.json  {"<flow_id>/E<n>": {"subject_line": "...", "preview_text": "..."}} (asuntos nuevos)
    --mapa ids.json       {"<id_origen>": "<id_destino>"} para listas/metricas que no se resuelvan por nombre
    --prefijo "MARCA PAIS"    prefijo del nombre de flows y plantillas (defecto: IMPORT)
    --from-email correo@ejemplo.com  --from-label "Marca"   remitente de todos los correos
    --solo FLOW_ID[,FLOW_ID]    importar solo esos

QUE HACE (la receta probada 3 veces: canela UK, ajo UK, Marca4 CL):
  1. resuelve cada lista/metrica del origen por NOMBRE en la cuenta destino (o por --mapa); si falta una, aborta;
  2. crea una plantilla CODE por correo (POST /api/templates);
  3. por cada accion: id -> temporary_id; time-delay con unit != days pierde delay_until_*;
     send-email: template_id nuevo, sin message.id, remitente y asuntos nuevos;
  4. POST /api/flows y ACTO SEGUIDO PATCH status=draft + GET para verificarlo
     (POST los deja LIVE aunque la respuesta diga draft);
  5. guarda mapa_import.json (flows y plantillas creados).
Nada queda encendido. Para encender: PATCH /api/flows/<id> {"status":"live"} cuando el usuario lo diga.
"""
import copy
import glob
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REV = '2025-07-15'


def arg(nombre, defecto=None):
    if nombre in sys.argv:
        return sys.argv[sys.argv.index(nombre) + 1]
    return defecto


# SECRETO: --key RUTA.txt (fuera del proyecto) o la variable KLAVIYO_API_KEY
KEY = (io.open(arg('--key'), encoding='utf-8').read().strip() if arg('--key')
       else os.environ['KLAVIYO_API_KEY'])
EXP = arg('--export')
HTML = arg('--html', EXP + '/templates')
TEXTOS = json.load(io.open(arg('--textos'), encoding='utf-8-sig')) if arg('--textos') else {}
MAPA = json.load(io.open(arg('--mapa'), encoding='utf-8-sig')) if arg('--mapa') else {}
PREF = arg('--prefijo', 'IMPORT')
FROM_EMAIL, FROM_LABEL = arg('--from-email'), arg('--from-label')
SOLO = set(arg('--solo').split(',')) if arg('--solo') else None
CREAR = '--crear' in sys.argv


def api(metodo, ruta, cuerpo=None):
    url = ruta if ruta.startswith('http') else 'https://a.klaviyo.com/api' + ruta
    datos = json.dumps(cuerpo, ensure_ascii=False).encode('utf-8') if cuerpo is not None else None
    for intento in range(5):
        req = urllib.request.Request(url, data=datos, method=metodo, headers={
            'Authorization': 'Klaviyo-API-Key ' + KEY, 'revision': REV, 'User-Agent': 'importa-flows/1.0',
            'accept': 'application/vnd.api+json', 'content-type': 'application/vnd.api+json'})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                t = r.read().decode('utf-8')
                return json.loads(t) if t.strip() else {}
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(3 * (intento + 1))
                continue
            return {'_error': e.code, '_cuerpo': e.read().decode('utf-8', 'replace')[:600]}
    return {'_error': 'reintentos agotados'}


def todos(ruta):
    out, url = [], ruta
    while url:
        r = api('GET', url)
        out += r.get('data', [])
        url = (r.get('links') or {}).get('next')
    return out


# ── 1 · re-mapeo de ids por nombre ──────────────────────────────────────────
refs = json.load(io.open(EXP + '/ids_referenciados.json', encoding='utf-8'))
metricas = todos('/metrics/')
listas = todos('/lists/')
segmentos = todos('/segments/')
remap, faltan = {}, []
for r in refs:
    if r['id'] in MAPA:
        remap[r['id']] = MAPA[r['id']]
        continue
    pool = {'metric': metricas, 'list': listas, 'segment': segmentos}[r['tipo']]
    cand = [x for x in pool if (x['attributes'].get('name') or '') == r['nombre']]
    if r['tipo'] == 'metric' and r.get('integracion') and len(cand) > 1:
        cand = [x for x in cand if ((x['attributes'].get('integration') or {}).get('name')) == r['integracion']] or cand
    if len(cand) == 1:
        remap[r['id']] = cand[0]['id']
        print('  %-7s «%s» %s -> %s' % (r['tipo'], r['nombre'], r['id'], cand[0]['id']))
    else:
        faltan.append('%s «%s» (%s): %d candidatos en destino' % (r['tipo'], r['nombre'], r['id'], len(cand)))
if faltan:
    print('\nNO SE PUDIERON RESOLVER (pasarlos con --mapa):')
    for f in faltan:
        print('  ' + f)
    raise SystemExit(1)


def cambia_ids(defin):
    s = json.dumps(defin, ensure_ascii=False)
    for v, n in remap.items():
        s = s.replace('"%s"' % v, '"%s"' % n)
    return json.loads(s)


# ── 2 y 3 · plantillas + definicion ─────────────────────────────────────────
creados = {'flows': {}, 'plantillas': {}}
for ruta in sorted(glob.glob(EXP + '/flows/*.json')):
    src = json.load(io.open(ruta, encoding='utf-8'))
    fid = src['data']['id']
    if SOLO and fid not in SOLO:
        continue
    at = src['data']['attributes']
    defin = cambia_ids(copy.deepcopy(at['definition']))
    nombre = '%s · %s' % (PREF, at['name'])
    print('\n%s  (origen %s)' % (nombre, fid))
    for a in defin.get('actions', []):
        if 'id' in a:
            a['temporary_id'] = a.pop('id')
        dat = a.get('data') or {}
        if a.get('type') == 'time-delay' and dat.get('unit') != 'days':
            dat.pop('delay_until_weekdays', None)
            dat.pop('delay_until_time', None)
        if a.get('type') == 'send-email':
            m = dat.get('message') or {}
            m.pop('id', None)
            tid_viejo = m.get('template_id')
            arch = glob.glob('%s/%s/E*__%s.html' % (HTML, fid, tid_viejo))
            if not arch:
                raise SystemExit('  falta el HTML de la plantilla %s del flow %s en %s' % (tid_viejo, fid, HTML))
            etq = '%s/%s' % (fid, os.path.basename(arch[0]).split('__')[0])
            for k in ('subject_line', 'preview_text'):
                if (TEXTOS.get(etq) or {}).get(k):
                    m[k] = TEXTOS[etq][k]
            if FROM_EMAIL:
                m['from_email'] = FROM_EMAIL
                if m.get('reply_to_email'):
                    m['reply_to_email'] = FROM_EMAIL
            if FROM_LABEL:
                m['from_label'] = FROM_LABEL
            html = io.open(arch[0], encoding='utf-8').read()
            if CREAR:
                t = api('POST', '/templates/', {'data': {'type': 'template', 'attributes': {
                    'name': '%s %s' % (PREF, etq.replace('/', '-')), 'editor_type': 'CODE', 'html': html}}})
                if 'data' not in t:
                    raise SystemExit('  ERROR creando plantilla %s: %s' % (etq, json.dumps(t, ensure_ascii=False)[:400]))
                m['template_id'] = t['data']['id']
                creados['plantillas'][etq] = t['data']['id']
            print('  %-16s %s | «%s» -> %s' % (etq, tid_viejo, m.get('subject_line'), m.get('template_id') if CREAR else '(ensayo)'))
    if not CREAR:
        continue

    # ── 4 · crear el flow y bajarlo a draft al instante ──────────────────────
    r = api('POST', '/flows/', {'data': {'type': 'flow', 'attributes': {'name': nombre, 'definition': defin}}})
    if 'data' not in r:
        print('  ERROR creando flow: %s' % json.dumps(r, ensure_ascii=False)[:600])
        continue
    nid = r['data']['id']
    api('PATCH', '/flows/%s/' % nid, {'data': {'type': 'flow', 'id': nid, 'attributes': {'status': 'draft'}}})
    est = ((api('GET', '/flows/%s/' % nid).get('data') or {}).get('attributes') or {}).get('status')
    creados['flows'][fid] = {'nuevo': nid, 'nombre': nombre, 'estado': est}
    print('  creado %s · estado verificado: %s %s' % (nid, est, '' if est == 'draft' else '  !!! NO QUEDÓ EN DRAFT'))

if CREAR:
    io.open('mapa_import.json', 'w', encoding='utf-8').write(json.dumps(creados, ensure_ascii=False, indent=1))
    print('\nmapa_import.json escrito')
else:
    print('\nENSAYO: no se escribió nada. Repetir con --crear.')
