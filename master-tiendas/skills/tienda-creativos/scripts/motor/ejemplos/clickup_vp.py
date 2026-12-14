# -*- coding: utf-8 -*-
"""Sube a ClickUp los batches de Marca4 CL que NUNCA se subieron (auditado 7-sep: la lista
`Workflow Creativo Marca3` tenia canela 1-6 y Ajo UK 1-22, y CERO de Marca4).

Formato calcado del ajo (`clickup_ajo_uk.py`): tarea madre «BATCH #n · Marca4 CL | concepto»
en estado `testeando` con hipotesis, campana/adset/cuenta, titular, destino; y una subtarea por
anuncio con el nombre EXACTO del anuncio en Meta, su ad_id y su fichero local.

Fuentes: los MISMOS JSON que crearon los anuncios (`_AD_COPIES_CL*.json` + `_LANZAMIENTO_IDS*.json`
+ `_AD_COPIES_BOF.json` + `_LANZAMIENTO_IDS_BOF.json`) y las hipotesis de `bz_batches` del hub.
Resumible: `_clickup_vp_ids.json` se guarda tras cada tarea.

Uso: python -u clickup_vp.py [--dry]
"""
import io, json, os, sys, urllib.request, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor_config import get_token

LISTA = '123456789012'
ESTADO = r'D:\CarpetaAnterior\motor-creativos-dtc\_clickup_vp_ids.json'
VM = r'D:\apify\marca4\assets\videos_mx'
BOF = r'D:\apify\marca4\assets\bof_cl'
PDP = 'https://ejemplo.com'
SUPA = 'https://PROYECTO.supabase.co/rest/v1'
SKEY = os.environ['SUPABASE_SERVICE_ROLE']  # SECRETO: antes leía growth-marca3\\secrets\\supabase-service-role.txt
TOK = get_token('CLICKUP_TOKEN')
DRY = '--dry' in sys.argv


def post(path, payload):
    for k in range(4):
        try:
            req = urllib.request.Request('https://api.clickup.com/api/v2' + path, data=json.dumps(payload).encode('utf-8'),
                                         method='POST', headers={'Authorization': TOK, 'Content-Type': 'application/json'})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode('utf-8', 'replace')
            if e.code == 429:
                time.sleep(20); continue
            raise RuntimeError('%s %s' % (e.code, cuerpo[:300]))
    raise RuntimeError('429 persistente')


def supa(p):
    r = urllib.request.Request(SUPA + p, headers={'apikey': SKEY, 'Authorization': 'Bearer ' + SKEY})
    return json.loads(urllib.request.urlopen(r).read())


def j(p):
    return json.load(io.open(p, encoding='utf-8'))


hub = {b['batch_number']: b for b in supa('/bz_batches?producto=eq.Marca4CL&select=*')}

# ── los 13 batches, en la forma comun: n, concepto, adset_id, titular, destino, piezas[(nombre, ad_id, fichero, nota)] ──
batches = []
for copies, ids, fecha in ((j(VM + r'\_AD_COPIES_CL.json'), j(VM + r'\_LANZAMIENTO_IDS.json'), '2026-09-01'),
                           (j(VM + r'\_AD_COPIES_CL2.json'), j(VM + r'\_LANZAMIENTO_IDS_2.json'), '2026-09-04')):
    for a in copies['adsets']:
        n = int(a['batch'].replace('BATCH', ''))
        batches.append(dict(
            n=n, concepto=a['adset'].split(' - ', 1)[1], adset_id=ids['adsets'][a['adset']],
            titular=a['headlines'][0], fecha=fecha, formato='video 9:16 (banca MX, subtitulos quemados)',
            destino='%s?utm_campaign=vp_cl_batch%d' % (PDP, n),
            destino_nota='Lanzado al advertorial del oftalmologo; el 7-sep el usuario paso TODOS los videos directo a la PDP',
            piezas=[(v, ids['ads'][v], r'D:\apify\marca4\assets\videos_mx\_banca (hardlink) · %s.mp4' % v, 'video') for v in a['videos']]))
bofc, bofi = j(BOF + r'\_AD_COPIES_BOF.json'), j(BOF + r'\_LANZAMIENTO_IDS_BOF.json')
for b in bofc['batches']:
    batches.append(dict(
        n=b['n'], concepto=b['nombre'].split(' - ', 1)[1], adset_id=bofi['adsets'][b['nombre']],
        titular=b['headline'], fecha='2026-09-08', formato='estatico 1:1 (BOF, sobre los ejemplos MX)',
        destino=b['link'], destino_nota='Enlace de descuento VISION10 (10% extra, se aplica solo) -> PDP con utm',
        piezas=[(p, bofi['ads'][p], r'D:\apify\marca4\assets\bof_cl\%s.png' % p, 'imagen') for p in b['piezas']]))
batches.sort(key=lambda b: b['n'])

led = j(ESTADO) if os.path.exists(ESTADO) else {}


def guarda():
    io.open(ESTADO, 'w', encoding='utf-8').write(json.dumps(led, ensure_ascii=False, indent=1))


for b in batches:
    k = str(b['n']); h = hub.get(b['n'], {})
    nombre = 'BATCH #%d · Marca4 CL | %s' % (b['n'], b['concepto'])
    if k in led and led[k].get('id'):
        print('  (ya) %s' % nombre)
    else:
        desc = ('**%s** — %s\n\n%d anuncios, %s, una subtarea por anuncio: %s\n\n'
                '**Hipotesis** (escrita antes de lanzar, se tira el dia 7): %s\n\n'
                'Destino del CTA: %s\n%s\nutm_campaign: `vp_cl_batch%d`\n\n'
                '|  |  |\n| ---| --- |\n| campana | Marca4 CL - ONE CBO - videos · `123456789012345678` |\n'
                '| adset | `%s` |\n| cuenta | PANDA 4 `1234567890123456` |\n| titular del anuncio | %s |\n'
                '| angulo | %s |\n| lanzamiento | %s |\n\n'
                'El copy es UNO por batch y lo comparten sus anuncios: lo que cambia entre ellos es el %s. '
                'Si el copy cambiara, el test mediria copy+creativo mezclados.\n'
                ) % (b['concepto'], b['formato'], len(b['piezas']), b['formato'], ' · '.join(p[0] for p in b['piezas']),
                     h.get('hipotesis') or '(sin hipotesis en el hub)', b['destino'], b['destino_nota'], b['n'],
                     b['adset_id'], b['titular'], h.get('angulo') or b['concepto'], b['fecha'],
                     'VIDEO' if b['piezas'][0][3] == 'video' else 'IMAGEN')
        if DRY:
            print('DRY', nombre); print(desc[:400]); led[k] = {'id': None, 'subs': {}}; continue
        r = post('/list/%s/task' % LISTA, {'name': nombre, 'markdown_description': desc, 'status': 'testeando'})
        led[k] = {'id': r['id'], 'url': r.get('url'), 'nombre': nombre, 'subs': {}}; guarda()
        print('  madre %s  %s' % (r['id'], nombre))
    for (p, ad_id, fichero, tipo) in b['piezas']:
        if p in led[k]['subs']:
            continue
        sn = '%s BATCH #%d - %s' % (p, b['n'], b['concepto'])
        sd = ('**Anuncio en Meta:** `%s` (nombre EXACTO del anuncio = nombre del archivo)\n\n'
              'Concepto: %s\nTipo: %s\nDestino del CTA: %s\n\n|  |  |\n| ---| --- |\n| ad_id en Meta | `%s` |\n'
              '| adset | `%s` |\n| fichero local | `%s` |\n') % (p, b['concepto'], tipo, b['destino'], ad_id, b['adset_id'], fichero)
        if DRY:
            print('   DRY sub', sn); continue
        r = post('/list/%s/task' % LISTA, {'name': sn, 'markdown_description': sd, 'status': 'testeando', 'parent': led[k]['id']})
        led[k]['subs'][p] = r['id']; guarda()
        print('     sub %s  %s' % (r['id'], sn))
print('\n%d batches en el ledger' % len(led))
