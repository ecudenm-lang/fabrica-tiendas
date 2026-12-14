# -*- coding: utf-8 -*-
"""FICHA DE NUMEROS del ajo UK. Calcula M y lo carga en el hub.

DE DONDE SALE EL METODO
  De la ficha de la casa (Google Sheets, "FICHA DE NUMEROS - [TIENDA] v1.1"). Las letras
  son las suyas, no inventadas:

    I = A - B - C - (D% x A) - (E% x A)      margen de contribucion por pedido
    J = F / G                                 costo fijo por pedido
    K = I                                     CPA breakeven BRUTO (contribucion = 0)
    L = K - J                                 CPA breakeven NETO, el techo real
    O = (A / K) + 1                           ROAS objetivo, "la regla del +1" (EVOLVE 1.5)
    M = A / O                                 CPA OBJETIVO. Gobierna el kill (3xM),
                                              el cost cap de la zombie (0,8xM) y el piso
                                              de presupuesto por batch (3xM).
    N = A / L                                 ROAS breakeven

POR QUE EN USD Y NO EN LIBRAS
  Porque M gobierna el kill rule (3xM) y se compara contra el gasto que reporta Meta, y la
  cuenta UK-ADC37 esta en USD. Si M queda en libras, la regla del dia 3 compara peras con
  manzanas. Los precios de venta son en GBP y se convierten aqui.

QUE ESTABA MAL EN LA FICHA VIEJA
  1. A = $80,83 no corresponde a la oferta real: una unidad son GBP 29,99, que al cambio
     de hoy son unos $41. El AOV de $80,83 venia de otra tienda o de otro mix.
  2. G = 2 pedidos/mes hacia que J = $224 por pedido y que L y N salieran NEGATIVOS. No es
     un error de formula: es cierto que con 2 pedidos al mes los fijos no se cubren. Pero
     como numero de operacion no sirve, asi que aqui L y N se dan a varios volumenes.
  3. Los COGS cambiaron. La tabla de bundles (1x 6,80 / 3x 16,60 / 5x 26,40) esta obsoleta.

RECALCULO 26-ago: LA OFERTA CAMBIO A 1+1
  El variant UK subio a GBP 39,99 y Kaching vende por tramos con precio especifico y
  redondeo .99: 2 pouches GBP 39,99 (BUY 1 GET 1 FREE) / 4 por 69,99 / 6 por 99,99. El
  widget no ofrece comprar 1, asi que la oferta de ENTRADA — lo que la regla del producto
  sin historial llama "el precio de la oferta de 1 unidad" — es ahora el pack de 2.
  Verificado contra las compras del hub: $54,52 = 39,99 x 1,3634 exacto.
"""
import io
import json
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

FX = 1.3634            # GBP -> USD, 25-ago-2026 (ejemplo.com)
MONEDA = 'USD'

# Precios de venta EN LIBRAS, de la oferta viva (26-ago: tramos Kaching 1+1 / 2+2 / 3+3;
# no se puede comprar 1 suelto)
PRECIO_GBP = {2: 39.99, 4: 69.99, 6: 99.99}

# COGS LANDED por pack, en USD — producto + flete + ultima milla. Confirmado por el
# usuario el 25-ago, asi que B no lleva nada encima y M no se mueve por este lado.
COGS_USD = {1: 5.30, 2: 7.70, 3: 10.30, 4: 12.80, 5: 15.60, 6: 18.20, 7: 21.20}

D_FEES = 0.0608        # pasarela + Shopify, de payouts reales
E_PROV = 0.0300        # contracargos, fallidas, reembolsos
F_FIJOS = 448.71       # costos fijos mensuales asignables
C_ENVIO = 0.00         # envio UK gratis y ya contemplado en el landed


def ficha(A, B, etiqueta):
    d = A * D_FEES
    e = A * E_PROV
    I = A - B - C_ENVIO - d - e
    K = I
    O = (A / K) + 1
    M = A / O
    return dict(etiqueta=etiqueta, A=A, B=B, fees=d, prov=e, I=I, K=K, O=O, M=M)


def linea(f):
    print('  %-34s A=$%6.2f  B=$%5.2f  I=$%6.2f  O=%.2f  M=$%6.2f'
          % (f['etiqueta'], f['A'], f['B'], f['I'], f['O'], f['M']))


print('FICHA DE NUMEROS - ajo UK - %s - FX GBP/USD %.4f' % (MONEDA, FX))
print('')
print('bundles vivos:')
for u in sorted(PRECIO_GBP):
    p = PRECIO_GBP[u] * FX
    c = COGS_USD[u]
    print('  %dx  GBP %6.2f = $%6.2f   COGS $%5.2f (%.2f/u)   margen bruto $%6.2f  (%.0f%%)'
          % (u, PRECIO_GBP[u], p, c, c / u, p - c, 100 * (p - c) / p))
print('')

# ── escenario 1: la regla de la ficha para producto sin historial ────────────────
# "PRODUCTO NUEVO SIN HISTORIAL: escribe el precio de la oferta de 1 unidad + el envio que
# cobras, y en B el COGS de ESA MISMA unidad. Cambia a AOV blended a los ~30 pedidos."
# Desde el 26-ago la oferta de entrada es el 1+1 (2 pouches, no se vende 1 suelto).
f1 = ficha(PRECIO_GBP[2] * FX, COGS_USD[2], '1 · oferta de entrada 1+1 (2 pouches)')

# ── escenario 2: mix. Es una SUPOSICION y hay que decirlo ────────────────────────
MIX = {2: 0.50, 4: 0.35, 6: 0.15}
A2 = sum(PRECIO_GBP[u] * FX * w for u, w in MIX.items())
B2 = sum(COGS_USD[u] * w for u, w in MIX.items())
f2 = ficha(A2, B2, '2 · mix 50/35/15 (SUPUESTO)')

print('los dos escenarios:')
linea(f1)
linea(f2)
print('')
print('  El ROAS objetivo sale casi igual en los dos (%.2f y %.2f) porque el margen '
      'relativo apenas cambia' % (f1['O'], f2['O']))
print('  entre bundles. Lo que se mueve con el mix es A, y con A se mueve M.')
print('')

# ── J, L y N a distintos volumenes: con G=2 no significan nada ───────────────────
print('costo fijo por pedido y techo real, segun el volumen (escenario 1):')
print('  %8s %10s %12s %10s' % ('pedidos', 'J = F/G', 'L = K - J', 'N = A/L'))
for G in (2, 10, 30, 100, 300, 800):
    J = F_FIJOS / G
    L = f1['K'] - J
    N = (f1['A'] / L) if L > 0 else None
    print('  %8d %10.2f %12s %10s'
          % (G, J, ('%.2f' % L) if L > 0 else 'NEGATIVO',
             ('%.2f' % N) if N else '—'))
print('')
print('  Con los 2 pedidos/mes de la ficha vieja, L y N son negativos y no sirven para')
print('  operar. Dejan de estorbar pasados unos 30 pedidos al mes.')
print('')

# ── lo que esto implica para la campana que ya esta corriendo ────────────────────
PRESUP = 480.0
ADSETS = 16
for f in (f1, f2):
    piso = 3 * f['M']
    print('%s' % f['etiqueta'])
    print('   kill del dia 3 por adset:      3 x M = $%.2f' % piso)
    print('   cost cap de la zombie:       0,8 x M = $%.2f' % (0.8 * f['M']))
    print('   piso de presupuesto por batch: 3 x M = $%.2f/dia' % piso)
    print('   con $%.0f/dia eso da para %.1f batches, y tenemos %d'
          % (PRESUP, PRESUP / piso, ADSETS))
    print('')

salida = dict(fx=FX, moneda=MONEDA, precios_gbp=PRECIO_GBP, cogs_usd=COGS_USD,
              escenario_1=f1, escenario_2=f2, mix_supuesto=MIX,
              fees=D_FEES, provisiones=E_PROV, fijos_mes=F_FIJOS)
io.open(r'D:\CarpetaAnterior\growth-marca3\_ficha_uk.json', 'w',
        encoding='utf-8', newline='\n').write(
    json.dumps(salida, ensure_ascii=False, indent=1))
print('escrito _ficha_uk.json')
