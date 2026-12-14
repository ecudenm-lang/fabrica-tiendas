# -*- coding: utf-8 -*-
"""Crea los 5 flows de Marca4 Chile clonando la definicion de los 5 en espanol de canela.

LA RECETA (la del ajo, que ya funciono dos veces)
  1. cada accion: `id` -> `temporary_id` (links y entry ya referencian ese valor);
  2. `time-delay`: fuera `delay_until_weekdays` / `delay_until_time` si `unit != days`;
  3. `send-email`: plantilla nueva, asunto/preview de Marca4, remitente Marca4, y
     FUERA `message.id`.

TRAMPA CONOCIDA: POST /api/flows los deja LIVE aunque la respuesta diga draft. El usuario
pidio que NO queden activos, asi que tras crear cada uno se hace PATCH status=draft y se
verifica con GET. Los triggers heredados (lista Email List, Placed Order, Checkout Started,
Viewed Product) son los de la tienda y hoy no los usa ningun otro flow: todos estan en draft.
"""
import copy as copiar
import io
import os
import json
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
K = os.environ['KLAVIYO_API_KEY']  # SECRETO: antes se leía de D:/CarpetaAnterior/tools/klaviyo_key.txt
REV = '2025-07-15'
CREAR = '--crear' in sys.argv
BASE = 'D:/CarpetaAnterior/KLAVIYO_VP'  # MARCA: tiendas/<slug>/klaviyo/
TPL = json.load(io.open(BASE + '/mapa_plantillas.json', encoding='utf-8'))['nuevas']

# MARCA: ids de los flows BASE que se clonan (klaviyo.flows de la marca origen)
FLOWS = [('KLV011', 'WELCOME', 'Welcome CL (ES) - Marca4'),
         ('KLV025', 'CART', 'Carrito Abandonado CL (ES) - Marca4'),
         ('KLV027', 'BROWSE', 'Browse Abandonment CL (ES) - Marca4'),
         ('KLV066', 'POSTPURCHASE', 'Post Purchase CL (ES) - Marca4'),
         ('KLV019', 'WINBACK', 'Winback CL (ES) - Marca4')]

FROM_LABEL = 'Marca4'  # MARCA: marca.nombre
FROM_EMAIL = 'correo@ejemplo.com'  # MARCA: klaviyo.remitente   # el de las politicas de la tienda; DMARC p=none

CORREOS = {
 'WELCOME-E1': ('¡Aquí está tu regalo de bienvenida! 🎁', 'Tu 10% para volver a ver nítido · código MARCACLUB10'),
 'WELCOME-E2': ('Te damos la bienvenida 👋', 'Por qué más de 10.000 personas ya confían en Marca4'),
 'WELCOME-E3': ('¿Esto es lo que andabas buscando? 👀', 'Sin cirugía, sin gotas y sin pastillas'),
 'WELCOME-E4': ('¿Sabes qué? Así somos 💚', 'Queremos contarte por qué existe Marca4'),
 'WELCOME-E5': ('¡Te lo teníamos que presentar! 💚', 'Lo que más están eligiendo quienes cuidan su vista'),
 'WELCOME-E6': ('No lo decimos nosotros, lo dicen ellos ⭐', 'Excelente: 4,8 sobre más de 10.000 opiniones'),
 'WELCOME-E7': ('Tu 10% vence mañana ⏰', 'Envío gratis a todo Chile · Garantía de 90 días'),
 'CART-E1': ("{{ first_name|default:'Hey👋🏼' }} ¡Tu pedido está listo! 🚀", '¿La dirección de entrega es correcta?'),
 'CART-E2': ('Te lo reservamos', 'Tu Marca4 sigue guardado · envío gratis a todo Chile'),
 'CART-E3': ("{{ first_name|default:'¡Psst!' }} ¡Aquí tienes un regalo! 🎁", 'Un 10% para terminar tu pedido hoy'),
 'CART-E4': ('Últimas horas ⏰', 'Si no finalizas hoy, tu pedido no podrá guardarse.'),
 'BROWSE-E1': ('{{ first_name }}, ¿viste algo que te gustó? 👀', 'Sigue aquí esperándote'),
 'POSTPURCHASE-E1': ('Gracias por tu compra, {{ first_name }} — ya lo estamos preparando 💚', 'Elegiste cuidar tu vista de verdad'),
 'POSTPURCHASE-E2': ('{{ first_name }}, volviste 💚', 'No sabes lo que significa para nosotros'),
 'POSTPURCHASE-E3': ("{{ first_name|default:'Hey' }}, ahora eres VIP 💚", '10% permanente con el código VIP10'),
 'POSTPURCHASE-E4': ('¡{{ first_name }}, tu pedido está en camino! 🚚', 'Llega en 3 a 7 días hábiles · 5 cosas sobre tu Marca4'),
 'POSTPURCHASE-E5': ('¡{{ first_name }}, tu pedido está en camino! 🚚', 'Llega en 3 a 7 días hábiles · 5 cosas sobre tu Marca4'),
 'POSTPURCHASE-E6': ('¡{{ first_name }}, tu pedido está en camino! 🚚', 'Llega en 3 a 7 días hábiles · 5 cosas sobre tu Marca4'),
 'POSTPURCHASE-E7': ('¿Ya viste tu regalo, {{ first_name }}? 💚', 'Gracias por confiar · aquí tu 5% OFF'),
 'POSTPURCHASE-E8': ("{{ first_name|default:'Oye' }}, ¡ganaste algo! 🎁✨", '¡Ganaste! Mira tu premio 🎁'),
 'WINBACK-E1': ('Ya ha pasado un tiempo {{ first_name }}...', 'Tu vista no debería quedar en pausa'),
 'WINBACK-E2': ('{{ first_name }}, te extrañamos 💚', '90 días para decidir · envío gratis a todo Chile'),
}


def api(metodo, ruta, cuerpo=None):
    cmd = ['curl', '-sSg', '-X', metodo, 'https://a.klaviyo.com/api' + ruta,
           '-H', 'Authorization: Klaviyo-API-Key %s' % K, '-H', 'revision: %s' % REV,
           '-H', 'accept: application/vnd.api+json']
    if cuerpo is not None:
        tmp = BASE + '/_flowbody.json'
        io.open(tmp, 'w', encoding='utf-8', newline='\n').write(json.dumps(cuerpo, ensure_ascii=False))
        cmd += ['-H', 'content-type: application/vnd.api+json', '--data-binary', '@' + tmp]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    t = (p.stdout or '').strip()
    try:
        return json.loads(t) if t else {}
    except Exception:
        return {'_raw': t[:400]}


def prepara(defin, flow):
    d = copiar.deepcopy(defin)
    i = 0
    cambios = []
    for a in d.get('actions', []):
        if 'id' in a:
            a['temporary_id'] = a.pop('id')
        if a.get('type') == 'time-delay':
            dat = a.get('data') or {}
            if dat.get('unit') != 'days':
                for k in ('delay_until_weekdays', 'delay_until_time'):
                    if dat.pop(k, None) is not None:
                        cambios.append('time-delay: fuera %s' % k)
        if a.get('type') == 'send-email':
            i += 1
            etq = '%s-E%d' % (flow, i)
            m = (a.get('data') or {}).get('message') or {}
            m.pop('id', None)
            if etq not in TPL:
                raise SystemExit('sin plantilla para %s' % etq)
            m['template_id'] = TPL[etq]
            m['subject_line'], m['preview_text'] = CORREOS[etq]
            m['from_label'] = FROM_LABEL
            m['from_email'] = FROM_EMAIL
            if 'reply_to_email' in m:
                m['reply_to_email'] = FROM_EMAIL
            cambios.append('%s -> %s' % (etq, TPL[etq]))
    return d, cambios


creados = {}
for fid, flow, nombre in FLOWS:
    src = json.load(io.open('%s/def/def_%s.json' % (BASE, fid), encoding='utf-8'))
    defin, cambios = prepara(src['data']['attributes'].get('definition') or {}, flow)
    n_mail = sum(1 for a in defin.get('actions', []) if a.get('type') == 'send-email')
    print('%s  (desde %s)  %d correos  trigger=%s' % (nombre, fid, n_mail,
          json.dumps(defin.get('triggers'), ensure_ascii=False)))
    for c in cambios:
        print('    ' + c)
    if not CREAR:
        continue
    r = api('POST', '/flows/', {'data': {'type': 'flow', 'attributes': {'name': nombre, 'definition': defin}}})
    if 'data' not in r:
        print('    ERROR: %s' % json.dumps(r, ensure_ascii=False)[:500])
        continue
    nid = r['data']['id']
    creados[nombre] = nid
    print('    creado -> %s (respuesta: %s)' % (nid, r['data']['attributes'].get('status')))
    # el usuario pidio que NO queden activos: a draft de inmediato y verificado
    p = api('PATCH', '/flows/%s' % nid, {'data': {'type': 'flow', 'id': nid, 'attributes': {'status': 'draft'}}})
    g = api('GET', '/flows/%s' % nid)
    est = ((g.get('data') or {}).get('attributes') or {}).get('status')
    print('    estado tras PATCH draft: %s' % est)
    if est != 'draft':
        print('    !!! NO QUEDO EN DRAFT: %s' % json.dumps(p, ensure_ascii=False)[:300])
    print('')

if CREAR:
    io.open(BASE + '/mapa_flows.json', 'w', encoding='utf-8').write(json.dumps(creados, ensure_ascii=False, indent=1))
    print('creados %d de 5 · mapa en mapa_flows.json' % len(creados))
else:
    print('\nensayo. Para crearlos: python crea_flows_vp.py --crear')
