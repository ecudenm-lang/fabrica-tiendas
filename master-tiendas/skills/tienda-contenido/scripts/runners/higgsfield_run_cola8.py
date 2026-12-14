# -*- coding: utf-8 -*-
"""Lanza / espera / baja las 25 imagenes de los advertoriales.

  python run.py submit [IDs...]   -> crea los jobs (todos, o solo los IDs indicados)
  python run.py poll              -> revisa estado y baja las terminadas
  python run.py status            -> resumen
"""
import json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import os as _os
if _os.environ.get('BATCH3'):
    from prompts108 import PROMPTS108 as PROMPTS
    STYLE = ''
elif _os.environ.get('BATCH2'):
    from prompts2 import PROMPTS2 as PROMPTS
    STYLE = ''
else:
    from prompts import PROMPTS, STYLE

STATE = os.path.join(HERE, 'jobs3.json' if os.environ.get('BATCH3') else ('jobs2.json' if os.environ.get('BATCH2') else 'jobs.json'))
OUT = os.path.join(HERE, 'out3' if os.environ.get('BATCH3') else ('out2' if os.environ.get('BATCH2') else 'out'))
os.makedirs(OUT, exist_ok=True)


def load():
    return json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) else {}


def save(d):
    json.dump(d, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


HF = r'C:\Users\<usuario>\AppData\Roaming\npm\higgsfield.cmd'


def run(args):
    if args and args[0] == 'higgsfield':
        args = [HF] + args[1:]
    p = subprocess.run(args, capture_output=True, text=True, encoding='utf-8',
                       errors='ignore', shell=False)
    return (p.stdout or '') + (p.stderr or '')


def full_prompt(body):
    return body.strip() + ' ' + STYLE


def submit(only=None):
    st = load()
    for item in PROMPTS:
        pid, ar, body = item[0], item[1], item[2]
        refs = item[3] if len(item) > 3 else []
        if only and pid not in only:
            continue
        if st.get(pid, {}).get('job') and st[pid].get('status') != 'failed':
            print('%s ya lanzado (%s)' % (pid, st[pid]['job'][:12]))
            continue
        cmd = ['higgsfield', 'generate', 'create', 'gpt_image_2',
               '--prompt', full_prompt(body), '--aspect_ratio', ar,
               '--quality', 'high', '--resolution', '2k', '--json']
        for r in refs:
            cmd += ['--image', r]
        out = run(cmd)
        m = re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', out)
        if m:
            st[pid] = {'job': m.group(0), 'status': 'queued', 'ar': ar}
            print('%s -> job %s' % (pid, m.group(0)[:13]))
        else:
            st[pid] = {'job': None, 'status': 'failed', 'err': out[-260:]}
            print('%s -> FALLO: %s' % (pid, out[-160:].replace('\n', ' ')))
        save(st)
    save(st)


def refs_for(pid):
    for item in PROMPTS:
        if item[0] == pid:
            return item[3] if len(item) > 3 else []
    return []


def is_ref_copy(pid, dest):
    """Guarda: si el archivo bajado pesa exactamente lo mismo que una referencia,
    es que nos hemos bajado la imagen de ENTRADA, no el resultado."""
    try:
        sz = os.path.getsize(dest)
    except OSError:
        return False
    for r in refs_for(pid):
        try:
            if os.path.getsize(r) == sz:
                return True
        except OSError:
            pass
    return False


def result_url(out):
    """Saca SOLO la url del resultado del JSON de `generate get`.
    Nunca las de params/medias (esas son las imagenes de entrada)."""
    try:
        j = json.loads(out[out.index('{'):out.rindex('}') + 1])
    except Exception:
        j = None
    if isinstance(j, dict):
        for k in ('result_url', 'output_url', 'url'):
            if isinstance(j.get(k), str) and j[k].startswith('http'):
                return j[k]
        for k in ('results', 'outputs'):
            v = j.get(k)
            if isinstance(v, list) and v:
                x = v[-1]
                if isinstance(x, str) and x.startswith('http'):
                    return x
                if isinstance(x, dict):
                    for kk in ('url', 'result_url'):
                        if isinstance(x.get(kk), str):
                            return x[kk]
        return None
    # fallback texto: quita el bloque de params antes de buscar
    txt = out.split('"params"')[0]
    m = re.findall(r'https://[^\s"\']+?\.(?:png|jpg|jpeg|webp)', txt)
    return m[-1] if m else None


def poll():
    st = load()
    done = pend = fail = 0
    for pid, v in sorted(st.items()):
        dest = os.path.join(OUT, pid + '.png')
        if os.path.exists(dest) and os.path.getsize(dest) > 20000:
            v['status'] = 'downloaded'
            done += 1
            continue
        if not v.get('job'):
            fail += 1
            continue
        out = run(['higgsfield', 'generate', 'get', v['job'], '--json'])
        url = result_url(out)
        low = out.lower()
        if url:
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                open(dest, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
                if is_ref_copy(pid, dest):
                    os.remove(dest)
                    v['status'] = 'failed'
                    v['err'] = 'descarga identica a la imagen de referencia'
                    fail += 1
                    print('%s DESCARTADA: identica a la referencia' % pid)
                    save(st)
                    continue
                v['status'] = 'downloaded'
                v['url'] = url
                done += 1
                print('%s BAJADA (%d KB)' % (pid, os.path.getsize(dest) // 1024))
            except Exception as e:
                v['status'] = 'dlerror'
                print('%s error de descarga: %s' % (pid, e))
                fail += 1
        elif any(k in low for k in ('nsfw', 'fail', 'error', 'reject', 'blocked')):
            v['status'] = 'failed'
            v['err'] = out[-260:]
            fail += 1
            print('%s FALLIDO' % pid)
        else:
            v['status'] = 'running'
            pend += 1
        save(st)
    print('\nbajadas=%d  pendientes=%d  fallidas=%d  (de %d)' % (done, pend, fail, len(PROMPTS)))
    return pend


def status():
    st = load()
    for pid, ar, *_ in [(p[0], p[1]) for p in PROMPTS]:
        v = st.get(pid, {})
        f = os.path.join(OUT, pid + '.png')
        sz = os.path.getsize(f) // 1024 if os.path.exists(f) else 0
        print('%-5s %-11s %-12s %s' % (pid, ar, v.get('status', '-'), ('%d KB' % sz) if sz else ''))


MAX_INFLIGHT = 8


def drive(rounds=200, gap=25):
    """Mantiene <=8 jobs en vuelo: baja los terminados y lanza los que faltan."""
    import time
    for r in range(rounds):
        st = load()
        poll()
        st = load()
        inflight = [k for k, v in st.items()
                    if v.get('job') and v.get('status') in ('queued', 'running')]
        pending = [p[0] for p in PROMPTS
                   if st.get(p[0], {}).get('status') not in ('downloaded',)
                   and p[0] not in inflight]
        if not pending and not inflight:
            print('\n=== TODO LISTO ===')
            status()
            return
        slots = MAX_INFLIGHT - len(inflight)
        if slots > 0 and pending:
            nxt = pending[:slots]
            print('\n[ronda %d] en vuelo=%d · lanzando %s' % (r + 1, len(inflight), ','.join(nxt)))
            for pid in nxt:
                st = load()
                if st.get(pid, {}).get('status') == 'failed':
                    st[pid] = {}
                    save(st)
            submit(nxt)
        else:
            print('[ronda %d] en vuelo=%d · esperando...' % (r + 1, len(inflight)))
        time.sleep(gap)
    print('se acabaron las rondas')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'drive':
        drive()
    elif cmd == 'submit':
        submit(sys.argv[2:] or None)
    elif cmd == 'poll':
        poll()
    else:
        status()
