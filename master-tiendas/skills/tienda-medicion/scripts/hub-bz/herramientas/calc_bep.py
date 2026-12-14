#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
calc_bep.py — de dónde salen los bep_roas del config. Ejecutable, para que nadie
tenga que creerme una cuenta hecha a mano.

    bep_roas = 1 / margen_de_contribución
    margen   = (AOV - costo_producto_del_pedido - fee_pasarela) / AOV

FUENTES (todas verificadas 2026-07-16, ninguna inventada):
  - AOV y pouches/pedido : Shopify, últimos 100 pedidos pagados (05-jul → 15-jul).
  - Costo por país/cantidad: tabla del proveedor (WhatsApp 11-jul), USD, ENVÍO INCLUIDO.
  - Fee 5.90%            : EFECTIVO, no el de tabla. 82 cargos reales de Shopify
                           Payments: $5.505,44 brutos → $325,06 de comisión.
                           El de lista (~2.9%+30¢) daría un BEP optimista = mentira.
"""

# costo del PEDIDO según cuántos pouches lleva (tabla proveedor, envío incluido)
COSTO = {
    "USA":    {1: 8.20, 2: 14.40, 3: 20.60, 4: 26.80, 5: 33.00, 6: 39.20, 7: 45.40},
    "Spain":  {1: 8.40, 2: 14.80, 3: 21.20, 4: 27.60, 5: 34.00, 6: 40.40, 7: 46.80},
    "Mexico": {1: 6.90, 2: 11.80, 3: 16.70, 4: 21.60, 5: 26.50, 6: 31.40, 7: 36.30},
    "Chile":  {1: 6.50, 2: 11.00, 3: 15.50, 4: 20.00, 5: 24.50, 6: 29.00, 7: 33.50},
}

FEE = 0.059  # efectivo, medido

# lo que pasa de verdad en cada mercado (Shopify)
MERCADOS = [
    # (key config, tabla de costo, AOV USD, pouches por pedido, pedidos en la muestra)
    ("Spain",     "Spain",  63.12, 2.10, 50),
    ("Mexico",    "Mexico", 67.09, 2.45, 38),
    ("UsaLatino", "USA",    76.62, 2.83, 12),
]


def costo_pedido(pais, pouches):
    """Interpola entre los tramos de la tabla. La tabla es por unidad entera y el
    promedio no lo es: 2,10 pouches = el costo de 2 + el 10% del salto al 3º."""
    t = COSTO[pais]
    lo = int(pouches)
    hi = lo + 1
    if lo < 1:
        return t[1] * pouches
    if hi not in t:
        return t[max(t)]
    return t[lo] + (pouches - lo) * (t[hi] - t[lo])


print("=" * 74)
print("BEP por mercado — Marca3")
print("=" * 74)
print("%-11s %8s %8s %9s %8s %8s %7s" % ("mercado", "AOV", "pouches", "costo", "fee", "margen", "BEP"))
print("-" * 74)

for key, pais, aov, pouches, n in MERCADOS:
    costo = costo_pedido(pais, pouches)
    fee = aov * FEE
    contrib = aov - costo - fee
    margen = contrib / aov
    bep = 1 / margen
    print("%-11s %8.2f %8.2f %9.2f %8.2f %7.1f%% %7.3f" % (key, aov, pouches, costo, fee, margen * 100, bep))

print("-" * 74)
print("""
LO QUE ESTO ASUME (si algo de esto es falso, el BEP cambia):

1. El ebook y el 'Regalo Misterioso' entran en el AOV con costo ~0 (son digitales).
   Aparecen en 89 y 54 de los 100 pedidos: si el regalo es FÍSICO y cuesta plata,
   este BEP está optimista y hay que sumarlo.
2. La tabla del proveedor incluye el envío (dicho por el usuario).
3. No hay reembolsos/chargebacks en la cuenta. Cada punto de refund sube el BEP.
4. LATAM (PE/EC/CO/PY) NO tiene costo en la tabla del proveedor -> sin BEP.
   No uso Chile como proxy: es otro país y otro envío. Falta el dato.
""")
