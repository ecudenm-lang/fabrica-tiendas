# -*- coding: utf-8 -*-
"""Sube a Archivos de Marca1 lo que haya en ref/ e img/ (vt-advar-*) y guarda las URL en _urls.json. Resumible.
  python _sube.py [--forzar]"""
import io, json, os, sys, glob
sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import _vs
from _sube_imgs import sube
HERE = os.path.dirname(os.path.abspath(__file__))
URLS = os.path.join(HERE, '_urls.json')


def sube_video(shop, tok, ruta):
    import time, uuid, urllib.request
    nombre = os.path.basename(ruta)
    d = _vs.gql(shop, tok, '''mutation($in:[StagedUploadInput!]!){ stagedUploadsCreate(input:$in){ stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }''',
                {'in': [{'filename': nombre, 'mimeType': 'video/mp4', 'httpMethod': 'POST', 'resource': 'VIDEO', 'fileSize': str(os.path.getsize(ruta))}]})
    t = d['data']['stagedUploadsCreate']['stagedTargets'][0]
    b = uuid.uuid4().hex; p = []
    for q in t['parameters']:
        p.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, q['name'], q['value'])).encode())
    p.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: video/mp4\r\n\r\n' % (b, nombre)).encode())
    p.append(open(ruta, 'rb').read()); p.append(('\r\n--%s--\r\n' % b).encode())
    urllib.request.urlopen(urllib.request.Request(t['url'], data=b''.join(p), method='POST',
                                                  headers={'Content-Type': 'multipart/form-data; boundary=%s' % b}), timeout=300)
    r = _vs.gql(shop, tok, '''mutation($f:[FileCreateInput!]!){ fileCreate(files:$f){ files{ id } userErrors{ message } } }''',
                {'f': [{'originalSource': t['resourceUrl'], 'contentType': 'VIDEO', 'alt': 'Marca1'}]})
    fid = r['data']['fileCreate']['files'][0]['id']
    for _ in range(80):
        q = _vs.gql(shop, tok, 'query($id:ID!){ node(id:$id){ ... on Video { fileStatus sources{ url mimeType height } } } }', {'id': fid})['data']['node']
        mp4 = [s for s in (q.get('sources') or []) if s['mimeType'] == 'video/mp4']
        if q.get('fileStatus') == 'READY' and mp4:
            return sorted(mp4, key=lambda s: s['height'] or 0)[-1]['url']
        time.sleep(5)
    raise SystemExit('no se procesó ' + nombre)


def main():
    shop, tok = _vs.token()
    urls = json.load(io.open(URLS, encoding='utf-8')) if os.path.exists(URLS) else {}
    forzar = '--forzar' in sys.argv
    solo = [a for a in sys.argv[1:] if not a.startswith('--')]
    for ruta in sorted(glob.glob(os.path.join(HERE, 'ref', 'vt-advar-*')) + glob.glob(os.path.join(HERE, 'img', 'vt-advar-*'))):
        clave = os.path.basename(ruta).rsplit('.', 1)[0]
        if solo and clave not in solo:
            continue
        if clave in urls and not forzar:
            continue
        urls[clave] = (sube_video if ruta.endswith('.mp4') else sube)(shop, tok, ruta)
        io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, indent=1))
        print('subida', clave, flush=True)
    print(len(urls), 'en', URLS)


if __name__ == '__main__':
    main()
