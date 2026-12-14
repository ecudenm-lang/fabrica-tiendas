# -*- coding: utf-8 -*-
"""RT de BOFU con descuento (11-oct): los 7 BOFU que convirtieron salen de «ONE CBO | MX» a una CBO aparte de $80.

Selección (vida entera al 11-oct, ≥2 compras y ROAS ≥2): D1 350 cada bolsa · B2 remate bodega · F3 mala noticia ·
F4 tianguis · A3 le pedimos perdón · D3 menos que su café · E2 oh no pretexto. Los otros 11 solo se apagan.
Público ABIERTO como la RT de Marca2 (decisión del usuario): MX 18-65, Advantage+, 7d clic / 1d vista.
Un batch = un adset. Los anuncios reusan el MISMO creative_id (mismo post: copy, link AJO10 y prueba social).

  python _lanza_rt.py            → crea campaña, adsets y anuncios en PAUSED (resumible, ids en _RT_IDS.json)
  python _lanza_rt.py --activar  → enciende campaña → adsets → anuncios y apaga los 6 adsets BOFU de ONE CBO | MX
"""
import io, json, os, sys, time, urllib.request, urllib.parse, urllib.error

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
API = 'v21.0'
ACT = '123456789012345'
PIXEL = '123456789012345'
PRESUPUESTO = 8000                     # $80/día en centavos USD
NOMBRE = 'RT | BOFU AJO10 | MX'
IDS = json.load(io.open(os.path.join(AQUI, '_LANZAMIENTO_IDS.json'), encoding='utf-8'))
SALIDA = os.path.join(AQUI, '_RT_IDS.json')
ELEGIDOS = ['D1_350_cada_bolsa', 'B2_remate_bodega', 'F3_mala_noticia', 'F4_tianguis_marchante',
            'A3_le_pedimos_perdon', 'D3_menos_que_su_cafe', 'E2_oh_no_pretexto']


def lee():
    return json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}


def guarda(obj):
    io.open(SALIDA, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace'); c = crudo.replace(' ', '')
            if e.code in (429, 500, 503) or '"code":4,' in c or '"code":17,' in c or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:600]))
    raise RuntimeError('reintentos agotados en ' + path)


def plan():
    """[(clave_batch, adset_name, [(ad_name, creative_id, img)])] solo con los elegidos."""
    out = []
    for clave, b in IDS.items():
        if not clave.startswith('B'): continue
        ads = [(n, a['creative_id'], a['img']) for n, a in b['ads'].items() if a['img'] in ELEGIDOS]
        if ads: out.append((clave, b['adset_name'], ads))
    assert sum(len(x[2]) for x in out) == len(ELEGIDOS), 'no encontré los 7 elegidos'
    return out


def crea():
    h = lee()
    if 'campaign_id' not in h:
        h['campaign_id'] = post('act_%s/campaigns' % ACT, {
            'name': NOMBRE, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED', 'special_ad_categories': '[]',
            'daily_budget': PRESUPUESTO, 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP'})['id']
        guarda(h); print('campaña', h['campaign_id'])
    h.setdefault('adsets', {}); h.setdefault('ads', {})
    for clave, adset_name, ads in plan():
        if clave not in h['adsets']:
            h['adsets'][clave] = post('act_%s/adsets' % ACT, {
                'name': adset_name, 'campaign_id': h['campaign_id'], 'status': 'PAUSED',
                'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
                'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
                'targeting': json.dumps({'geo_locations': {'countries': ['MX'], 'location_types': ['home', 'recent']},
                                         'age_min': 18, 'age_max': 65, 'targeting_automation': {'advantage_audience': 1}}),
                'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                                {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
            })['id']
            guarda(h); print('adset', clave, h['adsets'][clave], adset_name)
        for nombre, creative_id, img in ads:
            if img in h['ads']: continue
            h['ads'][img] = post('act_%s/ads' % ACT, {
                'name': nombre, 'adset_id': h['adsets'][clave], 'status': 'PAUSED',
                'creative': json.dumps({'creative_id': creative_id}),
                'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
            })['id']
            guarda(h); print('   ad', h['ads'][img], nombre)


def activar():
    h = lee()
    post(h['campaign_id'], {'status': 'ACTIVE'}); print('campaña ACTIVE')
    for clave, i in h['adsets'].items():
        post(i, {'status': 'ACTIVE'}); print('adset ACTIVE', clave)
    for img, i in h['ads'].items():
        post(i, {'status': 'ACTIVE'}); print('ad ACTIVE', img)
    h.setdefault('apagados_core', [])
    for clave, b in IDS.items():
        if not clave.startswith('B') or b['adset_id'] in h['apagados_core']: continue
        post(b['adset_id'], {'status': 'PAUSED'}); h['apagados_core'].append(b['adset_id']); guarda(h)
        print('ONE CBO | MX: adset PAUSED', clave, b['adset_name'])


if __name__ == '__main__':
    activar() if '--activar' in sys.argv else crea()
