# -*- coding: utf-8 -*-
"""Crea en ClickUp (Workflow Creativo MARCA2 CHILE) la madre + una subtarea por imagen de los BATCH #220-#223
(estáticas Cyber que bajó el usuario el 05-oct, sin tarjeta), con la imagen adjunta en su subtarea y el copy en la
madre. Token de El usuario. Quedan en «launch ad» y guarda los ids en `_PLAN_RT.json` (`_clickup`); después
`_clickup_lanzado.py` comenta los ids de Meta y las pasa a «testeando». Resumible."""
import io, json, mimetypes, os, re, sys, uuid, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.abspath(__file__))
TOK = os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía de motor-creativos-dtc\\.env (token de Usuario)
LISTA = '123456789012'
RUTA_PLAN = os.path.join(RAIZ, '_PLAN_RT.json')
PLAN = json.load(io.open(RUTA_PLAN, encoding='utf-8'))
CARDS = os.path.join(RAIZ, '_CARDS.json')
cards = json.load(io.open(CARDS, encoding='utf-8')) if os.path.exists(CARDS) else {}


def api(m, r, c=None):
    req = urllib.request.Request('https://api.clickup.com/api/v2/' + r, method=m, data=json.dumps(c).encode('utf-8') if c is not None else None,
                                 headers={'Authorization': TOK, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read() or b'{}')


def adjunta(tarea, ruta):
    b = uuid.uuid4().hex
    nombre = os.path.basename(ruta)
    cuerpo = (('--%s\r\nContent-Disposition: form-data; name="attachment"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
               % (b, nombre, mimetypes.guess_type(nombre)[0] or 'image/jpeg')).encode('utf-8')
              + io.open(ruta, 'rb').read() + ('\r\n--%s--\r\n' % b).encode())
    req = urllib.request.Request('https://api.clickup.com/api/v2/task/%s/attachment' % tarea, data=cuerpo, method='POST',
                                 headers={'Authorization': TOK, 'Content-Type': 'multipart/form-data; boundary=' + b})
    urllib.request.urlopen(req, timeout=120).read()


def guarda():
    io.open(CARDS, 'w', encoding='utf-8').write(json.dumps(cards, ensure_ascii=False, indent=1))


for a in PLAN['adsets']:
    n = a['batch']
    c = cards.setdefault(str(n), {'subs': {}})
    angulo = a['adset'].split('| ', 1)[1]
    if not c.get('madre'):
        nombre = 'BATCH #%d · CYBER | %s | %s | ESTÁTICAS 4:5 · META' % (n, a['nivel'].upper(), angulo.replace('Cyber: ', '').upper())
        desc = ['### Archivos',
                '*   Estáticas 4:5 (1080×1350) que bajó el equipo el 05-10 (sin tarjeta previa). Cada imagen va adjunta en su subtarea.',
                '',
                '* * *',
                '',
                '**Producto:** Gotas Marca2 (drenaje linfático) · **Campaña:** Cyber Marca2 · **Nivel:** %s' % a['nivel'],
                '**Ángulo:** %s' % angulo,
                '',
                '## Meta (ADC12 act\\_1042787283901823)',
                '*   **CBO:** RT | Linfático - Most Aware (regla: todo lo Cyber a RT) · un adset · público %s' % ('mujeres' if a.get('generos') == [2] else 'abierto'),
                '*   **Destino:** PDP nueva `ejemplo.com/products/marca2-pdp-nueva` (CTA Comprar) · página Marca2 + IG',
                '*   Nombre del anuncio = nombre del archivo.',
                '',
                '**Copy (2 textos + 2 títulos)**']
        desc += ['*   %s' % t for t in a['bodies']]
        desc.append('*   Títulos: %s' % ' · '.join('«%s»' % t for t in a['titles']))
        d = api('POST', 'list/%s/task' % LISTA, {'name': nombre, 'markdown_description': '\n'.join(desc), 'status': 'launch ad'})
        c['madre'] = d['id']; c['url'] = d.get('url'); guarda()
        print('madre #%d %s %s' % (n, d['id'], d.get('url')), flush=True)
    for i, ad in enumerate(a['ads'], 1):
        arch = os.path.basename(ad['img'])
        if arch in c['subs']:
            continue
        d = api('POST', 'list/%s/task' % LISTA, {'name': 'E%d BATCH #%d · %s' % (i, n, arch), 'parent': c['madre'], 'status': 'launch ad',
                                               'markdown_description': 'Imagen adjunta: `%s` (4:5).' % arch})
        adjunta(d['id'], os.path.join(RAIZ, ad['img']))
        c['subs'][arch] = d['id']; guarda()
        print('   sub E%d %s %s' % (i, d['id'], arch), flush=True)
    PLAN['_clickup'][str(n)] = c['madre']
io.open(RUTA_PLAN, 'w', encoding='utf-8').write(json.dumps(PLAN, ensure_ascii=False, indent=1))
print('listo')
