# -*- coding: utf-8 -*-
"""Sube los 22 BATCH del ajo UK a la lista «Workflow Creativo Marca3».

POR QUE UN SCRIPT NUEVO Y NO `clickup_upload.py`
  El de siempre lee un `bundle.json` del motor de canela, con su estructura de conceptos y
  su convencion «1 batch = 1 formato = 4 sub-avatares». El ajo va al reves: **1 batch = 1
  ANGULO x 4 formatos**, y la fuente no es un bundle sino `_manifiesto_batches.json`, que
  se construye desde `bz_batches` + los ids reales de Meta. Forzar el otro script pedia
  inventarse un bundle falso.
  Lo que si se copia palabra por palabra es la FORMA de la tarea, leida de las madres y
  subtareas de canela que ya estaban en la lista.

LA NUMERACION, y es la trampa
  La lista ya tiene BATCH #1..#6 de CANELA. El numero de batch es unico POR CUENTA, no
  global, asi que el 1 del ajo y el 1 de la canela conviven. La convencion que ya usaban
  las madres de canela lo resuelve: **el producto va dentro del nombre**.
      BATCH #17 · Ajo UK | C6 · tu pastilla cierra una puerta

IDEMPOTENTE
  `_clickup_ajo_ids.json` guarda lo subido despues de CADA tarea. Si se corta a mitad, al
  reanudar se salta lo que ya existe: con 110 tareas, eso es lo que evita dejar la lista
  con madres duplicadas.

ESTADO
  `testeando`, no `idea`: los 22 estan en el aire y entregando. Poner `idea` seria mentir
  sobre donde esta cada cosa.
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

API = 'https://api.clickup.com/api/v2'
LISTA = '123456789012'
ESTADO_TAREA = 'testeando'
ESTADO = r'D:\CarpetaAnterior\motor-creativos-dtc\_clickup_ajo_ids.json'
MANIFIESTO = r'D:\videos\_manifiesto_batches.json'

# las cinco carpetas de Drive, una por grupo, creadas hoy dentro de CREATIVOS
DRIVE = {
 'C_viejo': 'https://ejemplo.com',
 'H':       'https://ejemplo.com',
 'B':       'https://ejemplo.com',
 'G':       'https://ejemplo.com',
 'C_v2':    'https://ejemplo.com',
}
AVATAR = {'C': 'el miedo a lo que hace donde no se ve',
          'H': 'el farmaco me hace algo',
          'B': 'hago todo bien y no baja',
          'G': 'no entiendo mi lectura'}
# de donde sale cada formato, para que quien lo lea sepa que esta mirando
ORIGEN = {
 'hero': 'molde B7_01 de canela · ROAS 2,25 sobre $1.300 y 48 ventas. No argumenta: re-encuadra y ofrece',
 'editorial': 'molde B2_01 de canela · ROAS 2,12 sobre $394 y 11 ventas. Es el que argumenta: dos parrafos de cuerpo',
 'pizarra': 'molde 17.1/A de canela · diagrama anatomico a marcador: dos sitios del cuerpo y una flecha',
 'nota': 'diario del problema en la app de notas. El angulo vive en la SECUENCIA',
 'split': 'contraste de sitio o de estado, nunca de resultado',
 'rayosX': 'infografia medica, un sujeto radiografiado distinto por angulo',
}


def token():
    return os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía del .env de motor-creativos-dtc


TOK = token()


def post(path, payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(API + path, data=data, method='POST',
                                 headers={'Authorization': TOK,
                                          'Content-Type': 'application/json'})
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 502, 503) and i < 3:
                time.sleep(4 * (i + 1)); continue
            raise SystemExit('FALLO en %s\n%s' % (path, cuerpo[:600]))
    raise SystemExit('sin reintentos en %s' % path)


def carpeta(b):
    if b['nuevo']:
        return DRIVE['C_v2']
    return DRIVE['C_viejo'] if b['avatar'] == 'C' else DRIVE[b['avatar']]


def desc_madre(b):
    fmts = ' · '.join(p['formato'] for p in b['piezas'])
    L = []
    L.append('**%s · %s** — sub-avatar %s (%s)' % (b['angulo'], b['concepto'],
                                                   b['avatar'], AVATAR[b['avatar']]))
    L.append('')
    L.append('4 estaticos 1:1, un formato por subtarea: %s' % fmts)
    L.append('')
    L.append('**Hipotesis** (escrita antes de lanzar, se tira el dia 7): %s' % b['hipotesis'])
    L.append('')
    L.append('Carpeta de carga de creativos: %s' % carpeta(b))
    L.append('Destino del CTA: %s' % b['destino'])
    L.append('utm_campaign: `%s`' % b['utm'])
    L.append('')
    L.append('| | |')
    L.append('|---|---|')
    L.append('| campana | ONE CBO AJO UK · `123456789012345678` |')
    L.append('| adset | `%s` |' % (b['adset_id'] or 'FALTA'))
    L.append('| cuenta | UK-ADC37 `123456789012345` |')
    L.append('| titular del anuncio | %s |' % (b['titular'] or '—'))
    L.append('| nivel de conciencia | %s |' % (b['awareness'] or '—'))
    L.append('| gancho | %s |' % (b['gancho'] or '—'))
    L.append('')
    L.append('El copy es UNO por angulo y lo comparten los 4 anuncios: lo que cambia entre '
             'ellos es el FORMATO. Si el copy cambiara entre formatos, el test mediria '
             'copy+formato mezclados.')
    if b['batch'] == 21:
        L.append('')
        L.append('> **OJO:** el brief deja este angulo FUERA del test — es de conducta y '
                 'pisa el terreno de G. Se subio para tenerlo, no porque este decidido que '
                 'entra. Y su copy de anuncio sigue siendo el del C2 viejo, que corrige la '
                 'conducta en vez de validarla.')
    return '\n'.join(L)


def desc_sub(b, p):
    L = []
    L.append('**Formato:** %s — %s' % (p['formato'], ORIGEN.get(p['formato'], '')))
    L.append('')
    L.append('Concepto: %s · %s' % (b['angulo'], b['concepto']))
    L.append('Nombre creativo: `%s`' % os.path.basename(p['fichero']))
    L.append('Carga de creativos: %s' % carpeta(b))
    L.append('Destino del CTA: %s' % b['destino'])
    L.append('')
    L.append('| | |')
    L.append('|---|---|')
    L.append('| ad_id en Meta | `%s` |' % (p['ad_id'] or 'FALTA'))
    L.append('| adset | `%s` |' % (b['adset_id'] or 'FALTA'))
    L.append('| fichero local | `%s` |' % p['fichero'])
    L.append('')
    L.append('El nombre del anuncio en Meta es SOLO el formato, a proposito: asi se puede '
             'agrupar por formato sobre todos los adsets de una vez, que es lo que hace '
             'legible ese eje del test.')
    return '\n'.join(L)


def cargar():
    if os.path.exists(ESTADO):
        return json.load(io.open(ESTADO, encoding='utf-8'))
    return {}


def guardar(s):
    io.open(ESTADO, 'w', encoding='utf-8').write(json.dumps(s, ensure_ascii=False, indent=1))


def main():
    m = json.load(io.open(MANIFIESTO, encoding='utf-8'))
    s = cargar()
    solo = [a for a in sys.argv[1:] if a.isdigit()]
    ensayo = not os.environ.get('TIRAR')
    print('CLICKUP · ajo UK · lista %s · estado «%s» · %d batches'
          % (LISTA, ESTADO_TAREA, len(m)))
    for b in m:
        if solo and str(b['batch']) not in solo:
            continue
        clave = str(b['batch'])
        nombre = 'BATCH #%d · Ajo UK | %s · %s' % (b['batch'], b['angulo'], b['concepto'])
        if ensayo:
            print('  %s' % nombre)
            for p in b['piezas']:
                print('      %-10s %s' % (p['formato'], os.path.basename(p['fichero'])))
            continue
        if clave not in s:
            r = post('/list/%s/task' % LISTA,
                     {'name': nombre, 'markdown_description': desc_madre(b),
                      'status': ESTADO_TAREA})
            s[clave] = {'id': r['id'], 'url': r['url'], 'nombre': nombre, 'subs': {}}
            guardar(s)
            print('  madre %s  %s' % (r['id'], nombre))
        madre = s[clave]['id']
        for p in b['piezas']:
            if p['formato'] in s[clave]['subs']:
                continue
            t = '%s BATCH #%d - %s · %s' % (p['formato'], b['batch'], b['angulo'],
                                            b['concepto'][:38])
            r = post('/list/%s/task' % LISTA,
                     {'name': t, 'markdown_description': desc_sub(b, p),
                      'status': ESTADO_TAREA, 'parent': madre})
            s[clave]['subs'][p['formato']] = r['id']
            guardar(s)
            print('      sub %s  %s' % (r['id'], p['formato']))
    if ensayo:
        print('')
        print('ensayo. Para subirlo:  TIRAR=1 python -u clickup_ajo_uk.py')
    else:
        subs = sum(len(v['subs']) for v in s.values())
        print('')
        print('%d madres · %d subtareas en la lista' % (len(s), subs))


if __name__ == '__main__':
    main()
