# -*- coding: utf-8 -*-
"""05-nov: copia los anuncios ACTIVOS de la ONE CBO | MX de Marca1 (PANDA 7) a PANDA 5 (1234567890123456),
CBO nueva de $750/día que arranca YA (pedido del usuario). Mismo píxel MARCA1 WORLD, mismos públicos y nombres.
- videos: se suben a PANDA 5 desde el source de Meta + miniatura copiada (adimages copy_from); creativo rehecho igual
  (object_story_spec + asset_feed_spec + DOF + url_tags).
- estáticos/posts sin object_story_spec: se reusa el mismo post (object_story_id) → conservan la prueba social.
Resumible: ids en _IDS_PANDA5.json.
  python -u _copia_a_panda5.py            → crea todo en PAUSED
  python -u _copia_a_panda5.py --activar  → enciende campaña, adsets y anuncios
"""
import io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
API = 'v21.0'; ORIGEN = '123456789012345'; DESTINO = '1234567890123456'
CAMPANA_ORIGEN = '123456789012345678'
CAMPANA = 'ONE CBO | MX | PANDA 5 (copia activos 05-nov)'
PRESUPUESTO = 750
RAIZ = os.path.dirname(os.path.abspath(__file__)); IDS = os.path.join(RAIZ, '_IDS_PANDA5.json'); FUENTE = os.path.join(RAIZ, '_FUENTE_ACTIVOS.json')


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


def fuente():
    f = lee(FUENTE)
    if f: return f
    campos = ('name,adset{id,name,targeting,promoted_object,attribution_spec,optimization_goal,billing_event,bid_strategy},'
              'creative{id,name,object_story_spec,asset_feed_spec,degrees_of_freedom_spec,url_tags,image_hash,object_type,'
              'effective_object_story_id,instagram_user_id,call_to_action_type}')
    r = req('%s/ads?%s' % (CAMPANA_ORIGEN, urllib.parse.urlencode({'fields': campos, 'limit': 100, 'effective_status': '["ACTIVE"]'})))
    ads = r['data']
    guarda(FUENTE, ads); return ads


def copia_imagen(h):
    r = req('act_%s/adimages' % DESTINO, {'copy_from': json.dumps({'source_account_id': ORIGEN, 'hash': h})})
    return list(r['images'].values())[0]['hash']


def copia_video(vid, nombre):
    src = req('%s?fields=source,title' % vid)['source']
    nuevo = req('act_%s/advideos' % DESTINO, {'file_url': src, 'name': nombre[:90]}, host='graph-video.facebook.com')['id']
    for _ in range(60):
        st = req('%s?fields=status' % nuevo)['status']
        if st.get('video_status') == 'ready': return nuevo
        if st.get('video_status') == 'error': raise RuntimeError('video %s con error %s' % (nuevo, st))
        time.sleep(10)
    raise RuntimeError('video %s no quedó listo' % nuevo)


def creativo(ad, h):
    c = ad['creative']; nom = ad['name'][:80] + ' · P5'
    oss = c.get('object_story_spec') or {}
    if 'video_data' in oss:
        vd = dict(oss['video_data']); vd.pop('image_url', None)
        vd['video_id'] = h.setdefault('videos', {}).get(vd['video_id']) or vd['video_id']
        vd['image_hash'] = copia_imagen(vd['image_hash'])
        oss = {**oss, 'video_data': vd}
        campos = {'name': nom, 'object_story_spec': json.dumps(oss, ensure_ascii=False)}
        if c.get('asset_feed_spec'): campos['asset_feed_spec'] = json.dumps(c['asset_feed_spec'], ensure_ascii=False)
    else:
        campos = {'name': nom, 'object_story_id': c['effective_object_story_id']}
        if c.get('instagram_user_id'): campos['instagram_user_id'] = c['instagram_user_id']
    if c.get('url_tags'): campos['url_tags'] = c['url_tags']
    dof = (c.get('degrees_of_freedom_spec') or {}).get('creative_features_spec')
    if dof:
        campos['degrees_of_freedom_spec'] = json.dumps({'creative_features_spec': {k: {'enroll_status': v['enroll_status']} for k, v in dof.items()}})
    try:
        return req('act_%s/adcreatives' % DESTINO, campos)['id']
    except RuntimeError as e:
        if 'degrees_of_freedom_spec' not in campos: raise
        print('    DOF completo rechazado, voy con el mínimo:', str(e)[:200], flush=True)
        campos['degrees_of_freedom_spec'] = json.dumps({'creative_features_spec': {
            'advantage_plus_creative': {'enroll_status': 'OPT_OUT'}, 'biz_ai': {'enroll_status': 'OPT_OUT'}}})
        return req('act_%s/adcreatives' % DESTINO, campos)['id']


def crea():
    ads = fuente(); h = lee(IDS)
    print(len(ads), 'anuncios activos en la ONE CBO | MX', flush=True)
    if not h.get('campaign_id'):
        h['campaign_id'] = req('act_%s/campaigns' % DESTINO, {
            'name': CAMPANA, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED', 'special_ad_categories': '[]',
            'buying_type': 'AUCTION', 'daily_budget': str(PRESUPUESTO * 100), 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP'})['id']
        guarda(IDS, h); print('campaña', h['campaign_id'], flush=True)
    sets = h.setdefault('adsets', {}); anuncios = h.setdefault('ads', {}); vids = h.setdefault('videos', {})
    for ad in ads:
        s = ad['adset']
        if s['id'] not in sets:
            t = dict(s['targeting']); t.pop('age_range', None)
            sets[s['id']] = req('act_%s/adsets' % DESTINO, {
                'name': s['name'], 'campaign_id': h['campaign_id'], 'status': 'PAUSED',
                'optimization_goal': s['optimization_goal'], 'billing_event': s['billing_event'],
                'promoted_object': json.dumps({'pixel_id': s['promoted_object']['pixel_id'], 'custom_event_type': 'PURCHASE'}),
                'targeting': json.dumps(t, ensure_ascii=False),
                'attribution_spec': json.dumps(s['attribution_spec'])})['id']
            guarda(IDS, h); print('  adset', sets[s['id']], s['name'][:70], flush=True)
        if ad['id'] in anuncios: continue
        vd = (ad['creative'].get('object_story_spec') or {}).get('video_data')
        if vd and vd['video_id'] not in vids:
            vids[vd['video_id']] = copia_video(vd['video_id'], ad['name']); guarda(IDS, h)
            print('    video', vd['video_id'], '→', vids[vd['video_id']], flush=True)
        cid = creativo(ad, h)
        anuncios[ad['id']] = {'creative_id': cid, 'ad_id': req('act_%s/ads' % DESTINO, {
            'name': ad['name'], 'adset_id': sets[s['id']], 'creative': json.dumps({'creative_id': cid}), 'status': 'PAUSED'})['id'], 'name': ad['name']}
        guarda(IDS, h); print('    ad', anuncios[ad['id']]['ad_id'], ad['name'][:70], flush=True)
    print('LISTO en PAUSED:', len(sets), 'adsets,', len(anuncios), 'anuncios', flush=True)


def activar():
    h = lee(IDS)
    req(h['campaign_id'], {'status': 'ACTIVE'}); print('ACTIVE campaña', h['campaign_id'], flush=True)
    for v in h['adsets'].values(): req(v, {'status': 'ACTIVE'})
    print('ACTIVE', len(h['adsets']), 'adsets', flush=True)
    for v in h['ads'].values(): req(v['ad_id'], {'status': 'ACTIVE'})
    print('ACTIVE', len(h['ads']), 'anuncios', flush=True)


if __name__ == '__main__':
    activar() if '--activar' in sys.argv else crea()
