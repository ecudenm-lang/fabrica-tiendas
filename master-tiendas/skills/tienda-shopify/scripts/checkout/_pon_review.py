# -*- coding: utf-8 -*-
"""11-nov-2026: calco de Marca4. El título «Pago exprés» del checkout pasa a ser una reseña.
Clave shopify.checkout.alternative_payment_method_banner.express_checkout en locales/es.json del tema publicado.
Respaldo: _es_json_antes_2026-11-11.json"""
import io, json, sys
sys.path.insert(0, '.'); sys.stdout.reconfigure(encoding='utf-8')
import _vt as V
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
ESP = ' ' * 30
REVIEW = ESP + '★★★★★' + ESP + '"Llevo dos meses y mi presión ya no se dispara. Y cero olor a ajo"' + ESP + '–⁠ Cliente Verificado' + ESP
d = json.loads(V.asset(TEMA, 'locales/es.json'))
b = d.setdefault('shopify', {}).setdefault('checkout', {}).setdefault('alternative_payment_method_banner', {})
b['express_checkout'] = REVIEW
b.setdefault('or', 'O')
V.asset(TEMA, 'locales/es.json', json.dumps(d, ensure_ascii=False, indent=2))
for i in range(2):
    v = json.loads(V.asset(TEMA, 'locales/es.json'))['shopify']['checkout']['alternative_payment_method_banner']
    assert v['express_checkout'] == REVIEW, v
print('OK', json.dumps(v, ensure_ascii=False))
