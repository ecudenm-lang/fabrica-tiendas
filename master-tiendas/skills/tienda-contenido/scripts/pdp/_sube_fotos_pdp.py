# -*- coding: utf-8 -*-
"""Sube las fotos nuevas a Shopify y las engancha en la PDP.

QUE SUSTITUYE
  · 13 `bz_ugc_uk_*` — el carrusel eran senores britanicos con el pouch de AJO.
  · `presion_alta.png` — una mujer con un TENSIOMETRO, en la seccion del dolor.
  · `bz_ico_gmo/gluten/aditivos` — sellos de un suplemento oral en el ticker.
  · `bz_cmp_pouch_v3.png` — el pouch de ajo en la tabla comparativa.
  · 3 avatares de resena, recortados de los propios UGC para que la cara del testimonio
    sea la misma persona que sale en el carrusel.

LA SUBIDA
  Tres pasos de GraphQL —`stagedUploadsCreate`, POST del binario, `fileCreate`— porque
  `files` no acepta un fichero por REST. Y hay que esperar a `fileStatus: READY` antes de
  poder referenciar la imagen: recien subida todavia no tiene `image.url`.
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

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMA = 123456789012
API = '2025-01'
PDP = 'templates/product.marca4.json'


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
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if 'errors' in r:
        raise RuntimeError(json.dumps(r['errors'])[:300])
    return r['data']


def asset(shop, tok, key, valor=None):
    base = 'https://%s/admin/api/%s/themes/%s/assets.json' % (shop, API, TEMA)
    if valor is None:
        req = urllib.request.Request(base + '?asset[key]=' + urllib.parse.quote(key),
                                     headers={'X-Shopify-Access-Token': tok})
        return json.loads(urllib.request.urlopen(req, timeout=90).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:300]))
        raise


def optimiza(ruta, ancho=1400, q=86):
    im = Image.open(ruta).convert('RGB')
    if im.size[0] > ancho:
        im = im.resize((ancho, int(im.size[1] * ancho / im.size[0])), Image.LANCZOS)
    tmp = os.path.join(RAIZ, 'assets', '_subir')
    os.makedirs(tmp, exist_ok=True)
    salida = os.path.join(tmp, os.path.splitext(os.path.basename(ruta))[0] + '.jpg')
    im.save(salida, 'JPEG', quality=q, optimize=True, progressive=True)
    return salida


def sube(shop, tok, ruta):
    nombre = '%s-%s' % (uuid.uuid4().hex[:6], os.path.basename(ruta))
    tam = os.path.getsize(ruta)
    tipo = 'image/png' if ruta.lower().endswith('.png') else 'image/jpeg'
    d = gql(shop, tok, """
      mutation($input:[StagedUploadInput!]!){ stagedUploadsCreate(input:$input){
        stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }""",
            {'input': [{'filename': nombre, 'mimeType': tipo, 'resource': 'FILE',
                        'httpMethod': 'POST', 'fileSize': str(tam)}]})
    t = d['stagedUploadsCreate']['stagedTargets'][0]
    linea = '--x'
    cuerpo = io.BytesIO()
    for p in t['parameters']:
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (linea, p['name'], p['value'])).encode('utf-8'))
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\n'
                  'Content-Type: %s\r\n\r\n' % (linea, nombre, tipo)).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read())
    cuerpo.write(('\r\n--%s--\r\n' % linea).encode('utf-8'))
    urllib.request.urlopen(urllib.request.Request(
        t['url'], data=cuerpo.getvalue(),
        headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea}), timeout=180)

    d = gql(shop, tok, """
      mutation($files:[FileCreateInput!]!){ fileCreate(files:$files){
        files{ id } userErrors{ message } } }""",
            {'files': [{'originalSource': t['resourceUrl'], 'contentType': 'IMAGE',
                        'alt': 'Marca4'}]})
    fid = d['fileCreate']['files'][0]['id']
    for _ in range(40):
        time.sleep(2)
        q = gql(shop, tok, 'query($id:ID!){ node(id:$id){ ... on MediaImage { fileStatus '
                           'image{ url } } } }', {'id': fid})['node']
        if q and q.get('fileStatus') == 'READY' and q.get('image'):
            return q['image']['url'].split('?')[0].split('/')[-1]
    return None


def avatares():
    """Recorta tres caras de los propios UGC: el testimonio y el carrusel deben ser la
    misma persona, si no la prueba social se lee como un banco de imagenes."""
    salida = []
    for src, caja in [('ugc_02', (0.30, 0.05, 0.75, 0.45)),
                      ('ugc_08', (0.28, 0.06, 0.72, 0.44)),
                      ('ugc_13', (0.22, 0.10, 0.70, 0.52))]:
        f = os.path.join(RAIZ, 'assets', 'ugc', src + '.png')
        im = Image.open(f).convert('RGB')
        w, h = im.size
        c = im.crop((int(w * caja[0]), int(h * caja[1]), int(w * caja[2]), int(h * caja[3])))
        lado = min(c.size)
        c = c.crop(((c.size[0] - lado) // 2, 0, (c.size[0] + lado) // 2, lado))
        c = c.resize((300, 300), Image.LANCZOS)
        dst = os.path.join(RAIZ, 'assets', '_subir', 'avatar_%s.jpg' % src)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        c.save(dst, 'JPEG', quality=88)
        salida.append(dst)
    return salida


def main():
    shop, tok = token()
    A = os.path.join(RAIZ, 'assets')

    piezas = []
    for i in range(1, 14):
        piezas.append(('ugc_%02d' % i, os.path.join(A, 'ugc', 'ugc_%02d.png' % i)))
    piezas.append(('dolor', os.path.join(A, 'escenas', 'dolor_letra_chica.png')))
    piezas.append(('uso', os.path.join(A, 'escenas', 'uso_parpado.png')))
    for ico in ['esteroides', 'parabenos', 'conservantes', 'lentes', 'topico']:
        piezas.append(('ico_' + ico, os.path.join(A, 'escenas', 'ico_%s.png' % ico)))
    piezas.append(('pack', os.path.join(A, 'mockup_mx', 'MX_duo.png')))

    subidos = {}
    for nombre, ruta in piezas:
        if not os.path.exists(ruta):
            print('  falta', nombre)
            continue
        opt = optimiza(ruta) if not nombre.startswith('ico_') else ruta
        try:
            subidos[nombre] = sube(shop, tok, opt)
            print('  %-14s %s' % (nombre, subidos[nombre]))
        except Exception as e:
            print('  %-14s FALLO %s' % (nombre, str(e)[:60]))

    for i, f in enumerate(avatares(), 1):
        try:
            subidos['avatar_%d' % i] = sube(shop, tok, f)
            print('  %-14s %s' % ('avatar_%d' % i, subidos['avatar_%d' % i]))
        except Exception as e:
            print('  avatar_%d FALLO %s' % (i, str(e)[:60]))

    io.open(os.path.join(RAIZ, 'backup_tema', '_subidos.json'), 'w',
            encoding='utf-8').write(json.dumps(subidos, ensure_ascii=False, indent=1))

    # ── engancharlas en la plantilla ──────────────────────────────────────────
    d = json.loads(asset(shop, tok, PDP))
    S = d['sections']
    n = 0

    tk = S['image_ticker_7AC3nb']
    orden = tk.get('block_order') or list(tk.get('blocks', {}).keys())
    for i, k in enumerate(orden):
        b = tk['blocks'].get(k)
        if not b or 'image' not in (b.get('settings') or {}):
            continue
        clave = 'ugc_%02d' % ((i % 13) + 1)
        if clave in subidos:
            b['settings']['image'] = 'shopify://shop_images/%s' % subidos[clave]
            n += 1

    if 'dolor' in subidos:
        S['problem_statement_i3YVfn']['settings']['image'] = \
            'shopify://shop_images/%s' % subidos['dolor']
        n += 1
    if 'uso' in subidos and 'image' in (S['solution_statement_7xTijR'].get('settings') or {}):
        S['solution_statement_7xTijR']['settings']['image'] = \
            'shopify://shop_images/%s' % subidos['uso']
        n += 1
    if 'pack' in subidos and 'own_image' in S['comparison_table_PgpHDR']['settings']:
        S['comparison_table_PgpHDR']['settings']['own_image'] = \
            'shopify://shop_images/%s' % subidos['pack']
        n += 1

    ht = S['horizontal_ticker_bxP9Px']
    icos = ['ico_esteroides', 'ico_parabenos', 'ico_conservantes']
    for i, k in enumerate(ht.get('block_order') or list(ht.get('blocks', {}).keys())):
        b = ht['blocks'].get(k)
        if b and 'icon_url' in (b.get('settings') or {}) and i < len(icos):
            if icos[i] in subidos:
                b['settings']['icon_url'] = (
                    'https://cdn.shopify.com/s/files/TIENDA/archivo'
                    % subidos[icos[i]])
                n += 1

    rc = S['reviews_carousel_6mdY9K']
    for i, k in enumerate(rc.get('block_order') or list(rc.get('blocks', {}).keys())):
        b = rc['blocks'].get(k)
        if b and 'avatar' in (b.get('settings') or {}):
            clave = 'avatar_%d' % (i + 1)
            if clave in subidos:
                b['settings']['avatar'] = 'shopify://shop_images/%s' % subidos[clave]
                n += 1

    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(crudo)
    asset(shop, tok, PDP, crudo)
    print()
    print('%d imagenes enganchadas en la PDP' % n)


if __name__ == '__main__':
    main()
