# -*- coding: utf-8 -*-
"""Sube a Shopify Files lo de assets/gen (+ lo neutro de assets/ajenos) y guarda assets/_urls.json.

  python _sube_imagenes.py [id ...]     (sin ids = todo lo que falte)   --forzar resube

Cada PNG se pasa a JPG (calidad 86, lado mayor 1600) con nombre `marca2-ar-<id>.jpg`; ese nombre
es tambien el de `shopify://shop_images/<nombre>` para los image_picker del tema.
Resumible: _urls.json se escribe tras cada archivo.
"""
import io, json, os, sys, time, mimetypes, urllib.request, uuid
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import _ar
from PIL import Image

GEN = os.path.join(RAIZ, 'assets', 'gen'); AJ = os.path.join(RAIZ, 'assets', 'ajenos')
TMP = os.path.join(RAIZ, 'assets', '_subida'); FU = os.path.join(RAIZ, 'assets', '_urls.json')
NEUTROS = {'bg_hojas': 'hf0302.jpg', 'timeline_sofa': 'timeline.webp', 'flujo_video': 'flujo.mp4', 'adv_hero_video': 'hero_propio.mp4'}

STAGED = '''mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}'''
CREATE = '''mutation($f:[FileCreateInput!]!){fileCreate(files:$f){files{id fileStatus} userErrors{field message}}}'''
NODE = '''query($id:ID!){node(id:$id){... on MediaImage{fileStatus image{url}} ... on Video{fileStatus sources{url mimeType height}} ... on GenericFile{fileStatus url}}}'''


def multipart(campos, nombre, datos, mime):
    b = uuid.uuid4().hex; out = []
    for k, v in campos:
        out.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, k, v)).encode())
    out.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: %s\r\n\r\n' % (b, nombre, mime)).encode())
    out.append(datos); out.append(('\r\n--%s--\r\n' % b).encode())
    return b''.join(out), 'multipart/form-data; boundary=' + b


def sube(shop, tok, ruta, nombre):
    datos = open(ruta, 'rb').read(); mime = mimetypes.guess_type(nombre)[0] or 'application/octet-stream'
    video = mime.startswith('video')
    r = _ar.gql(shop, tok, STAGED, {'i': [{'filename': nombre, 'mimeType': mime, 'httpMethod': 'POST',
                'resource': 'VIDEO' if video else 'IMAGE', 'fileSize': str(len(datos))}]})
    t = r['data']['stagedUploadsCreate']
    if t['userErrors']: raise SystemExit(t['userErrors'])
    t = t['stagedTargets'][0]
    cuerpo, ct = multipart([(p['name'], p['value']) for p in t['parameters']], nombre, datos, mime)
    urllib.request.urlopen(urllib.request.Request(t['url'], data=cuerpo, headers={'Content-Type': ct}), timeout=300).read()
    r = _ar.gql(shop, tok, CREATE, {'f': [{'originalSource': t['resourceUrl'], 'contentType': 'VIDEO' if video else 'IMAGE', 'filename': nombre}]})
    c = r['data']['fileCreate']
    if c['userErrors']: raise SystemExit(c['userErrors'])
    fid = c['files'][0]['id']
    for _ in range(60):
        time.sleep(2)
        n = _ar.gql(shop, tok, NODE, {'id': fid})['data']['node']
        if n.get('fileStatus') == 'READY':
            if n.get('image'): return n['image']['url']
            if n.get('sources'):
                s = sorted([x for x in n['sources'] if x['mimeType'] == 'video/mp4'], key=lambda x: x['height'])
                return s[0]['url'] if s else n['sources'][0]['url']
            return n.get('url')
        if n.get('fileStatus') == 'FAILED': raise SystemExit('FAILED ' + nombre)
    raise SystemExit('timeout ' + nombre)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; forzar = '--forzar' in sys.argv
    urls = json.load(io.open(FU, encoding='utf-8')) if os.path.exists(FU) else {}
    os.makedirs(TMP, exist_ok=True)
    cola = []
    for f in sorted(os.listdir(GEN)) if os.path.isdir(GEN) else []:
        if f.lower().endswith('.png') and not f.startswith('_'):
            cola.append((f[:-4], os.path.join(GEN, f)))
    cola += [(k, os.path.join(AJ, v)) for k, v in NEUTROS.items()]
    PNGS = os.path.join(RAIZ, 'assets', 'png')
    if os.path.isdir(PNGS):
        cola += [(f[:-4], os.path.join(PNGS, f)) for f in sorted(os.listdir(PNGS)) if f.lower().endswith('.png')]
    shop, tok = _ar.token()
    for i, ruta in cola:
        if args and i not in args: continue
        if i in urls and not forzar: continue
        if ruta.lower().endswith('.mp4'):
            nombre, salida = 'marca2-ar-%s.mp4' % i.replace('_', '-'), ruta
        elif i.endswith('_png'):
            im = Image.open(ruta).convert('RGBA'); im.thumbnail((1200, 1200))
            nombre = 'marca2-ar-%s.png' % i.replace('_', '-'); salida = os.path.join(TMP, nombre); im.save(salida, optimize=True)
        else:
            im = Image.open(ruta).convert('RGB'); im.thumbnail((1600, 1600))
            nombre = 'marca2-ar-%s.jpg' % i.replace('_', '-'); salida = os.path.join(TMP, nombre)
            im.save(salida, quality=86, optimize=True, progressive=True)
        u = sube(shop, tok, salida, nombre); urls[i] = u
        io.open(FU, 'w', encoding='utf-8').write(json.dumps(urls, ensure_ascii=False, indent=1))
        print(i, '->', u)
    print(len(urls), 'urls en', FU)


if __name__ == '__main__':
    main()
