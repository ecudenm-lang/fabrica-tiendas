# -*- coding: utf-8 -*-
"""Extrae como COMUNICA el vendedor original: aperturas, promesas y cierres.

Existe porque el copy que escribi para la PDP explicaba el PRODUCTO («aporta luteina de
flor de calendula sobre el parpado cerrado») en vez del BENEFICIO. El original hace lo
contrario, y la forma de verlo es leer sus primeras lineas seguidas.
"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(RAIZ, 'assets', 'ads_marca4', '_COPIES.md')

t = io.open(F, encoding='utf-8').read()
bloques = t.split('\n## ')

print('=' * 78)
print('APERTURAS — la primera linea de cada anuncio en vivo')
print('=' * 78)
for b in bloques[1:]:
    nombre = b.split('\n')[0]
    m = re.search(r'### copy\s*\n+```\n(.*?)\n```', b, re.S)
    if not m:
        continue
    lineas = [l.strip() for l in m.group(1).strip().split('\n') if l.strip()]
    if not lineas:
        continue
    print()
    print('-- %s' % nombre[:50])
    for l in lineas[:3]:
        print('   %s' % l[:150])

print()
print('=' * 78)
print('FRASES DE BENEFICIO — lo que prometen, no lo que es')
print('=' * 78)
texto = t.lower()
patrones = [
    r'[^.\n]{0,90}(?:read|reading)[^.\n]{0,70}\.',
    r'[^.\n]{0,90}(?:drive|driving|night)[^.\n]{0,70}\.',
    r'[^.\n]{0,90}(?:glasses)[^.\n]{0,70}\.',
    r'[^.\n]{0,90}(?:see|vision)[^.\n]{0,60}(?:clear|sharp|again)[^.\n]{0,40}\.',
]
vistos = set()
for p in patrones:
    for m in re.finditer(p, texto):
        f = re.sub(r'\s+', ' ', m.group(0)).strip()
        if 25 < len(f) < 150 and f not in vistos:
            vistos.add(f)
            print('   · %s' % f)
