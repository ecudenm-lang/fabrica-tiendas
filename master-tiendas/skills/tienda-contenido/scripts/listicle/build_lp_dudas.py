# -*- coding: utf-8 -*-
"""Listicle «7 dudas» de Marca1 World sobre el cascarón de lp-esceptico (la plantilla de Kimi que el equipo ya
adaptó al tema de Marca1: mb-* + pmoffer + fbc). Solo se sustituye el contenido (contenido_dudas.py); el
cascarón, las 5 capas de estilo y el widget de reseñas se conservan.

  python build_lp_dudas.py               -> sube imágenes que falten, escribe _LP_dudas.html y comprueba
  python build_lp_dudas.py --push        -> crea o actualiza la página en ejemplo.com
"""
import io, json, os, re, sys, time, urllib.request, uuid
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import contenido_dudas as C

SHELL = r'D:\apify\marca1\zigpoll\_lp_esceptico_actual.html'
PDP = 'https://ejemplo.com'
CDN = 'https://cdn.shopify.com/s/files/TIENDA/archivo'
# imágenes que ya están en el CDN de Marca1 (de la plantilla)
YA = {'esceptico': CDN + 'hf_20260826_220658_268537fe-630d-43a6-b1c8-51f4724ebd87.png?v=1787783476',
      'ajo_fresco_envejecido': CDN + 'VT_P3_ajo_fresco_vs_envejecido_v2.webp?v=1788367614'}
NUEVAS = ['hero', 'hero_hombre', 'pastilla', 'olor', 'original', 'cuaderno', 'paquete', 'oferta', 'rev1', 'rev2', 'rev3', 'rev4', 'rev5', 'rev6', 'fb1', 'fb2', 'fb3', 'fb4', 'fb5', 'fb6', 'fb7']
URLS_JSON = os.path.join(HERE, '_urls.json')

CR = json.load(open(os.path.expanduser('~/shopify_data/marca1/creds.json')))
SHOP = CR.get('shop') or CR.get('store') or CR.get('domain')
_tok = None


def tok():
    global _tok
    if not _tok:
        body = json.dumps({'grant_type': 'client_credentials', 'client_id': CR['client_id'], 'client_secret': CR['client_secret']}).encode()
        _tok = json.loads(urllib.request.urlopen(urllib.request.Request('https://%s/admin/oauth/access_token' % SHOP, data=body,
                                                                         headers={'Content-Type': 'application/json'})).read())['access_token']
    return _tok


def gql(q, v=None):
    r = urllib.request.Request('https://%s/admin/api/2025-07/graphql.json' % SHOP, data=json.dumps({'query': q, 'variables': v or {}}).encode(),
                               headers={'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok()})
    return json.loads(urllib.request.urlopen(r, timeout=120).read())


def rest(path, metodo='GET', data=None):
    r = urllib.request.Request('https://%s/admin/api/2025-07/%s' % (SHOP, path), method=metodo,
                               data=json.dumps(data).encode() if data else None,
                               headers={'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok()})
    try:
        with urllib.request.urlopen(r, timeout=120) as f:
            return f.status, json.loads(f.read() or b'{}')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')


def sube_imagenes():
    """JPG de 1600 px a Archivos de Shopify como vt-lp-dudas-<nombre>.jpg; guarda las URL del CDN."""
    from PIL import Image
    urls = json.load(io.open(URLS_JSON, encoding='utf-8')) if os.path.exists(URLS_JSON) else {}
    for n in NUEVAS:
        if n in urls: continue
        src = os.path.join(HERE, 'img', n + '.png'); jpg = os.path.join(HERE, 'img', n + '.jpg')
        im = Image.open(src).convert('RGB'); im.thumbnail((240, 240) if n.startswith('fb') else (700, 700) if n.startswith('rev') else (1600, 1600)); im.save(jpg, quality=86)
        nombre = 'vt-lp-dudas-%s.jpg' % n
        d = gql('''mutation($in:[StagedUploadInput!]!){ stagedUploadsCreate(input:$in){ stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }''',
                {'in': [{'filename': nombre, 'mimeType': 'image/jpeg', 'httpMethod': 'POST', 'resource': 'FILE', 'fileSize': str(os.path.getsize(jpg))}]})
        t = d['data']['stagedUploadsCreate']['stagedTargets'][0]
        b = uuid.uuid4().hex; p = []
        for q in t['parameters']:
            p.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, q['name'], q['value'])).encode())
        p.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: image/jpeg\r\n\r\n' % (b, nombre)).encode())
        p.append(open(jpg, 'rb').read()); p.append(('\r\n--%s--\r\n' % b).encode())
        urllib.request.urlopen(urllib.request.Request(t['url'], data=b''.join(p), method='POST',
                                                      headers={'Content-Type': 'multipart/form-data; boundary=%s' % b}), timeout=300)
        r = gql('''mutation($f:[FileCreateInput!]!){ fileCreate(files:$f){ files{ id } userErrors{ message } } }''',
                {'f': [{'originalSource': t['resourceUrl'], 'contentType': 'IMAGE', 'alt': 'Marca1'}]})
        fid = r['data']['fileCreate']['files'][0]['id']
        for _ in range(30):
            q = gql('query($id:ID!){ node(id:$id){ ... on MediaImage { fileStatus image{ url } } } }', {'id': fid})['data']['node']
            if q.get('fileStatus') == 'READY' and q.get('image'):
                urls[n] = q['image']['url']; break
            time.sleep(3)
        assert n in urls, 'no se procesó %s' % n
        print('  subida', n, urls[n][-60:])
        io.open(URLS_JSON, 'w', encoding='utf-8').write(json.dumps(urls, indent=1))
    return urls


def cierra_div(txt, i):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', txt[i:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0: return i + m.end()
    raise AssertionError('div sin cerrar')


def construye(U):
    url = lambda k: YA[k[4:]] if k.startswith('cdn:') else U[k]
    h = io.open(SHELL, encoding='utf-8').read()

    def rep(pat, fn, etq, n=1):
        nonlocal h
        nuevo, k = re.subn(pat, fn, h, count=n, flags=re.S)
        assert k == n, 'no se pudo sustituir %s (%d de %d)' % (etq, k, n)
        h = nuevo

    rep(r'(<div class="mb-promobar">\s*<span>).*?(</span>).*?(</div>)', lambda m: m.group(1) + C.PROMO[0] + m.group(2) + C.PROMO[1] + m.group(3), 'promobar')
    rep(r'(<h1 class="mb-h1">).*?(</h1>)', lambda m: m.group(1) + C.H1 + m.group(2), 'h1')
    rep(r'(<div class="mb-h1sub">).*?(</div>)', lambda m: m.group(1) + C.H1SUB + m.group(2), 'h1sub')
    rep(r'(<p class="mb-intro">).*?(</p>)', lambda m: m.group(1) + C.INTRO + m.group(2), 'intro')
    rep(r'(<div class="mb-heroimg"[^>]*><img src=")[^"]+(" alt=")[^"]*(">)', lambda m: m.group(1) + url(C.HERO_IMG) + m.group(2) + C.HERO_ALT + m.group(3), 'hero')

    def beneficio(b):
        return ('<div class="mb-benefit">\n<div class="mb-btxt">\n<div class="mb-kicker">\n'
                '<span class="eyebrow">%s</span><span class="num">%s</span>\n</div>\n<h2>%s</h2>\n</div>\n'
                '<div class="mb-benefit-img"><img src="%s" alt="%s"></div>\n<div class="mb-body">\n%s\n</div>\n</div>'
                % (b['eyebrow'], b['num'], b['h2'], url(b['img']), b['alt'], '\n'.join('<p>%s</p>' % p for p in b['parrafos'])))
    pos = [m.start() for m in re.finditer(r'<div class="mb-benefit"', h)]
    assert len(pos) == 7 and len(C.BENEFICIOS) == 7, (len(pos), len(C.BENEFICIOS))
    st = h.find('<div class="mb-stats')
    antes = [p for p in pos if p < st]; despues = [p for p in pos if p > st]
    assert len(antes) == 5 and len(despues) == 2, (len(antes), len(despues))
    # los dos de después primero, para no mover índices
    h = h[:despues[0]] + '\n'.join(beneficio(b) for b in C.BENEFICIOS[5:]) + h[cierra_div(h, despues[1]):]
    h = h[:antes[0]] + '\n'.join(beneficio(b) for b in C.BENEFICIOS[:5]) + h[cierra_div(h, antes[4]):]
    # datos
    rep(r'(<div class="mb-stats-in">\s*<h2>).*?(</h2>)', lambda m: m.group(1) + C.STATS_H2 + m.group(2), 'stats h2')
    rep(r'(<p class="mb-stats-intro">).*?(</p>)', lambda m: m.group(1) + C.STATS_INTRO + m.group(2), 'stats intro')
    i = h.find('<div class="mb-stats-grid">'); j = cierra_div(h, i)
    h = h[:i] + '<div class="mb-stats-grid">\n' + '\n'.join('<div class="mb-stat">\n<b>%s</b><span>%s</span>\n</div>' % s for s in C.STATS) + '\n</div>' + h[j:]
    # reseñas: foto UGC propia, nombre y texto (las caras de la plantilla se repetían con los comentarios)
    i = h.find('<div class="mb-crw-grid">'); j = cierra_div(h, i)
    grid = h[i:j]; k = iter(C.RESENAS)

    def resena(m):
        r = next(k); nom = r['nombre'].split(' &mdash;')[0]
        return (m.group(1) + url(r['foto']) + m.group(2) + nom + ', cliente Marca1' + m.group(3) + r['nombre']
                + m.group(4) + r['texto'] + m.group(5))
    grid, n = re.subn(r'(<div class="mb-crw-card">\s*<img src=")[^"]+(" alt=")[^"]*(">.*?<div class="mb-rname">).*?(</div>\s*<div class="mb-verif">.*?</div>\s*<p>).*?(</p>)',
                      resena, grid, flags=re.S)
    assert n == 6, n
    h = h[:i] + grid + h[j:]
    # comentarios: avatar (selfie propia), nombre, texto, hora y likes
    i = h.find('<div class="fbx__container">'); j = cierra_div(h, i)
    hilo = h[i:j]; k = iter(C.COMENTARIOS)

    def com(m):
        c = next(k)
        return (m.group(1) + url(c['foto']) + m.group(2) + c['nombre'] + m.group(3) + c['nombre'] + m.group(4) + c['texto']
                + m.group(5) + c['hace'] + m.group(6) + c['likes'] + m.group(7))
    hilo, n = re.subn(r'(<img class="fbc__avatar" src=")[^"]+(" alt=")[^"]*(">.*?<span class="fbc__name">).*?(</span><p class="fbc__text">).*?'
                      r'(</p>\s*</div>\s*<div class="fbc__meta">\s*<span>).*?(</span>.*?<span class="fbl">).*?(</span>)', com, hilo, flags=re.S)
    assert n == 7, n
    # qué comentarios van como respuesta
    bloques = re.split(r'(?=<div class="fbc(?: fbc--reply)?">)', hilo)
    out, ci = [bloques[0]], 0
    for bq in bloques[1:]:
        cls = 'fbc fbc--reply' if C.COMENTARIOS[ci].get('respuesta') else 'fbc'
        out.append(re.sub(r'^<div class="fbc(?: fbc--reply)?">', '<div class="%s">' % cls, bq)); ci += 1
    h = h[:i] + ''.join(out) + h[j:]
    # oferta
    O = C.OFERTA
    rep(r'(<div class="mb-offer-in">\s*<h2>).*?(</h2>)', lambda m: m.group(1) + O['h2'] + m.group(2), 'oferta h2')
    rep(r'(<div class="mb-offer-in">.*?<p class="lead">).*?(</p>)', lambda m: m.group(1) + O['lead'] + m.group(2), 'oferta lead')
    rep(r'(<div class="pmoffer__media"><img src=")[^"]+(" alt=")[^"]*(">)', lambda m: m.group(1) + url(O['img']) + m.group(2) + O['alt'] + m.group(3), 'oferta img')
    rep(r'(<div class="pmoffer__deal">\s*<span class="g">).*?(</span>).*?(</div>)', lambda m: m.group(1) + O['destacado'] + m.group(2) + O['resto'] + m.group(3), 'oferta deal')
    rep(r'(<p class="pmoffer__sub">).*?(</p>)', lambda m: m.group(1) + O['sub'] + m.group(2), 'oferta sub')
    rep(r'(<div class="pmoffer__guar">).*?(</div>)', lambda m: m.group(1) + O['garantia'] + m.group(2), 'oferta garantía')
    # cierre: los párrafos del mb-final (antes del botón)
    i = h.find('<div class="mb-final">'); a = h.find('<a ', i)
    h = h[:i] + '<div class="mb-final">\n' + '\n'.join('<p class="mb-intro"%s>%s</p>' % (' style="margin-top:0"' if n == 0 else '', p) for n, p in enumerate(C.FINAL)) + '\n' + h[a:]
    # enlaces y botones
    link = '%s?utm_source=lp&amp;utm_campaign=%s' % (PDP, C.UTM)
    h = re.sub(r'href="https://ejemplo.com\.marca1world\.com/products/[^"]*"', 'href="%s"' % link, h)
    h = re.sub(r'(<a class="mb-cta"[^>]*>).*?(</a>)', lambda m: m.group(1) + C.CTA + m.group(2), h, flags=re.S)
    h = re.sub(r'(<a class="pmoffer__cta"[^>]*>).*?(</a>)', lambda m: m.group(1) + C.CTA + m.group(2), h, flags=re.S)
    rep(r'(<div class="mb-sticky">\s*<a [^>]*>).*?(</a>)', lambda m: m.group(1) + C.STICKY + m.group(2), 'sticky')
    # si la página viene de un anuncio, sus utm/fbclid pasan a todos los botones de la PDP (pisan las del listicle)
    h += PASA_UTM
    return h


PASA_UTM = '''
<script>(function(){var q=new URLSearchParams(location.search),k=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','fbclid'];
if(!k.some(function(x){return q.get(x)}))return;
document.querySelectorAll('a[href*="/products/extracto-de-ajo-japones"]').forEach(function(a){var u=new URL(a.href);
k.forEach(function(x){if(q.get(x))u.searchParams.set(x,q.get(x))});a.href=u.toString()})})();</script>'''


def comprueba(h):
    f = []
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[^>]*>.*?</\1>', '', h, flags=re.S)))
    for c in ['mb-promobar', 'mb-hero', 'mb-stats', 'pmoffer', 'mb-crw-grid', 'mb-final', 'mb-footer', 'mb-sticky', 'fbx__container']:
        if c not in h: f.append('falta sección ' + c)
    if h.count('<style') != 5: f.append('esperaba 5 <style>, hay %d' % h.count('<style'))
    if h.count('class="mb-benefit"') != 7: f.append('beneficios %d' % h.count('class="mb-benefit"'))
    if h.count('class="mb-stat"') != 4: f.append('stats %d' % h.count('class="mb-stat"'))
    for viejo in ['584', 'encuesta', 'nos escribieron', '¿Y si']:
        if viejo in txt: f.append('el copy nombra lo que dijeron los clientes: ' + viejo)
    g = h[h.find('<div class="mb-crw-grid">'):h.find('fbx__container')]
    if 'hf_20260826_221536' in g or g.count('vt-lp-dudas-rev') != 6: f.append('las reseñas no tienen las 6 fotos nuevas')
    for viejo in ['extracto-de-ajo-envejecido', 'pdp-p3', 'lp-esceptico', 'Leer esta etiqueta', 'cajón', 'Seis envases', 'seis envases', '6 envases']:
        if viejo in h: f.append('queda texto de la plantilla: ' + viejo)
    if 'extracto-de-ajo-japones' not in h: f.append('los CTA no van a la PDP actual')
    g = h[h.find('<div class="fbx__container">'):]
    if 'hf_20260826_221536' in g or g.count('vt-lp-dudas-fb') != 7: f.append('los comentarios no tienen las 7 selfies nuevas')
    ok = set(re.findall(r'href="([^"]+)"', h))
    if ok != {PDP + '?utm_source=lp&amp;utm_campaign=' + C.UTM}: f.append('hay enlaces que no van a la PDP de lanzamiento: %s' % ok)
    for k in ['1,4 mg', 'veinticuatro meses', 'sesenta días', 'otra gratis', 'junto con tu']:
        if k not in txt: f.append('falta el dato: ' + k)
    if '—' in ''.join(C.INTRO + C.H1 + str(C.BENEFICIOS)): f.append('hay rayas largas en el copy')
    return f


if __name__ == '__main__':
    U = sube_imagenes()
    h = construye(U)
    f = comprueba(h)
    io.open(os.path.join(HERE, '_LP_dudas.html'), 'w', encoding='utf-8').write(h)
    print('html %d · controles: %s' % (len(h), 'TODO OK' if not f else ''))
    for x in f: print('   x', x)
    if '--push' in sys.argv:
        if f: sys.exit('NO se publica: hay controles sin pasar')
        st, d = rest('pages.json?limit=250&fields=id,handle')
        ya = {p['handle']: p['id'] for p in d['pages']}
        if C.HANDLE in ya:
            st, r = rest('pages/%s.json' % ya[C.HANDLE], 'PUT', {'page': {'id': ya[C.HANDLE], 'body_html': h, 'title': C.TITULO}})
            print('actualizada', st, ya[C.HANDLE])
        else:
            st, r = rest('pages.json', 'POST', {'page': {'title': C.TITULO, 'handle': C.HANDLE, 'body_html': h, 'published': True}})
            print('creada', st, (r.get('page') or {}).get('id') if isinstance(r, dict) else r[:200])
        print('https://ejemplo.com' % C.HANDLE)
