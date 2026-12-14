# -*- coding: utf-8 -*-
"""Rótulo rojo «Ahorra X% OFF» de las barras de Kaching (script global de layout/theme.liquid).
El script calcula el % contra el precio tachado de la barra y, si no hay tachado, pone 50% fijo.
Cambio (02-oct): una plantilla puede fijar el % real con  window.__kachingAhorroPct = N  ; sin esa
variable todo sigue igual. La plantilla Cyber Early la fija en 10: el pack 2+1 a $31.490 cuesta $3.500
menos (−10%) que el 1+1 habitual de $34.990 (HANDOFF Cyber Marca2, sección 1).
Respaldo de theme.liquid en chile\\cyber_early\\_theme_antes_2026-10-02.liquid (se lee de ahí: repetible)."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BK = r'D:\apify\marca2\chile\cyber_early'
PCT = 70
s, t = _cl.token()

v = io.open(os.path.join(BK, '_theme_antes_2026-10-02.liquid'), encoding='utf-8').read()
viejo = '      function calcDiscount(container) {\n'
assert v.count(viejo) == 1
v = v.replace(viejo, viejo + '        if (window.__kachingAhorroPct) return window.__kachingAhorroPct; // % real fijado por la plantilla\n')
_cl.asset(s, t, 'layout/theme.liquid', v)
print('theme.liquid ok')

TPL = 'templates/product.marca2-pdp-2-1-early.json'
raw = _cl.asset(s, t, TPL)
cab = re.match(r'^\s*/\*.*?\*/\s*', raw, re.S)
tpl = json.loads(raw[cab.end():] if cab else raw)
b = tpl['sections']['main']['blocks']['pdp21_kaching_extras']['settings']
linea = '<script>window.__kachingAhorroPct = %d;</script>\n' % PCT
b['custom_liquid'] = re.sub(r'<script>window\.__kachingAhorroPct = \d+;</script>\n', '', b['custom_liquid'])
b['custom_liquid'] = linea + b['custom_liquid']
_cl.asset(s, t, TPL, (cab.group(0) if cab else '') + json.dumps(tpl, ensure_ascii=False, indent=2))
print('plantilla early ok:', b['custom_liquid'][:120].replace('\n', ' | '))
