# -*- coding: utf-8 -*-
"""11-nov-2026 (pedido del usuario): la reseña va en el separador «O» del checkout
(shopify.checkout.alternative_payment_method_banner.or) y «Pago exprés» vuelve al texto de Shopify (se borra la clave)."""
import json, sys, time
sys.path.insert(0, '.'); sys.stdout.reconfigure(encoding='utf-8')
import _vt as V
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
ESP = ' ' * 30
REVIEW = ESP + '★★★★★' + ESP + '"Llevo dos meses y mi presión ya no se dispara. Y cero olor a ajo"' + ESP + '–⁠ Cliente Verificado' + ESP
d = json.loads(V.asset(TEMA, 'locales/es.json'))
b = d['shopify']['checkout'].setdefault('alternative_payment_method_banner', {})
b.pop('express_checkout', None)
b['or'] = REVIEW
V.asset(TEMA, 'locales/es.json', json.dumps(d, ensure_ascii=False, indent=2))
time.sleep(4)
for i in range(2):
    v = json.loads(V.asset(TEMA, 'locales/es.json'))['shopify']['checkout']['alternative_payment_method_banner']
    print(i, json.dumps(v, ensure_ascii=False))
assert v.get('or') == REVIEW and 'express_checkout' not in v
print('OK')
