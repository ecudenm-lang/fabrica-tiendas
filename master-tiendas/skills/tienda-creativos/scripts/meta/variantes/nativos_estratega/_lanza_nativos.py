"""Lanzador de los nativos de Estratega (imágenes) · ADC12 · CBO propia · página Nosotras y La Hinchazón.
  python _lanza_nativos.py --seco      → valida plan e imágenes, muestra los nombres, no toca Meta
  python _lanza_nativos.py --sube      → sube las imágenes (resumible, _META_IDS.json)
  python _lanza_nativos.py             → crea campaña CBO + adset + anuncios en PAUSED (resumible, _LANZAMIENTO_IDS.json)
  python _lanza_nativos.py --previews  → un link de preview por anuncio (_PREVIEWS.txt)
  python _lanza_nativos.py --activar   → enciende campaña → adsets → anuncios (start_time 06:00 Chile)
Claves sueltas = solo esos batches (p. ej. «--activar AD12»). Misma receta de adset/creativo que
batch_videos_oct\\_lanza_videos.py (Advantage+ con edad y sexo como sugerencia, mejoras OPT_OUT)."""
import io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, uuid
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'; PIXEL = '123456789012345'
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN.json'), encoding='utf-8'))
META = os.path.join(RAIZ, '_META_IDS.json')
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS.json')
SOLO = [x for x in sys.argv[1:] if not x.startswith('--')]
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'},
    'carousel_to_video': {'enroll_status': 'OPT_OUT'}}})


def batches():
    return [b for b in PLAN['batches'] if not SOLO or b['clave'] in SOLO]


def lee(ruta):
    return json.load(io.open(ruta, encoding='utf-8')) if os.path.exists(ruta) else {}


def guarda(ruta, obj):
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":4,' in crudo.replace(' ', '') or '"code":17,' in crudo.replace(' ', '') or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:600]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def multipart(url, campos, ruta):
    linea = '----vt%s' % uuid.uuid4().hex[:12]; cuerpo = io.BytesIO()
    for k, v in campos.items():
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (linea, k, v)).encode('utf-8'))
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="filename"; filename="%s"\r\nContent-Type: image/jpeg\r\n\r\n'
                  % (linea, os.path.basename(ruta).replace(' ', '_'))).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read()); cuerpo.write(b'\r\n')
    cuerpo.write(('--%s--\r\n' % linea).encode('utf-8'))
    req = urllib.request.Request(url, data=cuerpo.getvalue(), method='POST',
                                 headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())


# --- nombres: convención de Estratega (FICHAS.md) ---
def nombre_adset(b):
    return 'MARCA2__SALES__PUR__WEBSITE__7DC1DV__W18+__BROAD__%s__%s__%s' % (b['clave'], b['concepto'], b['fecha'])


def nombre_ad(b, ad):
    destino = PLAN['landing'].rstrip('/').rsplit('/', 1)[1]
    return 'NOSOTRAS__IMG__%s__1x1__%s__%s__%s' % (ad['slug'], b['concepto'].lower(), destino, b['fecha'])


def link(b, ad):
    return PLAN['landing'] + '?utm_source=facebook&utm_medium=paid&utm_campaign=marca2_nativos_%s&utm_content=%s' % (
        b['clave'].lower(), ad['slug'].rsplit('-', 1)[1].lower())


def seco():
    c = PLAN['campana']
    print('campaña', c['nombre'], '· $%d/día' % c['daily_budget_usd'])
    for b in batches():
        print(' adset', nombre_adset(b), '· arranca', b['start'])
        assert 1 <= len(b['bodies']) <= 5 and 1 <= len(b['titles']) <= 5
        for t in b['bodies']:
            assert '**' not in t
        for ad in b['ads']:
            hay = os.path.exists(os.path.join(RAIZ, ad['ruta']))
            print('  %-4s %s' % ('ok' if hay else 'FALTA', nombre_ad(b, ad)))
            assert hay
        print('  textos', [len(t) for t in b['bodies']], 'caracteres · títulos', b['titles'])
        print('  link', link(b, b['ads'][0]))
    print('plan OK')


def sube():
    hechos = lee(META)
    for b in batches():
        for ad in b['ads']:
            if hechos.get(ad['slug'], {}).get('image_hash'):
                print('  %-18s ya estaba' % ad['slug']); continue
            d = multipart('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT, TOKEN), {},
                          os.path.join(RAIZ, ad['ruta']))
            img = next(iter(d['images'].values()))
            hechos[ad['slug']] = {'image_hash': img['hash'], 'url': img.get('url')}; guarda(META, hechos)
            print('  %-18s %s' % (ad['slug'], img['hash']), flush=True)


def targeting():
    return {
        'geo_locations': {'countries': ['CL'], 'location_types': ['home', 'recent', 'frequently_in']},
        'age_min': 18, 'age_max': 65, 'genders': [2],
        'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
        'targeting_automation': {'advantage_audience': 1, 'individual_setting': {'age': 1, 'gender': 1}},
    }


def crea():
    meta = lee(META); hechos = lee(SALIDA)
    c = hechos.setdefault('_campana', {})
    if not c.get('id'):
        d = post('act_%s/campaigns' % ACT, {
            'name': PLAN['campana']['nombre'], 'objective': 'OUTCOME_SALES', 'buying_type': 'AUCTION',
            'status': 'PAUSED', 'special_ad_categories': '[]', 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP',
            'daily_budget': str(PLAN['campana']['daily_budget_usd'] * 100)})
        c.update(id=d['id'], nombre=PLAN['campana']['nombre']); guarda(SALIDA, hechos)
        print('  campaña  %s' % d['id'], flush=True)
    pg = PLAN['pagina']
    for b in batches():
        if any(ad['slug'] not in meta for ad in b['ads']):
            print('  %s: faltan imágenes subidas (correr --sube), salto' % b['clave']); continue
        h = hechos.setdefault(b['clave'], {'ads': {}})
        if not h.get('adset_id'):
            d = post('act_%s/adsets' % ACT, {
                'name': nombre_adset(b), 'campaign_id': c['id'], 'status': 'PAUSED',
                'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
                'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
                'targeting': json.dumps(targeting()),
                'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                                {'event_type': 'VIEW_THROUGH', 'window_days': 1},
                                                {'event_type': 'ENGAGED_VIDEO_VIEW', 'window_days': 1}]),
                'start_time': b['start']})
            h.update(adset_id=d['id'], adset_name=nombre_adset(b)); guarda(SALIDA, hechos)
            print('  adset    %s %s' % (b['clave'], d['id']), flush=True)
        for ad in b['ads']:
            x = h['ads'].setdefault(ad['slug'], {})
            if not x.get('creative_id'):
                ld = {'image_hash': meta[ad['slug']]['image_hash'], 'link': link(b, ad),
                      'message': b['bodies'][0], 'name': b['titles'][0],
                      'call_to_action': {'type': PLAN['cta'], 'value': {'link': link(b, ad)}}}
                d = post('act_%s/adcreatives' % ACT, {
                    'name': nombre_ad(b, ad),
                    'object_story_spec': json.dumps({'page_id': pg['page_id'], 'instagram_user_id': pg['ig'], 'link_data': ld}),
                    'asset_feed_spec': json.dumps({'bodies': [{'text': t} for t in b['bodies']],
                                                   'titles': [{'text': t} for t in b['titles']],
                                                   'optimization_type': 'DEGREES_OF_FREEDOM'}),
                    'degrees_of_freedom_spec': DOF})
                x['creative_id'] = d['id']; guarda(SALIDA, hechos)
            if not x.get('ad_id'):
                d = post('act_%s/ads' % ACT, {
                    'name': nombre_ad(b, ad), 'adset_id': h['adset_id'], 'status': 'PAUSED',
                    'creative': json.dumps({'creative_id': x['creative_id']}),
                    'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}])})
                x['ad_id'] = d['id']; guarda(SALIDA, hechos)
            print('  ad       %s %s' % (nombre_ad(b, ad), x['ad_id']), flush=True)
            time.sleep(1)
    print('\nlisto en PAUSED. ids en', SALIDA)


def previews():
    hechos = lee(SALIDA); lineas = []
    for b in batches():
        for slug, x in hechos.get(b['clave'], {}).get('ads', {}).items():
            d = get('%s/previews' % x['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
            src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
            lineas.append('%s %s' % (slug, src))
    io.open(os.path.join(RAIZ, '_PREVIEWS.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))


def activar():
    hechos = lee(SALIDA)
    post(hechos['_campana']['id'], {'status': 'ACTIVE'})
    print('ACTIVE  campaña', hechos['_campana']['id'], flush=True)
    for b in batches():
        h = hechos.get(b['clave'])
        if not h: continue
        post(h['adset_id'], {'status': 'ACTIVE'})
        for x in h['ads'].values():
            post(x['ad_id'], {'status': 'ACTIVE'}); time.sleep(1)
        print('ACTIVE  %s (%d anuncios)' % (b['clave'], len(h['ads'])), flush=True)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    {'--seco': seco, '--sube': sube, '--previews': previews, '--activar': activar, '': crea}[modo]()
