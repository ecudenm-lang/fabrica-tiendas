# -*- coding: utf-8 -*-
"""CYBER en todas las PDP (pedido del usuario 05-oct, Figma «Marca2 x ConvertMate» → Buy Boxes).
ConvertMate ya puso en bp39 / clorofila / pack-reset el buy box Cyber (`marca2-ea3-buybox`, variant 'cyber',
bloque `vea4_buybox`) JUSTO ANTES del botón de compra. Aquí se copia igual en las plantillas de producto ACTIVAS que
no lo tienen, y el «BLACK SALE 2026» que quedó en dos de ellas pasa a «HASTA 60% OFF» como en las demás.
Trabaja sobre el tema PUBLICADO; respaldo de cada plantilla en backup_tema\\_cyber_<plantilla>_<tema>.json.
Uso: python _cyber_buybox_todas.py [--seco]"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SECO = '--seco' in sys.argv
BK = r'D:\apify\marca2\chile\backup_tema'
PLANTILLAS = ['marca2-pdp-2-1', 'avatar-menopausia', 'gotas-hombre', 'linfatico-google-ads', 'linfatico-ggads-celulitis',
              'linfatico-ggads-retencion', 'clorofila-ggads', 'clorofila-inflamacion', 'pack-reset-google-ads']
BLOQUE = {'type': 'custom_liquid', 'settings': {'custom_liquid': "{% render 'marca2-ea3-buybox', variant: 'cyber' %}"}}

s, t = _cl.token()
TEMA = _cl.tema_main(s, t)
print('tema publicado', TEMA)
for p in PLANTILLAS:
    key = 'templates/product.%s.json' % p
    raw = _cl.asset(s, t, key)
    cab = re.match(r'^\s*/\*.*?\*/\s*', raw, re.S)
    tpl = json.loads(raw[cab.end():] if cab else raw)
    m = tpl['sections']['main']; o = m['block_order']; B = m['blocks']
    cambios = []
    if any('marca2-ea3-buybox' in json.dumps(B[k]) for k in o):
        cambios.append('ya tenía buy box')
    else:
        atc = [i for i, k in enumerate(o) if B[k]['type'] == 'add_to_cart' and not B[k].get('disabled')]
        assert atc, '%s: sin botón add_to_cart' % p
        B['vea4_buybox'] = json.loads(json.dumps(BLOQUE))
        o.insert(atc[0], 'vea4_buybox')
        cambios.append('buy box antes de %s' % o[atc[0] + 1])
    for k in o:
        if B[k]['type'] == 'number_one_award' and (B[k]['settings'].get('title_text') or '').strip().upper() == 'BLACK SALE 2026':
            B[k]['settings']['title_text'] = 'HASTA 60% OFF'; cambios.append('award BLACK SALE → HASTA 60% OFF')
    print('%-28s %s' % (p, ' · '.join(cambios)))
    if SECO:
        continue
    io.open(os.path.join(BK, '_cyber_%s_%d.json' % (p, TEMA)), 'w', encoding='utf-8').write(raw)
    _cl.asset(s, t, key, (cab.group(0) if cab else '') + json.dumps(tpl, ensure_ascii=False, indent=2))
