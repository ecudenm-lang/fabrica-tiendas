# -*- coding: utf-8 -*-
"""12-nov: Marca2 CHILE — sacar TODO plazo de entrega (24/48 h, horas hábiles, 48-72 h…) porque hay retrasos.
Pedido del usuario: «cambiemos todos, no pongamos ninguna fecha». Queda «Envío gratis a todo Chile», sin plazo.
Toca: (A) el tema PUBLICADO (plantillas JSON parseadas, no regex sobre el JSON crudo; liquid por texto),
(B) el contenido de 3 páginas (adv-cl-angiologo, su copia el-ritual-herbal-…-2, sobre-nosotros),
(C) la foto principal de marca2-pdp-nueva, gotas-marca2 y gotas-marca2-hombre (círculo «Envio en 24/48 HRS» →
«Envio a todo Chile», misma posición con fileUpdate). El checkout (extensión vt-confianza) va aparte con deploy.
No se toca lo de la garantía («te devolvemos la plata en 24 horas») ni las etiquetas «Formato 24h» de los contadores.
  python _quita_plazos.py --seco   → muestra cada cambio, no sube nada
  python _quita_plazos.py          → respalda y publica, y vuelve a escanear
"""
import sys, io, os, re, json, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl

AQUI = os.path.dirname(os.path.abspath(__file__))
SECO = '--seco' in sys.argv
shop, tok = _cl.token()
MAIN = next(t for t in _cl.rest(shop, tok, 'themes.json')['themes'] if t['role'] == 'main')
BK = os.path.join(AQUI, 'backup_%s' % time.strftime('%Y%m%d_%H%M%S'))

NUEVO_FAQ = ('<p>Envío gratis a todo Chile, de Arica a Punta Arenas. Despachamos con seguimiento y te avisamos '
             'por correo cuando sale tu pedido.</p>')
REEMPLAZOS = [  # (regex, reemplazo) en orden; sobre texto ya des-escapado
    (r'¡ENVIO GRATIS X CYBERDAY! Despacho en 24/48H', '¡ENVÍO GRATIS A TODO CHILE!'),
    (r'\s*Despacho en 24/48H', ''),
    (r'^\s*ENVIO GRATIS 24/48H A TODO CHILE', 'ENVÍO GRATIS A TODO CHILE'),
    (r'ENVÍO GRATIS 24/48H A TODO CHILE', 'ENVÍO GRATIS A TODO CHILE'),
    (r'Envío gratis 24/48H en Chile', 'Envío gratis a todo Chile'),
    (r'Env[ií]o 24/48H', 'Envío gratis'),
    (r'envío gratis 24-48 h', 'envío gratis'),
    (r'Envio GRATIS(?:&nbsp;|\s)24/48H', 'Envío GRATIS a todo Chile'),
    (r'^24-48h todo Chile$', 'A todo Chile'),
    (r' \(24-48h en la RM, 48-72h en regiones\)', ''),
    # páginas
    (r'con envío en 24-48 horas', 'con envío gratis a todo Chile'),
    (r'Envío gratis · si compras hoy, tu pedido sale en 24-48 h', 'Envío gratis a todo Chile'),
    (r'Para asegurar el despacho de tu pedido en las próximas 48 h, ', 'Para asegurar tu pedido, '),
    (r'Despacho en 24-48 h a todo Chile', 'Envío gratis a todo Chile'),
    (r'Despachamos en 24 a 48 horas hábiles, con envío gratis a todo Chile\. En Santiago suele llegar en 1 a 2 días; en regiones, en 2 a 4\. ',
     'Despachamos con envío gratis a todo Chile y te avisamos por correo cuando sale tu pedido. '),
    (r'Para asegurar que tu pedido salga dentro de las próximas 48 horas, te recomendamos comprar hoy\.', 'Para asegurar tu pedido, te recomendamos comprar hoy.'),
    (r'Envío gratis 24-48h', 'Envío gratis a todo Chile'),
    (r'Despachamos en 24 a 48 horas a todo el país\.', 'Despachamos a todo el país.'),
]
PLAZO = re.compile(r'24\s*(?:/|-|a)\s*48|48\s*(?:-\s*72|h\b|hrs|horas)|horas h[aá]biles|d[ií]as h[aá]biles|pr[oó]ximas 48', re.I)


def limpia(s, clave=None):
    o = s
    if 'hábiles' in s and '<ul' in s and re.search(r'Preparaci[oó]n est[aá]ndar|Tiempo de entrega', s):
        s = re.sub(r'<p>\s*<strong>\s*Plazo de despacho actualizado\s*</strong>\s*</p>', '', s)
        s = re.sub(r'<ul>(?:(?!</ul>).)*?h[aá]biles(?:(?!</ul>).)*?</ul>', NUEVO_FAQ, s, flags=re.S)
        s = re.sub(r'<p>(?:(?!</p>).)*?(?:tiempo de entrega|d[ií]as h[aá]biles)(?:(?!</p>).)*?</p>', '', s, flags=re.S | re.I)
    for a, b in REEMPLAZOS:
        s = re.sub(a, b, s)
    if clave == 'number' and s == '24h':
        s = '$0'
    return s


cambios = []


def camina(x, donde, clave=None):
    if isinstance(x, dict):
        return {k: camina(v, donde, k) for k, v in x.items()}
    if isinstance(x, list):
        return [camina(v, donde) for v in x]
    if isinstance(x, str):
        y = limpia(x, clave)
        if y != x:
            cambios.append((donde, clave, x, y))
        return y
    return x


def resto_plazos(t):
    t = re.sub(r'devol\w*[^.<]{0,80}24\s*h(?:oras)?|24\s*h(?:oras)?[^.<]{0,40}(?:sin preguntas|reembols)|HH:MM, 24h|Formato 24h', '', t, flags=re.I)
    return [re.sub(r'\s+', ' ', t[max(0, m.start() - 70):m.end() + 50]) for m in PLAZO.finditer(t)]


# ---------- A) tema publicado ----------
claves = json.load(io.open(os.path.join(AQUI, 'archivos_con_plazo.json'), encoding='utf-8'))
print('tema publicado %s «%s» · %d archivos' % (MAIN['id'], MAIN['name'], len(claves)))
nuevos = {}
for k in claves:
    v = _cl.asset(shop, tok, k, tema=MAIN['id'])
    if k.endswith('.json'):
        m = re.match(r'\s*/\*.*?\*/\s*', v, re.S)
        cab = m.group(0) if m else ''
        obj = json.loads(v[len(cab):])
        n0 = len(cambios)
        obj2 = camina(obj, k)
        if len(cambios) == n0:
            continue
        nuevo = cab + json.dumps(obj2, ensure_ascii=False, indent=2)
    else:
        nuevo = limpia(v)
        if nuevo != v:
            cambios.append((k, None, v, nuevo))
        else:
            continue
    nuevos[k] = (v, nuevo)

# ---------- B) páginas ----------
PAGINAS = {123456789012: 'adv-cl-angiologo', 123456789012: 'el-ritual-herbal-…-2', 123456789012: 'sobre-nosotros'}  # MARCA: destinos.advertoriales (ids de página)
pag_nuevas = {}
for pid, nom in PAGINAS.items():
    b = _cl.rest(shop, tok, 'pages/%d.json' % pid)['page']['body_html']
    b2 = limpia(b)
    if b2 != b:
        pag_nuevas[pid] = (b, b2); cambios.append(('page ' + nom, None, b, b2))

# ---------- informe ----------
for donde, clave, a, b in cambios:
    if len(a) < 400:
        print('· %s [%s]\n    - %s\n    + %s' % (donde, clave, a.strip()[:200], b.strip()[:200]))
    else:
        import difflib
        sa, sb = re.split(r'(?<=[.>])', a), re.split(r'(?<=[.>])', b)
        dif = [l for l in difflib.ndiff(sa, sb) if l[:1] in '+-']
        print('· %s [%s] (largo)\n' % (donde, clave) + '\n'.join('    ' + l.strip()[:220] for l in dif[:14]))
quedan = {k: resto_plazos(n) for k, (o, n) in list(nuevos.items()) + [('page %d' % p, x) for p, x in pag_nuevas.items()]}
quedan = {k: v for k, v in quedan.items() if v}
print('\n%d cambios en %d archivos del tema y %d páginas' % (len(cambios), len(nuevos), len(pag_nuevas)))
print('PLAZOS QUE QUEDARÍAN:', json.dumps(quedan, ensure_ascii=False, indent=1) if quedan else 'ninguno')
if SECO:
    raise SystemExit('[seco] nada subido')
assert not quedan, 'quedan plazos: revisar antes de publicar'

# ---------- publicar ----------
os.makedirs(BK, exist_ok=True)
for k, (o, n) in nuevos.items():
    io.open(os.path.join(BK, k.replace('/', '__')), 'w', encoding='utf-8').write(o)
    _cl.asset(shop, tok, k, n, tema=MAIN['id']); time.sleep(0.6)
    print('  tema ✓', k)
for pid, (o, n) in pag_nuevas.items():
    io.open(os.path.join(BK, 'page_%d.html' % pid), 'w', encoding='utf-8').write(o)
    _cl.rest(shop, tok, 'pages/%d.json' % pid, {'page': {'id': pid, 'body_html': n}}, 'PUT')
    print('  página ✓', PAGINAS[pid])
print('backups en', BK)
