# -*- coding: utf-8 -*-
"""Sube a ClickUp los batches de Marca4 CL que vienen en formato B14 (un JSON de copy por adset +
su `_LANZAMIENTO_IDS_*.json`): BATCH15 y BATCH16 (heroe/villano). Mismo formato que clickup_vp.py
(madre «BATCH #n · Marca4 CL | concepto» en `testeando` + una subtarea por anuncio). Resumible
en el MISMO ledger `_clickup_vp_ids.json`.  Uso: python -u clickup_vp_mrk.py [--dry] [15 16]"""
import io, json, os, sys, urllib.request, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor_config import get_token

LISTA = '123456789012'
ESTADO = r'D:\CarpetaAnterior\motor-creativos-dtc\_clickup_vp_ids.json'
BOF = r'D:\apify\marca4\assets\bof_cl'
SUPA = 'https://PROYECTO.supabase.co/rest/v1'
SKEY = os.environ['SUPABASE_SERVICE_ROLE']  # SECRETO: antes leía growth-marca3\\secrets\\supabase-service-role.txt
TOK = get_token('CLICKUP_TOKEN')
DRY = '--dry' in sys.argv
NUMS = [int(a) for a in sys.argv[1:] if a.isdigit()] or [15, 16]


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
led = j(ESTADO) if os.path.exists(ESTADO) else {}


def guarda():
    io.open(ESTADO, 'w', encoding='utf-8').write(json.dumps(led, ensure_ascii=False, indent=1))


for n in NUMS:
    doc = j(BOF + r'\_AD_COPIES_B%d.json' % n); ids = j(BOF + r'\_LANZAMIENTO_IDS_B%d.json' % n)
    k = str(n); h = hub.get(n, {}); concepto = doc['adset'].split(' - ', 1)[1]
    nombre = 'BATCH #%d · Marca4 CL | %s' % (n, concepto)
    if k in led and led[k].get('id'):
        print('  (ya) %s' % nombre)
    else:
        desc = ('**%s** — %s\n\n%d anuncios, una subtarea por anuncio: %s\n\n'
                '**Metodo:** %s\n\n**Hipotesis** (escrita antes de lanzar, se tira el dia 7): %s\n\n'
                'Destino del CTA: %s\nutm_campaign: `vp_cl_batch%d` · sin codigo de descuento\n\n'
                '|  |  |\n| ---| --- |\n| campana | Marca4 CL - ONE CBO - videos · `123456789012345678` |\n'
                '| adset | `%s` |\n| cuenta | PANDA 4 `1234567890123456` |\n| titular del anuncio | %s |\n'
                '| angulo | %s |\n| lanzamiento | %s 06:00 Chile |\n\n'
                'El copy es UNO por batch y lo comparten sus 3 anuncios: lo que cambia entre ellos es el HOOK.\n'
                ) % (concepto, doc.get('_formato', 'video 9:16 Pixar heroe/villano (Grok hablado)'), len(ids['ads']), ' · '.join(ids['ads'].keys()), doc.get('_metodo', ''),
                     h.get('hipotesis') or '(sin hipotesis en el hub)', doc['link'], n, ids['adset'], doc['headline'],
                     h.get('angulo') or concepto, doc['_fecha'])
        if DRY:
            print('DRY', nombre); print(desc[:500]); led[k] = {'id': None, 'subs': {}}; continue
        r = post('/list/%s/task' % LISTA, {'name': nombre, 'markdown_description': desc, 'status': 'testeando'})
        led[k] = {'id': r['id'], 'url': r.get('url'), 'nombre': nombre, 'subs': {}}; guarda()
        print('  madre %s  %s' % (r['id'], nombre))
    for p, ad_id in ids['ads'].items():
        if p in led[k]['subs']:
            continue
        sn = '%s BATCH #%d - %s' % (p, n, concepto)
        sd = ('**Anuncio en Meta:** `%s`\n\nConcepto: %s\nTipo: %s\nDestino del CTA: %s\n\n|  |  |\n| ---| --- |\n'
              '| ad_id en Meta | `%s` |\n| adset | `%s` |\n| fichero local | `%s` |\n') % (p, concepto, doc.get('_formato', 'video 9:16 Pixar heroe/villano'), doc['link'], ad_id, ids['adset'], (doc.get('videos') or doc.get('imagenes'))[p])
        if DRY:
            print('   DRY sub', sn); continue
        r = post('/list/%s/task' % LISTA, {'name': sn, 'markdown_description': sd, 'status': 'testeando', 'parent': led[k]['id']})
        led[k]['subs'][p] = r['id']; guarda()
        print('     sub %s  %s' % (r['id'], sn))
print('\n%d batches en el ledger' % len(led))
