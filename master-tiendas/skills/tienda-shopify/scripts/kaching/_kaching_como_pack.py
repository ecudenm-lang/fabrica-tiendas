# -*- coding: utf-8 -*-
"""PDP nueva (marca2-pdp-2-1) y gotas principal (bp39) quedan con el MISMO Kaching que pack-marca2 (pack-reset), pedido
del usuario 05-oct («copiar el código del kaching que usaron y ponerlo en el otro»):
- Kaching = solo `<kaching-bundle product-id="{{ product.id }}"></kaching-bundle>` (sin la prueba de Intelligems
  `kaching-bundle-v2` / `__igNewBundle`, que ponía «$X C/U» y las cintas «MÁS POPULAR / MAYOR AHORRO», y sin el
  renombrador «ELIGE TU PACK»). En la PDP nueva se apaga además el bloque de app de Kaching (quedaba duplicado).
- PDP nueva: banner verde «HASTA 60% OFF LLEVA 2 PAGA 1» (el custom_image de bp39, versión drenaje) y el
  «Listo para enviar, recíbelo el…» (shipping_notice), en el mismo orden que pack-marca2.
Trabaja sobre el tema PUBLICADO; respaldo en backup_tema\\_kaching_<plantilla>_<tema>.json."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BK = r'D:\apify\marca2\chile\backup_tema'
KACHING = '<div id="oferta"></div>\n<kaching-bundle product-id="{{ product.id }}"></kaching-bundle>'
s, t = _cl.token(); TEMA = _cl.tema_main(s, t)


def carga(p):
    raw = _cl.asset(s, t, 'templates/product.%s.json' % p)
    cab = re.match(r'^\s*/\*.*?\*/\s*', raw, re.S)
    return raw, cab, json.loads(raw[cab.end():] if cab else raw)


def sube(p, raw, cab, tpl):
    io.open(os.path.join(BK, '_kaching_%s_%d.json' % (p, TEMA)), 'w', encoding='utf-8').write(raw)
    _cl.asset(s, t, 'templates/product.%s.json' % p, (cab.group(0) if cab else '') + json.dumps(tpl, ensure_ascii=False, indent=2))


# --- gotas principal: sin la prueba de Intelligems
raw, cab, bp = carga('bp39-gotas-de-drenaje')
Bb = bp['sections']['main']['blocks']
assert "{% render 'kaching-bundle-v2' %}" in Bb['custom_liquid_P4zA8i']['settings']['custom_liquid']
Bb['custom_liquid_P4zA8i']['settings']['custom_liquid'] = KACHING
img_bp = json.loads(json.dumps(Bb['custom_image_FAYQLG']))
envio_bp = json.loads(json.dumps(Bb['shipping_notice_WqbthK']))
sube('bp39-gotas-de-drenaje', raw, cab, bp)
print('bp39: Kaching simple')

# --- PDP nueva
raw, cab, nv = carga('marca2-pdp-2-1')
m = nv['sections']['main']; B = m['blocks']; o = m['block_order']
B['custom_liquid_P4zA8i']['settings']['custom_liquid'] = KACHING
B['custom_liquid_P4zA8i'].pop('disabled', None)
B['pdp21_kaching_extras']['disabled'] = True
B['kaching_bundles_app_block_cC3Pgw']['disabled'] = True
# orden como pack-marca2: kaching → banner → (cyber image apagado) → envío → … → buy box cyber → botón
B['custom_image_FAYQLG'] = img_bp; B['custom_image_FAYQLG'].pop('disabled', None)
B['shipping_notice_WqbthK'] = envio_bp; B['shipping_notice_WqbthK'].pop('disabled', None)
for k in ('custom_image_FAYQLG', 'shipping_notice_WqbthK'):
    o.remove(k)
i = o.index('custom_liquid_P4zA8i')
o.insert(i + 1, 'custom_image_FAYQLG')
j = o.index('vea4_buybox')
o.insert(j, 'shipping_notice_WqbthK')
assert 'kaching-bundle-v2' not in json.dumps({k: B[k] for k in o if not B[k].get('disabled')})
sube('marca2-pdp-2-1', raw, cab, nv)
print('PDP nueva: Kaching simple + banner + envío')
print('orden:', [k for k in o[o.index('custom_liquid_P4zA8i') - 1:o.index('add_to_cart_Kr8rKx') + 1] if not B[k].get('disabled')])
