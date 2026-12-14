# -*- coding: utf-8 -*-
"""Instala la atribución real en la base de Marca2: SQL, secretos de Shopify, clave de la web, edge y cron.
Uso: python _instala.py [sql|secretos|clave|edge|cron|todo]"""
import io, json, os, secrets, sys, uuid
sys.path.insert(0, r'D:\CarpetaAnterior\growth-marca2\scripts')
from _pg import api, q, REFS
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUE = sys.argv[1] if len(sys.argv) > 1 else 'todo'


def sql(nombre):
    q('vt', io.open(os.path.join(RAIZ, 'sql', nombre), encoding='utf-8').read())
    print('sql', nombre, 'ok')


def esc(s):
    return s.replace("'", "''")


if QUE in ('sql', 'todo'):
    sql('01-schema.sql'); sql('02-funciones.sql')

if QUE in ('secretos', 'todo'):
    c = json.load(io.open(os.path.expanduser('~/shopify_data/marca2_cl/creds.json'), encoding='utf-8'))
    for k, v in (('shopify_shop', c['shop']), ('shopify_client_id', c['client_id']), ('shopify_client_secret', c['client_secret'])):
        q('vt', "insert into vt_secrets(key,value,updated_at) values('%s','%s',now()) on conflict (key) do update set value=excluded.value, updated_at=now()" % (k, esc(v)))
    print('secretos de Shopify guardados en vt_secrets')

if QUE in ('clave', 'todo'):
    ruta = os.path.join(RAIZ, 'secrets', 'clave_web.txt')
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if os.path.exists(ruta):
        clave = io.open(ruta, encoding='utf-8').read().strip()
    else:
        clave = secrets.token_urlsafe(9)
        io.open(ruta, 'w', encoding='utf-8').write(clave)
    q('vt', "insert into vt_secrets(key,value,updated_at) values('attr_clave_hash', crypt('%s', gen_salt('bf')), now()) "
            "on conflict (key) do update set value=excluded.value, updated_at=now()" % esc(clave))
    print('clave de la web en', ruta)

if QUE in ('edge', 'todo'):
    src = io.open(os.path.join(RAIZ, 'edge', 'vt-orders', 'index.ts'), encoding='utf-8').read()
    meta = {'name': 'vt-orders', 'entrypoint_path': 'index.ts', 'verify_jwt': False}
    bnd = '----vt' + uuid.uuid4().hex; body = b''
    for name, fn, content, ctype in [('metadata', None, json.dumps(meta), 'application/json'), ('file', 'index.ts', src, 'application/typescript')]:
        disp = 'form-data; name="%s"' % name + ('; filename="%s"' % fn if fn else '')
        body += ('--%s\r\nContent-Disposition: %s\r\nContent-Type: %s\r\n\r\n' % (bnd, disp, ctype)).encode('utf-8') + content.encode('utf-8') + b'\r\n'
    body += ('--%s--\r\n' % bnd).encode('utf-8')
    d = api(REFS['vt'], 'POST', 'functions/deploy?slug=vt-orders', body, 'multipart/form-data; boundary=' + bnd)
    print('edge vt-orders v%s %s' % (d.get('version'), d.get('status')))

if QUE in ('cron', 'todo'):
    sql('03-cron.sql')
