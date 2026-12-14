# -*- coding: utf-8 -*-
"""Precios de las tarjetas de /collections/cyber = la oferta Cyber de Kaching (pedido del usuario 05-oct).
Las tarjetas (sections/marca2-ea2-grid.liquid) mostraban el precio de la VARIANTE (34.990, gotas sin tachado), no la
oferta de Kaching («COMPRE 1, RECIBA 2» $31.490). No estaba escrito a mano: Liquid no puede leer los precios de Kaching.
Se agrega a la sección el campo «Precios Cyber por producto» (una línea por producto: handle | precio | tachado); si el
producto está en la lista, la tarjeta usa esos montos (precio, tachado, «Ahorra $X» y «% OFF»); si no, los de la variante.
Vacío = como antes (la colección privada del Early no cambia). Respaldo en backup_tema\\_marca2-ea2-grid_antes_precios_<tema>.liquid.
Uso: python _cyber_col_precios.py [--seco]"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SECO = '--seco' in sys.argv
BK = r'D:\apify\marca2\chile\backup_tema'
PRECIOS = ('marca2-gotas-de-drenaje-linfatico | 31490 | 69980\n'
           'marca2-pdp-nueva | 31490 | 69980\n'
           'gotas-de-clorofila-detox-intestinal | 31490 | 69980\n'
           'pack-marca2 | 32990 | 59980')
s, t = _cl.token(); TEMA = _cl.tema_main(s, t)
KEY = 'sections/marca2-ea2-grid.liquid'
src = _cl.asset(s, t, KEY)
assert 'precios_cyber' not in src, 'ya parchada'
bk = os.path.join(BK, '_marca2-ea2-grid_antes_precios_%d.liquid' % TEMA)
if not os.path.exists(bk):
    io.open(bk, 'w', encoding='utf-8').write(src)

VIEJO = "            assign saving = v.compare_at_price | minus: v.price\n"
NUEVO = """            assign c_price = v.price
            assign c_compare = v.compare_at_price | default: 0
            comment
              «Precios Cyber por producto»: handle | precio | tachado (en pesos). Manda sobre la variante.
            endcomment
            assign lineas = s.precios_cyber | newline_to_br | split: '<br />'
            for linea in lineas
              assign partes = linea | strip | split: '|'
              assign h = partes[0] | strip
              if h == product.handle and partes.size > 1
                assign c_price = partes[1] | strip | remove: '.' | remove: '$' | times: 100
                if partes.size > 2
                  assign c_compare = partes[2] | strip | remove: '.' | remove: '$' | times: 100
                endif
              endif
            endfor
            assign saving = c_compare | minus: c_price
"""
assert src.count(VIEJO) == 1
src = src.replace(VIEJO, NUEVO)
REEMPLAZOS = [
    ("if v.compare_at_price > v.price\n                      assign pct = v.compare_at_price | minus: v.price | times: 100.0 | divided_by: v.compare_at_price | round",
     "if c_compare > c_price\n                      assign pct = c_compare | minus: c_price | times: 100.0 | divided_by: c_compare | round"),
    ('<span class="vea2-card__price">{{ v.price | money | replace: \',\', \'.\' }}</span>',
     '<span class="vea2-card__price">{{ c_price | money | replace: \',\', \'.\' }}</span>'),
    ('<s class="vea2-card__compare">{{ v.compare_at_price | money | replace: \',\', \'.\' }}</s>',
     '<s class="vea2-card__compare">{{ c_compare | money | replace: \',\', \'.\' }}</s>'),
]
for a, b in REEMPLAZOS:
    assert src.count(a) == 1, a[:60]
    src = src.replace(a, b)
AJUSTE = """    {
      "type": "textarea",
      "id": "precios_cyber",
      "label": "Precios Cyber por producto",
      "info": "Una línea por producto: handle | precio | tachado (ej. pack-marca2 | 32990 | 59980). Manda sobre el precio de la variante. Vacío = precio de la variante."
    },
    {
      "type": "text",
      "id": "button_label","""
assert src.count('    {\n      "type": "text",\n      "id": "button_label",') == 1
src = src.replace('    {\n      "type": "text",\n      "id": "button_label",', AJUSTE)
print('sección parchada (%d chars)' % len(src))

# plantillas de colección que usan la grilla: solo la Cyber recibe los precios
TPL = 'templates/collection.marca2-ea2.json'
raw = _cl.asset(s, t, TPL)
cab = re.match(r'^\s*/\*.*?\*/\s*', raw, re.S)
tpl = json.loads(raw[cab.end():] if cab else raw)
grid = next(k for k, v in tpl['sections'].items() if v['type'] == 'marca2-ea2-grid')
tpl['sections'][grid]['settings']['precios_cyber'] = PRECIOS
print('plantilla', TPL, 'sección', grid, tpl['sections'][grid]['settings'].get('products'))
if SECO:
    sys.exit()
io.open(os.path.join(BK, '_collection.marca2-ea2_antes_precios_%d.json' % TEMA), 'w', encoding='utf-8').write(raw)
_cl.asset(s, t, KEY, src)
# OJO: si la plantilla sube justo después de la sección, Shopify aún no conoce el ajuste nuevo y lo BOTA sin error
import time
for intento in range(4):
    time.sleep(10)
    _cl.asset(s, t, TPL, (cab.group(0) if cab else '') + json.dumps(tpl, ensure_ascii=False, indent=2))
    if 'precios_cyber' in _cl.asset(s, t, TPL):
        break
else:
    sys.exit('la plantilla no guardó precios_cyber')
print('subido al tema', TEMA)
