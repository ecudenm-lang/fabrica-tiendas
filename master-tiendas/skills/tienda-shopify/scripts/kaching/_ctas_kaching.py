# -*- coding: utf-8 -*-
"""Plantilla marca2-pdp-2-1: todos los CTA «QUIERO MI 1+1 GRATIS» bajan al bloque de packs de Kaching.
- sections/pdp21-comparativa y pdp21-garantia: buscaban [id*='kaching_bundles_app_block'] (no existe aquí) y además
  un listener del tema sobre los href="#…" cancelaba el scroll: se corta con stopImmediatePropagation.
- La barra fija (sticky-atc-pdp21) se deja agregando al carrito, por decisión del usuario.
Respaldos en backup_tema\\_*_2026-10-01.liquid (se leen de ahí, así el script es repetible)."""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl

BK = r'D:\apify\marca2\chile\backup_tema'
DESTINO = "(document.querySelector('kaching-bundles-block')||document.querySelector('.kaching-bundles__bars'))"

s, t = _cl.token()
for n in ['pdp21-comparativa', 'pdp21-garantia']:
    v = io.open(os.path.join(BK, '_%s_2026-10-01.liquid' % n), encoding='utf-8').read()
    viejo = "document.querySelector('[id*=\\'kaching_bundles_app_block\\']')"
    assert viejo in v, n
    nuevo = v.replace(viejo, DESTINO).replace('window.scrollY-150', 'window.scrollY-100').replace('event.preventDefault();var k=', 'event.preventDefault();event.stopImmediatePropagation();var k=')
    _cl.asset(s, t, 'sections/%s.liquid' % n, nuevo)
    print(n, 'ok', v.count(viejo))

# La barra fija (snippets/sticky-atc-pdp21) NO se toca: el usuario la quiere agregando al carrito (decisión 01-oct).
