# -*- coding: utf-8 -*-
"""Despliega edge/conta-sync/index.ts desde el FICHERO en disco (nunca por el MCP, que reemplaza).

python _deploy_edge.py            despliega la función
python _deploy_edge.py --secretos además sube CONTA_META_TOKEN y CONTA_SYNC_SECRET a la función
                                  y guarda el secreto del cron en bz_secrets (key conta_sync_secret)
"""
import io, json, secrets, sys, uuid, os
from _sb import api, q, SEC

SRC = io.open(r'D:\CarpetaAnterior\contabilidad-ads\edge\conta-sync\index.ts', encoding='utf-8').read()

if '--secretos' in sys.argv:
    tok = os.environ['CONTA_META_TOKEN']  # SECRETO: token del usuario del sistema Contabilidad
    ruta = SEC + r'\conta-sync-secret.txt'
    try:
        sec = io.open(ruta, encoding='utf-8').read().strip()
    except FileNotFoundError:
        sec = secrets.token_urlsafe(32)
        io.open(ruta, 'w', encoding='utf-8').write(sec)
    api('POST', 'secrets', [{'name': 'CONTA_META_TOKEN', 'value': tok}, {'name': 'CONTA_SYNC_SECRET', 'value': sec}])
    q("insert into public.bz_secrets(key, value) values ('conta_sync_secret', '%s') "
      "on conflict (key) do update set value = excluded.value" % sec)
    print('secretos subidos')

meta = {'name': 'conta-sync', 'entrypoint_path': 'index.ts', 'verify_jwt': False}
bnd = '----conta' + uuid.uuid4().hex
body = b''
for name, fn, content, ctype in [('metadata', None, json.dumps(meta), 'application/json'),
                                 ('file', 'index.ts', SRC, 'application/typescript')]:
    disp = 'form-data; name="%s"' % name + ('; filename="%s"' % fn if fn else '')
    body += ('--%s\r\nContent-Disposition: %s\r\nContent-Type: %s\r\n\r\n' % (bnd, disp, ctype)).encode('utf-8')
    body += content.encode('utf-8') + b'\r\n'
body += ('--%s--\r\n' % bnd).encode('utf-8')
d = api('POST', 'functions/deploy?slug=conta-sync', body, 'multipart/form-data; boundary=' + bnd)
print('desplegada v%s · %s · %s bytes' % (d.get('version'), d.get('status'), len(SRC)))
