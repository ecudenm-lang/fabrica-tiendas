# -*- coding: utf-8 -*-
"""BUEN FIN 2026 (13-17 nov) · 10 estáticos BOF de Marca1 (conceptos Cyber de ADC12 nunca usados) → DLG - MX,
CBO «RT | BOFU AJO10 | MX | DLG» 120251063662790477. 3 batches = 3 adsets nuevos (#159 Historia, #161 Voz del cliente,
#163 Oferta; #160 y #162 son del equipo). Adset copiado del #85 de esa CBO (público abierto MX 18-65 Advantage+, compra).
Creativo = el del BOFU estático (página MARCA1 + su IG, SHOP_NOW, todas las mejoras de Meta en OPT_OUT) con link
/discount/MIBUENFIN?redirect=PDP (el código queda aplicado). Arranca 13-nov 00:00 CDMX.
Piezas: D:/apify/marca1/buen_fin/final/. Resumible (ids en _IDS_DLG_BUENFIN.json).
  python -u _lanza_dlg_buenfin.py | --previews | --activar | --repagina (creativos nuevos con PAGE/IG y se los asigna a los anuncios)
"""
import io, json, os, re, subprocess, sys, urllib.parse
sys.argv = [sys.argv[0], 'DLG_RT'] + sys.argv[1:]
import _copia_cuenta as C
DLG = C.DLG; CBO = '123456789012345678'; ADSET_REF = '123456789012345678'   # BATCH #85 de la RT DLG
CREATIVO_REF = '1234567890123456'
START = '2026-11-13T00:00:00-0600'
PAGE = '123456789012345'; IG = '12345678901234567'   # página Marca1 + su IG (pedido del usuario 12-nov: estos van con Marca1, no Comunidad)
PIEZAS = r'D:/apify/marca1/buen_fin/final'
PDP = '/products/extracto-de-ajo-japones'
SAL = os.path.join(C.RAIZ, '_IDS_DLG_BUENFIN.json')

PIE = ("\n\nEntra por este enlace y el código MIBUENFIN queda aplicado solo en tu carrito, sin escribir nada.\n"
       "✅ Envío gratis a todo México · 60 días de garantía o te devolvemos tu dinero.")
BATCHES = [
 {'num': 159, 'tema': 'HISTORIA', 'slug': 'historia',
  'adset': 'BATCH #159 | EXT AJO | ESTATICO BOF BUEN FIN | HISTORIA: MES 1-2-3 · CATRINES · ARTERIA ILUSTRADA',
  'title': 'Buen Fin: 10% EXTRA con MIBUENFIN', 'desc': 'Compra 2 y llévate 1 gratis · envío gratis',
  'body': ("Si tu presión no baja de 140 aunque tomes la pastilla, no es la edad: es la pared de tus arterias, que se fue "
           "endureciendo.\n\nEl ajo negro japonés de Marca1 se envejece 24 meses hasta concentrar la S-alil cisteína. Una "
           "cápsula al día con el desayuno, sin olor a ajo y junto a tu pastilla de siempre.\n\n🔥 BUEN FIN: 10% EXTRA con el "
           "código MIBUENFIN, encima de Compra 2 y llévate 1 GRATIS. Solo del 13 al 17 de noviembre.") + PIE,
  'piezas': [('P01_timeline_pastilla', 'TIMELINE-NO-ME-SUBIO-LA-PASTILLA'), ('P02_catrines_placa', 'CATRINES-NO-ES-LA-EDAD'),
             ('P03_arteria_ilustrada', 'ARTERIA-ILUSTRADA')]},
 {'num': 161, 'tema': 'VOZ DEL CLIENTE', 'slug': 'cliente',
  'adset': 'BATCH #161 | EXT AJO | ESTATICO BOF BUEN FIN | VOZ DEL CLIENTE: LA TARJETA · DICCIONARIO · PERIODICO',
  'title': 'Buen Fin: 1+1 a $799 + 10% extra', 'desc': 'Código MIBUENFIN · envío gratis',
  'body': ("«Pensar en tener que estar medicado de por vida no lo imaginaba.» Eso nos escribió un cliente después de comprar."
           "\n\nMás de 12,400 mexicanos ya toman su cápsula de ajo negro japonés envejecido 24 meses junto a su pastilla de "
           "siempre. Sin olor a ajo.\n\n🔥 BUEN FIN: Compra 1 y llévate 2 por $799 + 10% EXTRA con MIBUENFIN. Solo hasta el "
           "martes 17.") + PIE,
  'piezas': [('P07_la_tarjeta', 'LA-TARJETA-MEDICADO-DE-POR-VIDA'), ('P08_diccionario', 'DICCIONARIO-TRANQUILO'),
             ('P10_periodico', 'PERIODICO-SALUD-AL-DIA')]},
 {'num': 163, 'tema': 'OFERTA', 'slug': 'oferta',
  'adset': 'BATCH #163 | EXT AJO | ESTATICO BOF BUEN FIN | OFERTA: SOMBRA DOBLE · ROMPA EL VIDRIO · ANTI-ANUNCIO · CAJA',
  'title': 'El precio más bajo del año', 'desc': '10% extra con MIBUENFIN · termina el martes 17',
  'body': ("Este Buen Fin el ajo negro japonés de Marca1 está al precio más bajo del año:\n\n👉 Compra 1 y llévate 2: $799\n"
           "👉 Compra 2 y llévate 3: $1,399\n👉 Compra 3 y llévate 5: $1,937 (el mejor precio por bolsa)\n\nY con el código "
           "MIBUENFIN te llevas 10% EXTRA encima. Termina el martes 17 a las 23:59; después vuelve el precio normal.") + PIE,
  'piezas': [('P04_sombra_doble', 'SOMBRA-DOBLE'), ('P05_rompa_el_vidrio', 'ROMPA-EL-VIDRIO'),
             ('P06_anti_anuncio', 'ANTI-ANUNCIO-TABLA'), ('P09_caja_regalo', 'CAJA-DE-REGALO-3MAS2')]},
]

def link(b, pieza):
    utm = 'utm_source=meta&utm_medium=paid&utm_campaign=pdp&utm_content=b%d-buenfin-%s-%s' % (
        b['num'], b['slug'], pieza.split('_', 1)[1].replace('_', '-'))
    return 'https://ejemplo.com' % (urllib.parse.quote(PDP, safe=''), utm), utm

h = C.lee(SAL)

if '--previews' in sys.argv:
    out = []
    for k, v in h.items():
        if k.startswith('ad_'):
            r = C.req('%s/previews?ad_format=MOBILE_FEED_STANDARD' % v)
            out.append('%s %s' % (k, re.search(r'src="([^"]+)"', r['data'][0]['body']).group(1).replace('&amp;', '&')))
    io.open(os.path.join(C.RAIZ, '_PREVIEWS_BUENFIN.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out)); sys.exit(0)
if '--activar' in sys.argv:
    for b in BATCHES:
        C.req(h['adset_%d' % b['num']], {'status': 'ACTIVE'})
        for p, _ in b['piezas']: C.req(h['ad_%s' % p], {'status': 'ACTIVE'})
        print('ACTIVADO #%d' % b['num'], h['adset_%d' % b['num']], flush=True)
    print('arranca', START); sys.exit(0)

if '--repagina' in sys.argv:
    for b in BATCHES:
        for p, gancho in b['piezas']:
            nombre = 'VT%d - estatico - %s - PDP - C1H1 | %s.jpg' % (b['num'], gancho, p)
            url, utm = link(b, p)
            ld = {'image_hash': h['hash_' + p], 'link': url, 'message': b['body'], 'name': b['title'], 'description': b['desc'],
                  'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': url}}}
            dof = C.req('%s?fields=degrees_of_freedom_spec' % CREATIVO_REF)['degrees_of_freedom_spec']
            h['creative_comunidad_' + p] = h.get('creative_comunidad_' + p) or h['creative_' + p]
            h['creative_' + p] = C.req('act_%s/adcreatives' % DLG, {
                'name': nombre, 'object_story_spec': json.dumps({'page_id': PAGE, 'instagram_user_id': IG, 'link_data': ld}, ensure_ascii=False),
                'url_tags': utm, 'degrees_of_freedom_spec': json.dumps(dof)})['id']
            C.req(h['ad_' + p], {'creative': json.dumps({'creative_id': h['creative_' + p]})})
            C.guarda(SAL, h); print('repaginado', p, h['creative_' + p], flush=True)
    sys.exit(0)

ref = C.req('%s?fields=targeting,promoted_object,attribution_spec,optimization_goal,billing_event' % ADSET_REF)
dof = C.req('%s?fields=degrees_of_freedom_spec' % CREATIVO_REF)['degrees_of_freedom_spec']
for b in BATCHES:
    ka = 'adset_%d' % b['num']
    if not h.get(ka):
        h[ka] = C.req('act_%s/adsets' % DLG, {
            'name': b['adset'], 'campaign_id': CBO, 'status': 'PAUSED', 'start_time': START,
            'optimization_goal': ref['optimization_goal'], 'billing_event': ref['billing_event'],
            'promoted_object': json.dumps(ref['promoted_object']), 'targeting': json.dumps(ref['targeting'], ensure_ascii=False),
            'attribution_spec': json.dumps(ref['attribution_spec'])})['id']
        C.guarda(SAL, h); print('adset #%d' % b['num'], h[ka], flush=True)
    for p, gancho in b['piezas']:
        ki, kc, kd = 'hash_' + p, 'creative_' + p, 'ad_' + p
        nombre = 'VT%d - estatico - %s - PDP - C1H1 | %s.jpg' % (b['num'], gancho, p)
        if not h.get(ki):
            r = subprocess.run(['curl.exe', '-s', '-F', 'filename=@' + os.path.join(PIEZAS, p + '.jpg'), '-F', 'access_token=' + C.TOKEN,
                                'https://graph.facebook.com/%s/act_%s/adimages' % (C.API, DLG)], capture_output=True, text=True)
            h[ki] = list(json.loads(r.stdout)['images'].values())[0]['hash']; C.guarda(SAL, h); print(' imagen', p, flush=True)
        if not h.get(kc):
            url, utm = link(b, p)
            ld = {'image_hash': h[ki], 'link': url, 'message': b['body'], 'name': b['title'], 'description': b['desc'],
                  'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': url}}}
            h[kc] = C.req('act_%s/adcreatives' % DLG, {
                'name': nombre, 'object_story_spec': json.dumps({'page_id': PAGE, 'instagram_user_id': IG, 'link_data': ld}, ensure_ascii=False),
                'url_tags': utm, 'degrees_of_freedom_spec': json.dumps(dof)})['id']
            C.guarda(SAL, h); print(' creativo', p, h[kc], flush=True)
        if not h.get(kd):
            h[kd] = C.req('act_%s/ads' % DLG, {'name': nombre, 'adset_id': h[ka], 'status': 'PAUSED',
                                                'creative': json.dumps({'creative_id': h[kc]})})['id']
            C.guarda(SAL, h); print(' anuncio', p, h[kd], flush=True)
print('LISTO en PAUSED:', json.dumps(h))
