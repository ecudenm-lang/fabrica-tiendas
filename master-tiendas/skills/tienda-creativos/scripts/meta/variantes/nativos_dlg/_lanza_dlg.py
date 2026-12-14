# -*- coding: utf-8 -*-
"""Relanzamiento de los nativos de FOTO en la cuenta DLG - MX (act_<ID_CUENTA>), para calentarla.
Sale del backup D:\\apify\\marca1\\backup_nativos\\2026-10-30: mismas fotos, mismo copy y mismo destino que la
versión MX de cada batch; lo que cambia es la cuenta y la página (siempre Comunidad). Sin los videos #127/#128.
Una CBO nueva con un adset por batch. Dentro de cada adset solo cambia la foto.

Uso:
  python _lanza_dlg.py --seco      → arma el plan desde el backup y lo muestra, no toca Meta
  python _lanza_dlg.py --sube      → sube las fotos a la cuenta y comprueba que el hash coincide (resumible)
  python _lanza_dlg.py             → crea campaña, adsets, creativos y anuncios en PAUSED (resumible)
  python _lanza_dlg.py --previews  → un link de preview por anuncio (_PREVIEWS.txt)
  python _lanza_dlg.py --activar   → enciende campaña, adsets y anuncios (claves sueltas = solo esos adsets)
"""
import collections, glob, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, uuid
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '123456789012345'; API = 'v21.0'
RAIZ = os.path.dirname(os.path.abspath(__file__))
BACKUP = r'D:\apify\marca1\backup_nativos\2026-10-30'
META = os.path.join(RAIZ, '_META_IDS.json')
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS.json')

PIXEL = '123456789012345'
PAGINA = '123456789012345'        # Comunidad de apoyo a la presión arterial
IG = '12345678901234567'          # el IG con que corrían los nativos de esa página
CAMPANA = 'CBO | NATIVOS | MX | DLG'
PRESUPUESTO = 10000               # centavos USD por día
START = '2026-10-31T06:00:00-0600'   # 06:00 México
DESTINO = 'https://ejemplo.com'   # pedido del usuario: todos al advertorial que funciona
SOLO =[x for x in sys.argv[1:] if not x.startswith('--')]
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'},
    'carousel_to_video': {'enroll_status': 'OPT_OUT'}}})
CLAVES = {'BATCH 1# NATIVOS': 'B1', 'BATCH 2# NATIVOS': 'B2', 'BATCH 3# NATIVOS': 'B3',
          'BATCH 3# NATIVOS - ADV - COMUNIDAD': 'B3ADV', 'BATCH 4# NATIVOS - iteración 3': 'B4',
          'BATCH 5# NATIVOS': 'B5', 'BATCH 5# NATIVOS - ADV': 'B5ADV'}


def lee(ruta):
    return json.load(io.open(ruta, encoding='utf-8')) if os.path.exists(ruta) else {}


def guarda(ruta, obj):
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def crudo(nombre):
    d = json.load(io.open(os.path.join(BACKUP, '_crudo', nombre), encoding='utf-8'))
    return d if isinstance(d, list) else d.get('data')


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            txt = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":4,' in txt.replace(' ', '') or '"code":17,' in txt.replace(' ', '') or '(#613)' in txt:
                print('    limite/transitorio, espero 60 s:', txt[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, txt[:700]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def multipart(url, campos, fichero):
    linea = '----vt%s' % uuid.uuid4().hex[:12]; cuerpo = io.BytesIO()
    for k, v in campos.items():
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (linea, k, v)).encode('utf-8'))
    nom, ruta, tipo = fichero
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                  % (linea, nom, os.path.basename(ruta), tipo)).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read()); cuerpo.write(b'\r\n')
    cuerpo.write(('--%s--\r\n' % linea).encode('utf-8'))
    req = urllib.request.Request(url, data=cuerpo.getvalue(), method='POST',
                                 headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())


def texto(afs, ld, clave_afs, campo_afs, clave_ld):
    if ld.get(clave_ld):
        return ld[clave_ld]
    v = afs.get(clave_afs) or []
    return v[0].get(campo_afs, '') if v else ''


def plan():
    """Toma de la campaña MX del backup cada anuncio: foto, copy, título, descripción, CTA y destino."""
    camp = {c['id']: c['name'] for c in crudo('campanas.json')}
    adsets = {a['id']: a['name'] for a in crudo('adsets.json')}
    grupos = collections.OrderedDict()
    for a in crudo('ads.json'):
        if camp.get(a['campaign_id']) != 'CBO | NATIVOS | MX':
            continue
        nombre = adsets[a['adset_id']]
        c = a['creative']; afs = c.get('asset_feed_spec') or {}; ld = (c.get('object_story_spec') or {}).get('link_data') or {}
        h = ld.get('image_hash') or (afs.get('images') or [{}])[0].get('hash')
        link = ld.get('link') or (afs.get('link_urls') or [{}])[0].get('website_url')
        cta = (ld.get('call_to_action') or {}).get('type') or (afs.get('call_to_action_types') or [None])[0]
        fotos = glob.glob(os.path.join(BACKUP, 'imagenes', '*__%s.*' % h[:8]))
        assert len(fotos) == 1, (nombre, a['name'], h)
        grupos.setdefault(nombre, []).append({
            'anuncio': re.sub(r'\s+', ' ', a['name']).strip(), 'hash': h, 'foto': fotos[0], 'link': DESTINO, 'cta': cta,
            'body': texto(afs, ld, 'bodies', 'text', 'message'), 'titulo': texto(afs, ld, 'titles', 'text', 'name'),
            'desc': texto(afs, ld, 'descriptions', 'text', 'description')})
    salida = []
    for nombre, ads in grupos.items():
        ads.sort(key=lambda x: x['anuncio'])
        # el copy es uno por adset: si la versión de un anuncio trae título o descripción vacíos, heredan los del adset
        for k in ('titulo', 'desc', 'body'):
            vals = {x[k] for x in ads if x[k]}
            assert len(vals) <= 1, (nombre, k, vals)
            for x in ads:
                x[k] = next(iter(vals), '')
        salida.append({'clave': CLAVES[nombre], 'adset': nombre, 'ads': ads})
    salida.sort(key=lambda a: list(CLAVES.values()).index(a['clave']))
    return [a for a in salida if not SOLO or a['clave'] in SOLO]


def seco():
    p = plan()
    for a in p:
        x = a['ads'][0]
        print('%-6s %-36s %d fotos  %s  %s\n       título: %s\n       desc:   %s\n       copy:   %d car. · %s…' % (
            a['clave'], a['adset'], len(a['ads']), x['link'].split('ejemplo.com')[-1], x['cta'], x['titulo'], x['desc'], len(x['body']), x['body'][:60].replace('\n', ' ')))
        for ad in a['ads']:
            print('         %-12s %s' % (ad['anuncio'], os.path.basename(ad['foto'])))
        for m in re.finditer(r'.{45}(\d+ ?d[ií]as|\$\s?\d[\d.,]*|\b\d{2,3}%).{25}', x['body'].replace('\n', ' ')):
            print('       ojo copy: …%s…' % m.group(0))
    print('total: %d adsets, %d anuncios, %d fotos distintas' % (len(p), sum(len(a['ads']) for a in p), len({x['hash'] for a in p for x in a['ads']})))


def sube():
    hechos = lee(META)
    for a in plan():
        for ad in a['ads']:
            if ad['hash'] in hechos:
                continue
            d = multipart('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT), {'access_token': TOKEN},
                          ('filename', ad['foto'], 'image/jpeg'))
            nuevo = list(d['images'].values())[0]['hash']
            print('  %-60s %s' % (os.path.basename(ad['foto']), 'ok' if nuevo == ad['hash'] else 'HASH DISTINTO ' + nuevo), flush=True)
            hechos[ad['hash']] = nuevo; guarda(META, hechos)
    print('fotos en la cuenta:', len(hechos))


def targeting():
    # como los últimos batches de MX: Advantage+ audience con edad y sexo como sugerencia; mejoras de creativo en OPT_OUT (DOF)
    return {'geo_locations': {'countries': ['MX'], 'location_types': ['home', 'recent', 'frequently_in']},
            'age_min': 18, 'age_max': 65,
            'targeting_automation': {'advantage_audience': 1, 'individual_setting': {'age': 1, 'gender': 1}}}


def crea_creative(a, ad, h_nuevo, con_ig=True):
    tipo = 'adv' if '/pages/' in ad['link'] else 'pdp'
    utm = 'dlg-%s-%s' % (a['clave'].lower(), re.sub(r'[^a-z0-9]+', '', ad['anuncio'].lower()))
    link = ad['link'] + '?utm_source=meta&utm_medium=paid&utm_campaign=%s&utm_content=%s' % (tipo, utm)
    ld = {'link': link, 'image_hash': h_nuevo, 'message': ad['body'], 'name': ad['titulo'],
          'call_to_action': {'type': ad['cta'], 'value': {'link': link}}}
    if ad['desc']:
        ld['description'] = ad['desc']
    oss = dict({'page_id': PAGINA, 'link_data': ld}, **({'instagram_user_id': IG} if con_ig else {}))
    return post('act_%s/adcreatives' % ACT, {'name': '%s · %s' % (a['clave'], ad['anuncio']),
                                             'object_story_spec': json.dumps(oss), 'degrees_of_freedom_spec': DOF})['id']


def crea():
    fotos = lee(META); hechos = lee(SALIDA)
    if not hechos.get('campaign_id'):
        hechos['campaign_id'] = post('act_%s/campaigns' % ACT, {
            'name': CAMPANA, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED', 'special_ad_categories': '[]',
            'daily_budget': PRESUPUESTO, 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP'})['id']
        guarda(SALIDA, hechos); print('campaña', hechos['campaign_id'], flush=True)
    for a in plan():
        h = hechos.setdefault(a['clave'], {'ads': {}})
        if not h.get('adset_id'):
            h['adset_id'] = post('act_%s/adsets' % ACT, {
                'name': a['adset'], 'campaign_id': hechos['campaign_id'], 'status': 'PAUSED',
                'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
                'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
                'targeting': json.dumps(targeting()),
                'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                                {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
                'start_time': START})['id']
            guarda(SALIDA, hechos); print('adset', a['clave'], h['adset_id'], flush=True)
        for ad in a['ads']:
            x = h['ads'].setdefault(ad['anuncio'], {})
            if not x.get('creative_id'):
                x['creative_id'] = crea_creative(a, ad, fotos[ad['hash']]); guarda(SALIDA, hechos)
            if not x.get('ad_id'):
                nombre = '%s | %s' % (ad['anuncio'], os.path.basename(ad['foto']))
                x['ad_id'] = post('act_%s/ads' % ACT, {
                    'name': nombre, 'adset_id': h['adset_id'], 'status': 'PAUSED',
                    'creative': json.dumps({'creative_id': x['creative_id']}),
                    'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}])})['id']
                guarda(SALIDA, hechos)
            print('  ad', a['clave'], ad['anuncio'], x['ad_id'], flush=True)
            time.sleep(1)
    print('listo en PAUSED. ids en', SALIDA)


def recrea():
    """Rehace los creativos (p. ej. tras cambiar el destino) y se los pone a sus anuncios."""
    fotos = lee(META); hechos = lee(SALIDA)
    for a in plan():
        for ad in a['ads']:
            x = hechos[a['clave']]['ads'][ad['anuncio']]
            nuevo = crea_creative(a, ad, fotos[ad['hash']])
            post(x['ad_id'], {'creative': json.dumps({'creative_id': nuevo})})
            x.setdefault('creative_viejo', []).append(x['creative_id']); x['creative_id'] = nuevo
            guarda(SALIDA, hechos)
            print('  ', a['clave'], ad['anuncio'], nuevo, flush=True)
            time.sleep(1)


def verifica():
    """Lee de la cuenta cada anuncio y compara con el plan; las fotos, contra el tamaño del archivo del backup."""
    from PIL import Image
    fotos = lee(META); hechos = lee(SALIDA); malos = 0
    c = get(hechos['campaign_id'], {'fields': 'name,status,effective_status,daily_budget,objective'}); print(c)
    tam = {}
    lista = list(fotos.values())
    for i in range(0, len(lista), 10):
        for d in get('act_%s/adimages' % ACT, {'hashes': json.dumps(lista[i:i + 10]), 'fields': 'hash,width,height'})['data']:
            tam[d['hash']] = (d['width'], d['height'])
    for a in plan():
        h = hechos[a['clave']]
        s = get(h['adset_id'], {'fields': 'name,status,start_time,promoted_object'})
        print(a['clave'], s['name'], s['status'], s['start_time'], s['promoted_object'].get('pixel_id'))
        for ad in a['ads']:
            x = h['ads'][ad['anuncio']]
            r = get(x['ad_id'], {'fields': 'status,effective_status,creative{id,object_story_spec,degrees_of_freedom_spec}'})
            o = r['creative']['object_story_spec']; ld = o['link_data']
            nuevo = fotos[ad['hash']]
            with Image.open(ad['foto']) as im:
                orig = im.size
            ok = (o['page_id'] == PAGINA and ld['link'].startswith(DESTINO + '?') and ld['image_hash'] == nuevo
                  and ld['message'] == ad['body'] and ld['name'] == ad['titulo'] and tam.get(nuevo) == orig)
            malos += 0 if ok else 1
            print('   %-3s %-12s %-8s ig %s %s %s %s' % ('ok' if ok else 'MAL', ad['anuncio'], r['effective_status'], o.get('instagram_user_id'), tam.get(nuevo), ld['link'].split('?')[1].split('utm_campaign=')[1], ld['call_to_action']['type']))
    print('anuncios con problema:', malos)


def previews():
    hechos = lee(SALIDA); lineas = []
    for a in plan():
        for nombre, x in hechos.get(a['clave'], {}).get('ads', {}).items():
            d = get('%s/previews' % x['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
            src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
            lineas.append('%s %s %s' % (a['clave'], nombre, src))
    io.open(os.path.join(RAIZ, '_PREVIEWS.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('previews:', len(lineas))


def ajusta():
    """Lleva a la cuenta el presupuesto y la hora de arranque de arriba."""
    hechos = lee(SALIDA)
    post(hechos['campaign_id'], {'daily_budget': PRESUPUESTO})
    for a in plan():
        post(hechos[a['clave']]['adset_id'], {'start_time': START})
        print('start', a['clave'], START, flush=True)


def activar():
    hechos = lee(SALIDA)
    post(hechos['campaign_id'], {'status': 'ACTIVE'})
    for a in plan():
        h = hechos.get(a['clave'])
        if not h:
            continue
        post(h['adset_id'], {'status': 'ACTIVE'})
        for x in h['ads'].values():
            post(x['ad_id'], {'status': 'ACTIVE'}); time.sleep(1)
        print('ACTIVE', a['clave'], len(h['ads']), flush=True)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    {'--seco': seco, '--sube': sube, '--previews': previews, '--activar': activar, '--recrea': recrea, '--verifica': verifica, '--ajusta': ajusta, '': crea}[modo]()
