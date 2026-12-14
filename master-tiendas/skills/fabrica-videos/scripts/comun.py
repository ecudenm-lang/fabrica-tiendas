# -*- coding: utf-8 -*-
"""comun.py — piezas compartidas de la fábrica: llaves, kie (subir, crear, esperar, bajar), ElevenLabs Scribe, ffmpeg.
Lo importan los demás scripts de esta carpeta. No se corre solo.

Llaves: SIEMPRE por variable de entorno, nunca escritas en un script ni en el chat.
  KIE_API_KEY          kie.ai  (imágenes nano-banana / gpt-image, Grok, Wan)
  ELEVENLABS_API_KEY   ElevenLabs (TTS, STS, Scribe, aislador de voz)
"""
import base64, io, json, os, re, subprocess, sys, time, unicodedata, urllib.request, urllib.error

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

def _base_kie():
    """api.kie.ai si resuelve; si no, la dirección antigua de la API (08-dic-2026: kie.ai salió del registro .ai
    y solo funcionaba kieai.erweima.ai). KIE_API_BASE fuerza una base."""
    b = os.environ.get('KIE_API_BASE', '').strip()
    if b: return b.rstrip('/')
    import socket
    try:
        socket.gethostbyname('api.kie.ai'); return 'https://api.kie.ai'
    except OSError:
        return 'https://kieai.erweima.ai'


KIE = _base_kie() + '/api/v1'
KIE_UPLOAD = 'https://kieai.redpandaai.co/api/file-base64-upload'
USD_POR_CREDITO_KIE = 0.005


def llave(nombre):
    v = os.environ.get(nombre, '').strip()
    if not v:
        raise SystemExit('Falta la variable de entorno %s. Ver references/conexiones.md (setx %s "...") y abrir una terminal nueva.'
                         % (nombre, nombre))
    return v


# ---------------------------------------------------------------- kie
def kie_api(path, data=None):
    req = urllib.request.Request(KIE + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={'Authorization': 'Bearer ' + llave('KIE_API_KEY'), 'Content-Type': 'application/json'})
    for i in range(5):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except urllib.error.HTTPError as e:
            cuerpo = e.read()[:300]
            if e.code in (429, 500, 502, 503) and i < 4:
                print('  kie HTTP %s, reintento en 15 s' % e.code, flush=True); time.sleep(15); continue
            raise SystemExit('kie HTTP %s %s' % (e.code, cuerpo))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print('  red, reintento', str(e)[:60], flush=True); time.sleep(10)
    raise SystemExit('kie sin respuesta')


def kie_sube(ruta, carpeta='fabrica'):
    """Sube un archivo local a kie y devuelve una URL pública (kie no acepta rutas locales). Las URL caducan en días."""
    if re.match(r'^https?://', ruta):
        return ruta
    ext = ruta.lower().rsplit('.', 1)[-1]
    mime = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png', 'webp': 'image/webp', 'mp4': 'video/mp4',
            'mp3': 'audio/mpeg', 'wav': 'audio/wav'}.get(ext, 'application/octet-stream')
    b64 = base64.b64encode(open(ruta, 'rb').read()).decode()
    req = urllib.request.Request(KIE_UPLOAD, data=json.dumps({'base64Data': 'data:%s;base64,%s' % (mime, b64), 'uploadPath': carpeta,
                                                              'fileName': os.path.basename(ruta)}).encode(),
                                 headers={'Authorization': 'Bearer ' + llave('KIE_API_KEY'), 'Content-Type': 'application/json'})
    d = json.loads(urllib.request.urlopen(req, timeout=180).read()).get('data') or {}
    u = d.get('downloadUrl') or d.get('fileUrl')
    if not u:
        raise SystemExit('falló la subida de ' + ruta)
    return u


def kie_lote(trabajos, modelo, carpeta, ext='png', log_path=None, pausa=3.2, espera_max=1800):
    """trabajos = {id: input}. Crea las tareas (≈20 por minuto como máximo), espera, baja <carpeta>/<id>.<ext>.
    Si ya existe el archivo, el viejo pasa a <id>_v2, _v3… (nunca se pisa lo que el usuario ya vio).
    Devuelve los créditos gastados. log_path guarda taskId, créditos y URL por id."""
    os.makedirs(carpeta, exist_ok=True)
    log = json.load(io.open(log_path, encoding='utf-8')) if log_path and os.path.exists(log_path) else {}
    tareas = {}
    for n, (pid, inp) in enumerate(trabajos.items()):
        j = kie_api('/jobs/createTask', {'model': modelo, 'input': inp})
        tid = (j.get('data') or {}).get('taskId')
        if not tid:
            print(pid, 'FALLÓ createTask', str(j)[:300], flush=True); continue
        tareas[pid] = tid; print(pid, 'tarea', tid, flush=True)
        if n % 20 == 19:
            print('  pausa de 60 s (tope de kie ~20 tareas por minuto)', flush=True); time.sleep(60)
        else:
            time.sleep(pausa)
    t0 = time.time(); total = 0
    while tareas and time.time() - t0 < espera_max:
        time.sleep(6)
        for pid, tid in list(tareas.items()):
            d = kie_api('/jobs/recordInfo?taskId=' + tid).get('data') or {}
            if d.get('state') == 'success':
                u = json.loads(d.get('resultJson') or '{}').get('resultUrls', [None])[0]
                dest = os.path.join(carpeta, '%s.%s' % (pid, ext))
                if os.path.exists(dest):
                    v = 2
                    while os.path.exists(os.path.join(carpeta, '%s_v%d.%s' % (pid, v, ext))):
                        v += 1
                    os.replace(dest, os.path.join(carpeta, '%s_v%d.%s' % (pid, v, ext)))
                open(dest, 'wb').write(urllib.request.urlopen(u, timeout=300).read())
                c = d.get('creditsConsumed') or 0; total += c
                if log_path:
                    log.setdefault(pid, []).append({'task': tid, 'creditos': c, 'url': u, 'modelo': modelo})
                    io.open(log_path, 'w', encoding='utf-8').write(json.dumps(log, indent=1, ensure_ascii=False))
                print(pid, 'ok', c, 'cr', flush=True); del tareas[pid]
            elif d.get('state') == 'fail':
                print(pid, 'FAIL', d.get('failCode'), d.get('failMsg'), flush=True); del tareas[pid]
    for pid in tareas:
        print(pid, 'TIMEOUT (la tarea sigue en kie: taskId %s)' % tareas[pid], flush=True)
    print('créditos de esta tanda: %s (≈ $%.2f)' % (total, total * USD_POR_CREDITO_KIE))
    return total


# ---------------------------------------------------------------- ElevenLabs
def scribe(audio, cache=None, idioma='es', diarizar=False):
    """Speech-to-text de ElevenLabs con tiempos por palabra. cache = .json donde se guarda (si existe, no se vuelve a pagar).
    Scribe a veces devuelve basura una vez: si un transcript sale raro, borrar su caché y repetir."""
    if cache and os.path.exists(cache):
        return json.load(io.open(cache, encoding='utf-8'))
    import requests
    wav = audio
    if not audio.lower().endswith('.wav'):
        wav = os.path.splitext(audio)[0] + '.scribe.wav'
        ff('-i', audio, '-vn', '-ac', '1', '-ar', '22050', wav)
    data = {'model_id': 'scribe_v1', 'timestamps_granularity': 'word'}
    if idioma: data['language_code'] = idioma
    if diarizar: data['diarize'] = 'true'
    for i in range(3):
        try:
            r = requests.post('https://api.elevenlabs.io/v1/speech-to-text', headers={'xi-api-key': llave('ELEVENLABS_API_KEY')},
                              files={'file': open(wav, 'rb')}, data=data, timeout=300)
            r.raise_for_status(); d = r.json(); break
        except Exception as e:
            print('  scribe reintento', e, flush=True); time.sleep(5)
    else:
        raise SystemExit('Scribe falló 3 veces')
    if cache:
        io.open(cache, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False))
    return d


# ---------------------------------------------------------------- ffmpeg y texto
def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def tamano(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p],
                       capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1])


def lufs(f):
    e = subprocess.run(['ffmpeg', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])


def norm(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def carga_plan():
    """Importa plan.py de la carpeta del proyecto (la carpeta desde donde se corre el script)."""
    sys.path.insert(0, os.getcwd())
    if not os.path.exists('plan.py'):
        raise SystemExit('No hay plan.py en %s. Correr los scripts DESDE la carpeta del video (ver assets/plan_ejemplo.py).' % os.getcwd())
    import plan
    return plan
