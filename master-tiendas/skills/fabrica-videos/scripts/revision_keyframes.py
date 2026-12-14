# -*- coding: utf-8 -*-
"""revision_keyframes.py — arma la página HTML de revisión de keyframes (puerta 2: el usuario aprueba ANTES de animar).
Correr desde la carpeta del video:
  python <skill>/scripts/revision_keyframes.py <salida.html> --titulo "Soy el losartán" [--bajada "texto"] [--previo kf_v1]
Por cada escena de plan.py: el cuadro de la referencia (ref/Pnn.jpg, si existe) a la izquierda y nuestro kf/Pnn.png a la
derecha, la línea en español, quién es y qué hará Grok (jobs.json si ya existe). Arriba: reparto (fichas/) y un resumen con
créditos gastados (_log_kf.json) y el estimado de animar. --previo <carpeta> pone la versión anterior al lado (para rehacer).
Las imágenes van dentro del HTML como JPEG chicos en base64 (la página no puede cargar archivos externos; tope 16 MB).
Después: publicarla con la herramienta Artifact (ver references/artifacts.md) y ESPERAR el OK del usuario."""
import base64, html, io, json, math, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import carga_plan

AQUI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
def opt(n, d=None):
    if n in args:
        i = args.index(n); v = args[i + 1]; del args[i:i + 2]; return v
    return d
TITULO = opt('--titulo', 'Keyframes para aprobar'); BAJADA = opt('--bajada', ''); PREVIO = opt('--previo')
if not args:
    print(__doc__); sys.exit(1)
OUT = args[0]
plan = carga_plan()
TMP = tempfile.mkdtemp()
CSS = io.open(os.path.join(AQUI, '..', 'assets', 'revision.css'), encoding='utf-8').read()
LOG = json.load(io.open('_log_kf.json', encoding='utf-8')) if os.path.exists('_log_kf.json') else {}
JOBS = {j['n']: j for j in json.load(io.open('jobs.json', encoding='utf-8'))} if os.path.exists('jobs.json') else {}
CORTES = json.load(io.open(os.path.join('ref', '_cortes.json'))) if os.path.exists(os.path.join('ref', '_cortes.json')) else []
GREF = {}
if os.path.exists(os.path.join('ref', '_guion.txt')):
    GREF = {m.group(1): m.group(2) for m in re.finditer(r'^(P\d+) .*?\] {2}(.*)$', io.open(os.path.join('ref', '_guion.txt'), encoding='utf-8').read(), re.M)}


def img(ruta, ancho=420):
    if not ruta or not os.path.exists(ruta): return ''
    dst = os.path.join(TMP, '%d.jpg' % abs(hash(ruta)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ruta, '-vf', 'scale=%d:-2' % ancho, '-q:v', '5', dst], check=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(open(dst, 'rb').read()).decode()


def fig(src, alt, cap):
    if not src: return '<figure><div class="falta">sin imagen</div><figcaption>%s</figcaption></figure>' % html.escape(cap)
    return '<figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (src, html.escape(alt), html.escape(cap))


e = lambda s: html.escape(str(s))
cr = sum(sum(x.get('creditos', 0) for x in v) for v in LOG.values())
seg = sum(max(6, j['dur']) for j in JOBS.values()) if JOBS else sum(6 for _ in plan.ESCENAS)
anima = seg * 4.5
fichas = ''.join('<figure class="ficha"><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (img(os.path.join('fichas', k + '.png'), 260), e(k), e(k))
                 for k in getattr(plan, 'FICHAS', {}) if os.path.exists(os.path.join('fichas', k + '.png')))
planos = []
for i, (pid, quien, linea, escena) in enumerate(plan.ESCENAS):
    durref = ' · %.1f s' % (CORTES[i][1] - CORTES[i][0]) if i < len(CORTES) else ''
    izq = fig(img(os.path.join(PREVIO, pid + '.png'), 300), 'antes ' + pid, 'Antes · ' + pid) if PREVIO else \
          fig(img(os.path.join('ref', pid + '.jpg'), 300), 'referencia ' + pid, 'Referencia · %s%s' % (pid, durref))
    der = fig(img(os.path.join('kf', pid + '.png')), 'nuestro ' + pid, 'Nuestro · ' + pid)
    j = JOBS.get(pid)
    grok = ('<p class="mov"><b>Grok:</b> %s s · %s</p>' % (j['dur'], 'habla' if j.get('texto') else 'mudo')) if j else ''
    ref = '<p class="mov"><b>Ref dice:</b> %s</p>' % e(GREF[pid]) if pid in GREF else ''
    planos.append('<article class="plano"><div class="par">%s%s</div><div class="meta"><span class="chip c-kf">%s</span></div>'
                  '<p class="dice">«%s»</p>%s%s</article>' % (izq, der, e(quien), e(linea or '(sin voz)'), ref, grok))

pagina = ('<title>%s</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
          '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
          '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,correo@ejemplo.com,600;12..96,800&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap">\n'
          % e(TITULO[:60])) + CSS.replace('</style>', '.dice{margin:0;font-size:15px;font-weight:600}\n</style>') + '''
<div class="wrap">
 <header><p class="eyebrow">Keyframes para aprobar antes de animar</p><h1>%s</h1><p class="lead">%s</p></header>
 <div class="resumen"><div><b>%d</b>planos</div><div><b>%.0f cr</b>gastados en imágenes (≈ $%.2f)</div><div><b>~%.0f cr</b>estimado para animar (≈ $%.2f)</div></div>
 %s
 <section class="video"><div class="planos">%s</div></section>
</div>''' % (e(TITULO), e(BAJADA), len(plan.ESCENAS), cr, cr * 0.005, anima, anima * 0.005,
             ('<section><p class="eyebrow">Reparto</p><div class="fichas">%s</div></section>' % fichas) if fichas else '', ''.join(planos))
io.open(OUT, 'w', encoding='utf-8').write(pagina)
mb = os.path.getsize(OUT) / 1e6
print('ok %s · %.2f MB%s · créditos imágenes %.0f · animar ~%.0f' % (OUT, mb, '  ← pasa de 15 MB: bajar el ancho de img()' if mb > 15 else '', cr, anima))
