# -*- coding: utf-8 -*-
"""FASE 4a · verifica los 5 flows nuevos ANTES de encenderlos.

POR QUE ESTO VA ANTES DEL ENCENDIDO
  Al clonar, cada flow HEREDA el trigger de su original. Si un flow del ajo se queda con el
  trigger de canela y se pone en vivo, empieza a mandar correos a la audiencia equivocada, y
  eso no se deshace: los correos ya salieron. Es el unico riesgo real de todo el trabajo.

Se comprueba, para cada flow:
  · el trigger (tipo y a que apunta), comparado con el del original;
  · el numero de send-email;
  · que cada send-email apunta a una plantilla NUEVA del ajo, no a una de canela;
  · el asunto de cada correo, para verlo escrito.
"""
import io
import os
import json
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
K = os.environ['KLAVIYO_API_KEY']  # SECRETO: antes se leía de D:/CarpetaAnterior/tools/klaviyo_key.txt
REV = '2025-07-15'
NUEVAS = set(json.load(io.open('D:/CarpetaAnterior/KLAVIYO_AJO/mapa_plantillas.json',
                               encoding='utf-8'))['nuevas'].values())
FLOWS = json.load(io.open('D:/CarpetaAnterior/KLAVIYO_AJO/mapa_flows.json', encoding='utf-8'))
# MARCA: flow nuevo -> flow original del que se clonó
ORIG = {'Welcome UK (EN) - AJO': 'KLV016', 'Cart Recovery UK (EN) - AJO': 'KLV046',
        'Browse Abandonment UK (EN) - AJO': 'KLV002', 'Post Purchase UK (EN) - AJO': 'KLV068',
        'Winback UK (EN) - AJO': 'KLV063'}
ESPERADOS = {'Welcome UK (EN) - AJO': 7, 'Cart Recovery UK (EN) - AJO': 4,
             'Browse Abandonment UK (EN) - AJO': 1, 'Post Purchase UK (EN) - AJO': 8,
             'Winback UK (EN) - AJO': 2}


def get(fid):
    p = subprocess.run(['curl', '-sSg',
                        'https://a.klaviyo.com/api/flows/%s?additional-fields%%5Bflow%%5D=definition' % fid,
                        '-H', 'Authorization: Klaviyo-API-Key %s' % K,
                        '-H', 'revision: %s' % REV],
                       capture_output=True, text=True, encoding='utf-8')
    return json.loads(p.stdout)


def resume_trigger(defin):
    e = (defin or {}).get('triggers') or (defin or {}).get('entry') or {}
    return json.dumps(e, ensure_ascii=False)[:300]


todo_ok = True
for nombre, fid in FLOWS.items():
    d = get(fid)
    at = d['data']['attributes']
    defin = at.get('definition') or {}
    mails = [a for a in defin.get('actions', []) if a.get('type') == 'send-email']
    tids = [((a.get('data') or {}).get('message') or {}).get('template_id') for a in mails]
    ajenas = [t for t in tids if t not in NUEVAS]

    o = get(ORIG[nombre])
    trig_nuevo = resume_trigger(defin)
    trig_orig = resume_trigger((o['data']['attributes'].get('definition') or {}))

    print('=' * 78)
    print('%s   %s   estado=%s' % (nombre, fid, at.get('status')))
    print('  correos: %d (esperados %d) %s'
          % (len(mails), ESPERADOS[nombre],
             'OK' if len(mails) == ESPERADOS[nombre] else '<-- NO CUADRA'))
    print('  plantillas del ajo: %d de %d %s'
          % (len(tids) - len(ajenas), len(tids),
             'OK' if not ajenas else '<-- %d de canela: %s' % (len(ajenas), ajenas)))
    print('  trigger heredado:  %s' % ('IGUAL al original' if trig_nuevo == trig_orig
                                       else 'DISTINTO al original'))
    print('    %s' % trig_nuevo)
    for i, a in enumerate(mails, 1):
        m = (a.get('data') or {}).get('message') or {}
        print('    %d. %s' % (i, (m.get('subject_line') or '')[:66]))
    if len(mails) != ESPERADOS[nombre] or ajenas:
        todo_ok = False

print('=' * 78)
print('estructura correcta en los 5' if todo_ok else 'REVISAR: algo no cuadra')
print('')
print('EL TRIGGER hay que decidirlo a mano: los 5 heredan el de su original de canela.')
