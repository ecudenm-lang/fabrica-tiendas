# -*- coding: utf-8 -*-
"""Pasa el FOOTER y las POLITICAS a Marca4.

LAS POLITICAS
  Tres de las cuatro nombran la marca a mano —devoluciones, envios y terminos— con
  **«MARCA3 WORLD»**, 27 menciones en total. La cuarta, la de privacidad, no la nombra
  ni una vez: usa la variable Liquid **`{{ shop_name }}`**, o sea que imprime el NOMBRE DE
  LA TIENDA. Por eso la de privacidad no se puede arreglar editando su texto — la unica
  forma es cambiar el nombre de la tienda.

EL CORREO Y EL DOMINIO SE QUEDAN, Y ES A PROPOSITO
  Las politicas enlazan a `correo@ejemplo.com` y a `ejemplo.com`. Ese
  correo es la UNICA via por la que un comprador reclama la garantia de 90 dias. Apuntarlo
  hoy a `ejemplo.com` —un dominio que todavia no esta comprado— deja la garantia
  sin buzon: el cliente escribe, rebota, y no hay reembolso.

  Asi que en esta pasada va **el nombre de la marca** y NO la direccion. Cambiar el dominio
  es un `--dominio` cuando el correo exista, y son treinta segundos.

EL FOOTER
  Ademas del nombre, arrastraba texto en INGLES en una tienda que vende en Chile: «Follow
  Us», «Subscribe to our emails», «Get the latest updates and special offers», «Subscribe».
  Y «Contactanos» sin tilde.
"""
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
API = '2025-01'
FOOTER = 'sections/footer-group.json'

# El nombre de la marca. El dominio y el correo NO entran aqui: ver la cabecera.
MARCA = [
    ('MARCA3 WORLD', 'MARCA4 WORLD'),
    ('Marca3 World', 'Marca4 World'),
    ('Marca3 World', 'Marca4 World'),
    ('MARCA3', 'MARCA4'),
    ('Marca3', 'Marca4'),
    ('Marca3', 'Marca4'),
]

DOMINIO = [
    ('correo@ejemplo.com', 'correo@ejemplo.com'),
    ('ejemplo.com', 'ejemplo.com'),
]

FOOTER_TEXTOS = {
    ('settings', 'newsletter_title'): 'Suscríbete y recibe nuestras novedades',
    ('settings', 'newsletter_subtitle'): 'Consejos para cuidar tu vista y ofertas solo para suscriptores',
    ('settings', 'newsletter_button_text'): 'Suscribirme',
    ('blocks.social_column_1.settings', 'heading'): 'Síguenos',
    ('blocks.custom_links_1.settings', 'link_3_text'): 'Contáctanos',
}


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def gql(shop, tok, q, v=None):
    req = urllib.request.Request(
        'https://%s/admin/api/%s/graphql.json' % (shop, API),
        data=json.dumps({'query': q, 'variables': v or {}}).encode('utf-8'),
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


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


def cambia(texto, tabla):
    n = 0
    for viejo, nuevo in tabla:
        if viejo in texto:
            n += texto.count(viejo)
            texto = texto.replace(viejo, nuevo)
    return texto, n


def main():
    con_dominio = '--dominio' in sys.argv
    shop, tok = token()
    tabla = MARCA + (DOMINIO if con_dominio else [])
    if con_dominio:
        print('  MODO --dominio: tambien se cambian el correo y las urls\n')

    # ── 1 · politicas ──────────────────────────────────────────────────────────
    r = gql(shop, tok, '{ shop { shopPolicies { id type title body } } }')
    pols = r['data']['shop']['shopPolicies']
    copia = {p['type']: p['body'] for p in pols}
    io.open(os.path.join(os.path.dirname(__file__), '..', 'backup_tema',
                         '_politicas_antes.json'), 'w', encoding='utf-8').write(
        json.dumps(copia, ensure_ascii=False, indent=1))

    M = """mutation($p:ShopPolicyInput!){ shopPolicyUpdate(shopPolicy:$p){
             shopPolicy{ type } userErrors{ field message } } }"""
    for p in pols:
        cuerpo = p['body'] or ''
        nuevo, n = cambia(cuerpo, tabla)
        if n == 0:
            print('  %-20s sin menciones' % p['type'])
            continue
        d = gql(shop, tok, M, {'p': {'type': p['type'], 'body': nuevo}})
        err = d.get('data', {}).get('shopPolicyUpdate', {}).get('userErrors')
        print('  %-20s %d menciones cambiadas%s'
              % (p['type'], n, ('  ERROR %s' % err) if err else ''))

    # ── 2 · footer ─────────────────────────────────────────────────────────────
    crudo = asset(shop, tok, FOOTER)
    io.open(os.path.join(os.path.dirname(__file__), '..', 'backup_tema',
                         '_footer_antes.json'), 'w', encoding='utf-8').write(crudo)
    t = json.loads(crudo)
    f = t['sections']['footer']

    for (ruta, campo), val in FOOTER_TEXTOS.items():
        o = f
        for paso in ruta.split('.'):
            o = o.get(paso, {}) if isinstance(o, dict) else {}
        if isinstance(o, dict) and campo in o:
            print('  footer  %-22s %r -> %r' % (campo, str(o[campo])[:34], val))
            o[campo] = val

    salida, n = cambia(json.dumps(t, ensure_ascii=False, indent=2), tabla)
    json.loads(salida)
    print('  footer  %d menciones de marca cambiadas' % n)
    asset(shop, tok, FOOTER, salida)

    # ── 3 · comprobacion ───────────────────────────────────────────────────────
    r = gql(shop, tok, '{ shop { name shopPolicies { type body } } }')
    quedan = sum(len(re.findall(r'(?i)marca3(?!world)', p['body'] or ''))
                 for p in r['data']['shop']['shopPolicies'])
    print('\n  politicas: quedan %d menciones de la marca vieja '
          '(las de ejemplo.com no cuentan)' % quedan)
    print('  nombre de la tienda: %r  <- la politica de PRIVACIDAD imprime esto'
          % r['data']['shop']['name'])


if __name__ == '__main__':
    main()
