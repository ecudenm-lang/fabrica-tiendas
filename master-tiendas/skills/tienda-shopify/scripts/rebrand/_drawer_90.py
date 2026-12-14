# -*- coding: utf-8 -*-
"""El drawer del carrito decia «Garantía de 60 Días» y toda la tienda dice 90.

Encontrado el 4-sep en la caza de congruencia: es el `h2` del cart drawer, el que se abre
JUSTO al agregar al carrito. No es un liquid: es el ajuste `money_back_guarantee_text` del
bloque `cart_money_back_guarantee_LgTUC6` en `config/settings_data.json`, o sea GLOBAL del
tema. Estaba en español para todos los mercados (los ingleses del ajo ya lo veian en
español), asi que cambiarlo a 90 no rompe nada que no estuviera roto: cuando se retome el
ajo UK (garantia 60) hay que gatearlo por locale, como el «Ahorras» del drawer.

Metodo de la casa: reemplazo LITERAL sobre el JSON, `json.loads` de validacion antes de
subir, y copia de seguridad en `backup_tema/`.
"""
import io
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _pdp as P  # noqa: E402

KEY = 'config/settings_data.json'
VIEJO = 'Garantía de 60 Días'
NUEVO = 'Garantía de 90 Días'


def main():
    shop, tok = P.token()
    crudo = P.asset(shop, tok, KEY)
    bk = os.path.join(P.RAIZ, 'backup_tema', '_settings_data_antes_drawer90.json')
    if not os.path.exists(bk):
        io.open(bk, 'w', encoding='utf-8').write(crudo)
        print('  copia de seguridad ->', bk)
    n = crudo.count(VIEJO)
    print('  «%s» aparece %d vez/veces' % (VIEJO, n))
    if n == 0:
        print('  nada que cambiar'); return
    nuevo = crudo.replace(VIEJO, NUEVO)
    json.loads(nuevo)
    P.asset(shop, tok, KEY, nuevo)
    # verificar releyendo, no confiando en el PUT
    releido = P.asset(shop, tok, KEY)
    print('  releido: %d de 60 · %d de 90' % (releido.count(VIEJO), releido.count(NUEVO)))
    # y en vivo, con cache-buster
    import urllib.request
    u = ('https://ejemplo.com'
         % time.time())
    h = urllib.request.urlopen(urllib.request.Request(
        u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'ignore')
    print('  en vivo (PDP): «60 Días» %d · «90 Días» %d' % (h.count('60 Días'), h.count('90 Días')))


if __name__ == '__main__':
    main()
