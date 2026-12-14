# -*- coding: utf-8 -*-
"""Crea en ClickUp (Workflow Creativo MARCA2 CHILE) madre + subtarea V1 de los BATCH #224-#226: pizarras animadas de
Marca2 Chile hechas por Claude el 05-oct (Remotion, guiones en D:\\videos\\VT_GUIONES_PIZARRA_OCT\\), con el video
adjunto en la madre. Token de El usuario. Quedan en «launch ad»; al lanzar, `_clickup_lanzado.py B224 B225 B226`
comenta los ids y las pasa a testeando. Resumible (_cards\\_224.json)."""
import io, json, mimetypes, os, re, sys, uuid, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.abspath(__file__))
TOK = os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía de motor-creativos-dtc\\.env (token de Usuario)
LISTA = '123456789012'
GUION = io.open(r'D:\videos\VT_GUIONES_PIZARRA_OCT\GUIONES_PIZARRA_CL_MARCA1.md', encoding='utf-8').read()
PLAN_P = os.path.join(RAIZ, '_PLAN_VIDEOS.json')
PLAN = json.load(io.open(PLAN_P, encoding='utf-8'))
CARDS = os.path.join(RAIZ, '_cards', '_224.json')
cards = json.load(io.open(CARDS, encoding='utf-8')) if os.path.exists(CARDS) else {}
B = {224: ('CL-1', 'LA GUATA DE LAS CUATRO DE LA TARDE', 'abdomen', '1:24'),
     225: ('CL-2', 'LA CARA DE LA MAÑANA', 'cara y papada', '1:23'),
     226: ('CL-3', 'LA RED SIN BOMBA', 'piernas y tobillos (adaptación de la pizarra argentina)', '1:35')}


def api(m, r, c=None):
    req = urllib.request.Request('https://api.clickup.com/api/v2/' + r, method=m, data=json.dumps(c).encode('utf-8') if c is not None else None,
                                 headers={'Authorization': TOK, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read() or b'{}')


def adjunta(tarea, ruta, nombre):
    b = uuid.uuid4().hex
    cuerpo = (('--%s\r\nContent-Disposition: form-data; name="attachment"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
               % (b, nombre, mimetypes.guess_type(nombre)[0] or 'video/mp4')).encode('utf-8')
              + io.open(ruta, 'rb').read() + ('\r\n--%s--\r\n' % b).encode())
    req = urllib.request.Request('https://api.clickup.com/api/v2/task/%s/attachment' % tarea, data=cuerpo, method='POST',
                                 headers={'Authorization': TOK, 'Content-Type': 'multipart/form-data; boundary=' + b})
    urllib.request.urlopen(req, timeout=600).read()


def seccion(cod):
    m = re.search(r'### %s .*?(?=\n### |\n## |\Z)' % re.escape(cod), GUION, re.S)
    return m.group(0).strip() if m else ''


for n, (cod, titulo, zona, dur) in B.items():
    a = next(x for x in PLAN['adsets'] if x['batch'] == n)
    ad = a['ads'][0]
    c = cards.setdefault(str(n), {})
    if not c.get('madre'):
        nombre = 'BATCH #%d · DRENAJE LINFÁTICO | PROBLEM AWARE | %s — PIZARRA ANIMADA (%s) | VIDEO 9:16 %s | META' % (n, titulo, zona, dur)
        desc = ['### Archivo',
                '*   **Final:** `%s` (1080×1920 · %s) — adjunto en esta tarjeta.' % (ad['archivo'], dur),
                '*   Hecho por Claude el 05-10: pizarra animada en Remotion (trazos que se dibujan, mano que sigue la punta, texto manuscrito), voz ElevenLabs Angela (chilena). Proyecto y guiones en `D:\\videos\\VT_GUIONES_PIZARRA_OCT\\`.',
                '', '* * *', '',
                '**Producto:** Gotas Marca2 (drenaje linfático) · **Nivel:** Problem Aware · **Formato:** pizarra animada 9:16 · **Plataforma:** Meta',
                '', '## Guion (%s)' % cod, seccion(cod), '',
                '## Meta (ADC12 act\\_1042787283901823)',
                '*   **CBO:** ONECBO - CORE · un adset · mujeres',
                '*   **Destino:** advertorial OG `ejemplo.com/pages/advertorial-gotas` (CTA Más información) · página Mi Camino al Bienestar + IG',
                '*   Nombre del anuncio = nombre del archivo.', '',
                '**Copy (2 textos + 2 títulos)**'] + ['*   %s' % t for t in a['bodies']] + \
               ['*   Títulos: %s' % ' · '.join('«%s»' % t for t in a['titles'])]
        d = api('POST', 'list/%s/task' % LISTA, {'name': nombre, 'markdown_description': '\n'.join(desc), 'status': 'launch ad'})
        c['madre'] = d['id']; c['url'] = d.get('url')
        io.open(CARDS, 'w', encoding='utf-8').write(json.dumps(cards, ensure_ascii=False, indent=1))
        print('madre #%d %s %s' % (n, d['id'], d.get('url')), flush=True)
    if not c.get('adjunto'):
        adjunta(c['madre'], os.path.join(RAIZ, 'videos', ad['video'] + '.mp4'), ad['archivo'])
        c['adjunto'] = True
        io.open(CARDS, 'w', encoding='utf-8').write(json.dumps(cards, ensure_ascii=False, indent=1))
        print('   video adjunto', flush=True)
    if not c.get('sub'):
        d = api('POST', 'list/%s/task' % LISTA, {'name': 'V1 BATCH #%d - %s (%s · %s)' % (n, titulo.capitalize(), ad['archivo'], dur),
                                               'parent': c['madre'], 'status': 'launch ad',
                                               'markdown_description': 'Archivo final: `%s` (adjunto en la madre).' % ad['archivo']})
        c['sub'] = d['id']
        io.open(CARDS, 'w', encoding='utf-8').write(json.dumps(cards, ensure_ascii=False, indent=1))
        print('   sub', d['id'], flush=True)
    PLAN['_clickup'][str(n)] = c['madre']
io.open(PLAN_P, 'w', encoding='utf-8').write(json.dumps(PLAN, ensure_ascii=False, indent=1))
print('listo')
