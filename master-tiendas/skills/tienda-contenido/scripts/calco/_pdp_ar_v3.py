# -*- coding: utf-8 -*-
"""PDP v3 = los bloques de la PDP de Marca5 TRASPLANTADOS tal cual (su html + su css + su js),
cambiando solo textos (`_pdp_mapa.py`), imagenes y marca. Cada bloque va en un archivo de seccion
propio `sections/va3-<clave>.liquid` dentro de {% raw %} (sin limite de 50 KB de los custom-liquid
y sin que Liquid interprete su JS). El buy box (`main`) es el nuestro, con la tarjeta de la experta
y el aviso de stock de la v2.

  python _pdp_ar_v3.py            -> local (reports/_pdp_v3.json + reports/va3/*.html), no sube
  python _pdp_ar_v3.py --sube     -> sube secciones + plantilla product.gotas-ar-v3 (?view=gotas-ar-v3)
  python _pdp_ar_v3.py --asigna   -> ademas asigna el producto
"""
import html, io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import _pdp_mapa as mapa
import _pdp_ar as v2
import _blinda_css

NUEVA = 'templates/product.gotas-ar-v3.json'
PROHIBIDOS = ('ivoria', 'aturvely', 'MARCA5', '/0923/0552/3073/', '/0953/5337/2971/', 'mg equivalentes', 'ublingual', 'Sublingual',
              '30 días', '30 DÍAS', 'Hortelano', 'Bardana', 'Trébol', 'Diente de León')
PARTE = re.compile(r'(<style[\s\S]*?</style>|<script[\s\S]*?</script>|<[^>]+>)')

# base tipografica del tema de ellos (Dawn: html 10px, Poppins 15/27 tracking .9, titulos Montserrat tracking .78)
BASE = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">'
        '<style>'
        # variables del tema de la tienda, redefinidas SOLO dentro de los bloques: el tema las aplica con !important
        '.va3{--font-body-family-override:Poppins,sans-serif;--font-body-family:Poppins,sans-serif;--font-weight-regular:400;'
        '--font-heading-family-override:Montserrat,sans-serif;--font-heading-family:Montserrat,sans-serif;--font-heading:Montserrat,sans-serif;'
        '--font-weight-bold:700;--font-weight-bold-override:700;--letter-spacing-body:.9px;--letter-spacing-heading:.78px;--color-text:18,18,18;'
        'font-family:Poppins,sans-serif;font-size:15px;line-height:1.8;letter-spacing:.9px;color:rgba(18,18,18,.9);font-weight:400;background:#fff}'
        '.va3 h1,.va3 h2,.va3 h3,.va3 h4,.va3 h5{word-break:break-word}'
        '.va3 h1{margin:.67em 0}.va3 h2{margin:.83em 0}.va3 h3{margin:1em 0}.va3 h4{margin:1.33em 0}.va3 p{margin:1em 0}'
        '.va3 *{box-sizing:border-box}.va3.va3>.gradient{background-color:#fff}'
        '.va3.va3 button{letter-spacing:normal!important;font-family:Arial!important;border-radius:0!important}'
        '.va3.va3 h1,.va3.va3 h2,.va3.va3 h3,.va3.va3 h4,.va3.va3 h5{font-family:Montserrat,sans-serif!important;letter-spacing:.78px!important;color:rgb(18,18,18)!important;line-height:calc(1 + .3/1.3)}'
        '.va3.va3 strong,.va3.va3 b{font-weight:bolder!important}'
        '.va3.va3 .tinicalm-guarantee-image img,.va3.va3 [class*=guarantee] img{border-radius:18px!important;object-fit:cover;max-width:340px;width:100%}'
        '.va3.va3 .tinicalm-results-stats{align-items:stretch!important}.va3.va3 .tinicalm-results-card{height:100%;display:flex;flex-direction:column}.va3.va3 .tinicalm-results-review-img{height:100%!important}'
        '.va3.va3 .tinicalm-reviews-rating-top{justify-content:center!important;flex-wrap:wrap!important;text-align:center!important;row-gap:4px}.va3.va3 .tinicalm-reviews-rating-top>span{flex:0 1 auto!important;letter-spacing:.2px!important;text-align:center!important}'
        '.va3.va3 p[class*="title"],.va3.va3 div[class*="title"],.va3.va3 span[class*="title"]{letter-spacing:inherit!important}'
        '</style>')


def bloque(clave, h, urls, faltan):
    P = PARTE.split(h)
    for i, t in mapa.M.get(clave, {}).items():
        assert i < len(P) and not P[i].startswith('<'), (clave, i, P[i][:50] if i < len(P) else 'fuera')
        lead = P[i][:len(P[i]) - len(P[i].lstrip())]; tail = P[i][len(P[i].rstrip()):]
        P[i] = lead + html.escape(t.strip(), quote=False) + tail
    h = ''.join(P)
    def img(m):
        u = m.group(0)
        for frag, i in mapa.IMG.items():
            if frag in u:
                if not urls.get(i): faltan.append(i); return u
                return urls[i]
        return u
    h = re.sub(r'(?:https?:)?//cdn\.shopify\.com/s/files/[^"\'\s)]+', img, h)
    h = re.sub(r'\s(?:srcset|sizes)="[^"]*"', '', h)
    h = h.replace("var k=document.querySelector('[id*=\\'kaching_bundles_app_block\\']');if(k){window.scrollTo({top:k.getBoundingClientRect().top+window.scrollY-150,behavior:'smooth'});}", "var k=document.querySelector('kaching-bundles-block')||document.querySelector('[id*=kaching_bundles_app_block]');if(k){window.scrollTo({top:k.getBoundingClientRect().top+window.scrollY-90,behavior:'smooth'});k.classList.remove('vsp-flash');void k.offsetWidth;k.classList.add('vsp-flash');}")   # CTA -> bloque de packs de NUESTRO tema
    h = _blinda_css.html(h)
    if clave == 'DEDcpX':
        h = h.replace('¿Por qué confiar en Marca2?', '<img src="%s" alt="Marca2" style="height:34px;width:auto;display:block;margin:0 auto 12px;filter:brightness(0) invert(1)"><span>¿Por qué confiar en Marca2?</span>' % urls['logo_verde_png'], 1)
    for a, b in (('Amor de Hortelano (Cleavers)', 'Cola de Caballo'), ('Raíz de Diente de León', 'Aloe Vera'), ('Raíz de Bardana', 'Vitamina B1'), ('Trébol Rojo', 'Perejil'), ('30 días garantía', '45 días garantía'),
                 ('Marca5™', 'Marca2'), ('Marca5®', 'Marca2®'), ('MARCA5', 'MARCA2'), ('Marca5', 'Marca2'), ('marca5', 'marca2')):
        h = h.replace(a, b)
    return h


def main():
    S = json.load(io.open(os.path.join(RAIZ, 'ref', 'pdp_secciones.json'), encoding='utf-8'))
    porclave = {k.split('custom_liquid_')[-1]: v for k, v in S.items() if 'custom_liquid_' in k}
    urls = json.load(io.open(os.path.join(RAIZ, 'assets', '_urls.json'), encoding='utf-8'))
    faltan = []; archivos = {}
    for falta, sustituto in (('ugc_10', 'adv_mujer_frasco'), ('ugc_11', 'pdp_garantia'), ('raz_amigas', 'raz_5'), ('raz_lab', 'raz_2')):
        if not urls.get(falta): urls[falta] = urls[sustituto]; print('  provisional:', falta, '<-', sustituto)
    os.makedirs(os.path.join(RAIZ, 'reports', 'va3'), exist_ok=True)
    for n, clave in enumerate([c for c in mapa.ORDEN if c != 'main']):
        h = bloque(clave, porclave[clave], urls, faltan)
        cuerpo = (BASE if n == 0 else '') + '<div class="va3">' + h + '</div>'
        assert '{% endraw %}' not in cuerpo
        archivos['sections/va3-%s.liquid' % clave.lower()] = ('{% raw %}' + cuerpo + '{% endraw %}\n{% schema %}\n{"name":"VA3 ' + clave + '","settings":[]}\n{% endschema %}\n')
        io.open(os.path.join(RAIZ, 'reports', 'va3', clave + '.html'), 'w', encoding='utf-8').write(cuerpo)

    import _ar
    shop, tok = _ar.token()
    viva = json.loads(_ar.asset(shop, tok, v2.VIVA))
    base, f2 = v2.construye(viva, urls); faltan += f2
    tp = {'sections': {}, 'order': []}
    for k in ('sticky_add_to_cart_t3Rgf9',):
        if k in base['sections']: tp['sections'][k] = base['sections'][k]; tp['order'].append(k)
    for clave in mapa.ORDEN:
        if clave == 'main':
            tp['sections']['main'] = base['sections']['main']; tp['order'].append('main')
        else:
            k = 'va3_' + clave.lower(); tp['sections'][k] = {'type': 'va3-' + clave.lower(), 'settings': {}}; tp['order'].append(k)
    apps = [k for k, s in base['sections'].items() if s['type'] == 'apps']
    for k in apps: tp['sections'][k] = base['sections'][k]; tp['order'].append(k)
    # sticky propio que baja a los packs (sections/va3-sticky-packs.liquid, _sticky_packs.py); el del tema queda apagado
    tp['sections']['va3_sticky_packs'] = {'type': 'va3-sticky-packs', 'settings': {}}; tp['order'].append('va3_sticky_packs')
    if 'sticky_add_to_cart_t3Rgf9' in tp['sections']: tp['sections']['sticky_add_to_cart_t3Rgf9']['disabled'] = True
    import _anmat_pdp; _anmat_pdp.aplica(tp, archivos)   # refuerzo ANMAT (ticker, confianza, línea bajo el botón) 03-oct
    txt = json.dumps(tp, ensure_ascii=False)
    io.open(os.path.join(RAIZ, 'reports', '_pdp_v3.json'), 'w', encoding='utf-8').write(json.dumps(tp, ensure_ascii=False, indent=1))
    todo = txt + ''.join(archivos.values())
    malos = [x for x in PROHIBIDOS if x in todo]; faltan = sorted(set(faltan))
    print('v3: %d secciones · plantilla %d bytes · bloques %s KB · faltan: %s · prohibidos: %s' % (
        len(tp['order']), len(txt.encode()), [len(v) // 1024 for v in archivos.values()], faltan or 'ninguna', malos or 'ninguno'))
    if malos:
        for x in malos:
            for f, v in list(archivos.items()) + [('plantilla', txt)]:
                i = v.find(x)
                if i >= 0: print('   ', x, '->', f, '::', v[max(0, i - 60):i + 40].replace('\n', ' '))
    if '--sube' not in sys.argv and '--asigna' not in sys.argv: return
    if malos or faltan: raise SystemExit('NO subo')
    for f, v in archivos.items():
        _ar.asset(shop, tok, f, v); print('  subida', f)
    _ar.asset(shop, tok, NUEVA, txt)
    print('plantilla ->  https://ejemplo.com')
    if '--asigna' in sys.argv:
        _ar.rest(shop, tok, 'products/%d.json' % v2.PRODUCTO, {'product': {'id': v2.PRODUCTO, 'template_suffix': 'gotas-ar-v3'}}, 'PUT')
        print('producto asignado a gotas-ar-v3')


if __name__ == '__main__':
    main()
