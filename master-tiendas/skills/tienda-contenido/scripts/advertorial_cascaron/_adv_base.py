# -*- coding: utf-8 -*-
"""Cascaron compartido de los advertoriales chilenos.

Reusa TAL CUAL el CSS, la barra fija y su script de `_advertorial_cl.py` (el que corre),
para que los advertoriales por capa se vean como la misma casa y hereden los arreglos ya
pagados: el fixed colgado del body, el avatar redondo re-anclado, la barra que aparece
pasada una pantalla y media y se esconde cuando entra la oferta.

Lo unico que cambia entre advertoriales es el CUERPO: cada capa tiene su fichero
(`_advertorial_quirofano.py`, `_advertorial_calendula.py`) con su copy y sus aserciones.
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _advertorial_cl as base  # noqa: E402

RAIZ = base.RAIZ
PDP = base.PDP
CTA = ('<div class="pc-cta-wrap pc-cta-mid"><a class="pc-cta" href="%s">'
       'Revisar disponibilidad ›</a></div>' % PDP)


def _partes():
    """CSS de arriba y (sticky + script) de abajo del advertorial que corre."""
    doc = base.html({})
    ini = doc.index('<div class="pc-ad">')
    fin = doc.index('<div class="pc-sticky"')
    return doc[:ini], doc[fin:]


def arma(cuerpo, urls):
    """cuerpo = HTML entre <div class="pc-ad"> y su cierre, con {clave} de imagen y {{CTA}}."""
    css, cola = _partes()
    doc = css + '<div class="pc-ad">\n' + cuerpo + '\n<div style="height:78px"></div>\n</div>\n' + cola
    for k, v in urls.items():
        doc = doc.replace('{%s}' % k, v)
    doc = doc.replace('{PDP}', PDP).replace('{{CTA}}', CTA)
    return doc


def publica(handle, titulo, cuerpo, urls, prohibidos=(), fichero=None):
    doc = arma(cuerpo, urls)
    faltan = [x for x in ('{0', '{1', '{{', '{PDP}') if x in doc]
    if faltan:
        raise SystemExit('quedaron marcadores sin sustituir: %s' % faltan)
    for viejo in ('alegrestienda', '$499', '$999', '30 días', '60 días', '60 Días', 'gafas',
                  'móvil', 'conducir', 'México', 'MXN', '008f98') + tuple(prohibidos):
        if viejo in doc:
            raise SystemExit('quedo «%s» en el advertorial' % viejo)
    if fichero:
        io.open(os.path.join(RAIZ, 'advertorial', fichero), 'w', encoding='utf-8').write(doc)

    shop, tok = base.token()
    r = base.rest(shop, tok, 'pages.json?handle=%s' % handle)
    ex = (r.get('pages') or [None])[0]
    datos = {'page': {'title': titulo, 'handle': handle, 'body_html': doc, 'published': True}}
    if ex:
        base.rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
        print('  actualizada la página existente (id %s)' % ex['id'])
    else:
        rr = base.rest(shop, tok, 'pages.json', datos, 'POST')
        print('  página creada (id %s)' % rr['page']['id'])
    print('  %d caracteres · https://ejemplo.com' % (len(doc), handle))
    return doc
