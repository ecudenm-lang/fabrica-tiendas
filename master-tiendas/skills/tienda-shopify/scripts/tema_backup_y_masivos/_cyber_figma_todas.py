# -*- coding: utf-8 -*-
"""CYBER del Figma «Marca2 x ConvertMate» (página «Campaña CyberMarca2») en TODAS las PDP activas (05-oct).
Lo que ya existía en el tema (de ConvertMate, Cyber de mayo) y estaba apagado o faltaba:
- sección «Cyber» (custom-liquid con script + CSS): título de Kaching = «Ofertas Exclusivas» + logo cybermarca2,
  etiqueta `new-badge` en el pack destacado, pack seleccionado celeste con borde azul, sello #1 con el logo
  cybermarca2 y sin el «Ahorra X% OFF». Se copia TAL CUAL de product.b12-complex (donde está ON), cambiando solo el id
  del sello en el CSS por el de cada plantilla. Si la plantilla la tenía apagada, se enciende.
- sello #1 (number_one_award): azul #0057fa y subtítulo «La mejor oferta del año» (como el Figma).
- el buy box Cyber (marca2-ea3-buybox) ya quedó en todas con _cyber_buybox_todas.py.
La Early (oferta propia) NO se toca. Trabaja sobre el tema PUBLICADO; respaldo en backup_tema\\_cyberfig_<p>_<tema>.json.
Uso: python _cyber_figma_todas.py [--seco]"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SECO = '--seco' in sys.argv
BK = r'D:\apify\marca2\chile\backup_tema'
PLANTILLAS = ['marca2-pdp-2-1', 'bp39-gotas-de-drenaje', 'avatar-menopausia', 'gotas-hombre', 'linfatico-google-ads',
              'linfatico-ggads-celulitis', 'linfatico-ggads-retencion', 'clorofila', 'clorofila-ggads', 'clorofila-inflamacion',
              'pack-reset', 'pack-reset-google-ads']
AZUL = '#0057fa'
s, t = _cl.token()
TEMA = _cl.tema_main(s, t)


def carga(key):
    raw = _cl.asset(s, t, key)
    cab = re.match(r'^\s*/\*.*?\*/\s*', raw, re.S)
    return raw, cab, json.loads(raw[cab.end():] if cab else raw)


def es_cyber(sec):
    return sec.get('type') == 'custom-liquid' and 'Ofertas Exclusivas' in json.dumps(sec)


_, _, b12 = carga('templates/product.b12-complex.json')
MODELO = next(sec for sec in b12['sections'].values() if es_cyber(sec) and not sec.get('disabled'))
CSS_ID = 'number_one_award_FDkXfj'
assert CSS_ID in MODELO['settings']['custom_liquid']
print('tema publicado', TEMA)

for p in PLANTILLAS:
    key = 'templates/product.%s.json' % p
    raw, cab, tpl = carga(key)
    S = tpl['sections']; m = S['main']; B = m['blocks']
    award = next((bk for bk in m['block_order'] if B[bk]['type'] == 'number_one_award' and not B[bk].get('disabled')), None)
    cambios = []
    # 1) sección «Cyber»
    sec_key = next((k for k, sec in S.items() if es_cyber(sec)), None)
    nuevo = json.loads(json.dumps(MODELO))
    if award:
        nuevo['settings']['custom_liquid'] = nuevo['settings']['custom_liquid'].replace(CSS_ID, award)
    if sec_key:
        S[sec_key] = nuevo; cambios.append('sección Cyber %s → ON' % sec_key)
    else:
        sec_key = 'cyber_figma'
        S[sec_key] = nuevo
        # al final, antes de las secciones de app si las hay (igual que en la B12: penúltima)
        o = tpl['order']
        pos = next((i for i, k in enumerate(o) if S[k]['type'] == 'apps'), len(o))
        o.insert(pos, sec_key); cambios.append('sección Cyber agregada')
    S[sec_key].pop('disabled', None)
    # 2) sello #1 azul + subtítulo del Figma
    if award:
        st = B[award]['settings']
        st['gradient_start_color'] = AZUL; st['gradient_end_color'] = AZUL
        st['subtitle_text'] = 'La mejor oferta del año'
        cambios.append('sello %s azul' % award)
    else:
        cambios.append('(sin sello #1)')
    print('%-28s %s' % (p, ' · '.join(cambios)))
    if SECO:
        continue
    io.open(os.path.join(BK, '_cyberfig_%s_%d.json' % (p, TEMA)), 'w', encoding='utf-8').write(raw)
    _cl.asset(s, t, key, (cab.group(0) if cab else '') + json.dumps(tpl, ensure_ascii=False, indent=2))
