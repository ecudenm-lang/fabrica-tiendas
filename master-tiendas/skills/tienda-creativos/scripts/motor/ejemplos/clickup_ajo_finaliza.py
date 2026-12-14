# -*- coding: utf-8 -*-
"""Cierra el circulo: mete el link del Doc de Drive en cada tarea madre y subtarea del ajo.

POR QUE UN SEGUNDO PASO Y NO UNO SOLO
  Es el mismo orden que usa `clickup_finalize.py` de la casa, y por una razon: el link del
  Doc **no existe** hasta que Drive lo crea, y Drive no se puede llamar desde el script que
  habla con ClickUp. Asi que primero se montan las tareas, luego se suben los Docs, y este
  paso los cose. Si se intentara en una sola pasada habria que inventarse el link.

IDEMPOTENTE Y NO DESTRUCTIVO
  Lee la descripcion que ya tiene la tarea y solo **anade** el bloque del brief si no esta.
  Un PUT de ClickUp REEMPLAZA la descripcion entera: sin leerla primero, este paso borraria
  la ficha, la hipotesis y los ad_id que puso el paso 1.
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
RAIZ = r'D:\CarpetaAnterior\motor-creativos-dtc'
IDS = os.path.join(RAIZ, '_clickup_ajo_ids.json')
DOCS = os.path.join(RAIZ, '_clickup_ajo_docs.json')
MARCA = '**Brief:**'          # con esto se detecta si ya se coso


def token():
    return os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía del .env de motor-creativos-dtc


TOK = token()
CAB = {'Authorization': TOK, 'Content-Type': 'application/json'}


def pide(path, payload=None, metodo='GET'):
    data = json.dumps(payload).encode('utf-8') if payload is not None else None
    req = urllib.request.Request(API + path, data=data, method=metodo, headers=CAB)
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 502, 503) and i < 3:
                time.sleep(4 * (i + 1)); continue
            raise SystemExit('FALLO %s %s\n%s' % (metodo, path, cuerpo[:500]))
    raise SystemExit('sin reintentos en %s' % path)


def main():
    s = json.load(io.open(IDS, encoding='utf-8'))
    docs = json.load(io.open(DOCS, encoding='utf-8'))
    ensayo = not os.environ.get('TIRAR')
    faltan = [k for k in s if k not in docs]
    if faltan:
        raise SystemExit('batches sin Doc en el mapa: %s' % sorted(faltan, key=int))
    print('COSIENDO %d batches (madre + 4 subtareas cada uno)%s'
          % (len(s), '  [ENSAYO]' if ensayo else ''))
    tocadas = saltadas = 0
    for k in sorted(s, key=int):
        url = 'https://ejemplo.com' % docs[k]
        objetivos = [s[k]['id']] + list(s[k]['subs'].values())
        for tid in objetivos:
            t = pide('/task/%s?include_markdown_description=true' % tid)
            desc = t.get('markdown_description') or t.get('description') or ''
            if MARCA in desc:
                saltadas += 1
                continue
            nuevo = desc.rstrip() + '\n\n%s %s\n' % (MARCA, url)
            if ensayo:
                tocadas += 1
                continue
            pide('/task/%s' % tid, {'markdown_description': nuevo}, 'PUT')
            tocadas += 1
        print('  BATCH %-3s  %d tareas  %s' % (k, len(objetivos), url))
    print('')
    print('%d tareas actualizadas, %d ya lo tenian' % (tocadas, saltadas))
    if ensayo:
        print('ensayo. Para escribir:  TIRAR=1 python -u clickup_ajo_finaliza.py')


if __name__ == '__main__':
    main()
