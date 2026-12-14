# -*- coding: utf-8 -*-
"""BATCH8-13 (estaticos BOF) DENTRO de la ONE CBO existente (decision del usuario, 7-sep noche).

Cuelga 6 adsets nuevos con las 19 imagenes de `assets/bof_cl/` de la campana viva
`123456789012345678`, arrancando a las 06:00 de la cuenta (America/Santiago). Receta de
`_lanza_cbo_cl` / `_lanza_cbo_cl2` (cupo, veto de Advantage+ y de mejoras de creativo,
resumible con ids guardados tras cada paso), con dos diferencias:
  · IMAGEN en vez de video: `adimages` por multipart (campo `filename`, el `bytes` falla) y
    creative con `link_data` + `image_hash`, CTA SHOP_NOW.
  · El destino es el ENLACE DE DESCUENTO: /discount/VISION10?redirect=PDP+utm (§0.053).

AVISO ASUMIDO: 13 adsets a $150/dia. El CBO concentra; un batch sin gasto no perdio, no jugo.

Uso:  python -u _lanza_bof_cl.py            sube imagenes y crea todo en PAUSED
      python -u _lanza_bof_cl.py --activar  crea lo que falte y enciende adsets+ads
"""
import io, json, os, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lanza_cbo_cl as base

CAMPANA_ID = '123456789012345678'
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMGS = os.path.join(RAIZ, 'assets', 'bof_cl')
COPIES = os.path.join(IMGS, '_AD_COPIES_BOF.json')
ESTADO = os.path.join(IMGS, '_LANZAMIENTO_IDS_BOF.json')


def cargar():
    if os.path.exists(ESTADO):
        return json.load(io.open(ESTADO, encoding='utf-8'))
    return {'campana': CAMPANA_ID, 'imagenes': {}, 'adsets': {}, 'creativos': {}, 'ads': {}}


def guardar(s):
    io.open(ESTADO, 'w', encoding='utf-8').write(json.dumps(s, ensure_ascii=False, indent=1))


def sube_imagen(ruta):
    """POST multipart a /adimages con curl: el campo se llama `filename` (con `bytes` falla)."""
    r = subprocess.run(['curl', '-s', '-F', 'filename=@%s' % ruta, '-F', 'access_token=%s' % base.TOKEN,
                        '%s/%s/adimages' % (base.API, base.ACT)], capture_output=True, text=True, encoding='utf-8')
    js = json.loads(r.stdout)
    if 'images' not in js:
        raise RuntimeError('adimages: %s' % r.stdout[:300])
    return list(js['images'].values())[0]['hash']


def main():
    activar = '--activar' in sys.argv
    doc = json.load(io.open(COPIES, encoding='utf-8'))
    s = cargar()

    # 1 · imagenes
    for b in doc['batches']:
        for p in b['piezas']:
            if p in s['imagenes']:
                continue
            ruta = os.path.join(IMGS, p + '.png')
            assert os.path.exists(ruta), ruta
            s['imagenes'][p] = sube_imagen(ruta)
            guardar(s)
            print('  img %-22s %s' % (p, s['imagenes'][p]))

    arr, faltan_s = base.arranque_6am()
    print('\narranque %s  (dentro de %.1f h) · campana existente %s\n' % (arr, faltan_s / 3600.0, CAMPANA_ID))

    # 2 · adsets
    for b in doc['batches']:
        n = b['nombre']
        if n in s['adsets']:
            print('  adset %s  %s (ya estaba)' % (s['adsets'][n], n))
            continue
        r = base.llama('%s/adsets' % base.ACT, {
            'name': n, 'campaign_id': CAMPANA_ID,
            'billing_event': 'IMPRESSIONS', 'optimization_goal': 'OFFSITE_CONVERSIONS',
            'promoted_object': json.dumps({'pixel_id': base.PIXEL, 'custom_event_type': 'PURCHASE'}),
            'targeting': json.dumps({'geo_locations': {'countries': [base.PAIS]},
                                     'targeting_automation': {'advantage_audience': 0}}),
            'start_time': arr, 'status': 'PAUSED',
        })
        s['adsets'][n] = r['id']; guardar(s)
        print('  adset %s  %s' % (r['id'], n))

    # 3 · creativos + anuncios
    for b in doc['batches']:
        for p in b['piezas']:
            if p in s['ads']:
                print('    ad %s  %-22s (ya estaba)' % (s['ads'][p], p)); continue
            if p not in s['creativos']:
                c = base.llama('%s/adcreatives' % base.ACT, {
                    'name': p,
                    'object_story_spec': json.dumps({
                        'page_id': base.PAGE,
                        'link_data': {
                            'image_hash': s['imagenes'][p],
                            'link': b['link'],
                            'message': b['message'],
                            'name': b['headline'],
                            'description': b['description'],
                            'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': b['link']}},
                        }}),
                    'degrees_of_freedom_spec': json.dumps({'creative_features_spec': {
                        f: {'enroll_status': 'OPT_OUT'} for f in (
                            'text_optimizations', 'image_touchups', 'enhance_cta',
                            'image_brightness_and_contrast', 'inline_comment',
                            'image_templates', 'add_text_overlay', 'adapt_to_placement')}}),
                })
                s['creativos'][p] = c['id']; guardar(s)
            r = base.llama('%s/ads' % base.ACT, {
                'name': p, 'adset_id': s['adsets'][b['nombre']],
                'creative': json.dumps({'creative_id': s['creativos'][p]}), 'status': 'PAUSED'})
            s['ads'][p] = r['id']; guardar(s)
            print('    ad %s  %-22s  %s' % (r['id'], p, b['nombre']))

    print('\n%d adsets · %d anuncios · en PAUSED' % (len(s['adsets']), len(s['ads'])))

    if activar:
        print('\n── ENCENDIENDO (esperan a las 06:00; la campana ya esta ACTIVE) ──')
        for n, i in s['adsets'].items():
            base.llama(i, {'status': 'ACTIVE'}); print('  adset ON  %s' % n)
        for p, i in s['ads'].items():
            base.llama(i, {'status': 'ACTIVE'}); print('  ad    ON  %s' % p)


if __name__ == '__main__':
    main()
