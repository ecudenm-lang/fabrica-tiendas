# -*- coding: utf-8 -*-
"""Sube las imágenes del correo «nuevo envase» a Archivos de Shopify (Marca2 CL) y guarda las URL del CDN en urls.json."""
import sys, os, io, json, time, mimetypes, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl
AQUI = os.path.dirname(os.path.abspath(__file__))
shop, tok = _cl.token()
ARCH = {'IMG_HERO': 'hero_nuevo_envase.jpg', 'IMG_R1': 'ritual1.jpg', 'IMG_R2': 'ritual2.jpg', 'IMG_LOGO_VERDE': 'logo_verde.png', 'IMG_LOGO_BLANCO': 'logo_blanco.png'}
urls = json.load(io.open(os.path.join(AQUI, 'urls.json'), encoding='utf-8')) if os.path.exists(os.path.join(AQUI, 'urls.json')) else {}


def sube(ruta):
    nombre = 'email-nuevo-envase-' + os.path.basename(ruta); datos = open(ruta, 'rb').read(); mime = mimetypes.guess_type(ruta)[0]
    st = _cl.gql(shop, tok, 'mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}',
                 {'i': [{'filename': nombre, 'mimeType': mime, 'resource': 'IMAGE', 'httpMethod': 'POST', 'fileSize': str(len(datos))}]})
    tg = st['data']['stagedUploadsCreate']['stagedTargets'][0]
    lim = '----vt%d' % int(time.time() * 1000); cuerpo = b''
    for p in tg['parameters']:
        cuerpo += ('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (lim, p['name'], p['value'])).encode()
    cuerpo += ('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: %s\r\n\r\n' % (lim, nombre, mime)).encode() + datos + ('\r\n--%s--\r\n' % lim).encode()
    urllib.request.urlopen(urllib.request.Request(tg['url'], data=cuerpo, headers={'Content-Type': 'multipart/form-data; boundary=' + lim}), timeout=120)
    r = _cl.gql(shop, tok, 'mutation($f:[FileCreateInput!]!){fileCreate(files:$f){files{id fileStatus} userErrors{message}}}',
                {'f': [{'originalSource': tg['resourceUrl'], 'contentType': 'IMAGE', 'alt': nombre}]})
    e = r['data']['fileCreate']['userErrors']; assert not e, e
    fid = r['data']['fileCreate']['files'][0]['id']
    for _ in range(40):
        q = _cl.gql(shop, tok, '{node(id:"%s"){... on MediaImage{fileStatus image{url}}}}' % fid)['data']['node']
        if q['fileStatus'] == 'READY' and q.get('image'): return fid, q['image']['url']
        time.sleep(3)
    raise SystemExit('no quedó READY: ' + nombre)


for k, f in ARCH.items():
    if k in urls: print('ya estaba', k); continue
    fid, u = sube(os.path.join(AQUI, f)); urls[k] = u; urls[k + '_id'] = fid; print(k, u[:100])
    json.dump(urls, io.open(os.path.join(AQUI, 'urls.json'), 'w', encoding='utf-8'), indent=1)
