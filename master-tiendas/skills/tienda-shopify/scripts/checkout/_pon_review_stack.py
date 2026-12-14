# -*- coding: utf-8 -*-
"""11-nov-2026: reseña del separador «O» del checkout apilada en 3 líneas centradas (estrellas / frase / cliente).
El checkout (plan Grow, sin extensiones) colapsa \n y U+2028: cada línea va pegada con NBSP y las estrellas y la firma
llevan NBSP simétricos (20 y 12) para que no quepan junto a la frase. Probado a 360/390/430/1280 px: 3 líneas, centradas.
La frase pegada mide ~294 px: a 320 px de pantalla se saldría (celulares muy viejos)."""
import json, sys, time
sys.path.insert(0, '.'); sys.stdout.reconfigure(encoding='utf-8')
import _vt as V
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
NB = '\u00a0'
def g(s): return s.replace(' ', NB)
def pad(t, k): return NB * k + g(t) + NB * k
REVIEW = pad('★★★★★', 20) + ' ' + g('"Mi presión ya no se dispara y cero olor a ajo"') + ' ' + pad('–\u2060 Cliente Verificado', 12)
d = json.loads(V.asset(TEMA, 'locales/es.json'))
d['shopify']['checkout']['alternative_payment_method_banner']['or'] = REVIEW
V.asset(TEMA, 'locales/es.json', json.dumps(d, ensure_ascii=False, indent=2))
time.sleep(4)
for i in range(2):
    v = json.loads(V.asset(TEMA, 'locales/es.json'))['shopify']['checkout']['alternative_payment_method_banner']
assert v['or'] == REVIEW and 'express_checkout' not in v; print('OK guardado')
