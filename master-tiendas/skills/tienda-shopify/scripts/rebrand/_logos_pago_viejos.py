# -*- coding: utf-8 -*-
"""22-sep-2026: vuelve los logos de pago de la PDP a los ANTIGUOS (los del bloque
`payment_icons` del 30-ago: Mastercard, Visa, American Express, PayPal, Shop Pay, Apple Pay,
Google Pay) en vez de Visa/Mastercard/Mercado Pago/Webpay/Apple Pay/Google Pay.

Los SVG salen del propio tema (`snippets/payment-icons.liquid`, guardado en
backup_tema/_payment-icons_snippet.liquid); el CSS del snippet actual se conserva.
Toca `snippets/metodos-pago-logos.liquid` (lo que renderizan las PDP CL y MX por
custom_liquid) y `sections/metodos-pago.liquid` (misma fila, por si alguna plantilla la usa).
"""
import io
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _pdp_v2 import token, asset  # noqa: E402

B = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backup_tema')
ORDEN = ['Mastercard', 'Visa', 'American Express', 'PayPal', 'Shop Pay', 'Apple Pay', 'Google Pay']


def main():
    fuente = io.open(os.path.join(B, '_payment-icons_snippet.liquid'), encoding='utf-8').read()
    svgs = {}
    for m in re.findall(r'<svg.*?</svg>', fuente, re.S):
        svgs[re.search(r'<title[^>]*>([^<]*)</title>', m).group(1)] = re.sub(r'\s+', ' ', m)
    faltan = [t for t in ORDEN if t not in svgs]
    assert not faltan, faltan
    logos = '<div class="pay-logos">\n' + ''.join(
        '    <div class="pay-logo">%s</div>\n' % svgs[t] for t in ORDEN) + '  </div>\n'

    viejo = io.open(os.path.join(B, '_metodos-pago-logos_2026-09-22.liquid'), encoding='utf-8').read()
    snippet = logos + '\n' + viejo[viejo.index('<style>'):]
    sec = io.open(os.path.join(B, '_metodos-pago_2026-09-22.liquid'), encoding='utf-8').read()
    seccion = re.sub(r'<div class="pay-logos">.*?\n  </div>\n', lambda m: logos, sec, count=1, flags=re.S)
    for doc in (snippet, seccion):
        assert 'Webpay' not in doc and 'Mercado Pago' not in doc and doc.count('class="pay-logo">') == 7

    shop, tok = token()
    asset(shop, tok, 'snippets/metodos-pago-logos.liquid', snippet)
    asset(shop, tok, 'sections/metodos-pago.liquid', seccion)
    time.sleep(2)
    for k in ('snippets/metodos-pago-logos.liquid', 'sections/metodos-pago.liquid'):
        back = asset(shop, tok, k)
        print(k, re.findall(r'<title[^>]*>([^<]*)</title>', back), '| Webpay:', 'Webpay' in back)
        assert 'Webpay' not in back


if __name__ == '__main__':
    main()
