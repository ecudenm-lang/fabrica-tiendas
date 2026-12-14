# -*- coding: utf-8 -*-
# Reporte funnel + friccion 100% via Clarity Data Export API (1 SOLA llamada, dimension URL).
# OJO cuota: 10 requests/dia por proyecto. Este script gasta 1.
# Uso: python funnel_report.py [dias]  (max 3)
import io, json, sys, urllib.request, os
from urllib.parse import urlparse, parse_qs
from collections import defaultdict

DIAS = sys.argv[1] if len(sys.argv) > 1 else '1'
TOK = os.environ['CLARITY_TOKEN']  # SECRETO: token de Clarity Data Export

req = urllib.request.Request(
    f'https://www.clarity.ms/export-data/api/v1/project-live-insights?numOfDays={DIAS}&dimension1=URL',
    headers={'Authorization': 'Bearer ' + TOK})
raw = urllib.request.urlopen(req).read().decode('utf-8')
io.open(r'D:\CarpetaAnterior\adv_usa_latino\_clarity_url_dump.json', 'w', encoding='utf-8').write(raw)
data = json.loads(raw)

metrics = {m['metricName']: m['information'] for m in data}

# indexar por URL
por_url = defaultdict(dict)
for name in ('Traffic', 'ScrollDepth', 'EngagementTime', 'QuickbackClick'):
    for row in metrics.get(name, []):
        u = row.get('Url')
        if u: por_url[u][name] = row

def path_of(u):
    return urlparse(u).path.rstrip('/')

def qs_of(u):
    return parse_qs(urlparse(u).query)

PDP = '/products/marca3-canela-ceylan-12-1-mct'
LANDINGS = {}
for a in ['azucar', 'rinones', 'presion', 'corazon', 'mecanismo', 'neuropatia', 'metformina']:
    LANDINGS[f'/pages/lp-canela-{"7-beneficios" if a == "azucar" else a}'] = 'lp-' + a
    LANDINGS[f'/pages/adv-usa-{a}'] = 'adv-' + a
LANDINGS['/pages/adxes-mx'] = 'adxes-mx'

# agregados por landing: sesiones, scroll ponderado, tiempo, quickbacks
agg = defaultdict(lambda: {'ses': 0, 'scr_w': 0.0, 'scr_n': 0, 'act': 0.0, 'act_n': 0, 'qb': 0})
llegadas_pdp = defaultdict(int)
pdp_ses = 0
for u, m in por_url.items():
    p = path_of(u)
    ses = int(m.get('Traffic', {}).get('totalSessionCount', 0) or 0)
    if p == PDP:
        pdp_ses += ses
        camp = (qs_of(u).get('utm_campaign') or [''])[0]
        if camp.startswith(('lp-', 'adv-')):
            llegadas_pdp[camp] += ses
    tag = LANDINGS.get(p)
    if not tag: continue
    a = agg[tag]
    a['ses'] += ses
    sd = m.get('ScrollDepth', {}).get('averageScrollDepth')
    if sd is not None and ses: a['scr_w'] += float(sd) * ses; a['scr_n'] += ses
    et = m.get('EngagementTime', {}).get('activeTime')
    if et is not None and ses: a['act'] += float(et) * ses; a['act_n'] += ses
    a['qb'] += int(m.get('QuickbackClick', {}).get('subTotal', 0) or 0)

print(f'FUNNEL + FRICCION (ultimos {DIAS} dia(s), Clarity dim URL)')
print(f'{"landing":<16}{"ses":>6}{"a PDP":>7}{"% paso":>8}{"scroll":>8}{"seg act":>8}{"quickb":>7}')
for tag in sorted(agg, key=lambda t: -agg[t]['ses']):
    a = agg[tag]
    paso = llegadas_pdp.get(tag, 0)
    pct = f'{100*paso/a["ses"]:.0f}%' if a['ses'] else '-'
    scr = f'{a["scr_w"]/a["scr_n"]:.0f}%' if a['scr_n'] else '-'
    act = f'{a["act"]/a["act_n"]:.0f}s' if a['act_n'] else '-'
    print(f'{tag:<16}{a["ses"]:>6}{paso:>7}{pct:>8}{scr:>8}{act:>8}{a["qb"]:>7}')
print(f'\nPDP sesiones totales: {pdp_ses} | llegadas etiquetadas: {dict(llegadas_pdp)}')
print('Dump completo guardado en _clarity_url_dump.json (analisis por adset via utm_term disponible ahi).')
