# -*- coding: utf-8 -*-
"""Envíos Andreani por provincia para Marca2 Argentina (orden de trabajo «DASELO A TU CLAUDE - envios shopify.md»),
con NUESTROS precios: puntos de retiro $0 · domicilio $1.990 · express + garantía 60 días $4.990.

  python _envios_andreani.py            -> seco: valida datos, respalda la zona actual, imprime el plan (no escribe)
  python _envios_andreani.py --aplica   -> borra la zona «Argentina» del perfil general y crea las 24 zonas (lotes de 3)
  python _envios_andreani.py --verifica -> relee y cuenta zonas/tarifas
No toca las zonas «Chile» ni «International»."""
import io, json, os, re, sys, time
sys.stdout.reconfigure(encoding='utf-8')
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import _ar

MD = os.path.join(os.path.expanduser('~'), 'Downloads', 'DASELO A TU CLAUDE - envios shopify.md')
PERFIL = 'gid://shopify/DeliveryProfile/1234567890'  # MARCA: shopify.envios.perfil (clave nueva)
GRUPO = 'gid://shopify/DeliveryLocationGroup/1234567890'  # MARCA: shopify.envios.grupo (clave nueva)

DOMICILIO = {'name': '🚚 Envío a Domicilio - Andreani', 'description': 'De 1 a 3 días hábiles', 'price': '1990'}
EXPRESS = {'name': 'Despacho Express + Garantía de 60 días', 'description': 'Dentro de las 24hs hábiles', 'price': '4990'}

LEE = '''{deliveryProfiles(first:10){nodes{id name default
 profileLocationGroups{locationGroup{id}
  locationGroupZones(first:100){nodes{zone{id name countries{code{countryCode restOfWorld} provinces{code name}}}
   methodDefinitions(first:100){nodes{id name description active rateProvider{... on DeliveryRateDefinition{price{amount currencyCode}}}}}}}}}}}'''
MUT = '''mutation($id: ID!, $profile: DeliveryProfileInput!){deliveryProfileUpdate(id:$id, profile:$profile){profile{id} userErrors{field message}}}'''


def datos():
    t = io.open(MD, encoding='utf-8').read()
    bloques = re.findall(r'```json\s*(\{.*?\})\s*```', t, re.S)
    return json.loads(bloques[-1])['zonas']


def metodo(nombre, desc, precio):
    m = {'name': nombre, 'active': True, 'rateDefinition': {'price': {'amount': precio, 'currencyCode': 'ARS'}}}
    if desc: m['description'] = desc
    return m


def zona_input(z):
    ms = [metodo(p['nombre'], p['descripcion'], '0') for p in z['puntos_de_retiro']]
    ms.append(metodo(DOMICILIO['name'], DOMICILIO['description'], DOMICILIO['price']))
    ms.append(metodo(EXPRESS['name'], EXPRESS['description'], EXPRESS['price']))
    return {'name': z['provincia'], 'countries': [{'code': 'AR', 'provinces': [{'code': z['codigo_shopify']}]}],
            'methodDefinitionsToCreate': ms}


def estado(shop, tok):
    r = _ar.gql(shop, tok, LEE)
    if r.get('errors'): raise SystemExit(r['errors'])
    for p in r['data']['deliveryProfiles']['nodes']:
        if p['id'] == PERFIL:
            for g in p['profileLocationGroups']:
                if g['locationGroup']['id'] == GRUPO:
                    return [n for n in g['locationGroupZones']['nodes']]
    raise SystemExit('no encontré el perfil/grupo')


def llama(shop, tok, profile, intentos=6):
    for k in range(intentos):
        r = _ar.gql(shop, tok, MUT, {'id': PERFIL, 'profile': profile})
        if r.get('errors'):
            if 'THROTTLED' in json.dumps(r['errors']): time.sleep(3 + 2 * k); continue
            raise SystemExit('ERROR ARRIBA: %s' % json.dumps(r['errors'], ensure_ascii=False))
        ue = r['data']['deliveryProfileUpdate']['userErrors']
        if ue: raise SystemExit('userErrors: %s' % json.dumps(ue, ensure_ascii=False))
        return
    raise SystemExit('THROTTLED sin salida')


def main():
    zs = datos()
    shop, tok = _ar.token()
    actual = estado(shop, tok)
    ar = [n for n in actual if any(c['code']['countryCode'] == 'AR' for c in n['zone']['countries'])]
    otras = [n['zone']['name'] for n in actual if n not in ar]
    codigos_tienda = sorted(p['code'] for n in ar for c in n['zone']['countries'] for p in c['provinces'])
    codigos_md = sorted(z['codigo_shopify'] for z in zs)
    puntos = sum(len(z['puntos_de_retiro']) for z in zs)
    lmax_n = max(len(p['nombre']) for z in zs for p in z['puntos_de_retiro'])
    lmax_d = max(len(p['descripcion']) for z in zs for p in z['puntos_de_retiro'])
    print('zonas MD %d · puntos %d · tarifas totales %d · nombre máx %d car · descripción máx %d car'
          % (len(zs), puntos, puntos + 2 * len(zs), lmax_n, lmax_d))
    print('códigos MD == códigos de la zona actual:', codigos_md == codigos_tienda, '| faltan', set(codigos_tienda) - set(codigos_md), '| sobran', set(codigos_md) - set(codigos_tienda))
    print('zonas AR a borrar:', [n['zone']['name'] for n in ar], '· zonas que NO se tocan:', otras)
    os.makedirs(os.path.join(RAIZ, 'backup_tema'), exist_ok=True)
    bk = os.path.join(RAIZ, 'backup_tema', '_envios_antes_%s.json' % time.strftime('%Y-%m-%d_%H%M'))
    io.open(bk, 'w', encoding='utf-8').write(json.dumps(actual, ensure_ascii=False, indent=1)); print('respaldo', bk)

    if '--verifica' in sys.argv or '--aplica' not in sys.argv:
        tot = sum(len(n['methodDefinitions']['nodes']) for n in ar)
        print('HOY en zonas AR: %d zonas · %d tarifas' % (len(ar), tot))
        for n in ar:
            ms = n['methodDefinitions']['nodes']
            print('  %-32s %2d tarifas · %s' % (n['zone']['name'], len(ms),
                  sorted(set(str((m.get('rateProvider') or {}).get('price', {}).get('amount')) for m in ms))))
        return

    # 1) borrar la(s) zona(s) de Argentina
    llama(shop, tok, {'zonesToDelete': [n['zone']['id'] for n in ar]}); print('borradas', [n['zone']['name'] for n in ar])
    time.sleep(1)
    # 2) crear en lotes de 3
    for k in range(0, len(zs), 3):
        lote = zs[k:k + 3]
        llama(shop, tok, {'locationGroupsToUpdate': [{'id': GRUPO, 'zonesToCreate': [zona_input(z) for z in lote]}]})
        print('  creadas', [z['provincia'] for z in lote]); time.sleep(1.2)
    print('listo. Correr con --verifica')


if __name__ == '__main__':
    main()
