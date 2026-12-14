# -*- coding: utf-8 -*-
"""Pasa los nativos de Estratega a la Zombie activa de Marca2 (CBO_Zombie_BidCap_04.10) con el MISMO creative_id
(mismo post: copy, enlace y prueba social intactos). Un adset zombie por adset de origen, igual que el resto de
la Zombie: mismo nombre + « · Z», mismo público y atribución, tope de puja 950. El origen no se toca.
Resumible: ids en _ZOMBIE_IDS.json.
  python _pasa_zombie.py            → crea en PAUSED
  python _pasa_zombie.py --activar  → enciende adsets y anuncios en la Zombie
"""
import io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
T = os.environ['META_TOKEN']  # SECRETO: antes leía secrets\\meta-marca3-token.txt
ACT = '1234567890123456'; ZOMBIE = '123456789012345678'; ORIGEN = '123456789012345678'; TOPE = 950
RAIZ = os.path.dirname(os.path.abspath(__file__)); SALIDA = os.path.join(RAIZ, '_ZOMBIE_IDS.json')


def g(p, **q):
    q['access_token'] = T
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/v21.0/%s?%s' % (p, urllib.parse.urlencode(q)), timeout=120).read())


def post(p, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': T}).encode()
    for _ in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request('https://graph.facebook.com/v21.0/' + p, data=data, method='POST'), timeout=120).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":17' in crudo.replace(' ', '') or '(#613)' in crudo:
                print('   espera 60 s', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError(crudo[:600])
    raise RuntimeError('reintentos agotados')


def lee():
    return json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}


def guarda(x):
    io.open(SALIDA, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))


def crea():
    hechos = lee(); fuera = []
    campos_set = 'name,billing_event,optimization_goal,promoted_object,targeting,attribution_spec'
    for s in g(ORIGEN + '/adsets', fields=campos_set, limit=50)['data']:
        h = hechos.setdefault(s['id'], {'nombre': s['name'], 'ads': {}})
        if not h.get('adset_id'):
            h['adset_name'] = s['name'] + ' · Z'
            h['adset_id'] = post('act_%s/adsets' % ACT, {
                'name': h['adset_name'], 'campaign_id': ZOMBIE, 'status': 'PAUSED', 'bid_amount': TOPE,
                'billing_event': s['billing_event'], 'optimization_goal': s['optimization_goal'],
                'promoted_object': json.dumps(s['promoted_object']), 'targeting': json.dumps(s['targeting']),
                'attribution_spec': json.dumps(s['attribution_spec'])})['id']
            guarda(hechos)
        print(' adset', h['adset_id'], h['adset_name'], flush=True)
        for ad in g(s['id'] + '/ads', fields='name,status,effective_status,creative{id}', limit=100)['data']:
            if ad['status'] != 'ACTIVE' or ad['effective_status'] in ('DISAPPROVED', 'WITH_ISSUES'):
                fuera.append((ad['name'], ad['status'], ad['effective_status'])); continue
            x = h['ads'].setdefault(ad['id'], {'nombre': ad['name'], 'creative_id': ad['creative']['id']})
            if not x.get('ad_id'):
                x['ad_id'] = post('act_%s/ads' % ACT, {'name': ad['name'], 'adset_id': h['adset_id'], 'status': 'PAUSED',
                                                       'creative': json.dumps({'creative_id': x['creative_id']})})['id']
                guarda(hechos); time.sleep(1)
        print('   %d anuncios' % len(h['ads']), flush=True)
    print('total', sum(len(h['ads']) for h in hechos.values()), 'anuncios · fuera', len(fuera))
    for f in fuera:
        print('   fuera:', f)


def activar():
    hechos = lee()
    for h in hechos.values():
        post(h['adset_id'], {'status': 'ACTIVE'})
        for x in h['ads'].values():
            post(x['ad_id'], {'status': 'ACTIVE'}); time.sleep(1)
        print('ACTIVE', h['adset_name'], '(%d anuncios)' % len(h['ads']), flush=True)


if __name__ == '__main__':
    activar() if '--activar' in sys.argv else crea()
