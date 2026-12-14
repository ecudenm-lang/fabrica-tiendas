# -*- coding: utf-8 -*-
"""Sube a Shopify las piezas de regalo de Marca4 y el PDF del ebook.

QUE SUBE
  · las cinco versiones para Kaching (500x500, sin fondo, misma escala aparente),
  · los originales a resolucion completa, por si hacen falta en otro sitio,
  · el PDF del libro, que es lo que recibe el comprador.

LA SUBIDA
  Tres pasos de GraphQL —`stagedUploadsCreate`, POST del binario, `fileCreate`— porque
  `files` no acepta un fichero por REST. El PDF va con `contentType: FILE`; las imagenes
  con `IMAGE`, que es lo que hace que Shopify les de una URL de CDN con `?width=`.

  Y hay que ESPERAR a `READY`: recien subido un fichero todavia no tiene URL, y devolver
  una lista de URLs a medias es peor que no devolver nada.
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = '2025-01'
SRC = os.path.join(RAIZ, 'assets', 'regalos_vp')


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def gql(shop, tok, q, v=None):
    req = urllib.request.Request(
        'https://%s/admin/api/%s/graphql.json' % (shop, API),
        data=json.dumps({'query': q, 'variables': v or {}}).encode('utf-8'),
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    if 'errors' in r:
        raise RuntimeError(json.dumps(r['errors'])[:300])
    return r['data']


TIPOS = {'.png': ('image/png', 'IMAGE'), '.jpg': ('image/jpeg', 'IMAGE'),
         '.pdf': ('application/pdf', 'FILE')}


def sube(shop, tok, ruta):
    ext = os.path.splitext(ruta)[1].lower()
    mime, contenido = TIPOS.get(ext, ('application/octet-stream', 'FILE'))
    nombre = '%s-%s' % (uuid.uuid4().hex[:6], os.path.basename(ruta))
    tam = os.path.getsize(ruta)

    d = gql(shop, tok, """
      mutation($input:[StagedUploadInput!]!){ stagedUploadsCreate(input:$input){
        stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }""",
            {'input': [{'filename': nombre, 'mimeType': mime, 'resource': 'FILE',
                        'httpMethod': 'POST', 'fileSize': str(tam)}]})
    t = d['stagedUploadsCreate']['stagedTargets'][0]

    linea = '--x'
    cuerpo = io.BytesIO()
    for p in t['parameters']:
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (linea, p['name'], p['value'])).encode('utf-8'))
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\n'
                  'Content-Type: %s\r\n\r\n' % (linea, nombre, mime)).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read())
    cuerpo.write(('\r\n--%s--\r\n' % linea).encode('utf-8'))
    urllib.request.urlopen(urllib.request.Request(
        t['url'], data=cuerpo.getvalue(),
        headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea}), timeout=300)

    d = gql(shop, tok, """
      mutation($files:[FileCreateInput!]!){ fileCreate(files:$files){
        files{ id fileStatus } userErrors{ message } } }""",
            {'files': [{'originalSource': t['resourceUrl'], 'contentType': contenido,
                        'alt': 'Marca4'}]})
    err = d['fileCreate'].get('userErrors')
    if err:
        raise RuntimeError(json.dumps(err)[:200])
    fid = d['fileCreate']['files'][0]['id']

    for _ in range(45):
        time.sleep(2)
        n = gql(shop, tok,
                'query($id:ID!){ node(id:$id){ '
                '  ... on MediaImage { fileStatus image{ url } } '
                '  ... on GenericFile { fileStatus url } } }', {'id': fid})['node']
        if not n or n.get('fileStatus') != 'READY':
            continue
        if n.get('url'):
            return n['url'].split('?')[0]
        if n.get('image'):
            return n['image']['url'].split('?')[0]
    raise RuntimeError('no llego a READY')


def main():
    shop, tok = token()
    K = os.path.join(SRC, 'kaching')
    lote = [
        ('kaching · camión envío gratis', os.path.join(K, 'VP_envio.png')),
        ('kaching · regalo', os.path.join(K, 'VP_regalo.png')),
        ('kaching · giftcard $20', os.path.join(K, 'VP_giftcard.png')),
        ('kaching · giftcard $20.000', os.path.join(K, 'VP_giftcard_clp.png')),
        ('kaching · portada ebook', os.path.join(K, 'VP_ebook_portada.png')),
        ('original · camión', os.path.join(SRC, 'VP_envio_grande.png')),
        ('original · regalo', os.path.join(SRC, 'VP_regalo_grande.png')),
        ('original · giftcard $20', os.path.join(SRC, 'VP_giftcard.png')),
        ('original · giftcard $20.000', os.path.join(SRC, 'VP_giftcard_clp.png')),
        ('original · portada ebook', os.path.join(SRC, 'VP_ebook_portada.png')),
        ('EL LIBRO (pdf)', os.path.join(SRC, 'VP_ebook_rutina_cuidado_ocular.pdf')),
    ]

    salida = {}
    for etiqueta, ruta in lote:
        if not os.path.exists(ruta):
            print('  %-30s FALTA %s' % (etiqueta, os.path.basename(ruta)))
            continue
        try:
            u = sube(shop, tok, ruta)
            salida[etiqueta] = u
            print('  %-30s %s' % (etiqueta, u))
        except Exception as e:
            print('  %-30s FALLO %s' % (etiqueta, str(e)[:90]))

    dst = os.path.join(SRC, '_urls.json')
    io.open(dst, 'w', encoding='utf-8').write(
        json.dumps(salida, ensure_ascii=False, indent=1))
    print('\n%d ficheros arriba · urls en %s' % (len(salida), os.path.relpath(dst, RAIZ)))


if __name__ == '__main__':
    main()
