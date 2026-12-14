# -*- coding: utf-8 -*-
"""27-oct (pedido del usuario): utm a los anuncios ENCENDIDOS de PANDA 7 que no tienen (sale de _auditoria.json).
Cada anuncio recibe un creativo nuevo que REUSA SU MISMO POST (object_story_id = effective_object_story_id, conserva
likes y comentarios) + url_tags; con asset_feed_spec se copia el spec entero. Resumible: _UTM_IDS.json.
utm_campaign = pdp si va a la PDP, si no el handle de la página; utm_content = nombre del anuncio hecho slug.
   python _pone_utm.py --prueba <ad_id>   → solo ese anuncio
   python _pone_utm.py                    → todos los pendientes
   python _pone_utm.py --verifica         → relee post, estado y url_tags de cada uno"""
import io, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request
sys.path.insert(0, r'D:\apify\marca1\informe_panda7')
import meta
AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(AQUI, '_UTM_IDS.json')
AUD = json.load(io.open(os.path.join(AQUI, '_auditoria.json'), encoding='utf-8'))


def post(path, datos):
    d = urllib.parse.urlencode({**datos, 'access_token': meta.TOKEN}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(meta.G + path, data=d), timeout=180) as r: return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError('HTTP %s %s' % (e.code, e.read().decode('utf-8', 'replace')[:600]))


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70]


def tags(f):
    l = (f['links'] or [''])[0]
    p = urllib.parse.urlparse(l).path
    camp = 'pdp' if p.startswith('/products/') else (p.rsplit('/', 1)[-1] or 'home')
    return 'utm_source=meta&utm_medium=paid&utm_campaign=%s&utm_content=%s' % (camp, slug(f['nombre']))


def lee(): return json.load(io.open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
def guarda(o): io.open(SAL, 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, indent=1))


def uno(f, h):
    x = h.setdefault(f['ad'], {'nombre': f['nombre'], 'campana': f['campana'], 'creative_viejo': f['creative'], 'post': f['post']})
    if x.get('asignado'): return
    if not x.get('creative_id'):
        c = meta.get(f['creative'], {'fields': 'name,object_story_spec,asset_feed_spec,effective_object_story_id,actor_id,instagram_user_id,call_to_action_type'})
        nuevo = {'name': (c.get('name') or f['nombre'])[:90] + ' · utm', 'object_story_id': c['effective_object_story_id'], 'url_tags': tags(f)}
        if c.get('asset_feed_spec'): nuevo['asset_feed_spec'] = json.dumps(c['asset_feed_spec'])
        x['creative_id'] = post(meta.ACT + '/adcreatives', nuevo)['id']; x['url_tags'] = nuevo['url_tags']; guarda(h)
    estado = meta.get(f['ad'], {'fields': 'status'})['status']
    post(f['ad'], {'creative': json.dumps({'creative_id': x['creative_id']})})
    if meta.get(f['ad'], {'fields': 'status'})['status'] != estado:      # Meta a veces lo deja en PAUSED: vuelve a como estaba
        post(f['ad'], {'status': estado})
    x['asignado'] = time.strftime('%Y-%m-%d %H:%M'); guarda(h)
    print('  %-60s %s ← %s' % (f['nombre'][:60], f['ad'], x['url_tags']), flush=True)


def verifica():
    h = lee()
    for ad, x in h.items():
        d = meta.get(ad, {'fields': 'status,effective_status,creative{id,url_tags,effective_object_story_id}'})
        c = d['creative']
        print('%-55s %-15s post %s · %s' % (x['nombre'][:55], d['effective_status'], 'IGUAL' if c.get('effective_object_story_id') == x['post'] else 'CAMBIÓ ' + str(c.get('effective_object_story_id')),
              'utm ok' if 'utm_' in (c.get('url_tags') or '') else 'SIN UTM'))


if __name__ == '__main__':
    if '--verifica' in sys.argv: verifica(); sys.exit()
    h = lee()
    pend = [f for f in AUD if not f['con_utm'] and f['camp_estado'] == 'ACTIVE']
    if '--prueba' in sys.argv: pend = [f for f in pend if f['ad'] == sys.argv[sys.argv.index('--prueba') + 1]]
    for f in pend:
        try:
            uno(f, h)
        except RuntimeError as e:                                         # uno que Meta no deja no frena al resto
            h[f['ad']]['error'] = str(e)[:300]; guarda(h); print('  FALLA', f['nombre'][:50], str(e)[:160], flush=True)
        time.sleep(2)
