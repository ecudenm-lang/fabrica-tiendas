# -*- coding: utf-8 -*-
"""Sube a Archivos de Marca1 las imágenes propias de la PDP v3 (img/vt-pdp3-*) y guarda sus URL en _urls.json.
Resumible: lo que ya está en _urls.json no se vuelve a subir."""
import io, json, os, sys, time, uuid, glob, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import _vs

HERE = os.path.dirname(os.path.abspath(__file__))
URLS = os.path.join(HERE, '_urls.json')


def sube(shop, tok, ruta):
    nombre = os.path.basename(ruta)
    mime = 'image/png' if nombre.endswith('.png') else 'image/jpeg'
    d = _vs.gql(shop, tok, '''mutation($in:[StagedUploadInput!]!){ stagedUploadsCreate(input:$in){ stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }''',
                {'in': [{'filename': nombre, 'mimeType': mime, 'httpMethod': 'POST', 'resource': 'FILE', 'fileSize': str(os.path.getsize(ruta))}]})
    t = d['data']['stagedUploadsCreate']['stagedTargets'][0]
    b = uuid.uuid4().hex; p = []
    for q in t['parameters']:
        p.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, q['name'], q['value'])).encode())
    p.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: %s\r\n\r\n' % (b, nombre, mime)).encode())
    p.append(open(ruta, 'rb').read()); p.append(('\r\n--%s--\r\n' % b).encode())
    urllib.request.urlopen(urllib.request.Request(t['url'], data=b''.join(p), method='POST',
                                                  headers={'Content-Type': 'multipart/form-data; boundary=%s' % b}), timeout=300)
    r = _vs.gql(shop, tok, '''mutation($f:[FileCreateInput!]!){ fileCreate(files:$f){ files{ id } userErrors{ message } } }''',
                {'f': [{'originalSource': t['resourceUrl'], 'contentType': 'IMAGE', 'alt': 'Marca1'}]})
    fid = r['data']['fileCreate']['files'][0]['id']
    for _ in range(40):
        q = _vs.gql(shop, tok, 'query($id:ID!){ node(id:$id){ ... on MediaImage { fileStatus image{ url } } } }', {'id': fid})['data']['node']
        if q.get('fileStatus') == 'READY' and q.get('image'):
            return q['image']['url']
        time.sleep(3)
    raise SystemExit('no se procesó ' + nombre)


def main():
    shop, tok = _vs.token()
    urls = json.load(io.open(URLS, encoding='utf-8')) if os.path.exists(URLS) else {}
    for ruta in sorted(glob.glob(os.path.join(HERE, 'img', 'vt-pdp3-*'))):
        clave = os.path.basename(ruta).rsplit('.', 1)[0]
        if clave in urls:
            continue
        urls[clave] = sube(shop, tok, ruta)
        io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, indent=1))
        print('subida', clave, urls[clave][-70:], flush=True)
    print(len(urls), 'imágenes en', URLS)


if __name__ == '__main__':
    main()
