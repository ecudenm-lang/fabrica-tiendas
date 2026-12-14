# -*- coding: utf-8 -*-
r"""Orégano de PRUEBA con nuestro bundle (calco de Kaching), en Marca1. El orégano original y su Kaching no se tocan.

  python _monta_oregano_bb.py --seco         -> muestra lo que haría
  python _monta_oregano_bb.py --producto     -> duplica el orégano (oculto), opción «Paquete» con 3 variantes (una por pack)
  python _monta_oregano_bb.py --descuentos   -> 3 descuentos automáticos (uno por variante, precio exacto del pack)
  python _monta_oregano_bb.py --regalos      -> copias ocultas a $0 de los regalos con precio (recetario, giftcard)
  python _monta_oregano_bb.py --precios      -> precio fijo + compare_at en la lista de México (variantes y regalos)
  python _monta_oregano_bb.py --oferta       -> escribe el metafield bbundles.oferta en el producto copia
  python _monta_oregano_bb.py --tema         -> sube snippets/bb-bundles.liquid y templates/product.oregano-bb.json
  python _monta_oregano_bb.py --todo         -> todo lo anterior en orden

Por qué una variante por pack: los códigos de la tienda (AJO10, PRIMERA5...) se suman solo a descuentos que aceptan
sumarse; si los 3 packs aceptaran sumarse sobre la MISMA variante se apilarían entre ellos. Con una variante por pack,
cada descuento toca solo la suya: precio exacto, una sola etiqueta y los códigos se siguen sumando como con Kaching.
Las 3 variantes son el mismo frasco (mismo SKU ORE-GELS-60, mismo precio unitario).
Resumible: los ids quedan en ..\ofertas\oregano-bb.ids.json tras cada paso.
"""
import io, json, os, sys, datetime
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _vs, _ar
_ar.API = '2025-10'

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OFERTA = os.path.join(BASE, 'ofertas', 'oregano-bb.json')
IDS = os.path.join(BASE, 'ofertas', 'oregano-bb.ids.json')
SNIPPET = os.path.join(BASE, 'tema', 'snippets', 'bb-bundles.liquid')
ORIGEN = 12345678901234            # Marca1® Aceite de Orégano + Comino Negro
HANDLE = 'aceite-de-oregano-bb'
SUFIJO = 'oregano-bb'
PLANTILLA_BASE = 'templates/product.oregano-v3.json'
BLOQUE_KACHING = 'kaching_bundles_app_block_ore01'
TEMA = 123456789012
SECO = '--seco' in sys.argv


def g(shop, tok, q, v=None):
    r = _vs.gql(shop, tok, q, v)
    if r.get('errors'):
        raise SystemExit('GraphQL: %s' % json.dumps(r['errors'], ensure_ascii=False)[:1500])
    return r['data']


def ue(d, k):
    errs = d[k].get('userErrors') or []
    if errs:
        raise SystemExit('%s: %s' % (k, json.dumps(errs, ensure_ascii=False)))
    return d[k]


def lee(p, defecto=None):
    return json.load(io.open(p, encoding='utf-8')) if os.path.exists(p) else defecto


def guarda_ids(ids):
    io.open(IDS, 'w', encoding='utf-8').write(json.dumps(ids, ensure_ascii=False, indent=1))


def producto(shop, tok, of, ids):
    if not ids.get('product_id'):
        if SECO:
            print('[seco] duplicaría el producto', ORIGEN); return
        d = g(shop, tok, '''mutation($id:ID!,$t:String!){ productDuplicate(productId:$id, newTitle:$t, includeImages:true, newStatus:ACTIVE){
              newProduct{ id handle variants(first:5){ nodes{ id } } } userErrors{ field message } } }''',
              {'id': 'gid://shopify/Product/%d' % ORIGEN, 't': 'Marca1® Aceite de Orégano + Comino Negro'})
        np = ue(d, 'productDuplicate')['newProduct']
        ids['product_id'] = np['id']; ids['variante_base'] = np['variants']['nodes'][0]['id']; guarda_ids(ids)
        print('duplicado', np['id'], np['handle'])
    pid = ids['product_id']
    if SECO:
        print('[seco] handle/plantilla/variantes sobre', pid); return
    # handle, plantilla, etiquetas, oculto en buscador
    d = g(shop, tok, '''mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id handle templateSuffix } userErrors{ field message } } }''',
          {'p': {'id': pid, 'handle': HANDLE, 'templateSuffix': SUFIJO, 'tags': ['oregano', 'bb-bundles', 'prueba-bundle-propio']}})
    print('producto', ue(d, 'productUpdate')['product'])
    d = g(shop, tok, '''mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ userErrors{ field message } } }''',
          {'m': [{'ownerId': pid, 'namespace': 'seo', 'key': 'hidden', 'type': 'number_integer', 'value': '1'}]})
    ue(d, 'metafieldsSet')
    # opción Paquete + 3 variantes
    p = g(shop, tok, '''query($id:ID!){ product(id:$id){ options{ name } variants(first:10){ nodes{ id title price compareAtPrice selectedOptions{ name value } } } } }''', {'id': pid})['product']
    opciones = [o['name'] for o in p['options']]
    if 'Paquete' not in opciones:
        d = g(shop, tok, '''mutation($id:ID!,$o:[OptionCreateInput!]!){ productOptionsCreate(productId:$id, options:$o, variantStrategy:LEAVE_AS_IS){
              product{ id } userErrors{ field message code } } }''',
              {'id': pid, 'o': [{'name': 'Paquete', 'values': [{'name': pk['opcion']} for pk in of['packs']]}]})
        ue(d, 'productOptionsCreate')
        p = g(shop, tok, '''query($id:ID!){ product(id:$id){ variants(first:10){ nodes{ id title selectedOptions{ name value } } } } }''', {'id': pid})['product']
    existentes = {v['selectedOptions'][0]['value']: v['id'] for v in p['variants']['nodes']}
    faltan = [pk for pk in of['packs'] if pk['opcion'] not in existentes]
    if faltan:
        d = g(shop, tok, '''mutation($id:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkCreate(productId:$id, variants:$v){
              productVariants{ id title } userErrors{ field message code } } }''',
              {'id': pid, 'v': [{'optionValues': [{'optionName': 'Paquete', 'name': pk['opcion']}], 'price': str(of['precio_unit']),
                                 'compareAtPrice': str(of['compare_unit']), 'inventoryPolicy': 'CONTINUE',
                                 'inventoryItem': {'sku': 'ORE-GELS-60', 'tracked': False, 'requiresShipping': True}} for pk in faltan]})
        for v in ue(d, 'productVariantsBulkCreate')['productVariants']:
            existentes[v['title']] = v['id']
    ids['variantes'] = {pk['clave']: existentes[pk['opcion']] for pk in of['packs']}
    guarda_ids(ids)
    print('variantes', ids['variantes'])
    # publicado SOLO en la tienda online
    pubs = g(shop, tok, '{ publications(first:30){ nodes{ id name } } }')['publications']['nodes']
    tienda = [x['id'] for x in pubs if x['name'] in ('Online Store', 'Tienda online')]
    otros = [x['id'] for x in pubs if x['id'] not in tienda]
    d = g(shop, tok, '''mutation($id:ID!,$in:[PublicationInput!]!){ publishablePublish(id:$id, input:$in){ userErrors{ message } } }''',
          {'id': pid, 'in': [{'publicationId': tienda[0]}]})
    print('publicado en tienda online', d['publishablePublish'])
    if otros:
        d = g(shop, tok, '''mutation($id:ID!,$in:[PublicationInput!]!){ publishableUnpublish(id:$id, input:$in){ userErrors{ message } } }''',
              {'id': pid, 'in': [{'publicationId': x} for x in otros]})
        print('fuera de los demás canales', d['publishableUnpublish'])


def descuentos(shop, tok, of, ids):
    assert ids.get('variantes'), 'primero --producto'
    ids.setdefault('descuentos', {})
    ahora = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    junta = {'productDiscounts': True, 'orderDiscounts': True, 'shippingDiscounts': True}
    for pk in of['packs']:
        k = 'pack_' + pk['clave']
        monto = round(of['precio_unit'] * pk['cantidad'] - pk['precio'], 2)
        print('%s: %s · %d u · lista %d → %d (−%s)' % (k, pk['titulo'], pk['cantidad'], of['precio_unit'] * pk['cantidad'], pk['precio'], monto))
        if ids['descuentos'].get(k) or SECO:
            continue
        d = g(shop, tok, '''mutation($d:DiscountAutomaticBasicInput!){ discountAutomaticBasicCreate(automaticBasicDiscount:$d){
              automaticDiscountNode{ id } userErrors{ field message code } } }''',
              {'d': {'title': pk['titulo'], 'startsAt': ahora, 'combinesWith': junta,
                     'minimumRequirement': {'quantity': {'greaterThanOrEqualToQuantity': str(pk['cantidad'])}},
                     'customerGets': {'value': {'discountAmount': {'amount': '%.2f' % monto, 'appliesOnEachItem': False}},
                                      'items': {'products': {'productVariantsToAdd': [ids['variantes'][pk['clave']]]}}}}})
        ids['descuentos'][k] = ue(d, 'discountAutomaticBasicCreate')['automaticDiscountNode']['id']; guarda_ids(ids)
    # 03-dic: los regalos con precio NO van con BXGY. Shopify: «Buy X Get Y discounts stack only on the customer-gets
    # products, not the customer-buys products» -> como los frascos ya llevan el descuento del pack, el BXGY no aplica
    # (probado: recetario y giftcard salían a $186 y $379). Se borran los BXGY creados y los regalos van como copias a $0
    # (--regalos), igual que Envío Gratis y Pastillero, que ya son productos a $0 en la tienda.
    for k in [k for k in list(ids['descuentos']) if k.startswith('regalo_')]:
        print('borra BXGY que no aplica:', k)
        if SECO:
            continue
        d = g(shop, tok, 'mutation($id:ID!){ discountAutomaticDelete(id:$id){ deletedAutomaticDiscountId userErrors{ field message } } }', {'id': ids['descuentos'][k]})
        ue(d, 'discountAutomaticDelete')
        ids.setdefault('descuentos_borrados', {})[k] = ids['descuentos'].pop(k); guarda_ids(ids)
    print('descuentos', ids['descuentos'])


def regalos(shop, tok, of, ids):
    """Copias OCULTAS a $0 de los regalos que en la tienda tienen precio (mismo título, SKU y fotos).
    Publicadas solo en la tienda online (si no, el carrito no las acepta), fuera del buscador."""
    ids.setdefault('regalos', {})
    pubs = g(shop, tok, '{ publications(first:30){ nodes{ id name } } }')['publications']['nodes']
    tienda = [x['id'] for x in pubs if x['name'] in ('Online Store', 'Tienda online')]
    otros = [x['id'] for x in pubs if x['id'] not in tienda]
    for r in of['regalos']:
        if not r.get('precio_real') or ids['regalos'].get(r['clave']):
            continue
        v = g(shop, tok, 'query($id:ID!){ productVariant(id:$id){ product{ id title } } }', {'id': 'gid://shopify/ProductVariant/%d' % r['variante_id']})['productVariant']
        print('regalo %s: copia a $0 de «%s»' % (r['clave'], v['product']['title']))
        if SECO:
            continue
        d = g(shop, tok, '''mutation($id:ID!,$t:String!){ productDuplicate(productId:$id, newTitle:$t, includeImages:true, newStatus:ACTIVE){
              newProduct{ id variants(first:1){ nodes{ id } } } userErrors{ field message } } }''', {'id': v['product']['id'], 't': v['product']['title']})
        np = ue(d, 'productDuplicate')['newProduct']
        pid, vid = np['id'], np['variants']['nodes'][0]['id']
        d = g(shop, tok, '''mutation($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id handle } userErrors{ field message } } }''',
              {'p': {'id': pid, 'handle': 'regalo-bb-' + r['clave'], 'tags': ['regalo', 'bb-bundles', 'prueba-bundle-propio'], 'productType': 'Regalo'}})
        ue(d, 'productUpdate')
        d = g(shop, tok, '''mutation($id:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$id, variants:$v){ userErrors{ field message } } }''',
              {'id': pid, 'v': [{'id': vid, 'price': '0.00', 'compareAtPrice': None}]})
        ue(d, 'productVariantsBulkUpdate')
        d = g(shop, tok, '''mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ userErrors{ field message } } }''',
              {'m': [{'ownerId': pid, 'namespace': 'seo', 'key': 'hidden', 'type': 'number_integer', 'value': '1'}]})
        ue(d, 'metafieldsSet')
        g(shop, tok, '''mutation($id:ID!,$in:[PublicationInput!]!){ publishablePublish(id:$id, input:$in){ userErrors{ message } } }''',
          {'id': pid, 'in': [{'publicationId': tienda[0]}]})
        if otros:
            g(shop, tok, '''mutation($id:ID!,$in:[PublicationInput!]!){ publishableUnpublish(id:$id, input:$in){ userErrors{ message } } }''',
              {'id': pid, 'in': [{'publicationId': x} for x in otros]})
        ids['regalos'][r['clave']] = {'product_id': pid, 'variante_id': vid}; guarda_ids(ids)
        print('   ->', pid, vid)


LISTA_MX = 'gid://shopify/PriceList/1234567890'   # catálogo «Mexico» (MXN). El orégano original tiene precio FIJO ahí.


def precios(shop, tok, of, ids):
    """El carrito lateral tacha compare_at × cantidad y calcula «AHORRA» con el compare_at del MERCADO. El original tiene
    precio fijo en la lista de México con compare_at 1139; las variantes nuevas no, y en México salían SIN compare_at
    (tachaba 2.277 en vez de 3.417). Se les pone el mismo precio fijo. A las copias de regalo a $0 se les da compare_at =
    su precio real, para que el carrito diga «GRATIS ~186 $~ · AHORRA $186» como con Kaching."""
    precios_mx = [{'variantId': vid, 'price': {'amount': str(of['precio_unit']), 'currencyCode': 'MXN'},
                   'compareAtPrice': {'amount': str(of['compare_unit']), 'currencyCode': 'MXN'}} for vid in ids['variantes'].values()]
    for r in of['regalos']:
        copia = (ids.get('regalos') or {}).get(r['clave'])
        if not copia:
            continue
        precios_mx.append({'variantId': copia['variante_id'], 'price': {'amount': '0', 'currencyCode': 'MXN'},
                           'compareAtPrice': {'amount': str(r['precio_real']), 'currencyCode': 'MXN'}})
        print('regalo %s: compare_at %s' % (r['clave'], r['precio_real']))
        if not SECO:
            d = g(shop, tok, '''mutation($id:ID!,$v:[ProductVariantsBulkInput!]!){ productVariantsBulkUpdate(productId:$id, variants:$v){ userErrors{ field message } } }''',
                  {'id': copia['product_id'], 'v': [{'id': copia['variante_id'], 'compareAtPrice': str(r['precio_real'])}]})
            ue(d, 'productVariantsBulkUpdate')
    print('lista MX: %d precios fijos' % len(precios_mx))
    if SECO:
        return
    d = g(shop, tok, '''mutation($id:ID!,$p:[PriceListPriceInput!]!){ priceListFixedPricesAdd(priceListId:$id, prices:$p){
          prices{ variant{ id } price{ amount } compareAtPrice{ amount } } userErrors{ field message code } } }''', {'id': LISTA_MX, 'p': precios_mx})
    for x in ue(d, 'priceListFixedPricesAdd')['prices']:
        print('  ', x['variant']['id'].split('/')[-1], x['price']['amount'], (x['compareAtPrice'] or {}).get('amount'))


def oferta(shop, tok, of, ids):
    assert ids.get('variantes'), 'primero --producto'
    o = json.loads(json.dumps(of))
    for pk in o['packs']:
        pk['variante_id'] = int(ids['variantes'][pk['clave']].split('/')[-1])
    for r in o['regalos']:
        copia = (ids.get('regalos') or {}).get(r['clave'])
        if r.get('precio_real'):
            assert copia, 'regalo %s con precio y sin copia a $0: primero --regalos' % r['clave']
            r['variante_id'] = int(copia['variante_id'].split('/')[-1]); r['precio_real'] = 0
        if not r.get('imagen') and r.get('imagen_media'):
            n = g(shop, tok, 'query($id:ID!){ node(id:$id){ ... on MediaImage{ image{ url } } } }', {'id': r['imagen_media']})['node']
            r['imagen'] = n['image']['url'] if n and n.get('image') else None
    for k in ('origen',):
        o.pop(k, None)
    print('oferta:', json.dumps(o, ensure_ascii=False)[:600], '…')
    if SECO:
        return
    d = g(shop, tok, '''mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{ id } userErrors{ field message } } }''',
          {'m': [{'ownerId': ids['product_id'], 'namespace': 'bbundles', 'key': 'oferta', 'type': 'json', 'value': json.dumps(o, ensure_ascii=False)}]})
    ue(d, 'metafieldsSet'); print('metafield bbundles.oferta escrito')


def tema(shop, tok, of, ids):
    t = json.loads(_vs.asset(shop, tok, PLANTILLA_BASE))
    m = t['sections']['main']
    assert BLOQUE_KACHING in m['blocks'], 'la plantilla base ya no tiene el bloque de Kaching'
    pos = m['block_order'].index(BLOQUE_KACHING)
    del m['blocks'][BLOQUE_KACHING]
    m['block_order'][pos] = 'custom_liquid_bbk'
    m['blocks']['custom_liquid_bbk'] = {'type': 'custom_liquid', 'settings': {'custom_liquid': "{% render 'bb-bundles', product: product %}"}}
    snip = io.open(SNIPPET, encoding='utf-8').read()
    claves = ['snippets/bb-bundles.liquid', 'templates/product.%s.json' % SUFIJO]
    print('plantilla: bloque Kaching (posición %d) → custom_liquid con bb-bundles' % pos)
    if SECO:
        return
    _vs.asset(shop, tok, claves[0], snip)
    _vs.asset(shop, tok, claves[1], json.dumps(t, ensure_ascii=False))
    print('subidos', claves, 'al tema', TEMA)


def main():
    shop, tok = _vs.token()
    of = lee(OFERTA); ids = lee(IDS, {})
    todo = '--todo' in sys.argv
    if todo or '--producto' in sys.argv: producto(shop, tok, of, ids)
    if todo or '--descuentos' in sys.argv: descuentos(shop, tok, of, ids)
    if todo or '--regalos' in sys.argv: regalos(shop, tok, of, ids)
    if todo or '--precios' in sys.argv: precios(shop, tok, of, ids)
    if todo or '--oferta' in sys.argv: oferta(shop, tok, of, ids)
    if todo or '--tema' in sys.argv: tema(shop, tok, of, ids)
    if ids.get('product_id'):
        print('https://ejemplo.com' % HANDLE)


if __name__ == '__main__':
    main()
