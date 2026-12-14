# -*- coding: utf-8 -*-
"""Ensamblador de prompts del ajo UK. Los bloques inmutables salen de `_bloques_ajo.json`.

EL PROBLEMA QUE RESUELVE
  Los bloques que no pueden faltar —la regla del pouch, los deletreos exactos, el veto—
  vivian copiados dentro de cada script. Y un bloque que hay que acordarse de copiar es un
  bloque que algun dia no se copia. Ya paso dos veces, y las dos costaron dinero:
    · escribi un cascaron mas corto para la nota, se cayo la linea que forzaba «Quick
      Notes», y las cinco notas salieron con el marco en ESPANOL;
    · monte la pizarra v4 sin los deletreos y salio «Foud Supplement · 30 SOFNOG»,
      «Glutan Free», y dos pouches rediseñados — uno de ellos crema con un logo verde.

COMO FUNCIONA
  `arma(...)` concatena los bloques por nombre y **falla si falta uno de los obligatorios**.
  No hay forma de tirar una pieza con pouch sin la regla de oro y sin los deletreos: el
  script no llega a la API.

  El orden importa: el bloque del pouch va PRIMERO porque es lo que ancla la referencia de
  imagen, y el veto va el ULTIMO porque es lo que cierra.
"""
import io
import json
import os

RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_bloques_ajo.json')
B = json.load(io.open(RUTA, encoding='utf-8'))


def bloque(nombre):
    """Un bloque suelto. Falla si no existe, en vez de devolver cadena vacia."""
    if nombre not in B or not isinstance(B[nombre], str):
        raise KeyError('bloque «%s» no existe en _bloques_ajo.json' % nombre)
    return B[nombre]


def arma(cuerpo, con_pouch=True, extra=()):
    """Monta el prompt final.

    cuerpo    : el texto propio de la pieza (composicion, dibujo, textos).
    con_pouch : False solo para piezas que NO llevan envase — entonces se saltan la regla
                del pouch y los deletreos, y se prohibe que aparezca.
    extra     : nombres de bloques opcionales a insertar antes del cuerpo (p. ej. 'vaso').
    """
    partes = []
    if con_pouch:
        for n in B['obligatorios']:
            partes.append(bloque(n))
    else:
        partes.append('No product, pouch, packet, bottle or supplement appears anywhere '
                      'in the picture.')
    for n in extra:
        partes.append(bloque(n))
    partes.append(cuerpo)
    partes.append(bloque('veto') if not con_pouch else '')
    return ' '.join(p for p in partes if p)


def comprueba(prompt, con_pouch=True):
    """Aserciones sobre el prompt YA montado. Se corre antes de gastar creditos."""
    fallos = []
    if con_pouch:
        for clave, texto in (('regla del pouch', 'RECOGNISABLY THE SAME PRODUCT'),
                             ('deletreos', 'Odourless Aged Garlic Extract'),
                             ('deletreos', '30 Softgels'),
                             ('badges', 'High Potency')):
            if texto not in prompt:
                fallos.append('falta %s (%s)' % (clave, texto))
    if 'MCT' not in prompt:
        fallos.append('falta la prohibicion de MCT')
    for prohibido in ('NHS', 'mmHg'):
        if prohibido in prompt:
            fallos.append('el prompt menciona %s' % prohibido)
    return fallos
