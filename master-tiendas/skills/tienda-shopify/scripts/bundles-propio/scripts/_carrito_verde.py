# -*- coding: utf-8 -*-
r"""Carrito lateral VERDE en las páginas del orégano (pedido del usuario 03-dic): sube snippets/bb-carrito-verde.liquid
y agrega un bloque custom_liquid que lo renderiza al final del buy box de product.oregano-v3 (el orégano original;
respaldo antes en _respaldos\). El orégano de prueba (oregano-bb) se regenera desde oregano-v3 con
_monta_oregano_bb.py --tema y hereda el bloque. El ajo no usa esas plantillas: no cambia.
  python _carrito_verde.py [--seco]"""
import io, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _vs
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNIP = os.path.join(BASE, 'tema', 'snippets', 'bb-carrito-verde.liquid')
PLANTILLA = 'templates/product.oregano-v3.json'
BLOQUE = 'custom_liquid_bbverde'
seco = '--seco' in sys.argv
shop, tok = _vs.token()
crudo = _vs.asset(shop, tok, PLANTILLA)
os.makedirs(os.path.join(BASE, '_respaldos'), exist_ok=True)
resp = os.path.join(BASE, '_respaldos', 'product.oregano-v3.%s.json' % time.strftime('%Y%m%d_%H%M%S'))
io.open(resp, 'w', encoding='utf-8').write(crudo)
t = json.loads(crudo)
m = t['sections']['main']
if BLOQUE in m['blocks']:
    print('el bloque ya estaba en', PLANTILLA)
else:
    m['blocks'][BLOQUE] = {'type': 'custom_liquid', 'settings': {'custom_liquid': "{% render 'bb-carrito-verde' %}"}}
    m['block_order'].append(BLOQUE)
    print('bloque agregado al final de main (%d bloques)' % len(m['block_order']))
print('respaldo', resp)
if not seco:
    _vs.asset(shop, tok, 'snippets/bb-carrito-verde.liquid', io.open(SNIP, encoding='utf-8').read())
    time.sleep(0.6)
    _vs.asset(shop, tok, PLANTILLA, json.dumps(t, ensure_ascii=False))
    time.sleep(0.6)
    t2 = json.loads(_vs.asset(shop, tok, PLANTILLA))
    assert BLOQUE in t2['sections']['main']['blocks'] and 'kaching_bundles_app_block_ore01' in t2['sections']['main']['blocks']
    print('subido y verificado (Kaching sigue en el original)')
