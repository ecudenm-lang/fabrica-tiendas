# -*- coding: utf-8 -*-
"""Pasa anuncios de la ONE CBO | MX a «Marca1 · ZOMBIE · MX» (cost cap) con el MISMO creative_id
(mismo post: copy, enlace y prueba social intactos). Un adset por anuncio, copiando la configuración del
adset zombie del 22-sep (VT_B58 FOTO): COST_CAP con su bid_amount, MX 18-65, Advantage+ OFF, 7d clic.
Después pausa los adsets de origen en la CBO. Resumible: ids en _ZOMBIE_IDS.json.
  python _pasa_zombie.py            → crea en PAUSED
  python _pasa_zombie.py --activar  → enciende en la zombie y pausa el origen en la CBO
"""
import io, json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
T = os.environ['META_TOKEN']  # SECRETO: antes leía secrets\\meta-marca3-token.txt
ACT = '123456789012345'; ZOMBIE = '123456789012345678'; MOLDE = '123456789012345678'
RAIZ = os.path.dirname(os.path.abspath(__file__)); SALIDA = os.path.join(RAIZ, '_ZOMBIE_IDS.json')
ORIGEN = {  # adset de la CBO → (prefijo del adset zombie)
    # 12-oct: '123456789012345678' #82 VSL-CEMENTO · '123456789012345678' #58 LA-MISMA-QUE-VISTE
    # 19-oct: #95 LINAJE · #97 EL-CUADERNO · #84 CHAT-WHATSAPP · #101 DOCTORA-VITILIGO
    '123456789012345678': 'BATCH #72 | ZOMBIE | VSL-MONOS',  # 20-oct, ya → adv-arterias-tapadas
}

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
                print('   espera 60 s', crudo[:120]); time.sleep(60); continue
            raise RuntimeError(crudo[:600])
    raise RuntimeError('reintentos agotados')

def lee():
    return json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}

def guarda(x):
    io.open(SALIDA, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, indent=1))

def crea():
    m = g(MOLDE, fields='bid_strategy,bid_amount,billing_event,optimization_goal,promoted_object,targeting,attribution_spec')
    print('molde', m.get('bid_strategy'), m.get('bid_amount'), m['optimization_goal'], m['promoted_object'])
    hechos = lee()
    for origen, pref in ORIGEN.items():
        for ad in g(origen + '/ads', fields='name,status,creative{id}', limit=50)['data']:
            if ad['status'] != 'ACTIVE': continue  # el del anuncio, aunque su adset ya esté pausado
            x = hechos.setdefault(ad['id'], {'origen_adset': origen, 'nombre': ad['name'], 'creative_id': ad['creative']['id']})
            if not x.get('adset_id'):
                hook = ad['name'].split(' - ')[2] if ' - ' in ad['name'] else ad['name'].split('_')[-2]
                campos = {'name': '%s | %s' % (pref, hook), 'campaign_id': ZOMBIE, 'status': 'PAUSED',
                          'billing_event': m['billing_event'], 'optimization_goal': m['optimization_goal'],
                          'promoted_object': json.dumps(m['promoted_object']), 'targeting': json.dumps(m['targeting']),
                          'attribution_spec': json.dumps(m['attribution_spec'])}
                if m.get('bid_amount'): campos['bid_amount'] = m['bid_amount']
                x['adset_id'] = post('act_%s/adsets' % ACT, campos)['id']; x['adset_name'] = campos['name']; guarda(hechos)
            if not x.get('ad_id'):
                x['ad_id'] = post('act_%s/ads' % ACT, {'name': ad['name'], 'adset_id': x['adset_id'], 'status': 'PAUSED',
                                                       'creative': json.dumps({'creative_id': x['creative_id']})})['id']; guarda(hechos)
            print('  %-58s adset %s  ad %s' % (x['adset_name'], x['adset_id'], x['ad_id']))

def activar():
    hechos = lee()
    for x in hechos.values():
        if x['origen_adset'] not in ORIGEN: continue  # solo los de esta tanda
        post(x['adset_id'], {'status': 'ACTIVE'}); post(x['ad_id'], {'status': 'ACTIVE'})
        print('ACTIVE  ', x['adset_name'])
    for origen in ORIGEN:
        post(origen, {'status': 'PAUSED'}); print('PAUSED CBO', origen)

if __name__ == '__main__':
    activar() if '--activar' in sys.argv else crea()
