# -*- coding: utf-8 -*-
"""Despliega edge/bz-sync/index.ts por la Management API de Supabase.

POR QUE ASI Y NO POR EL MCP: `deploy_edge_function` REEMPLAZA la funcion con lo que se le
pasa en la llamada, asi que el fichero entero tiene que viajar dentro del mensaje. Ya paso
una vez que se mando un PLACEHOLDER de una linea y dejo bz-sync roto sin avisar de nada:
desplegar un fichero de una linea es perfectamente valido. Aqui la fuente es el FICHERO en
disco y no puede haber diferencia entre lo que se lee y lo que se sube.

verify_jwt se deja como estaba (false): el cron la llama con su propio secreto.
"""
import io, json, sys, urllib.request, uuid, os

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REF = 'bodibguonbtagsvfkhxs'
PAT = os.environ['SUPABASE_ACCESS_TOKEN']  # SECRETO: token de la Management API (sbp_...)
SRC = io.open(r'D:\CarpetaAnterior\growth-marca3\edge\bz-sync\index.ts',
              encoding='utf-8').read()

meta = {'name': 'bz-sync', 'entrypoint_path': 'index.ts', 'verify_jwt': False}
bnd = '----bz' + uuid.uuid4().hex
parts = [
    ('metadata', None, json.dumps(meta), 'application/json'),
    ('file', 'index.ts', SRC, 'application/typescript'),
]
body = b''
for name, fn, content, ctype in parts:
    disp = 'form-data; name="%s"' % name
    if fn:
        disp += '; filename="%s"' % fn
    body += ('--%s\r\nContent-Disposition: %s\r\nContent-Type: %s\r\n\r\n' % (bnd, disp, ctype)).encode('utf-8')
    body += content.encode('utf-8') + b'\r\n'
body += ('--%s--\r\n' % bnd).encode('utf-8')

url = ('https://api.supabase.com/v1/projects/%s/functions/deploy?slug=bz-sync' % REF)
r = urllib.request.Request(url, data=body, method='POST', headers={
    'Authorization': 'Bearer ' + PAT,
    'Content-Type': 'multipart/form-data; boundary=' + bnd,
    # Sin User-Agent, Cloudflare devuelve 403 con «error code: 1010» — no es que el token
    # este mal: es que rechaza el UA por defecto de urllib.
    'User-Agent': 'curl/8.4.0'})
try:
    with urllib.request.urlopen(r) as f:
        d = json.loads(f.read().decode('utf-8'))
    print('desplegada v%s · %s · %s bytes de fuente' % (d.get('version'), d.get('status'), len(SRC)))
except urllib.error.HTTPError as e:
    print('HTTP', e.code)
    print(e.read().decode('utf-8'))
    raise
