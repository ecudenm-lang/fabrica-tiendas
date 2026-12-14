# -*- coding: utf-8 -*-
"""05-nov (pedido del usuario: «hay que lanzarlas de nuevo, no confío en la regla»): las 4 copias de hoy se relanzan
como campañas NUEVAS cuyos adsets arrancan el 06-nov 06:00 México (start_time puesto; Meta no deja editarlo en las de hoy).
- pausa a nivel campaña las 4 de hoy (DLG ONE/RT/ZOMBIE y PANDA 5)
- campaña nueva por cada una: mismos adsets (targeting, atribución, píxel, bid_amount) y mismos anuncios reusando el
  creative_id ya creado en esa cuenta. Resumible: ids en _IDS_<TAG>_6AM.json.
  python -u _relanza_6am.py
"""
import io, json, os, sys
sys.argv = [sys.argv[0], 'DLG_ONE']
import _copia_cuenta as C
START = '2026-11-06T06:00:00-0600'
P5 = '1234567890123456'
LOTES = [
    # tag, cuenta, campaña vieja, fuente congelada, ids viejos, nombre nuevo, presupuesto, bid
    ('DLG_ONE', C.DLG, '123456789012345678', '_FUENTE_DLG_ONE.json', '_IDS_DLG_ONE.json', 'ONE CBO | MX | DLG (06-nov 6am MX)', 413, 'LOWEST_COST_WITHOUT_CAP'),
    ('DLG_RT', C.DLG, '123456789012345678', '_FUENTE_DLG_RT.json', '_IDS_DLG_RT.json', 'RT | BOFU AJO10 | MX | DLG (06-nov 6am MX)', 40, 'LOWEST_COST_WITHOUT_CAP'),
    ('DLG_ZOMBIE', C.DLG, '123456789012345678', '_FUENTE_DLG_ZOMBIE.json', '_IDS_DLG_ZOMBIE.json', 'Marca1 · ZOMBIE · MX | DLG top 10 (06-nov 6am MX)', 120, 'COST_CAP'),
    ('PANDA5', P5, '123456789012345678', '_FUENTE_ACTIVOS.json', '_IDS_PANDA5.json', 'ONE CBO | MX | PANDA 5 (06-nov 6am MX)', 750, 'LOWEST_COST_WITHOUT_CAP'),
]
R = lambda f: os.path.join(C.RAIZ, f)

for tag, cuenta, vieja, fuente, ids_viejos, nombre, presupuesto, bid in LOTES:
    C.req(vieja, {'status': 'PAUSED'}); print('PAUSADA la de hoy', tag, vieja, flush=True)

for tag, cuenta, vieja, fuente, ids_viejos, nombre, presupuesto, bid in LOTES:
    ads = C.lee(R(fuente)); viejo = C.lee(R(ids_viejos)); salida = R('_IDS_%s_6AM.json' % tag); h = C.lee(salida)
    if not h.get('campaign_id'):
        h['campaign_id'] = C.req('act_%s/campaigns' % cuenta, {
            'name': nombre, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED', 'special_ad_categories': '[]',
            'buying_type': 'AUCTION', 'daily_budget': str(presupuesto * 100), 'bid_strategy': bid})['id']
        C.guarda(salida, h); print(tag, 'campaña nueva', h['campaign_id'], '$%d' % presupuesto, flush=True)
    sets = h.setdefault('adsets', {}); anuncios = h.setdefault('ads', {})
    for ad in ads:
        s = ad['adset']
        if s['id'] not in sets:
            t = dict(s['targeting']); t.pop('age_range', None); t.pop('custom_audiences', None); t.pop('excluded_custom_audiences', None)
            campos = {'name': s['name'], 'campaign_id': h['campaign_id'], 'status': 'ACTIVE', 'start_time': START,
                      'optimization_goal': s['optimization_goal'], 'billing_event': s['billing_event'],
                      'promoted_object': json.dumps({'pixel_id': s['promoted_object']['pixel_id'], 'custom_event_type': 'PURCHASE'}),
                      'targeting': json.dumps(t, ensure_ascii=False), 'attribution_spec': json.dumps(s['attribution_spec'])}
            if bid == 'COST_CAP': campos['bid_amount'] = s.get('bid_amount') or 1500
            sets[s['id']] = C.req('act_%s/adsets' % cuenta, campos)['id']; C.guarda(salida, h)
        if ad['id'] in anuncios: continue
        cid = viejo['ads'][ad['id']]['creative_id']
        anuncios[ad['id']] = {'name': ad['name'], 'creative_id': cid, 'ad_id': C.req('act_%s/ads' % cuenta, {
            'name': ad['name'], 'adset_id': sets[s['id']], 'creative': json.dumps({'creative_id': cid}), 'status': 'ACTIVE'})['id']}
        C.guarda(salida, h)
    C.req(h['campaign_id'], {'status': 'ACTIVE'})
    print(tag, 'LISTA y encendida:', len(sets), 'adsets,', len(anuncios), 'anuncios, arrancan', START, flush=True)
