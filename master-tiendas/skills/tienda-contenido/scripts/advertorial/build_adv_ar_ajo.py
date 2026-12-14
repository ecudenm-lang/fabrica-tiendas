# -*- coding: utf-8 -*-
"""Advertorial «la pared» (ajo envejecido, México) en el FORMATO del advertorial de Marca2 Argentina (18-oct).

Mismo motor que D:/apify/marca2/argentina/scripts/_advertorial_ar_v2.py: el HTML renderizado del original
(ref/adv_parts.json) y su CSS compilado (ref/adv.css) sin tocar, cambiando solo textos (nodo por nodo, `_mapa_ajo.py`),
imágenes y video (Archivos `vt-advar-*`, `_urls.json`) y enlaces. Layout propio en el tema de Marca1
(`layout/adv-vt.liquid`, sin CSS ni header del tema pero con `content_for_header`) + `sections/adv-vt-body.liquid`
+ `templates/page.adv-vt.json`. Archivos NUEVOS: no pisa nada del tema.

  python build_adv_ar_ajo.py                  -> build/adv-pared-v2.html (local, para revisar)
  python build_adv_ar_ajo.py --push           -> sube tema + página BORRADOR /pages/adv-pared-v2 (no la usa ningún anuncio)
  python build_adv_ar_ajo.py --push --final   -> además sobreescribe /pages/adv-pared (page 123456789012), la del anuncio #101
"""
import html, io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))
REF = r'D:\apify\marca2\argentina\ref'
sys.path.insert(0, AQUI); sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _mapa_ajo as mapa

HANDLE_BORRADOR = 'adv-pared-v2'
TITULO_BORRADOR = 'ADV - La pared v2 (formato AR) BORRADOR'
PAGE_FINAL = 123456789012          # /pages/adv-pared, la del anuncio #101
TITULO_FINAL = 'ADV - La pared (doctora vitiligo)'
SUFIJO = 'adv-vt'
PDP = 'https://ejemplo.com'
ORIG = 'https://ejemplo.com'
COMENTARIOS = os.path.join(AQUI, 'ref', 'fb_comments.html')   # ruta o HTML ya armado (el de monos lo pasa armado)
LOGO = 'https://cdn.shopify.com/s/files/TIENDA/archivo.png'
# lo que NO puede quedar en el texto: restos del original, de Argentina, voseo y la oferta vieja
PROHIBIDOS = ('aturvely', 'Marca2 ', 'Marca2.', 'Marca2,', 'Gotas', 'linf', 'Linf', 'hinch', 'Hinch', 'retención',
              'Retención', 'drenaje', 'Drenaje', 'diurétic', 'Diurétic', 'rgentin', 'ANMAT', '45 días', '60% OFF',
              'Conseguí', 'Asegurá', 'sabés', 'Imaginate', 'Tocá', 'Descubrí', 'querés', 'podés', 'seguí', 'Emilio',
              'Angiólogo', 'MXN', '84,000', 'lovable', '__l5e', '{{IMG', 'Hortelano', 'Trébol', 'Bardana',
              '1+1', 'Compra 1 y llévate 1', 'Compra 1, lleva 1',   # 21-oct: la oferta vieja
              '2+1', 'Compra 2 y llévate')   # 24-oct: los advertoriales ya no nombran la oferta (escasez)

# 21-oct (pedido del usuario): la oferta pasa de «compra 1, lleva 1 gratis» a «compra 2, lleva 1 gratis». Se aplica sobre el
# HTML final de las dos páginas (adv-pared y adv-arterias-tapadas usan este mismo construye); si un literal no aparece, aborta.
OFERTA = [('Compra 1 y llévate 1 GRATIS', 'Compra 2 y llévate 1 GRATIS'),
          ('1+1 GRATIS', '2+1 GRATIS'), ('1+1 gratis', '2+1 gratis'),
          ('ahora sale el 1+1', 'ahora sale el 2+1'), ('Asegura tu 1+1 mientras', 'Asegura tu 2+1 mientras')]

JS = r"""
(function(){
  var M=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
  var d=new Date(Date.now()-864e5), f=d.getDate()+' de '+M[d.getMonth()]+' de '+d.getFullYear();
  document.querySelectorAll('p').forEach(function(p){ if(p.textContent.indexOf('{{FECHA}}')>-1) p.textContent=p.textContent.replace('{{FECHA}}',f); });
  // contadores: UN solo reloj para todas las cajas (arranca en el tiempo de la primera)
  var cds=[].slice.call(document.querySelectorAll('[data-cd]'));
  if(cds.length){
    var b0=cds[0].querySelectorAll('[data-n]'); var s=(+b0[0].textContent)*3600+(+b0[1].textContent)*60+(+b0[2].textContent);
    function p(n){return (n<10?'0':'')+n;}
    function pinta(){ cds.forEach(function(c){ var b=c.querySelectorAll('[data-n]'); b[0].textContent=p(Math.floor(s/3600)); b[1].textContent=p(Math.floor(s%3600/60)); b[2].textContent=p(s%60); }); }
    pinta(); setInterval(function(){ if(s>0)s--; pinta(); },1000);
  }
  // acordeón (uno abierto a la vez)
  var items=[].slice.call(document.querySelectorAll('[data-faq]'));
  function pon(it,ab){ var h=it.querySelector('h3'),bt=it.querySelector('button'),r=it.querySelector('[role=region]'),st=ab?'open':'closed';
    [it,h,bt,r].forEach(function(e){e.setAttribute('data-state',st);}); bt.setAttribute('aria-expanded',ab?'true':'false');
    if(ab){ r.hidden=false; r.style.setProperty('--radix-accordion-content-height', r.scrollHeight+'px'); } else { r.hidden=true; } }
  items.forEach(function(it){ it.querySelector('button').addEventListener('click',function(){ var ab=it.getAttribute('data-state')!=='open'; items.forEach(function(o){pon(o,false);}); pon(it,ab); }); });
  // barra móvil: aparece pasados 100 px
  var st=document.querySelector('[data-sticky]');
  function sc(){ if(!st)return; var v=window.scrollY>100; st.classList.toggle('translate-y-full',!v); st.classList.toggle('translate-y-0',v); }
  window.addEventListener('scroll',sc,{passive:true}); sc();
  // los parámetros del anuncio pasan a la PDP y pisan los del advertorial
  var q=location.search.replace(/^\?/,'');
  if(q){ document.querySelectorAll('a[data-pdp]').forEach(function(a){ var k=new URLSearchParams(a.search), n=new URLSearchParams(q); n.forEach(function(v,c){ k.set(c,v); }); a.search=k.toString(); }); }
  var v=document.querySelector('video'); if(v){ v.muted=true; var pl=v.play(); if(pl&&pl.catch) pl.catch(function(){}); }
})();
"""

LAYOUT = r"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="google" content="notranslate">
  <meta name="robots" content="noindex">
  <title>{{ page_title }}</title>
  <link rel="canonical" href="{{ canonical_url }}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  {{ 'adv-vt.css' | asset_url | stylesheet_tag }}
  {{ content_for_header }}
</head>
<body>
  {{ content_for_layout }}
</body>
</html>
"""

SECCION = r"""{{ page.content }}
{% schema %}
{"name":"Advertorial formato AR","settings":[]}
{% endschema %}
"""
PLANTILLA = {"layout": SUFIJO, "sections": {"main": {"type": "adv-vt-body", "settings": {}}}, "order": ["main"]}


# color de Marca1 (18-oct, pedido del usuario): el verde del calco pasa al burdeos del tema (#7d282b) y el verde claro
# de las cajas a un rosa muy claro. Cada literal tiene que existir en el CSS original (si no, aborta).
COLORES = [
    ('--cta: 134 61% 41%', '--cta: 358 52% 32%'),          # botones, números de sección, ✓, barras, bordes
    ('rgb(226 243 226', 'rgb(250 238 237'),                 # bg-[#e2f3e2] cajas verdes claras
    ('rgb(74 140 106', 'rgb(125 40 43'),                    # bg-[#4A8C6A] botón de la barra fija
    ('rgb(5 150 105', 'rgb(125 40 43'),                     # bg-emerald-600
    ('#28a7454d', '#7d282b4d'), ('#28a74566', '#7d282b66'),  # sombra de los botones
]


# las cajas verdes claras vienen como estilo en línea en el HTML del original
CAJAS = [('background-color: rgb(237, 243, 231);', 'background-color: rgb(250, 242, 240);'),   # checklist, notas
         ('background-color: rgb(230, 236, 218);', 'background-color: rgb(245, 232, 229);'),   # cajas de oferta
         ('background-color: rgb(223, 241, 223);', 'background-color: rgb(249, 236, 235);')]   # ✓ y tarjetas


def recolor(css):
    for a, b in COLORES:
        assert a in css, a
        css = css.replace(a, b)
    return css


def construye(urls):
    P = list(json.load(io.open(os.path.join(REF, 'adv_parts.json'), encoding='utf-8'))['parts'])
    for i, t in mapa.M.items():
        assert not P[i].startswith('<'), (i, P[i][:40])
        P[i] = html.escape(t, quote=False)
    # comentarios (18-oct, pedido del usuario): en vez de los de iniciales del original va el bloque estilo Facebook de
    # /pages/adv-pared (fotos de perfil, nombres, respuestas), copiado tal cual en ref/fb_comments.html
    assert P[2151].startswith('<h2') and P[2155].startswith('<div class="bg-background border border-border rounded-xl'), P[2155][:60]
    d = 0
    for fin in range(2155, len(P)):
        d += P[fin].startswith('<div') - (P[fin] == '</div>')
        if d == 0: break
    assert P[fin + 2] == '</section>', P[fin + 2]
    P[2151:fin + 1] = [COMENTARIOS if COMENTARIOS.lstrip().startswith('<') else io.open(COMENTARIOS, encoding='utf-8').read()]
    h = ''.join(P)
    faltan = []

    def src(m):
        for trozo, i in mapa.IMG.items():
            if trozo in m.group(2):
                u = urls.get('vt-advar-' + i.replace('_video', ''))
                if not u: faltan.append(i); return m.group(0)
                return '%s"%s"' % (m.group(1), u)
        return m.group(0)
    h = re.sub(r'(\ssrc=)"([^"]+)"', src, h)
    for a, b in mapa.ALT.items(): h = h.replace('="%s"' % a, '="%s"' % b)   # alt y aria-label
    h = h.replace('<video ', '<video muted poster="%s" ' % urls['vt-advar-hero-poster'], 1)
    for a, b in CAJAS:
        assert a in h, a
        h = h.replace(a, b)
    h = h.replace('href="%s"' % ORIG, 'data-pdp href="%s"' % html.escape(PDP))
    h = h.replace('<div class="flex justify-center gap-3 mb-8">', '<div data-cd class="flex justify-center gap-3 mb-8">')
    h = re.sub(r'(<div)( class="bg-foreground text-background font-black text-2xl[^"]*">\d\d</div>)', r'\1 data-n\2', h)
    n = [0]

    def faq(m):
        k = n[0]; n[0] += 1
        return m.group(1) + '<div class="pb-4 pt-0 text-foreground text-base leading-relaxed font-sans">%s</div>' % html.escape(mapa.FAQ[k], quote=False) + m.group(2)
    h = re.sub(r'(<div data-state="closed" id="radix-[^"]+" hidden="" role="region"[^>]*>)(</div>)', faq, h)
    assert n[0] == len(mapa.FAQ), n
    h = h.replace('<div data-state="closed" data-orientation="vertical" class="border-b border-border">', '<div data-faq data-state="closed" data-orientation="vertical" class="border-b border-border">')
    h = h.replace('class="md:hidden fixed bottom-0 left-0 right-0 z-50', 'data-sticky class="md:hidden fixed bottom-0 left-0 right-0 z-50', 1)
    # logo en la barra superior y en el pie
    h = h.replace('<span>✅</span>', '<img src="%s" alt="Marca1" style="height:20px;width:auto;margin-right:8px;flex:none" loading="eager">' % LOGO, 1)
    pie = html.escape(mapa.M[2920], quote=False)
    h = h.replace(pie, pie + '<br><img src="%s" alt="Marca1" style="height:26px;width:auto;margin:14px auto 0;display:block;opacity:.85">' % LOGO, 1)
    for a, b in OFERTA:
        assert a in h, a
        h = h.replace(a, b)
    import _escasez   # 24-oct: los CTA pasan de «2+1 gratis» a escasez (pedido del usuario); va después de OFERTA
    h, _ = _escasez.aplica(h)
    return h + '<script>%s</script>' % JS, sorted(set(faltan))


def texto_visible(h):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', t))


def main():
    urls = json.load(io.open(os.path.join(AQUI, '_urls.json'), encoding='utf-8'))
    doc, faltan = construye(urls)
    css = recolor(io.open(os.path.join(REF, 'adv.css'), encoding='utf-8').read()) + '\n' + io.open(os.path.join(AQUI, 'ref', 'fb_comments.css'), encoding='utf-8').read()
    os.makedirs(os.path.join(AQUI, 'build'), exist_ok=True)
    out = os.path.join(AQUI, 'build', HANDLE_BORRADOR + '.html')
    io.open(out, 'w', encoding='utf-8').write(
        '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">'
        '<style>%s</style></head><body>%s</body></html>' % (css, doc))
    vis = texto_visible(doc)
    malos = [x for x in PROHIBIDOS if x in vis or x in doc]
    print('local:', out, len(doc), 'car · faltan:', faltan or 'ninguna', '· prohibidos:', malos or 'ninguno')
    if '--push' not in sys.argv: return
    if malos or faltan: raise SystemExit('NO publico')
    import _vs
    shop, tok = _vs.token()
    _vs.asset(shop, tok, 'assets/adv-vt.css', css)
    _vs.asset(shop, tok, 'layout/adv-vt.liquid', LAYOUT)
    _vs.asset(shop, tok, 'sections/adv-vt-body.liquid', SECCION)
    _vs.asset(shop, tok, 'templates/page.%s.json' % SUFIJO, json.dumps(PLANTILLA))
    ex = (_vs.rest(shop, tok, 'pages.json?handle=%s' % HANDLE_BORRADOR).get('pages') or [None])[0]
    datos = {'page': {'title': TITULO_BORRADOR, 'handle': HANDLE_BORRADOR, 'body_html': doc, 'published': True, 'template_suffix': SUFIJO}}
    if ex: _vs.rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
    else: _vs.rest(shop, tok, 'pages.json', datos, 'POST')
    print('borrador: https://ejemplo.com' % HANDLE_BORRADOR)
    if '--final' in sys.argv:
        viejo = _vs.rest(shop, tok, 'pages/%s.json' % PAGE_FINAL)['page']
        import time  # un respaldo por publicación: nunca pisar el anterior
        io.open(os.path.join(AQUI, 'build', '_adv-pared_antes_%s.json' % time.strftime('%Y-%m-%d_%H%M')), 'w', encoding='utf-8').write(json.dumps(viejo, ensure_ascii=False))
        _vs.rest(shop, tok, 'pages/%s.json' % PAGE_FINAL, {'page': {'id': PAGE_FINAL, 'title': TITULO_FINAL, 'body_html': doc, 'template_suffix': SUFIJO}}, 'PUT')
        print('FINAL: https://ejemplo.com (respaldo build/_adv-pared_antes.json)')


if __name__ == '__main__':
    main()
