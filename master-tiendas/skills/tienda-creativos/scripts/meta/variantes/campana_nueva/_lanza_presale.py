# -*- coding: utf-8 -*-
"""Marca2 · Cyber PRESALE. Campaña NUEVA en ADC12: CBO $100/día OUTCOME_SALES sin puja,
1 adset (misma estructura de la cuenta: OFFSITE_CONVERSIONS · PURCHASE · Advantage+ audience ON
18-65 · CL · sin género), 9 anuncios de imagen con el mismo copy (`_AD_COPIES_PRESALE.json`).
Todo se crea EN PAUSA y es resumible (ids en `_LANZAMIENTO_PRESALE.json`).

  python _lanza_presale.py            → sube imágenes, crea campaña + adset + 9 anuncios en PAUSED
  python _lanza_presale.py --previews → un link de preview por anuncio (+ _PREVIEWS_PRESALE.html)
  python _lanza_presale.py --activar  → enciende campaña → adset → anuncios
"""
import io, json, os, re, sys, time, uuid, html, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_AD_COPIES_PRESALE.json'), encoding='utf-8'))
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_PRESALE.json')
IMG = os.path.join(RAIZ, 'raw')

START = '2026-09-18T06:00:00-0300'   # 06:00 Chile
PAGE = '123456789012345'; IG = '12345678901234567'   # página Marca2 (no Mi Camino al Bienestar)
PIXEL = '123456789012345'


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=120).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace'); c = crudo.replace(' ', '')
            if e.code in (429, 500, 503) or '"code":4,' in c or '"code":17,' in c or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:500]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def sube_imagen(ruta):
    linea = '----vt%s' % uuid.uuid4().hex[:12]; cuerpo = io.BytesIO()
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="access_token"\r\n\r\n%s\r\n' % (linea, TOKEN)).encode())
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="filename"; filename="%s"\r\nContent-Type: image/jpeg\r\n\r\n'
                  % (linea, os.path.basename(ruta))).encode())
    cuerpo.write(io.open(ruta, 'rb').read()); cuerpo.write(('\r\n--%s--\r\n' % linea).encode())
    req = urllib.request.Request('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT), data=cuerpo.getvalue(), method='POST',
                                 headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea})
    d = json.loads(urllib.request.urlopen(req, timeout=300).read())
    return list(d['images'].values())[0]['hash']


def guarda(h):
    io.open(SALIDA, 'w', encoding='utf-8').write(json.dumps(h, ensure_ascii=False, indent=1))


def crea_campana():
    d = post('act_%s/campaigns' % ACT, {
        'name': PLAN['campaign_name'], 'objective': 'OUTCOME_SALES', 'status': 'PAUSED',
        'buying_type': 'AUCTION', 'daily_budget': int(PLAN['daily_budget_usd'] * 100),
        'bid_strategy': 'LOWEST_COST_WITHOUT_CAP', 'special_ad_categories': json.dumps([]),
    })
    return d['id']


def crea_adset(campaign_id):
    targeting = {
        'geo_locations': {'countries': ['CL'], 'location_types': ['home', 'recent', 'frequently_in']},
        'age_min': 18, 'age_max': 65,
        'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
        'targeting_automation': {'advantage_audience': 1, 'individual_setting': {'age': 1}},
    }
    d = post('act_%s/adsets' % ACT, {
        'name': PLAN['adset_name'], 'campaign_id': campaign_id, 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps(targeting),
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1},
                                        {'event_type': 'ENGAGED_VIDEO_VIEW', 'window_days': 1}]),
        'start_time': START,
    })
    return d['id']


def crea_creative(n, image_hash):
    oss = {'page_id': PAGE, 'instagram_user_id': IG,
           'link_data': {'image_hash': image_hash, 'link': PLAN['link'],
                         'message': PLAN['bodies'][0], 'name': PLAN['titles'][0],
                         'call_to_action': {'type': PLAN['cta'], 'value': {'link': PLAN['link']}}}}
    afs = {'bodies': [{'text': t} for t in PLAN['bodies']],
           'titles': [{'text': t} for t in PLAN['titles']],
           'optimization_type': 'DEGREES_OF_FREEDOM'}
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'PRESALE Cyber · Img%d' % n,
        'object_story_spec': json.dumps(oss), 'asset_feed_spec': json.dumps(afs),
        'degrees_of_freedom_spec': json.dumps({'creative_features_spec': {
            'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
            'biz_ai': {'enroll_status': 'OPT_OUT'}}}),
    })
    return d['id']


def crea_ad(n, adset_id, creative_id):
    d = post('act_%s/ads' % ACT, {
        'name': PLAN['ad_name'].replace('{n}', str(n)), 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
    })
    return d['id']


def main():
    h = json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {'ads': {}}
    modo = sys.argv[1] if len(sys.argv) > 1 else ''
    if modo == '--previews':
        filas = []
        for img, a in h['ads'].items():
            d = get('%s/previews' % a['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
            src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
            print('%-6s %s' % (img, src))
            filas.append('<div class="c"><h3>%s</h3><iframe src="%s" width="400" height="720"></iframe></div>' % (img, html.escape(src)))
        io.open(os.path.join(RAIZ, '_PREVIEWS_PRESALE.html'), 'w', encoding='utf-8').write(
            '<!doctype html><meta charset="utf-8"><title>Marca2 PRESALE previews</title><style>body{font-family:sans-serif;display:flex;flex-wrap:wrap;gap:24px}</style>'
            '<pre style="width:100%%;white-space:pre-wrap">%s</pre>' % html.escape(PLAN['bodies'][0]) + ''.join(filas))
        print('→ _PREVIEWS_PRESALE.html'); return
    if modo == '--activar':
        post(h['campaign_id'], {'status': 'ACTIVE'}); print('ACTIVE campaña', h['campaign_id'])
        post(h['adset_id'], {'status': 'ACTIVE'}); print('ACTIVE adset', h['adset_id'])
        for img, a in h['ads'].items():
            post(a['ad_id'], {'status': 'ACTIVE'}); print('ACTIVE', img, a['ad_id'], flush=True); time.sleep(2)
        return
    if not h.get('campaign_id'):
        h['campaign_id'] = crea_campana(); print('campaña', h['campaign_id'], flush=True); guarda(h)
    if not h.get('adset_id'):
        h['adset_id'] = crea_adset(h['campaign_id']); print('adset  ', h['adset_id'], flush=True); guarda(h)
    for n, img in enumerate(PLAN['images'], 1):
        a = h['ads'].setdefault(img, {})
        if not a.get('image_hash'):
            a['image_hash'] = sube_imagen(os.path.join(IMG, img)); print('  img      %s %s' % (img, a['image_hash'][:12]), flush=True); guarda(h)
        if not a.get('creative_id'):
            a['creative_id'] = crea_creative(n, a['image_hash']); print('  creative %s %s' % (img, a['creative_id']), flush=True); guarda(h)
        if not a.get('ad_id'):
            a['ad_id'] = crea_ad(n, h['adset_id'], a['creative_id']); print('  ad       %s %s' % (img, a['ad_id']), flush=True); guarda(h)
        time.sleep(1)
    print('\nlisto: %d anuncios en PAUSED. ids en %s' % (len(h['ads']), SALIDA))


if __name__ == '__main__':
    main()
