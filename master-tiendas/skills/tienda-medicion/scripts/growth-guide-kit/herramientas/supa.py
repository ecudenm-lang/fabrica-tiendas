# -*- coding: utf-8 -*-
"""Instala y opera la Growth Guide en TU proyecto de Supabase por la Management API.

Necesita un token personal de Supabase (Dashboard → Account → Access Tokens) en la variable de
entorno SUPABASE_ACCESS_TOKEN, o guardado en salida/_secretos.json como "supabase_pat".

  python herramientas/supa.py sql salida/sql/01-schema.sql      corre un archivo SQL
  python herramientas/supa.py instala                            corre 01-06 y 08-10 en orden (el 07 = cron va al final)
  python herramientas/supa.py edge                               despliega la función gg-sync
  python herramientas/supa.py token <TOKEN_DE_META>              guarda el token de Meta en la base
  python herramientas/supa.py sync [dias]                        corre una sincronización ahora (por defecto 3 días)
  python herramientas/supa.py cron                               programa la sincronización cada hora (07-cron.sql)
  python herramientas/supa.py estado                             muestra gg_status (último sync, errores)
"""
import io, json, os, sys, urllib.request, uuid

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, 'salida')
C = json.load(io.open(os.path.join(RAIZ, 'config.json'), encoding='utf-8'))
S = json.load(io.open(os.path.join(OUT, '_secretos.json'), encoding='utf-8'))
REF = C['supabase']['ref']
PAT = os.environ.get('SUPABASE_ACCESS_TOKEN') or S.get('supabase_pat') or ''


def api(method, path, body=None, ctype='application/json'):
    if not PAT:
        raise SystemExit('falta el token personal de Supabase (SUPABASE_ACCESS_TOKEN o "supabase_pat" en salida/_secretos.json)')
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode('utf-8')
    h = {'Authorization': 'Bearer ' + PAT, 'User-Agent': 'curl/8.4.0'}
    if data:
        h['Content-Type'] = ctype
    r = urllib.request.Request('https://api.supabase.com/v1/projects/%s/%s' % (REF, path), data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=300) as f:
            t = f.read().decode('utf-8')
            return json.loads(t) if t else None
    except urllib.error.HTTPError as e:
        raise SystemExit('HTTP %s %s\n%s' % (e.code, path, e.read().decode('utf-8')[:3000]))


def sql(texto):
    return api('POST', 'database/query', {'query': texto})


def corre(archivo):
    print('→', os.path.relpath(archivo, RAIZ), flush=True)
    sql(io.open(archivo, encoding='utf-8').read())


def edge_llama(body):
    r = urllib.request.Request('https://%s.supabase.co/functions/v1/gg-sync' % REF, data=json.dumps(body).encode(), method='POST',
                               headers={'Content-Type': 'application/json', 'x-sync-secret': S['sync_secret']})
    try:
        with urllib.request.urlopen(r, timeout=200) as f:
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        return {'HTTP': e.code, 'cuerpo': e.read().decode('utf-8', 'replace')[:800]}


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    D = os.path.join(OUT, 'sql')
    if cmd == 'sql':
        corre(sys.argv[2])
    elif cmd == 'instala':
        for f in ['01-schema.sql', '02-vistas.sql', '03-permisos.sql', '04-config.sql', '05-sincronizar.sql',
                  '06-batches-auto.sql', '08-roas-cero.sql', '09-etiqueta-manual.sql', '10-inicio-fresco.sql']:
            corre(os.path.join(D, f))
        print('✓ base instalada')
    elif cmd == 'edge':
        src = io.open(os.path.join(OUT, 'edge', 'gg-sync', 'index.ts'), encoding='utf-8').read()
        meta = {'name': 'gg-sync', 'entrypoint_path': 'index.ts', 'verify_jwt': False}
        bnd = '----gg' + uuid.uuid4().hex
        body = b''
        for name, fn, content, ctype in [('metadata', None, json.dumps(meta), 'application/json'), ('file', 'index.ts', src, 'application/typescript')]:
            disp = 'form-data; name="%s"' % name + ('; filename="%s"' % fn if fn else '')
            body += ('--%s\r\nContent-Disposition: %s\r\nContent-Type: %s\r\n\r\n' % (bnd, disp, ctype)).encode('utf-8') + content.encode('utf-8') + b'\r\n'
        body += ('--%s--\r\n' % bnd).encode('utf-8')
        d = api('POST', 'functions/deploy?slug=gg-sync', body, 'multipart/form-data; boundary=' + bnd)
        print('✓ gg-sync desplegada v%s · %s' % (d.get('version'), d.get('status')))
    elif cmd == 'token':
        print(edge_llama({'set_token': sys.argv[2].strip()}))
    elif cmd == 'sync':
        print(json.dumps(edge_llama({'days': int(sys.argv[2]) if len(sys.argv) > 2 else 3}), ensure_ascii=False, indent=1))
    elif cmd == 'cron':
        corre(os.path.join(D, '07-cron.sql'))
        print('✓ sincronización programada cada hora (minuto 13)')
    elif cmd == 'estado':
        for r in sql('select key, left(value, 200) value, updated_at from gg_status order by key') or []:
            print('%-20s %s' % (r['key'], r['value']))
    else:
        print(__doc__)
