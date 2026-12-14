# -*- coding: utf-8 -*-
"""Helpers de Supabase por la Management API (mismo PAT que el hub).

python _sb.py sql <archivo.sql>     corre un archivo SQL
python _sb.py q "<sql>"             corre una consulta y la imprime
"""
import io, json, sys, urllib.request, os

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REF = 'bodibguonbtagsvfkhxs'
SEC = os.environ.get('AGENCIA_SECRETS_DIR', '')  # carpeta local de secretos (NO va en el plugin)
PAT = os.environ['SUPABASE_ACCESS_TOKEN']  # SECRETO
UA = {'User-Agent': 'curl/8.4.0'}  # sin UA, Cloudflare da 403 «error code: 1010»


def api(method, path, body=None, ctype='application/json'):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode('utf-8')
    r = urllib.request.Request('https://api.supabase.com/v1/projects/%s/%s' % (REF, path), data=data,
                               method=method, headers=dict(UA, Authorization='Bearer ' + PAT,
                                                           **({'Content-Type': ctype} if data else {})))
    try:
        with urllib.request.urlopen(r, timeout=120) as f:
            t = f.read().decode('utf-8')
            return json.loads(t) if t else None
    except urllib.error.HTTPError as e:
        raise SystemExit('HTTP %s %s\n%s' % (e.code, path, e.read().decode('utf-8')))


def q(sql):
    return api('POST', 'database/query', {'query': sql})


if __name__ == '__main__':
    if sys.argv[1] == 'sql':
        print(q(io.open(sys.argv[2], encoding='utf-8').read()))
    else:
        for row in q(sys.argv[2]) or []:
            print(row)
