# -*- coding: utf-8 -*-
"""Dos arreglos: el subrayado del subtitulo (como el ajo) y la foto rota en movil.

1 · EL SUBTITULO, COPIANDO LA ESTRUCTURA DEL AJO
  En `product.ajo-v4.json` el subtitulo del buy box no es un parrafo plano: tiene una
  arquitectura de tres tramos, y es lo que le da el ritmo.

    <strong>Helps lower your blood pressure and keep cholesterol at healthy levels</strong>
    with the power of Japanese aged garlic —
    <span style="text-decoration:underline"> no bad breath, no reflux, and none of the
    side effects of medication.</span>

  O sea: **el beneficio en negrita**, el mecanismo en texto plano, y **la frase que mata la
  objecion, subrayada**. El subrayado no es decoracion: cae siempre sobre el «sin nada de lo
  malo», que es lo ultimo que el lector necesita oir antes del precio.

  El nuestro era un parrafo corrido sin negrita ni subrayado. Se reescribe con los mismos
  tres tramos. Y la linea de resenas hace lo mismo en el ajo —«Excellent» en negrita y el
  volumen de resenas subrayado—, asi que va igual.

2 · LA FOTO DE LA SECCION DE LA SOLUCION, ROTA EN MOVIL
  Medido a 390 px con emulacion real: la foto del PROBLEMA mide **350x235** y llena la
  columna; la de la SOLUCION mide **280 dentro de un contenedor de 350**. Deja 70 px de aire
  a los lados, y como la seccion verde de la formula arranca pegada justo debajo, el
  conjunto se lee como una imagen cortada que se funde con lo siguiente.

  La causa es que la seccion del problema trae dos variantes de imagen —`ps-image--mobile` y
  `ps-image--desktop`— y la de la solucion solo trae una, dimensionada para escritorio. Se
  iguala por CSS y se le da aire por abajo.

  Ojo con el metodo: esto NO se puede diagnosticar con una captura de `--window-size=390`
  a secas. Una captura asi, con la ventana muy alta, salio con TODO el texto cortado y
  parecia un desbordamiento general; medido con `Emulation.setDeviceMetricsOverride`
  resulto que `scrollWidth` era exactamente 390 y no habia tal desbordamiento. La captura
  mentia. Herramienta: `scripts/_mide_movil.py`.
"""
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')
TEMA = 123456789012
API = '2025-01'
PDP = 'templates/product.marca4.json'

SUB = ('<p><strong>Recupera la nitidez que los años te fueron quitando</strong> — leer la '
       'letra chica, manejar de noche sin que las luces te encandilen, reconocer una cara '
       'antes de que te salude —<span style="text-decoration:underline"> dos sprays sobre '
       'el párpado cerrado, sin gotas y sin pastillas.</span></p>')

RESENAS = ('<p>Calificación 4.8<strong> «Excelente» | </strong>'
           '<span style="text-decoration:underline">+10.000 opiniones verificadas</span>'
           '<br/></p>')

CSS = """
{% comment %}
  16. la foto de la seccion de la SOLUCION, en movil.
      Medido a 390 px: la del PROBLEMA sale 350x235 y llena la columna; esta salia 280
      dentro de un contenedor de 350, con 70 px de aire a los lados, y la seccion verde de
      la formula arrancaba pegada debajo. La del problema trae variante de movil
      (`ps-image--mobile`) y esta no, asi que se iguala aqui.
{% endcomment %}
<style>
@media (max-width: 749px){
  html body [id*="solution_statement"] .ss-image{
    width:100% !important; max-width:100% !important; margin:0 0 18px !important;
    display:block !important;
  }
  html body [id*="solution_statement"] .ss-image img{
    width:100% !important; max-width:100% !important; height:auto !important;
    display:block !important; margin:0 !important;
  }
}
</style>
"""


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def asset(shop, tok, key, valor=None):
    base = 'https://%s/admin/api/%s/themes/%s/assets.json' % (shop, API, TEMA)
    if valor is None:
        req = urllib.request.Request(base + '?asset[key]=' + urllib.parse.quote(key),
                                     headers={'X-Shopify-Access-Token': tok})
        return json.loads(urllib.request.urlopen(req, timeout=120).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=180).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:400]))
        raise


def main():
    shop, tok = token()
    d = json.loads(asset(shop, tok, PDP))
    B = d['sections']['main']['blocks']

    B['custom_text_VEHNzL']['settings']['description'] = SUB
    print('  subtitulo con negrita + subrayado, como el ajo')

    B['reviews_R4dtXw']['settings']['rating_text_content'] = RESENAS
    print('  linea de reseñas igual: «Excelente» en negrita, el volumen subrayado')

    cl = d['sections']['accent_fix']['settings']['custom_liquid']
    if 'solution_statement"] .ss-image' in cl:
        print('  el CSS de la foto ya estaba')
    else:
        d['sections']['accent_fix']['settings']['custom_liquid'] = cl + CSS
        print('  CSS de la foto de la solucion en movil añadido')

    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(crudo)
    asset(shop, tok, PDP, crudo)
    print('publicado')


if __name__ == '__main__':
    main()
