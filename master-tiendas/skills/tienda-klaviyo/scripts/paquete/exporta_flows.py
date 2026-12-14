# -*- coding: utf-8 -*-
"""Exporta flows de Klaviyo a disco: definicion completa (JSON), el HTML de cada correo y un
resumen legible (ESTRUCTURA_FLOWS.md). Solo LEE la cuenta, no escribe nada en Klaviyo.

    python exporta_flows.py --key RUTA_KEY.txt --out CARPETA FLOW_ID [FLOW_ID ...]
    python exporta_flows.py --key RUTA_KEY.txt --out CARPETA --todos      (todos los no archivados)

Salida:
    CARPETA/flows/<id>.json            respuesta cruda de GET /api/flows/<id> con definition
    CARPETA/templates/<id>/E<n>__<tpl>.html   el HTML que de verdad ve el lector (la COPIA del flow)
    CARPETA/ids_referenciados.json     cada lista / metrica / segmento que usan los flows, con su NOMBRE
                                       (en otra cuenta los ids cambian: se re-mapean por nombre)
    CARPETA/ESTRUCTURA_FLOWS.md        el arbol de cada flow: trigger, filtros, esperas, splits, asuntos
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REV = '2025-07-15'   # con 2024-10-15 el additional-fields[flow]=definition da error


def arg(nombre, defecto=None):
    if nombre in sys.argv:
        return sys.argv[sys.argv.index(nombre) + 1]
    return defecto


# SECRETO: --key RUTA.txt (fuera del proyecto) o la variable KLAVIYO_API_KEY
KEY = (io.open(arg('--key'), encoding='utf-8').read().strip() if arg('--key')
       else os.environ['KLAVIYO_API_KEY'])
OUT = arg('--out', 'export')
ids_cli = [a for i, a in enumerate(sys.argv[1:], 1)
           if not a.startswith('--') and sys.argv[i - 1] not in ('--key', '--out')]


def api(ruta):
    url = ruta if ruta.startswith('http') else 'https://a.klaviyo.com/api' + ruta
    for intento in range(5):
        req = urllib.request.Request(url, headers={
            'Authorization': 'Klaviyo-API-Key ' + KEY, 'revision': REV,
            'accept': 'application/vnd.api+json', 'User-Agent': 'exporta-flows/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(3 * (intento + 1))
                continue
            return {'_error': e.code, '_cuerpo': e.read().decode('utf-8', 'replace')[:400]}
    return {'_error': 'reintentos agotados'}


# ── que flows ───────────────────────────────────────────────────────────────
if '--todos' in sys.argv:
    ids, url = [], '/flows/?filter=equals(archived,false)'
    while url:
        r = api(url)
        ids += [f['id'] for f in r.get('data', [])]
        url = (r.get('links') or {}).get('next')
else:
    ids = ids_cli
if not ids:
    raise SystemExit('pasa ids de flow o --todos')

os.makedirs(OUT + '/flows', exist_ok=True)
os.makedirs(OUT + '/templates', exist_ok=True)

# ── nombres de listas / metricas / segmentos (cache) ───────────────────────
nombres = {}


def nombre_de(tipo, ident):
    k = '%s:%s' % (tipo, ident)
    if k not in nombres:
        ruta = {'list': '/lists/%s', 'metric': '/metrics/%s', 'segment': '/segments/%s'}[tipo] % ident
        r = api(ruta)
        at = (r.get('data') or {}).get('attributes') or {}
        integ = (at.get('integration') or {}).get('name') if tipo == 'metric' else None
        nombres[k] = {'tipo': tipo, 'id': ident, 'nombre': at.get('name'), 'integracion': integ}
    return nombres[k]


def recorre_ids(obj):
    """Busca metric_id / list_id / segment_id en filtros anidados."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == 'metric_id' and isinstance(v, str):
                nombre_de('metric', v)
            elif k in ('list_id',) and isinstance(v, str):
                nombre_de('list', v)
            elif k in ('segment_id',) and isinstance(v, str):
                nombre_de('segment', v)
            else:
                recorre_ids(v)
    elif isinstance(obj, list):
        for x in obj:
            recorre_ids(x)


def txt_filtro(pf):
    """Resume un profile_filter en una linea."""
    if not pf:
        return ''
    grupos = []
    for g in pf.get('condition_groups', []):
        cs = []
        for c in g.get('conditions', []):
            if c.get('type') == 'profile-metric':
                n = nombre_de('metric', c['metric_id'])['nombre']
                mf = c.get('measurement_filter') or {}
                tf = c.get('timeframe_filter') or {}
                cs.append('«%s» %s %s %s (%s)' % (n, c.get('measurement'), mf.get('operator'), mf.get('value'),
                                                tf.get('operator')))
            else:
                cs.append(json.dumps(c, ensure_ascii=False)[:140])
        grupos.append(' Y '.join(cs))
    return ' · O · '.join(grupos)


def espera(d):
    s = '%s %s' % (d.get('value'), d.get('unit'))
    if d.get('delay_until_time'):
        s += ' hasta las %s (%s)' % (d['delay_until_time'], d.get('timezone'))
    return s


md = ['# Estructura de los flows exportados', '',
      'Exportado %s por `exporta_flows.py` (API Klaviyo, revision %s).' % (time.strftime('%Y-%m-%d %H:%M'), REV),
      'Cada correo tiene su HTML en `templates/<flow>/`. Los ids de listas y métricas son de la cuenta',
      'de ORIGEN: ver `ids_referenciados.json` para re-mapearlos por nombre en la cuenta destino.', '']

for fid in ids:
    r = api('/flows/%s/?additional-fields[flow]=definition' % fid)
    if 'data' not in r:
        print('%s ERROR %s' % (fid, json.dumps(r, ensure_ascii=False)[:300]))
        continue
    io.open('%s/flows/%s.json' % (OUT, fid), 'w', encoding='utf-8').write(json.dumps(r, ensure_ascii=False, indent=1))
    at = r['data']['attributes']
    df = at.get('definition') or {}
    recorre_ids(df)
    acciones = {a['id']: a for a in df.get('actions', [])}

    md += ['## %s · `%s` · %s' % (at['name'], fid, at.get('status')), '']
    for t in df.get('triggers', []):
        if t['type'] in ('list', 'metric', 'segment'):
            n = nombre_de(t['type'], t['id'])
            md.append('- **Trigger:** %s «%s» (`%s`%s)' % (t['type'], n['nombre'], t['id'],
                      ', ' + n['integracion'] if n.get('integracion') else ''))
        else:
            md.append('- **Trigger:** %s' % json.dumps(t, ensure_ascii=False))
    if df.get('profile_filter'):
        md.append('- **Filtro del flow:** %s' % txt_filtro(df['profile_filter']))
    md.append('')

    # recorrido en arbol desde la entrada, numerando los correos en orden de aparicion
    n_mail = [0]
    os.makedirs('%s/templates/%s' % (OUT, fid), exist_ok=True)
    vistos = {}   # id de accion -> etiqueta legible (para avisar cuando dos ramas se juntan)

    def pinta(aid, sangria):
        while aid:
            if aid in vistos:
                md.append('  ' * sangria + '- ↪ *se une al camino de arriba en: %s*' % vistos[aid])
                return
            a = acciones[aid]
            d = a.get('data') or {}
            pre = '  ' * sangria + '- '
            if a['type'] == 'time-delay':
                md.append(pre + '⏱ espera %s' % espera(d))
            elif a['type'] == 'send-email':
                n_mail[0] += 1
                m = d.get('message') or {}
                tid = m.get('template_id')
                archivo = ''
                if tid:
                    t = api('/templates/%s/' % tid)
                    html = ((t.get('data') or {}).get('attributes') or {}).get('html')
                    if html:
                        archivo = 'templates/%s/E%d__%s.html' % (fid, n_mail[0], tid)
                        io.open('%s/%s' % (OUT, archivo), 'w', encoding='utf-8').write(html)
                md.append(pre + '✉ **E%d · %s** — asunto «%s» · preview «%s» · from %s <%s>%s' % (
                    n_mail[0], m.get('name'), m.get('subject_line'), m.get('preview_text'),
                    m.get('from_label'), m.get('from_email'), ' · `%s`' % archivo if archivo else ''))
            elif a['type'] == 'conditional-split':
                md.append(pre + '◇ split: %s' % txt_filtro(d.get('profile_filter')))
                vistos[aid] = 'el split'
                lk = a.get('links') or {}
                md.append('  ' * (sangria + 1) + '- **SÍ →**')
                pinta(lk.get('next_if_true'), sangria + 2)
                md.append('  ' * (sangria + 1) + '- **NO →**')
                pinta(lk.get('next_if_false'), sangria + 2)
                return
            elif a['type'] == 'update-profile':
                ops = d.get('profile_operations') or []
                md.append(pre + '✎ actualiza perfil: %s' % ', '.join(
                    '%s=%s' % (o.get('property_key'), o.get('property_value')) for o in ops))
            else:
                md.append(pre + '%s %s' % (a['type'], json.dumps(d, ensure_ascii=False)[:160]))
            vistos[aid] = md[-1].strip()[2:90]
            aid = (a.get('links') or {}).get('next')

    pinta(df.get('entry_action_id'), 0)
    md.append('')
    print('%s  %-50s %d correos' % (fid, at['name'][:50], n_mail[0]))

io.open(OUT + '/ids_referenciados.json', 'w', encoding='utf-8').write(
    json.dumps(list(nombres.values()), ensure_ascii=False, indent=1))
io.open(OUT + '/ESTRUCTURA_FLOWS.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\nlisto: %s/ (flows, templates, ids_referenciados.json, ESTRUCTURA_FLOWS.md)' % OUT)
