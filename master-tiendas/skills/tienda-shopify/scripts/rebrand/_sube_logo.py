# -*- coding: utf-8 -*-
"""Prepara el logo de Marca4 y lo sube a Shopify, y lo pone en la cabecera.

QUE PREPARA
  El generador devuelve el logo sobre blanco opaco y con mucho margen. Aqui se recorta al
  contenido, se pasa el blanco a transparente por umbral y se sacan tres piezas:
    · `marca4_logo.png`        verde sobre transparente — la cabecera
    · `marca4_logo_blanco.png` blanco sobre transparente — pies y fondos oscuros
    · `marca4_favicon.png`     la V sobre un cuadrado verde, para la pestana

  El umbral es 244 y no 255 a proposito: el JPEG del generador deja el blanco sucio, y con
  255 quedaria un halo gris alrededor de cada letra.

COMO SE SUBE
  Shopify no acepta un fichero por REST en `files`. Van tres pasos de GraphQL:
  `stagedUploadsCreate` -> POST del binario a la URL firmada -> `fileCreate`. Y el fichero
  tarda un momento en procesarse, asi que hay que esperar a que tenga `image.url` antes de
  poder referenciarlo.
"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(RAIZ, 'assets', 'logo')
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
API = '2025-01'
VERDE = (14, 83, 72)


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def gql(shop, tok, query, variables=None):
    req = urllib.request.Request(
        'https://%s/admin/api/%s/graphql.json' % (shop, API),
        data=json.dumps({'query': query, 'variables': variables or {}}).encode('utf-8'),
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if 'errors' in r:
        raise RuntimeError(json.dumps(r['errors'])[:400])
    return r['data']


def prepara():
    src = os.path.join(LOGO, 'logo_wordmark.png')
    im = Image.open(src).convert('RGB')

    # recorte al contenido
    gris = im.convert('L')
    caja = gris.point(lambda p: 0 if p > 244 else 255).getbbox()
    m = 24
    im = im.crop((max(0, caja[0] - m), max(0, caja[1] - m),
                  min(im.size[0], caja[2] + m), min(im.size[1], caja[3] + m)))

    # blanco -> transparente.
    # OJO: la primera version calculaba el alfa como 255 - luminancia, y como la letra es
    # VERDE (luminancia ~90, no 0) salia al 63% de opacidad — el logo entero lavado. Lo
    # correcto es un umbral: todo lo que no sea casi blanco es letra y va OPACO, y solo la
    # franja estrecha del borde se suaviza para no dejar diente de sierra.
    gris = im.convert('L')

    def a_alfa(p):
        if p <= 205:
            return 255                      # letra: opaca del todo
        if p >= 246:
            return 0                        # papel: transparente
        return int(255 * (246 - p) / 41.0)  # borde: degradado corto

    alfa = gris.point(a_alfa)
    verde = Image.new('RGBA', im.size, VERDE + (255,))
    verde.putalpha(alfa)
    ancho = 1200
    verde = verde.resize((ancho, int(verde.size[1] * ancho / verde.size[0])), Image.LANCZOS)
    f1 = os.path.join(LOGO, 'marca4_logo.png')
    verde.save(f1)

    blanco = Image.new('RGBA', verde.size, (255, 255, 255, 255))
    blanco.putalpha(verde.getchannel('A'))
    f2 = os.path.join(LOGO, 'marca4_logo_blanco.png')
    blanco.save(f2)

    # Favicon: la V sola. Se localiza buscando la primera columna con tinta y la primera
    # columna vacia despues de ella. Recortar "un ancho aproximado" se llevaba "Vis".
    canal = verde.getchannel('A')
    col = [canal.crop((x, 0, x + 1, verde.size[1])).getbbox() is not None
           for x in range(verde.size[0])]
    ini = col.index(True)
    fin = ini
    while fin < len(col) and col[fin]:
        fin += 1
    lado = 512
    fav = Image.new('RGB', (lado, lado), VERDE)
    v = verde.crop((ini, 0, fin, verde.size[1]))
    v = v.crop(v.getchannel('A').getbbox())
    vb = Image.new('RGBA', v.size, (255, 255, 255, 255))
    vb.putalpha(v.getchannel('A'))
    k = int(lado * 0.56)
    vb = vb.resize((max(1, int(vb.size[0] * k / vb.size[1])), k), Image.LANCZOS)
    fav.paste(vb, ((lado - vb.size[0]) // 2, (lado - vb.size[1]) // 2), vb)
    f3 = os.path.join(LOGO, 'marca4_favicon.png')
    fav.save(f3)

    for f in (f1, f2, f3):
        print('  %-34s %s  %d KB' % (os.path.basename(f), Image.open(f).size,
                                     os.path.getsize(f) // 1024))
    return f1, f2, f3


def sube(shop, tok, ruta):
    nombre = '%s-%s' % (uuid.uuid4().hex[:6], os.path.basename(ruta))
    tam = os.path.getsize(ruta)
    d = gql(shop, tok, """
      mutation($input:[StagedUploadInput!]!){
        stagedUploadsCreate(input:$input){
          stagedTargets{ url resourceUrl parameters{ name value } }
          userErrors{ message } } }""",
            {'input': [{'filename': nombre, 'mimeType': 'image/png',
                        'resource': 'FILE', 'httpMethod': 'POST',
                        'fileSize': str(tam)}]})
    t = d['stagedUploadsCreate']['stagedTargets'][0]

    linea = '--x'
    cuerpo = io.BytesIO()
    for p in t['parameters']:
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (linea, p['name'], p['value'])).encode('utf-8'))
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\n'
                  'Content-Type: image/png\r\n\r\n' % (linea, nombre)).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read())
    cuerpo.write(('\r\n--%s--\r\n' % linea).encode('utf-8'))
    urllib.request.urlopen(urllib.request.Request(
        t['url'], data=cuerpo.getvalue(),
        headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea}), timeout=180)

    d = gql(shop, tok, """
      mutation($files:[FileCreateInput!]!){
        fileCreate(files:$files){ files{ id fileStatus alt } userErrors{ message } } }""",
            {'files': [{'originalSource': t['resourceUrl'], 'contentType': 'IMAGE',
                        'alt': 'Marca4'}]})
    err = d['fileCreate']['userErrors']
    if err:
        raise RuntimeError(json.dumps(err)[:300])
    fid = d['fileCreate']['files'][0]['id']

    # el fichero tarda en procesarse; hasta entonces no tiene url
    for _ in range(30):
        time.sleep(2)
        q = gql(shop, tok,
                'query($id:ID!){ node(id:$id){ ... on MediaImage { fileStatus '
                'image{ url } } } }', {'id': fid})['node']
        if q and q.get('fileStatus') == 'READY' and q.get('image'):
            return fid, q['image']['url']
    return fid, None


def main():
    shop, tok = token()
    print('preparando el logo...')
    f1, f2, f3 = prepara()

    print('subiendo a Shopify...')
    subidos = {}
    for f in (f1, f2, f3):
        fid, url = sube(shop, tok, f)
        subidos[os.path.basename(f)] = (fid, url)
        print('  %-34s %s' % (os.path.basename(f), (url or 'procesando').split('?')[0][-58:]))

    # el ajuste `logo` del tema referencia el fichero por su nombre en shop_images
    url = subidos['marca4_logo.png'][1]
    if url:
        nombre = url.split('?')[0].split('/')[-1]
        base = 'https://%s/admin/api/%s/themes/%s/assets.json' % (shop, API, TEMA)
        req = urllib.request.Request(base + '?asset[key]=config/settings_data.json',
                                     headers={'X-Shopify-Access-Token': tok})
        d = json.loads(urllib.request.urlopen(req, timeout=90).read())['asset']['value']
        cfg = json.loads(d)
        antes = cfg['current'].get('logo')
        cfg['current']['logo'] = 'shopify://shop_images/%s' % nombre
        cfg['current']['logo_width'] = 200
        req = urllib.request.Request(
            base, data=json.dumps({'asset': {
                'key': 'config/settings_data.json',
                'value': json.dumps(cfg, ensure_ascii=False, indent=2)}}).encode('utf-8'),
            method='PUT',
            headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=120)
        print()
        print('cabecera: %s' % antes)
        print('       -> shopify://shop_images/%s  (ancho 200)' % nombre)


if __name__ == '__main__':
    main()
