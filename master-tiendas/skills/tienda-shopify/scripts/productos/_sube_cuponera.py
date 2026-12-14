# -*- coding: utf-8 -*-
"""Crea la «Cuponera del Buen Ver» como PRODUCTO en Shopify, calcado del ebook de la rutina.

EL MOLDE ES «Rutina de Cuidado Ocular» (id 12345678901234), que el usuario creo a mano:
  ACTIVE · sin envio · no gravable · inventario CONTINUE · precio base USD 18 ·
  precio FIJO en la lista CHILE de CLP 18.000 · publicado en Online Store, POS y Shop ·
  una sola imagen (la portada). Aqui se replica eso mismo con vendor Marca4.

PASOS
  1. sube el PDF y la portada al CDN (stagedUploadsCreate -> POST -> fileCreate, via
     `_sube_regalos.sube`), y guarda las URLs en `_urls.json` con clave «CUPONERA».
  2. productCreate con la portada como media.
  3. productVariantsBulkUpdate: precio 18, taxable false, requiresShipping false.
  4. publishablePublish en las tres publicaciones.
  5. priceListFixedPricesAdd: CLP 18.000 en la lista CHILE.
  6. relee el producto y lo imprime: la verificacion es contra la tienda, no contra la
     salida de cada mutacion.
Resumible: si ya existe un producto con el handle, no crea otro.
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from _sube_regalos import gql, sube, token   # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(RAIZ, 'assets', 'regalos_vp')
PDF = os.path.join(REG, 'VP_cuponera_buen_ver.pdf')
PORTADA = os.path.join(REG, 'VP_cuponera_portada.png')
URLS = os.path.join(REG, '_urls.json')

HANDLE = 'cuponera-del-buen-ver'
TITULO = 'Cuponera del Buen Ver'
PRECIO_USD = '18'
PRECIO_CLP = '18000'
LISTA_CHILE = 'gid://shopify/PriceList/1234567890'  # MARCA: shopify.markets[pais].price_list (clave nueva)
PUBLICACIONES = ['gid://shopify/Publication/1234567890',   # Online Store
                 'gid://shopify/Publication/1234567890',   # Point of Sale
                 'gid://shopify/Publication/1234567890']   # Shop

DESCRIPCION = (
    '<p>Ebook-regalo de Marca4 con <strong>45 cupones y beneficios reales en Chile</strong>, '
    'agrupados en cinco capítulos: ópticas y oftalmólogos, farmacias, supermercado y casa, '
    'moverse y viajar, y salir y beneficios del Estado. Cada cupón indica qué ganas, la '
    'condición, cómo se cobra y la fecha en que fue verificado. Formato PDF, 32 páginas.</p>'
)


def main():
    shop, tok = token()
    urls = json.load(io.open(URLS, encoding='utf-8')) if os.path.exists(URLS) else {}

    # 1 · ficheros al CDN (solo si no estan ya)
    for clave, ruta in (('CUPONERA (pdf)', PDF), ('CUPONERA · portada', PORTADA)):
        if clave not in urls:
            urls[clave] = sube(shop, tok, ruta)
            io.open(URLS, 'w', encoding='utf-8').write(
                json.dumps(urls, ensure_ascii=False, indent=1))
        print('  %-20s %s' % (clave, urls[clave]))

    # 2 · producto (resumible por handle)
    d = gql(shop, tok, 'query($q:String){ products(first:1, query:$q){ nodes{ id } } }',
            {'q': 'handle:' + HANDLE})
    nodos = d['products']['nodes']
    if nodos:
        pid = nodos[0]['id']
        print('  producto ya existia:', pid)
    else:
        d = gql(shop, tok, """
          mutation($product:ProductCreateInput!, $media:[CreateMediaInput!]){
            productCreate(product:$product, media:$media){
              product{ id } userErrors{ field message } } }""",
                {'product': {'title': TITULO, 'handle': HANDLE, 'vendor': 'Marca4',
                             'status': 'ACTIVE', 'descriptionHtml': DESCRIPCION,
                             'productType': 'Ebook', 'tags': ['ebook', 'regalo', 'cl']},
                 'media': [{'originalSource': urls['CUPONERA · portada'],
                            'mediaContentType': 'IMAGE', 'alt': TITULO}]})
        err = d['productCreate']['userErrors']
        if err:
            raise RuntimeError(json.dumps(err, ensure_ascii=False))
        pid = d['productCreate']['product']['id']
        print('  producto creado:', pid)

    # 3 · variante: precio, sin envio, no gravable
    d = gql(shop, tok, 'query($id:ID!){ product(id:$id){ variants(first:1){ nodes{ id } } } }',
            {'id': pid})
    vid = d['product']['variants']['nodes'][0]['id']
    d = gql(shop, tok, """
      mutation($pid:ID!, $v:[ProductVariantsBulkInput!]!){
        productVariantsBulkUpdate(productId:$pid, variants:$v){
          userErrors{ field message } } }""",
            {'pid': pid, 'v': [{'id': vid, 'price': PRECIO_USD, 'taxable': False,
                                'inventoryPolicy': 'CONTINUE',
                                'inventoryItem': {'requiresShipping': False, 'tracked': True}}]})
    err = d['productVariantsBulkUpdate']['userErrors']
    if err:
        raise RuntimeError(json.dumps(err, ensure_ascii=False))

    # 4 · publicar en los tres canales
    d = gql(shop, tok, """
      mutation($id:ID!, $input:[PublicationInput!]!){
        publishablePublish(id:$id, input:$input){ userErrors{ field message } } }""",
            {'id': pid, 'input': [{'publicationId': p} for p in PUBLICACIONES]})
    err = d['publishablePublish']['userErrors']
    if err:
        raise RuntimeError(json.dumps(err, ensure_ascii=False))

    # 5 · precio fijo en Chile
    d = gql(shop, tok, """
      mutation($id:ID!, $prices:[PriceListPriceInput!]!){
        priceListFixedPricesAdd(priceListId:$id, prices:$prices){
          userErrors{ field message } } }""",
            {'id': LISTA_CHILE,
             'prices': [{'variantId': vid,
                         'price': {'amount': PRECIO_CLP, 'currencyCode': 'CLP'}}]})
    err = d['priceListFixedPricesAdd']['userErrors']
    if err:
        raise RuntimeError(json.dumps(err, ensure_ascii=False))

    # 6 · verificacion contra la tienda
    d = gql(shop, tok, """
      query($id:ID!){ product(id:$id){ id title handle status vendor onlineStoreUrl
        resourcePublicationsV2(first:5){ nodes{ publication{ name } isPublished } }
        media(first:2){ nodes{ ... on MediaImage{ image{ url } } } }
        variants(first:1){ nodes{ id price taxable inventoryItem{ requiresShipping }
          contextualPricing(context:{country:CL}){ price{ amount currencyCode } } } } } }""",
            {'id': pid})
    p = d['product']
    v = p['variants']['nodes'][0]
    print('\n  VERIFICADO EN LA TIENDA')
    print('  %s · %s · %s · vendor %s' % (p['title'], p['handle'], p['status'], p['vendor']))
    print('  url:', p['onlineStoreUrl'])
    print('  canales:', ', '.join('%s=%s' % (n['publication']['name'], n['isPublished'])
                                  for n in p['resourcePublicationsV2']['nodes']))
    print('  imagen:', p['media']['nodes'][0]['image']['url'] if p['media']['nodes'] else 'NINGUNA')
    print('  variante %s · base USD %s · envio=%s · gravable=%s' % (
        v['id'], v['price'], v['inventoryItem']['requiresShipping'], v['taxable']))
    print('  Chile: %s %s' % (v['contextualPricing']['price']['amount'],
                              v['contextualPricing']['price']['currencyCode']))
    urls['CUPONERA · producto'] = pid
    io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
