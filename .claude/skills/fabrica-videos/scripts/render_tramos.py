# -*- coding: utf-8 -*-
r"""_remotion_tramos.py — render POR TRAMOS para cualquier proyecto Remotion de la fábrica (la idea de los `_seg_` de
arma_exp.py llevada a Remotion): cada beat de src/tiempos.json se renderiza a su propio archivo `_tramos/<beat>.mp4`
(sin audio), se pegan con `-c copy` (segundos) y el audio completo (voz + música) se saca aparte en una pasada de solo
audio, que no dibuja cuadros. Al cambiar algo se vuelve a renderizar SOLO el tramo afectado.

Uso (desde la carpeta del proyecto, la que tiene remotion/):
  python <skill>/scripts/render_tramos.py <salida.mp4>              → renderiza los tramos que falten o cuyo tiempo cambió
  python <skill>/scripts/render_tramos.py <salida.mp4> D5 D7        → además fuerza esos beats (lo que se tocó en Video.tsx)
  python <skill>/scripts/render_tramos.py <salida.mp4> --todo       → todos (cambio global: subtítulos, estilos, música)
  python <skill>/scripts/render_tramos.py <salida.mp4> --audio      → rehace solo el audio (cambio de música/volumen); ningún tramo de video
  opciones: --borrador (scale 0.5, para revisar ritmo/posiciones; tramos aparte en _tramos_borrador/) · --comp <Id> ·
            --concurrency N (por defecto 6) · --gl angle (prueba de GPU)
Reglas: un render de Remotion a la vez (candado <temp>/fabrica_lock_render, se toma y se suelta solo)."""
import hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ARGS = sys.argv[1:]
if not ARGS or ARGS[0].startswith('-'):
    print(__doc__); sys.exit(1)
SALIDA = os.path.abspath(ARGS[0])
def opt(nombre, defecto=None):
    if nombre in ARGS:
        i = ARGS.index(nombre); v = ARGS[i + 1]; del ARGS[i:i + 2]; return v
    return defecto
COMP = opt('--comp'); CONC = opt('--concurrency', '6'); GL = opt('--gl')
BORRADOR = '--borrador' in ARGS; TODO = '--todo' in ARGS; AUDIO = '--audio' in ARGS
FORZAR = {a for a in ARGS[1:] if not a.startswith('--')}

BASE = os.getcwd(); REM = os.path.join(BASE, 'remotion'); SRC = os.path.join(REM, 'src')
FPS = 30
T = json.load(io.open(os.path.join(SRC, 'tiempos.json'), encoding='utf-8'))
if not COMP:
    m = re.search(r'id=["\']([^"\']+)["\']', io.open(os.path.join(SRC, 'Root.tsx'), encoding='utf-8').read())
    COMP = m.group(1)
DIR = os.path.join(BASE, '_tramos_borrador' if BORRADOR else '_tramos'); os.makedirs(DIR, exist_ok=True)
MAN = os.path.join(DIR, '_manifiesto.json')
man = json.load(io.open(MAN, encoding='utf-8')) if os.path.exists(MAN) else {}
LOCK = os.path.join(tempfile.gettempdir(), 'fabrica_lock_render')
NPX = 'npx.cmd' if os.name == 'nt' else 'npx'

# empaquetar UNA vez (4 s) y renderizar todos los tramos desde el paquete: sin esto cada tramo re-empaqueta (~15 s extra)
BUNDLE = os.path.join(BASE, '_bundle')
r = subprocess.run([NPX, 'remotion', 'bundle', 'src/index.ts', '--out-dir=' + BUNDLE, '--log=error'], cwd=REM, capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode != 0: print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit('falló el bundle')
r = subprocess.run([NPX, 'remotion', 'compositions', BUNDLE], cwd=REM, capture_output=True, text=True, encoding='utf-8', errors='replace')
m = re.search(r'^%s\s+\d+\s+\d+x\d+\s+(\d+)' % re.escape(COMP), r.stdout, re.M)
if not m: print(r.stdout[-1500:]); raise SystemExit('no encontré la composición ' + COMP)
TOTALF = int(m.group(1))   # duración REAL de la composición (cada Root.tsx la calcula a su manera)

# tramos = beats contiguos que cubren todo el video (cada uno va desde su inicio hasta el inicio del siguiente)
beats = T['beats']; tramos = []
# proyectos con varias composiciones (VT_CALCO_GOTA_MX, VT_VILLANO_PLACA_MX): tiempos.json trae 'dur' sin 'ini' y el orden de las
# tomas de cada composición vive en src/orden.json → se arma el 'ini' acumulado de las tomas de ESA composición
ORD = os.path.join(SRC, 'orden.json')
if beats and 'ini' not in beats[0] and os.path.exists(ORD):
    por_id = {b['id']: b for b in beats}; t0 = 0.0; bb = []
    for x in json.load(io.open(ORD, encoding='utf-8'))[COMP]:
        if x in por_id:
            bb.append(dict(por_id[x], ini=round(t0, 3))); t0 += por_id[x]['dur']
    beats = bb
for i, b in enumerate(beats):
    a = 0 if i == 0 else min(int(round(b['ini'] * FPS)), TOTALF - 1)
    z = TOTALF - 1 if i + 1 == len(beats) else int(round(beats[i + 1]['ini'] * FPS)) - 1
    firma = hashlib.sha1(json.dumps([a, z, b], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
    tramos.append(dict(id=b['id'], a=a, z=z, firma=firma))


def vivo(pid):
    """¿Sigue corriendo ese proceso? (en Windows no se usa os.kill(pid, 0): MATA el proceso)."""
    try:
        r = subprocess.run(['tasklist', '/FI', 'PID eq %d' % pid, '/NH'], capture_output=True, text=True, errors='replace')
        return str(pid) in r.stdout
    except Exception:
        return True


def candado():
    for _ in range(720):
        try:
            os.mkdir(LOCK)
            io.open(os.path.join(LOCK, 'pid'), 'w').write(str(os.getpid())); return
        except FileExistsError:
            # el dueño murió (render cortado por memoria, 07-dic: el siguiente esperó 13 min a nadie) → se saca al tiro
            try:
                dueno = int(io.open(os.path.join(LOCK, 'pid')).read().strip())
            except Exception:
                dueno = None
            if dueno is not None and not vivo(dueno):
                print('candado de un render muerto (pid %d), lo saco' % dueno, flush=True); shutil.rmtree(LOCK, ignore_errors=True); continue
            # sin pid (versión vieja) y de más de 20 min = render cortado a la mala
            if dueno is None and time.time() - os.path.getmtime(LOCK) > 1200:
                print('candado viejo, lo saco', flush=True); shutil.rmtree(LOCK, ignore_errors=True); continue
            time.sleep(5)
    raise SystemExit('el candado de render lleva 1 h tomado: revisar ' + LOCK)


def remotion(extra, out):
    cmd = [NPX, 'remotion', 'render', BUNDLE, COMP, out, '--concurrency=' + CONC, '--log=error'] + extra
    if GL: cmd.append('--gl=' + GL)
    r = subprocess.run(cmd, cwd=REM, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit('falló el render de ' + os.path.basename(out))


hacer = [t for t in tramos if TODO or t['id'] in FORZAR or man.get(t['id']) != t['firma'] or not os.path.exists(os.path.join(DIR, t['id'] + '.mp4'))]
print('%s · %d cuadros · %d tramos · a renderizar: %s' % (COMP, TOTALF, len(tramos), ' '.join(t['id'] for t in hacer) or 'ninguno'))
t0 = time.time()
candado()
try:
    for t in hacer:
        t1 = time.time(); out = os.path.join(DIR, t['id'] + '.mp4')
        remotion(['--frames=%d-%d' % (t['a'], t['z']), '--muted'] + (['--scale=0.5'] if BORRADOR else []), out)
        man[t['id']] = t['firma']; io.open(MAN, 'w', encoding='utf-8').write(json.dumps(man, indent=1))
        print('  %-5s cuadros %5d-%5d  %5.1fs' % (t['id'], t['a'], t['z'], time.time() - t1), flush=True)
    # audio completo (voz + música + sfx): pasada de solo audio, no dibuja cuadros
    aud = os.path.join(DIR, '_audio.wav'); firma_a = hashlib.sha1(json.dumps([x['firma'] for x in tramos]).encode()).hexdigest()[:12]
    if AUDIO or man.get("_audio") != firma_a or not os.path.exists(aud):   # --todo NO rehace el audio (4 min): solo cambia si cambian los tiempos o se pide --audio
        t1 = time.time(); remotion(['--codec=wav'], aud); man['_audio'] = firma_a
        io.open(MAN, 'w', encoding='utf-8').write(json.dumps(man, indent=1)); print('  audio  %5.1fs' % (time.time() - t1))
finally:
    shutil.rmtree(LOCK, ignore_errors=True)

lista = os.path.join(DIR, '_lista.txt')
io.open(lista, 'w', encoding='utf-8').write(''.join("file '%s'\n" % os.path.join(DIR, t['id'] + '.mp4').replace('\\', '/') for t in tramos))
video = os.path.join(DIR, '_video.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', video], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', os.path.join(DIR, '_audio.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SALIDA], check=True)
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SALIDA], capture_output=True, text=True).stdout)
print('OK %s · %.2fs (esperado %.2fs) · %d tramos renderizados en %.0fs' % (SALIDA, d, TOTALF / FPS, len(hacer), time.time() - t0))
