# -*- coding: utf-8 -*-
"""Advertorial AR v2 = el ORIGINAL de Marca5 pixel a pixel.

En vez de re-maquetar a ojo (v1), usa SU html renderizado (ref/adv_root.html, partido en
ref/adv_parts.json) y SU hoja de estilos compilada (ref/adv.css) sin tocar, y solo cambia:
  · los textos, nodo por nodo (`_adv_mapa.py`)   · las imagenes y el video   · los enlaces
Para que el tema de Shopify no pise nada, la pagina usa un LAYOUT propio (`layout/adv-ar.liquid`)
que no carga el CSS ni el header del tema, pero si `content_for_header` (pixeles y analitica).
El React del original no viene: contadores, acordeon de preguntas, fecha y barra movil van en JS plano.

  python _advertorial_ar_v2.py            -> advertorial/adv-ar-angiologo-v2.html (local, con su css al lado)
  python _advertorial_ar_v2.py --publica  -> sube css + layout + seccion + plantilla + pagina
"""
import html, io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import _adv_mapa as mapa

HANDLE = 'adv-ar-angiologo'
TITULO = 'Angiólogo líder: el ritual herbal de 30 segundos contra la hinchazón y la retención'
PDP = 'https://ejemplo.com'
ORIG = 'https://ejemplo.com'
PROHIBIDOS = ('ivoria', 'aturvely', '84,000', 'MXN', 'ublingual', 'Hortelano', 'Trébol', 'Bardana', 'Diente de León', '30 días',
              'CDMX', 'Monterrey', 'Guadalajara', 'lovable', '__l5e', '{{IMG')

JS = r"""
(function(){
  var M=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
  var d=new Date(Date.now()-864e5), f=d.getDate()+' de '+M[d.getMonth()]+' de '+d.getFullYear();
  document.querySelectorAll('p').forEach(function(p){ if(p.textContent.indexOf('{{FECHA}}')>-1) p.textContent=p.textContent.replace('{{FECHA}}',f); });
  // contadores: cada caja arranca en el tiempo que trae escrito, como el original
  // contadores: UN solo reloj para todas las cajas (arranca en el tiempo de la primera)
  var cds=[].slice.call(document.querySelectorAll('[data-cd]'));
  if(cds.length){
    var b0=cds[0].querySelectorAll('[data-n]'); var s=(+b0[0].textContent)*3600+(+b0[1].textContent)*60+(+b0[2].textContent);
    function p(n){return (n<10?'0':'')+n;}
    function pinta(){ cds.forEach(function(c){ var b=c.querySelectorAll('[data-n]'); b[0].textContent=p(Math.floor(s/3600)); b[1].textContent=p(Math.floor(s%3600/60)); b[2].textContent=p(s%60); }); }
    pinta(); setInterval(function(){ if(s>0)s--; pinta(); },1000);
  }
  // acordeon (single, collapsible)
  var items=[].slice.call(document.querySelectorAll('[data-faq]'));
  function pon(it,ab){ var h=it.querySelector('h3'),bt=it.querySelector('button'),r=it.querySelector('[role=region]'),st=ab?'open':'closed';
    [it,h,bt,r].forEach(function(e){e.setAttribute('data-state',st);}); bt.setAttribute('aria-expanded',ab?'true':'false');
    if(ab){ r.hidden=false; r.style.setProperty('--radix-accordion-content-height', r.scrollHeight+'px'); } else { r.hidden=true; } }
  items.forEach(function(it){ it.querySelector('button').addEventListener('click',function(){ var ab=it.getAttribute('data-state')!=='open'; items.forEach(function(o){pon(o,false);}); pon(it,ab); }); });
  // barra movil: aparece pasados 100 px
  var st=document.querySelector('[data-sticky]');
  function sc(){ if(!st)return; var v=window.scrollY>100; st.classList.toggle('translate-y-full',!v); st.classList.toggle('translate-y-0',v); }
  window.addEventListener('scroll',sc,{passive:true}); sc();
  // los parametros del anuncio pasan a la PDP y pisan los del advertorial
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
  <title>{{ page_title }}</title>
  {%- if page_description -%}<meta name="description" content="{{ page_description | escape }}">{%- endif -%}
  <link rel="canonical" href="{{ canonical_url }}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  {{ 'adv-ar.css' | asset_url | stylesheet_tag }}
  {{ content_for_header }}
</head>
<body>
  {{ content_for_layout }}
</body>
</html>
"""

SECCION = r"""{{ page.content }}
{% schema %}
{"name":"Advertorial AR","settings":[]}
{% endschema %}
"""
PLANTILLA = {"layout": "adv-ar", "sections": {"main": {"type": "adv-ar-body", "settings": {}}}, "order": ["main"]}


def construye(urls):
    P = json.load(io.open(os.path.join(RAIZ, 'ref', 'adv_parts.json'), encoding='utf-8'))['parts']
    P = list(P)
    for i, t in mapa.M.items():
        assert not P[i].startswith('<'), (i, P[i][:40])
        P[i] = html.escape(t, quote=False).replace('{{FECHA}}', '{{FECHA}}')
    h = ''.join(P)
    faltan = []
    # imagenes y video
    def src(m):
        for trozo, i in mapa.IMG.items():
            if trozo in m.group(2):
                if not urls.get(i): faltan.append(i); return m.group(0)
                return '%s"%s"' % (m.group(1), urls[i])
        return m.group(0)
    h = re.sub(r'(\ssrc=)"([^"]+)"', src, h)
    for a, b in mapa.ALT.items(): h = h.replace(a, b)
    h = h.replace('<video ', '<video muted poster="%s" ' % urls.get('adv_hero_poster', ''), 1)
    # enlaces
    h = h.replace('href="%s"' % ORIG, 'data-pdp href="%s"' % html.escape(PDP))
    # contadores
    h = h.replace('<div class="flex justify-center gap-3 mb-8">', '<div data-cd class="flex justify-center gap-3 mb-8">')
    h = re.sub(r'(<div)( class="bg-foreground text-background font-black text-2xl[^"]*">\d\d</div>)', r'\1 data-n\2', h)
    # acordeon: marca cada item y mete su respuesta
    n = [0]
    def faq(m):
        k = n[0]; n[0] += 1
        return m.group(1) + '<div class="pb-4 pt-0 text-foreground text-base leading-relaxed font-sans">%s</div>' % html.escape(mapa.FAQ[k], quote=False) + m.group(2)
    h = re.sub(r'(<div data-state="closed" id="radix-[^"]+" hidden="" role="region"[^>]*>)(</div>)', faq, h)
    assert n[0] == len(mapa.FAQ), n
    h = h.replace('<div data-state="closed" data-orientation="vertical" class="border-b border-border">', '<div data-faq data-state="closed" data-orientation="vertical" class="border-b border-border">')
    h = h.replace('class="md:hidden fixed bottom-0 left-0 right-0 z-50', 'data-sticky class="md:hidden fixed bottom-0 left-0 right-0 z-50', 1)
    # logo (23-sep): barra superior y pie
    h = h.replace('<span>✅</span>', '<img src="%s" alt="Marca2" style="height:22px;width:auto;margin-right:8px;flex:none" loading="eager">' % urls['logo_blanco_png'], 1)
    h = h.replace('Este es un advertorial. ©2026 Marca2 Argentina.', 'Este es un advertorial. ©2026 Marca2 Argentina.<br><img src="%s" alt="Marca2" style="height:28px;width:auto;margin:14px auto 0;display:block;opacity:.85">' % urls['logo_blanco_png'], 1)
    return h + '<script>%s</script>' % JS, sorted(set(faltan))


def main():
    urls = json.load(io.open(os.path.join(RAIZ, 'assets', '_urls.json'), encoding='utf-8'))
    doc, faltan = construye(urls)
    css = io.open(os.path.join(RAIZ, 'ref', 'adv.css'), encoding='utf-8').read()
    out = os.path.join(RAIZ, 'advertorial', HANDLE + '-v2.html')
    io.open(out, 'w', encoding='utf-8').write(
        '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">'
        '<style>%s</style></head><body>%s</body></html>' % (css, doc))
    malos = [x for x in PROHIBIDOS if x in doc]
    print('local:', out, len(doc), 'car · faltan:', faltan or 'ninguna', '· prohibidos:', malos or 'ninguno')
    if '--publica' not in sys.argv: return
    if malos or faltan: raise SystemExit('NO publico')
    import _ar
    shop, tok = _ar.token()
    _ar.asset(shop, tok, 'assets/adv-ar.css', css)
    _ar.asset(shop, tok, 'layout/adv-ar.liquid', LAYOUT)
    _ar.asset(shop, tok, 'sections/adv-ar-body.liquid', SECCION)
    _ar.asset(shop, tok, 'templates/page.adv-ar.json', json.dumps(PLANTILLA))
    ex = (_ar.rest(shop, tok, 'pages.json?handle=%s' % HANDLE).get('pages') or [None])[0]
    datos = {'page': {'title': TITULO, 'handle': HANDLE, 'body_html': doc, 'published': True, 'template_suffix': 'adv-ar'}}
    if ex: _ar.rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
    else: _ar.rest(shop, tok, 'pages.json', datos, 'POST')
    print('publicado: https://ejemplo.com' % HANDLE)


if __name__ == '__main__':
    main()
