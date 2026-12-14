# -*- coding: utf-8 -*-
"""Foto principal de las 3 PDP de Marca2 CL: reemplaza el ARCHIVO en su lugar (fileUpdate originalSource), así queda en
la misma posición del producto y en todo lugar que use esa imagen (p. ej. adv-cl-angiologo usa la de gotas-marca2).
  python _fotos.py sin_plazo   → sube fotos_sin_plazo\\ («Envio a todo Chile»)
  python _fotos.py restaura    → vuelve a las originales de backup_20261112_155629\\fotos_originales\\ («Envio en 24/48 HRS»)
"""
import sys, os, time, json, mimetypes, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl
AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = {  # handle: (MediaImage, original, sin plazo)
    'marca2-pdp-nueva': ('gid://shopify/MediaImage/1234567890', 'pdp_nueva_1.webp', 'nuevo_pdp_nueva_1.webp'),
    'gotas-marca2': ('gid://shopify/MediaImage/1234567890', 'gotas_1.webp', 'nuevo_gotas_1.webp'),
    'gotas-marca2-hombre': ('gid://shopify/MediaImage/1234567890', 'hombre_1.jpg', 'nuevo_hombre_1.png'),
}
modo = sys.argv[1]; assert modo in ('sin_plazo', 'restaura')
shop, tok = _cl.token()


def sube(ruta):
    nombre = os.path.basename(ruta); datos = open(ruta, 'rb').read(); mime = mimetypes.guess_type(ruta)[0] or 'image/webp'
    st = _cl.gql(shop, tok, 'mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}',
                 {'i': [{'filename': nombre, 'mimeType': mime, 'resource': 'IMAGE', 'httpMethod': 'POST', 'fileSize': str(len(datos))}]})
    tg = st['data']['stagedUploadsCreate']['stagedTargets'][0]
    lim = '----vt%d' % int(time.time() * 1000); cuerpo = b''
    for p in tg['parameters']:
        cuerpo += ('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (lim, p['name'], p['value'])).encode()
    cuerpo += ('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: %s\r\n\r\n' % (lim, nombre, mime)).encode() + datos + ('\r\n--%s--\r\n' % lim).encode()
    urllib.request.urlopen(urllib.request.Request(tg['url'], data=cuerpo, headers={'Content-Type': 'multipart/form-data; boundary=' + lim}), timeout=120)
    return tg['resourceUrl']


for h, (mid, orig, nuevo) in FOTOS.items():
    ruta = os.path.join(AQUI, 'fotos_sin_plazo', nuevo) if modo == 'sin_plazo' else os.path.join(AQUI, 'backup_20261112_155629', 'fotos_originales', orig)
    r = _cl.gql(shop, tok, 'mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id fileStatus} userErrors{field message code}}}',
                {'f': [{'id': mid, 'originalSource': sube(ruta)}]})
    err = (r.get('data') or {}).get('fileUpdate', {}).get('userErrors') or r.get('errors')
    if err:
        raise SystemExit('%s: %s' % (h, json.dumps(err, ensure_ascii=False)))
    for _ in range(40):
        q = _cl.gql(shop, tok, '{node(id:"%s"){... on MediaImage{fileStatus image{url}}}}' % mid)['data']['node']
        if q['fileStatus'] == 'READY' and q.get('image'):
            break
        time.sleep(3)
    print('%-20s %s · %s' % (h, q['fileStatus'], (q.get('image') or {}).get('url', '')[:110]))
