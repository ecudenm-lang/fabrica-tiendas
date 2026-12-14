# -*- coding: utf-8 -*-
"""Copia anuncios ACTIVOS de una campaña de Marca1 (PANDA 7) a otra cuenta, en una campaña nueva (generaliza
_copia_a_panda5.py). Videos e imágenes se copian a la cuenta destino; los posts sin object_story_spec reusan el post.
Copia targeting, atribución, píxel, bid_amount (para COST_CAP) y nombres. Resumible: ids en _IDS_<TAG>.json.

  python -u _copia_cuenta.py <TAG>             → crea en PAUSED
  python -u _copia_cuenta.py <TAG> --activar   → enciende campaña, adsets y anuncios
  python -u _copia_cuenta.py <TAG> --presupuesto 300   → cambia el presupuesto diario de la campaña creada
TAGs en TRABAJOS.
"""
import io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
API = 'v21.0'; ORIGEN = '123456789012345'; RAIZ = os.path.dirname(os.path.abspath(__file__))
DLG = '123456789012345'
ZOMBIE_TOP10 = ['123456789012345678', '123456789012345678', '123456789012345678', '123456789012345678', '123456789012345678',
                '123456789012345678', '123456789012345678', '123456789012345678', '123456789012345678', '123456789012345678']
TRABAJOS = {
    'DLG_ONE': dict(destino=DLG, origen='123456789012345678', nombre='ONE CBO | MX | DLG (copia activos 05-nov)',
                    presupuesto=413, bid='LOWEST_COST_WITHOUT_CAP'),
    'DLG_RT': dict(destino=DLG, origen='123456789012345678', nombre='RT | BOFU AJO10 | MX | DLG (copia 05-nov)',
                   presupuesto=40, bid='LOWEST_COST_WITHOUT_CAP'),
    'DLG_ZOMBIE': dict(destino=DLG, origen='123456789012345678', nombre='Marca1 · ZOMBIE · MX | DLG (top 10, 05-nov)',
                       presupuesto=120, bid='COST_CAP', solo_adsets=ZOMBIE_TOP10),
}
TAG = sys.argv[1]; J = TRABAJOS[TAG]; DESTINO = J['destino']
IDS = os.path.join(RAIZ, '_IDS_%s.json' % TAG); FUENTE = os.path.join(RAIZ, '_FUENTE_%s.json' % TAG)


def lee(r): return json.load(io.open(r, encoding='utf-8')) if os.path.exists(r) else {}
def guarda(r, o): io.open(r, 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, indent=1))


def req(path, campos=None, host='graph.facebook.com'):
    for i in range(6):
        try:
            if campos is None:
                sep = '&' if '?' in path else '?'
                return json.loads(urllib.request.urlopen('https://%s/%s/%s%saccess_token=%s' % (host, API, path, sep, TOKEN), timeout=180).read())
            data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode()
            return json.loads(urllib.request.urlopen(urllib.request.Request('https://%s/%s/%s' % (host, API, path), data=data, method='POST'), timeout=300).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace'); c = crudo.replace(' ', '')
            if e.code in (429, 500, 503) or '"code":4,' in c or '"code":17,' in c or '(#613)' in crudo or '"is_transient":true' in c:
                print('    transitorio, espero 60 s:', crudo[:150], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s :: %s' % (e.code, path, crudo[:900]))
    raise RuntimeError('reintentos agotados ' + path)


def todas(path):
    r = req(path); out = r.get('data', [])
    while r.get('paging', {}).get('next'):
        r = json.loads(urllib.request.urlopen(r['paging']['next'], timeout=180).read()); out += r['data']
    return out


def fuente():
    f = lee(FUENTE)
    if f: return f
    campos = ('name,adset{id,name,targeting,promoted_object,attribution_spec,optimization_goal,billing_event,bid_amount},'
              'creative{id,name,object_story_spec,asset_feed_spec,degrees_of_freedom_spec,url_tags,object_type,'
              'effective_object_story_id,instagram_user_id}')
    ads = todas('%s/ads?%s' % (J['origen'], urllib.parse.urlencode({'fields': campos, 'limit': 100, 'effective_status': '["ACTIVE"]'})))
    if J.get('solo_adsets'): ads = [a for a in ads if a['adset']['id'] in J['solo_adsets']]
    guarda(FUENTE, ads); return ads


def copia_imagen(hsh, h):
    m = h.setdefault('imagenes', {})
    if hsh not in m:
        r = req('act_%s/adimages' % DESTINO, {'copy_from': json.dumps({'source_account_id': ORIGEN, 'hash': hsh})})
        m[hsh] = list(r['images'].values())[0]['hash']; guarda(IDS, h)
    return m[hsh]


def copia_video(vid, nombre, h):
    m = h.setdefault('videos', {})
    if vid in m: return m[vid]
    src = req('%s?fields=source' % vid)['source']
    nuevo = req('act_%s/advideos' % DESTINO, {'file_url': src, 'name': nombre[:90]}, host='graph-video.facebook.com')['id']
    for _ in range(90):
        st = req('%s?fields=status' % nuevo)['status']
        if st.get('video_status') == 'ready':
            m[vid] = nuevo; guarda(IDS, h); print('    video', vid, '→', nuevo, flush=True); return nuevo
        if st.get('video_status') == 'error': raise RuntimeError('video %s con error %s' % (nuevo, st))
        time.sleep(10)
    raise RuntimeError('video %s no quedó listo' % nuevo)


def creativo(ad, h):
    c = ad['creative']; nom = ad['name'][:80] + ' · ' + TAG
    oss = json.loads(json.dumps(c.get('object_story_spec') or {}))
    afs = json.loads(json.dumps(c.get('asset_feed_spec') or {})) or None
    if oss:
        if 'video_data' in oss:
            vd = oss['video_data']; vd.pop('image_url', None)
            vd['video_id'] = copia_video(vd['video_id'], ad['name'], h)
            if vd.get('image_hash'): vd['image_hash'] = copia_imagen(vd['image_hash'], h)
        if 'link_data' in oss:
            ld = oss['link_data']
            if ld.get('image_hash'): ld['image_hash'] = copia_imagen(ld['image_hash'], h); ld.pop('picture', None)
            for ch in ld.get('child_attachments', []) or []:
                if ch.get('image_hash'): ch['image_hash'] = copia_imagen(ch['image_hash'], h); ch.pop('picture', None)
        if afs:
            for im in afs.get('images', []) or []:
                if im.get('hash'): im['hash'] = copia_imagen(im['hash'], h); im.pop('url', None)
            for v in afs.get('videos', []) or []:
                v['video_id'] = copia_video(v['video_id'], ad['name'], h)
                if v.get('thumbnail_hash'): v['thumbnail_hash'] = copia_imagen(v['thumbnail_hash'], h)
                v.pop('thumbnail_url', None)
        campos = {'name': nom, 'object_story_spec': json.dumps(oss, ensure_ascii=False)}
        if afs: campos['asset_feed_spec'] = json.dumps(afs, ensure_ascii=False)
    else:
        campos = {'name': nom, 'object_story_id': c['effective_object_story_id']}
        if c.get('instagram_user_id'): campos['instagram_user_id'] = c['instagram_user_id']
    if c.get('url_tags'): campos['url_tags'] = c['url_tags']
    dof = (c.get('degrees_of_freedom_spec') or {}).get('creative_features_spec')
    if dof:
        campos['degrees_of_freedom_spec'] = json.dumps({'creative_features_spec': {k: {'enroll_status': v['enroll_status']} for k, v in dof.items()}})
    for intento in range(3):
        try:
            return req('act_%s/adcreatives' % DESTINO, campos)['id']
        except RuntimeError as e:
            txt = str(e)
            if 'degrees_of_freedom_spec' in campos and intento == 0:
                print('    DOF completo rechazado, voy con el mínimo:', txt[:200], flush=True)
                campos['degrees_of_freedom_spec'] = json.dumps({'creative_features_spec': {
                    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'}, 'biz_ai': {'enroll_status': 'OPT_OUT'}}})
                continue
            if 'instagram_user_id' in campos and intento < 2:
                print('    IG rechazado, sin instagram_user_id:', txt[:200], flush=True); campos.pop('instagram_user_id'); continue
            raise


def crea():
    ads = fuente(); h = lee(IDS)
    print(TAG, ':', len(ads), 'anuncios activos a copiar', flush=True)
    if not h.get('campaign_id'):
        h['campaign_id'] = req('act_%s/campaigns' % DESTINO, {
            'name': J['nombre'], 'objective': 'OUTCOME_SALES', 'status': 'PAUSED', 'special_ad_categories': '[]',
            'buying_type': 'AUCTION', 'daily_budget': str(J['presupuesto'] * 100), 'bid_strategy': J['bid']})['id']
        guarda(IDS, h); print('campaña', h['campaign_id'], flush=True)
    sets = h.setdefault('adsets', {}); anuncios = h.setdefault('ads', {}); fallos = h.setdefault('fallos', {})
    for ad in ads:
        s = ad['adset']
        if s['id'] not in sets:
            t = dict(s['targeting']); t.pop('age_range', None)
            if t.get('custom_audiences') or t.get('excluded_custom_audiences'):
                print('  !! %s usa públicos personalizados de PANDA 7: se quitan' % s['name'][:60], flush=True)
                t.pop('custom_audiences', None); t.pop('excluded_custom_audiences', None)
            campos = {'name': s['name'], 'campaign_id': h['campaign_id'], 'status': 'PAUSED',
                      'optimization_goal': s['optimization_goal'], 'billing_event': s['billing_event'],
                      'promoted_object': json.dumps({'pixel_id': s['promoted_object']['pixel_id'], 'custom_event_type': 'PURCHASE'}),
                      'targeting': json.dumps(t, ensure_ascii=False), 'attribution_spec': json.dumps(s['attribution_spec'])}
            if J['bid'] == 'COST_CAP': campos['bid_amount'] = s.get('bid_amount') or 1500
            sets[s['id']] = req('act_%s/adsets' % DESTINO, campos)['id']
            guarda(IDS, h); print('  adset', sets[s['id']], s['name'][:70], flush=True)
        if ad['id'] in anuncios: continue
        try:
            cid = creativo(ad, h)
            anuncios[ad['id']] = {'creative_id': cid, 'name': ad['name'], 'ad_id': req('act_%s/ads' % DESTINO, {
                'name': ad['name'], 'adset_id': sets[s['id']], 'creative': json.dumps({'creative_id': cid}), 'status': 'PAUSED'})['id']}
            fallos.pop(ad['id'], None)
            guarda(IDS, h); print('    ad', anuncios[ad['id']]['ad_id'], ad['name'][:70], flush=True)
        except RuntimeError as e:
            fallos[ad['id']] = {'name': ad['name'], 'error': str(e)[:600]}; guarda(IDS, h)
            print('    !! FALLÓ', ad['name'][:60], str(e)[:300], flush=True)
    print('LISTO en PAUSED:', len(sets), 'adsets,', len(anuncios), 'anuncios,', len(fallos), 'fallos', flush=True)


def activar():
    h = lee(IDS)
    req(h['campaign_id'], {'status': 'ACTIVE'}); print('ACTIVE campaña', h['campaign_id'], flush=True)
    for v in h['adsets'].values(): req(v, {'status': 'ACTIVE'})
    print('ACTIVE', len(h['adsets']), 'adsets', flush=True)
    for v in h['ads'].values(): req(v['ad_id'], {'status': 'ACTIVE'})
    print('ACTIVE', len(h['ads']), 'anuncios', flush=True)


if __name__ == '__main__':
    if '--activar' in sys.argv: activar()
    elif '--presupuesto' in sys.argv:
        p = int(sys.argv[sys.argv.index('--presupuesto') + 1]); h = lee(IDS)
        req(h['campaign_id'], {'daily_budget': str(p * 100)}); print('presupuesto', p, 'USD/día en', h['campaign_id'])
    else: crea()
