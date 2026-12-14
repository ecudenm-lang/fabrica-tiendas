# -*- coding: utf-8 -*-
"""SQL por la Management API. python scripts/_pg.py <bz|vt> "<sql>"  |  <bz|vt> -f archivo.sql"""
import io, json, sys, urllib.request, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
REFS = {'bz': 'bodibguonbtagsvfkhxs', 'vt': 'lsdeiygbpyrbsiujkpzq'}
PAT = os.environ['SUPABASE_ACCESS_TOKEN']  # SECRETO: token de la Management API (sbp_...)


def api(ref, method, path, body=None, ctype='application/json'):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode('utf-8')
    h = {'Authorization': 'Bearer ' + PAT, 'User-Agent': 'curl/8.4.0'}
    if data: h['Content-Type'] = ctype
    r = urllib.request.Request('https://api.supabase.com/v1/projects/%s/%s' % (ref, path), data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=300) as f:
            t = f.read().decode('utf-8'); return json.loads(t) if t else None
    except urllib.error.HTTPError as e:
        raise SystemExit('HTTP %s %s\n%s' % (e.code, path, e.read().decode('utf-8')[:3000]))


def q(ref, sql):
    return api(REFS.get(ref, ref), 'POST', 'database/query', {'query': sql})


if __name__ == '__main__':
    ref, arg = sys.argv[1], sys.argv[2]
    sql = io.open(sys.argv[3], encoding='utf-8').read() if arg == '-f' else arg
    for row in q(ref, sql) or []: print(row)
