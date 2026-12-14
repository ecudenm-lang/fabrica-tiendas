# -*- coding: utf-8 -*-
"""Marca2 ARGENTINA · tanda 1 de estáticas en PANDA 4 (act_<ID_CUENTA>), EN PAUSA.
Plan y copies en `_PLAN_AR.json` (8 batches × 3 imágenes, 2 textos + 2 títulos por adset).

Campaña NUEVA «Marca2 AR - ONE CBO - estáticas»: OUTCOME_SALES, CBO, LOWEST_COST_WITHOUT_CAP.
Adset: OFFSITE_CONVERSIONS · PURCHASE del píxel «Marca2 Argentina» 1234567890123456 · Argentina ·
mujeres 25-65+ · Advantage+ audience OFF · atribución 7d clic / 1d vista · arranca 01-oct 06:00 AR.
Anuncio: página «La Ruta del Bienestar» 1234567890123456, imagen por image_hash, 2 textos + 2 títulos
por asset_feed_spec, mejoras de creativo OPT_OUT, utm_campaign=marca2_ar_b<N> y utm_content=<imagen>.

Uso:
  python _lanza_marca2_ar.py --seco     → valida plan, imágenes y largos; no toca Meta
  python _lanza_marca2_ar.py            → sube imágenes y crea campaña, adsets, creativos y anuncios en PAUSED (resumible)
  python _lanza_marca2_ar.py --previews → un link de preview por anuncio
  python _lanza_marca2_ar.py --activar  → enciende campaña, adsets y anuncios (solo tras ver previews)
"""
import io, json, os, sys, time, base64, glob, re, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'
RAIZ = os.path.dirname(os.path.abspath(__file__))
FOTOS = os.path.join(os.path.dirname(RAIZ), 'fotos_livoria', '_FINALES_MARCA2')
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_AR.json'), encoding='utf-8'))
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS_AR.json')
HASHES = os.path.join(RAIZ, '_HASHES_AR.json')

FECHA = '01/10'                          # prefijo del nombre del adset
START = '2026-10-01T06:00:00-0300'       # 06:00 Argentina (= 06:00 Santiago en octubre)
PAGE = '1234567890123456'; PIXEL = '1234567890123456'
CAMPANA = 'Marca2 AR - ONE CBO - estáticas'
PRESUPUESTO_USD = 100                    # por día, en la campaña
LAND = PLAN['_landings']
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'}}})
TARGETING = {
    'geo_locations': {'countries': ['AR'], 'location_types': ['home', 'recent']},
    'age_min': 25, 'age_max': 65, 'genders': [2],
    'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
    'targeting_automation': {'advantage_audience': 0},
}


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":4,' in crudo.replace(' ', '') or '"code":17,' in crudo.replace(' ', '') or '(#613)' in crudo:
                print('    límite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:800]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def guarda(ruta, obj):
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def ruta_img(i):
    r = glob.glob(os.path.join(FOTOS, '*', i + '.jpg'))
    assert len(r) == 1, 'imagen %s: %s' % (i, r)
    return r[0]


def nombre_adset(a):
    return '%s - Batch#%d - %s | %s' % (FECHA, a['batch'], a['nivel'], a['mensaje'])


def link_de(a, img):
    return LAND[a['landing']] + '?utm_source=facebook&utm_medium=paid&utm_campaign=marca2_ar_b%d&utm_content=%s' % (a['batch'], img)


def sube_imagen(i, hashes):
    if i in hashes:
        return hashes[i]
    b = base64.b64encode(open(ruta_img(i), 'rb').read()).decode()
    d = post('act_%s/adimages' % ACT, {'bytes': b, 'name': 'marca2_ar_%s.jpg' % i})
    hashes[i] = list(d['images'].values())[0]['hash']
    guarda(HASHES, hashes)
    print('  imagen   %s %s' % (i, hashes[i]), flush=True)
    return hashes[i]


def crea_campana():
    d = post('act_%s/campaigns' % ACT, {
        'name': CAMPANA, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED',
        'special_ad_categories': '[]', 'buying_type': 'AUCTION',
        'daily_budget': str(PRESUPUESTO_USD * 100), 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP'})
    return d['id']


def crea_adset(a, campana):
    d = post('act_%s/adsets' % ACT, {
        'name': nombre_adset(a), 'campaign_id': campana, 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps(TARGETING),
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
        'start_time': START,
    })
    return d['id']


def crea_creative(a, n, img, hashes):
    link = link_de(a, img)
    ld = {'link': link, 'image_hash': hashes[img], 'message': a['bodies'][0], 'name': a['titles'][0],
          'call_to_action': {'type': a['cta'], 'value': {'link': link}}}
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'AR Batch#%d · Img%d - %s' % (a['batch'], n, img),
        'object_story_spec': json.dumps({'page_id': PAGE, 'link_data': ld}),
        'asset_feed_spec': json.dumps({'bodies': [{'text': t} for t in a['bodies']],
                                       'titles': [{'text': t} for t in a['titles']],
                                       'optimization_type': 'DEGREES_OF_FREEDOM'}),
        'degrees_of_freedom_spec': DOF})
    return d['id']


def crea_ad(nombre, adset_id, creative_id):
    d = post('act_%s/ads' % ACT, {
        'name': nombre, 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
    })
    return d['id']


def seco():
    n = 0; vistos = set()
    for a in PLAN['adsets']:
        assert len(a['bodies']) == 2 and len(a['titles']) == 2, a['batch']
        for t in a['titles']: assert len(t) <= 40, (a['batch'], t, len(t))
        for b in a['bodies']: assert len(b) <= 2200
        print('%-15s %-10s %s' % (a['nivel'], a['cta'], nombre_adset(a)))
        print('    → %s' % link_de(a, a['imgs'][0]))
        print('    títulos: %s' % ' · '.join(a['titles']))
        for k, i in enumerate(a['imgs'], 1):
            assert i not in vistos, 'imagen repetida ' + i; vistos.add(i)
            print('    Img%d - %-4s %s' % (k, i, os.path.relpath(ruta_img(i), FOTOS))); n += 1
    print('\n%d adsets · %d anuncios · $%d/día en la campaña · inicio %s' % (len(PLAN['adsets']), n, PRESUPUESTO_USD, START))


def main():
    modo = next((x for x in sys.argv[1:] if x in ('--seco', '--previews', '--activar')), '')
    if modo == '--seco':
        return seco()
    hechos = json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}
    if modo == '--previews':
        for a in PLAN['adsets']:
            for nombre, h in hechos.get('b%d' % a['batch'], {}).get('ads', {}).items():
                if not h.get('ad_id'): continue
                d = get('%s/previews' % h['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
                src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
                print('B%-3d %-12s %s' % (a['batch'], nombre, src))
        return
    if modo == '--activar':
        post(hechos['campaign_id'], {'status': 'ACTIVE'}); print('ACTIVE  campaña', hechos['campaign_id'])
        for a in PLAN['adsets']:
            h = hechos.get('b%d' % a['batch'])
            if not h: continue
            post(h['adset_id'], {'status': 'ACTIVE'})
            for ad in h['ads'].values():
                post(ad['ad_id'], {'status': 'ACTIVE'})
            print('ACTIVE  Batch#%d (%d anuncios)' % (a['batch'], len(h['ads'])), flush=True); time.sleep(2)
        return
    hashes = json.load(io.open(HASHES, encoding='utf-8')) if os.path.exists(HASHES) else {}
    for a in PLAN['adsets']:
        for i in a['imgs']:
            sube_imagen(i, hashes)
    if not hechos.get('campaign_id'):
        hechos['campaign_id'] = crea_campana(); guarda(SALIDA, hechos)
        print('  campaña  %s' % hechos['campaign_id'], flush=True)
    for a in PLAN['adsets']:
        h = hechos.setdefault('b%d' % a['batch'], {'ads': {}})
        if not h.get('adset_id'):
            h['adset_id'] = crea_adset(a, hechos['campaign_id']); h['adset_name'] = nombre_adset(a); guarda(SALIDA, hechos)
            print('  adset    B%d %s' % (a['batch'], h['adset_id']), flush=True)
        for k, img in enumerate(a['imgs'], 1):
            nombre = 'Img%d - %s' % (k, img)
            x = h['ads'].setdefault(nombre, {})
            if not x.get('creative_id'):
                x['creative_id'] = crea_creative(a, k, img, hashes); guarda(SALIDA, hechos)
                print('  creative B%d %s %s' % (a['batch'], nombre, x['creative_id']), flush=True)
            if not x.get('ad_id'):
                x['ad_id'] = crea_ad(nombre, h['adset_id'], x['creative_id']); guarda(SALIDA, hechos)
                print('  ad       B%d %s %s' % (a['batch'], nombre, x['ad_id']), flush=True)
            time.sleep(1)
    print('\nlisto: todo en PAUSED. ids en %s' % SALIDA)


if __name__ == '__main__':
    main()
