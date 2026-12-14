# Subavatares: asigna cada creativo a un subavatar y junta la evidencia (Meta, Shopify, pais, edad/sexo, Zigpoll)
import json, io, collections, re, unicodedata
TAB = json.load(io.open('_tabla.json', encoding='utf-8'))
GV = json.load(io.open('_grupos_tx.json', encoding='utf-8'))
GI = json.load(io.open('_grupos_img.json', encoding='utf-8'))
PC = json.load(io.open('_pais_creativo.json', encoding='utf-8'))
EDAD = json.load(io.open('_ins_ad_edad.json', encoding='utf-8'))
ZIG = json.load(io.open(r'D:\apify\marca1\zigpoll\_respuestas.json', encoding='utf-8'))
ads = json.load(io.open('_ads_ajo.json', encoding='utf-8'))
vida = json.load(io.open('_ins_vida.json', encoding='utf-8'))

SUB = {
    'S1': 'El medicado que sigue alto',
    'S2': 'El que quiere depender menos de la pastilla',
    'S3': 'El que teme caer de golpe',
    'S4': 'El que siente que se le tapan las arterias',
    'S5': 'El que se mide y quiere ver bajar el número',
    'S6': 'El hombre con disfunción eréctil',
    'S7': 'El que ya probó ajo y desconfía',
    'S8': 'El que ya está listo y espera la oferta',
    'S9': 'Los que no compran',
}
# videos: por clave en el nombre
VMAP = [('COÁGULO', 'S3'), ('LA ADVERTENCIA', 'S3'), ('TIMELINE PRESION | C3', 'S5'), ('TIMELINE PRESION | C8', 'S9'), ('MUJER QUE LO NOTA', 'S9'),
        ('CONVERTIDOR', 'S7'), ('MEDICO AUTORIDAD', 'S9'), ('CORAZÓN MORIBUNDO | C5', 'S4'), ('CORAZÓN MORIBUNDO | C1', 'S3'),
        ('VULNERABILIDAD PECHO', 'S3'), ('TESTIMONIO CARDIACO', 'S3'), ('TRANSFORMACIÓN CORAZÓN', 'S2'), ('CASCADA PASTILLAS', 'S2'),
        ('PILLY', 'S1'), ('SOY MARCA1', 'S4'), ('DISFUNCIÓN', 'S6'), ('VT_B68', 'S6'), ('VT_B69', 'S6'), ('OBSERVACIÓN', 'S9'), ('SERENO', 'S9'),
        ('EXPERTO', 'S9'), ('CONFESIÓN', 'S9'), ('3 ETAPAS', 'S3'), ('El Rojo', 'S9'), ('vsl-monos', 'S7'), ('vsl-pixar', 'S7'), ('vsl-musical', 'S7'),
        ('vsl-gatos', 'S7'), ('mismo-ajo', 'S7'), ('corazon-voxel', 'S1'), ('pizarra', 'S1'), ('vsl-cemento', 'S1'), ('vsl-podcast', 'S1'),
        ('vsl-tapon', 'S3'), ('doctor - TRES', 'S1'), ('chat', 'S1'), ('ugc denuncia', 'S7'), ('ugc timeline', 'S5'), ('doctor modelo', 'S7')]
IMAP = {'ec6d': 'S5', '4c26': 'S1', '183c': 'S4', 'f608': 'S8', '2afb': 'S4', 'ae9d': 'S5', '228d': 'S6', '1223': 'S2', '5ee2': 'S4', '8e61': 'S3',
        'd7d0': 'S6', '9e35': 'S4', '6025': 'S5', 'b45b': 'S5', 'c662': 'S7', '2fb1': 'S3', 'bfc4': 'S7', '17a6': 'S4', '278d': 'S4', '2a70': 'S1',
        'a2d9': 'S4', 'd408': 'S3', 'e054': 'S1', 'ccff': 'S8', '3806': 'S4', 'a297': 'S4', '506e': 'S5', '1cc1': 'S2', '8a07': 'S5', '2540': 'S7',
        'e745': 'S4', '75e5': 'S4', 'c1d7': 'S1', 'd783': 'S4', '34db': 'S7', '337d': 'S4', '45cb': 'S7', 'a127': 'S8', 'bfb2': 'S8', 'f986': 'S4',
        '851c': 'S4', '26f9': 'S4', '0e6a': 'S3', 'd632': 'S5', '2fe5': 'S6', '3f10': 'S7', '1afc': 'S8', 'b5d5': 'S7', '51e1': 'S4', '9baa': 'S3',
        '18a0': 'S4', 'c980': 'S7', 'be03': 'S6', '33f0': 'S6', 'bc03': 'S6', '4a5b': 'S5', '366b': 'S8', '3735': 'S8', '7579': 'S3', 'b554': 'S4',
        'd3eb': 'S7', 'd4ec': 'S4', 'e56d': 'S4', '9c38': 'S3', 'c316': 'S6'}
gsub = {}
for r in TAB:
    if r['tipo'] == 'video':
        n = ' '.join(a['nombre'] for g in GV if g['id'] == r['id'] for a in g['ads'])
        s = next((c for k, c in VMAP if k in n), None)
        if s is None and r['formato'].startswith('Doctor japonés'): s = 'S1'
    else:
        s = IMAP.get(r['id'][:4])
    assert s, r['nombre']
    r['sub'] = s; gsub[r['id']] = s
ad2g = {}
for g in GV + GI:
    for a in g['ads']: ad2g[a['ad_id']] = g['id']
adset_ads = collections.defaultdict(list); ad_spend = {}
for r in vida:
    adset_ads[r['adset_id']].append(r['ad_id']); ad_spend[r['ad_id']] = float(r['spend'])


def act(r, k, t='actions'):
    for a in r.get(t) or []:
        if a['action_type'] == k: return float(a['value'])
    return 0


# totales por subavatar
S = {k: dict(code=k, nombre=v, spend=0, compras=0, valor=0, real=0, n=0, nvid=0, nimg=0, mx=[0, 0], us=[0, 0], otros=[0, 0], edad=collections.defaultdict(float),
             sexo=collections.defaultdict(float), primer='9', ultimo='0', piezas=[], zig=[], zigcat=collections.Counter()) for k, v in SUB.items()}
for r in TAB:
    x = S[r['sub']]; x['spend'] += r['spend']; x['compras'] += r['compras']; x['valor'] += r['valor']; x['real'] += r.get('compras_real', 0); x['n'] += 1
    x['nvid' if r['tipo'] == 'video' else 'nimg'] += 1; x['primer'] = min(x['primer'], r['primer'])
    p = PC.get(r['id'], {})
    for c, v in p.items():
        k = 'mx' if c == 'MX' else ('us' if c == 'US' else 'otros')
        x[k][0] += v[0]; x[k][1] += v[1]
    x['piezas'].append(r)
for r in EDAD:
    g = ad2g.get(r['ad_id'])
    if not g or g not in gsub: continue
    c = act(r, 'purchase')
    S[gsub[g]]['edad'][r['age']] += c; S[gsub[g]]['sexo'][r['gender']] += c

# Zigpoll: compradores que llegaron por un anuncio de cada subavatar
Q1 = '¿Qué te motivó a comprar con nosotros hoy?'


def n_(s): return unicodedata.normalize('NFD', (s or '').lower()).encode('ascii', 'ignore').decode()


TEMAS = [
    ('presión que no baja con pastilla', r'(con todo y medicament|aunque tom|a pesar de|no me baja|no baja|sigue alta|no se controla|descontrol)'),
    ('dejar o bajar la pastilla / efectos', r'(dejar (de|la|el)|no depender|no quiero tomar|bajar la dosis|bajar la cantidad|disminuir|efectos secundarios|farmaceut|quimic|medicamentos? (me|no))'),
    ('miedo: infarto, derrame, corazón', r'(infart|coraz|derrame|embolia|trombo|coagul|muerte|morir|cateter|stent)'),
    ('arterias, circulación, placa', r'(arteri|circula|placa|venas|tapad|calcio|colest|triglic)'),
    ('medirse / números', r'(\d{3}|medi|numer|cifra|lectura|baumanometro|tensiometro)'),
    ('intimidad', r'(ereccion|sexual|intim|disfuncion|viagra|sildenafil|cama)'),
    ('ya probó / desconfía', r'(probe|ya tome|he tomado|otros productos|otras marcas|no me (hizo|funciono)|reflujo|olor|ajo crudo|capsulas de ajo|original|enga)'),
    ('para un familiar', r'(mi (mama|madre|papa|padre|esposo|esposa|hijo|hija|suegra|familia)|mijo|familiar)'),
    ('oferta / precio / garantía', r'(oferta|promo|2x1|2 por 1|gratis|precio|garant|devoluc)'),
    ('probar / esperanza', r'(probar|ver si|espero|ojala|fe |confio)'),
]
mapz = 0
for z in ZIG:
    uc = z.get('utm_content') or ''
    if uc in ad2g: tg = [ad2g[uc]]
    elif uc in adset_ads:
        a = max(adset_ads[uc], key=lambda a: ad_spend.get(a, 0)); tg = [ad2g.get(a)]
    else: tg = []
    tg = [t for t in tg if t in gsub]
    if not tg: continue
    mapz += 1
    s = gsub[tg[0]]; txt = (z['respuestas'] or {}).get(Q1) or ''
    allt = ' '.join((z['respuestas'] or {}).values())
    for nm, rx in TEMAS:
        if re.search(rx, n_(allt)): S[s]['zigcat'][nm] += 1
    S[s]['zig'].append(dict(t=txt, pais=z.get('pais'), total=z.get('total'), moneda=z.get('moneda'), items=z.get('items'), todas=z['respuestas']))
print('zigpoll mapeados a creativo:', mapz, 'de', len(ZIG))
out = []
for k, x in S.items():
    x['edad'] = dict(x['edad']); x['sexo'] = dict(x['sexo']); x['zigcat'] = dict(x['zigcat'])
    x['nzig'] = len(x['zig'])
    out.append(x)
    tot = sum(x['sexo'].values()) or 1
    print('%s %-44s n%3d (v%d i%d) $%7.0f Meta %5.0f real %6.0f CPA %5.1f | MX %4.0f CPA %4.0f | US %4.0f | hombres %2.0f%% | zig %d %s' % (
        k, x['nombre'], x['n'], x['nvid'], x['nimg'], x['spend'], x['compras'], x['real'], x['spend'] / max(x['compras'], 1), x['mx'][1], x['mx'][0] / max(x['mx'][1], 1), x['us'][1],
        100 * x['sexo'].get('male', 0) / tot, x['nzig'], sorted(x['zigcat'].items(), key=lambda y: -y[1])[:4]))
for x in out: x['piezas'] = [dict(id=p['id'], tipo=p['tipo'], nombre=p['nombre'], compras=p['compras'], spend=p['spend'], real=p.get('compras_real', 0)) for p in x['piezas']]
json.dump(out, io.open('_subavatares.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
json.dump(TAB, io.open('_tabla.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
