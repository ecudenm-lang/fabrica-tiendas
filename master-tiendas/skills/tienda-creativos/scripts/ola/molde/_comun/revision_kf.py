# -*- coding: utf-8 -*-
"""Puerta 2 de la ola: keyframes de todos los batches + muestras de voz. Salida: <ola>/_puerta2/index.html + img/ + voces/.
Uso: python -u _comun/revision_kf.py   (con --previo <carpeta> por batch no se usa aún)"""
import html, importlib.util, io, json, math, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _rutas import OLA, CONF  # noqa: E402
import plan_comun  # noqa: E402
OUT = os.path.join(OLA, '_puerta2'); IMG = os.path.join(OUT, 'img'); VOZ = os.path.join(OUT, 'voces')
os.makedirs(IMG, exist_ok=True); os.makedirs(VOZ, exist_ok=True)
BATCHES = [(b['carpeta'], b['titulo']) for b in CONF['batches']]
QUIEN = getattr(plan_comun, 'QUIEN', {})
e = html.escape


def carga(carpeta):
    sys.path.insert(0, os.path.join(OLA, '_comun'))
    spec = importlib.util.spec_from_file_location('plan_' + carpeta, os.path.join(OLA, carpeta, 'plan.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def jpg(src, dst, w):
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', src, '-vf', 'scale=%d:-2' % w, '-q:v', '3', dst])


secciones, seg_total, n_kf, faltan = [], 0, 0, []
for carpeta, titulo in BATCHES:
    m = carga(carpeta)
    tarjetas, seg = [], 0
    for t in m.TOMAS:
        pid = t['id']; src = os.path.join(OLA, carpeta, 'kf', pid + '.png')
        nombre = '%s_%s.jpg' % (carpeta[:2], pid)
        if os.path.exists(src):
            jpg(src, os.path.join(IMG, nombre), 540); n_kf += 1
            img = '<img src="img/%s" alt="%s" loading="lazy">' % (nombre, pid)
        else:
            faltan.append(carpeta[:2] + ' ' + pid); img = '<div class="falta">falta</div>'
        linea = t.get('linea', '')
        if t.get('habla'):
            tipo = 'a cámara · ' + QUIEN.get(t['habla'], t['habla']); s = max(6, min(15, math.ceil(len(linea.split()) / 2.6 + 1.3)))
        elif t.get('vo') and linea:
            tipo = 'voz en off · ' + QUIEN.get(t['vo'], t['vo']); s = t.get('dur', 6)
        else:
            tipo = 'sin voz'; s = t.get('dur', 6)
        seg += s
        tarjetas.append('<figure class="%s">%s<figcaption><b>%s</b> <span class="tipo">%s</span><span class="lin">%s</span>%s</figcaption></figure>' % (
            'gancho' if pid[0] == 'H' else '', img, pid, e(tipo), ('«%s»' % e(linea)) if linea else '',
            ('<span class="sup">%s</span>' % e(t['sup'])) if t.get('sup') else ''))
    seg_total += seg
    secciones.append('<section id="%s"><h2>%s</h2><p class="meta">%d keyframes · animar ≈ %d s de Grok ≈ US$%.2f</p>'
                     '<div class="kfs">%s</div></section>' % (carpeta[:2], e(titulo), len(m.TOMAS), seg, seg * 4.5 * 0.005, ''.join(tarjetas)))

voces = json.load(io.open(os.path.join(OLA, '_comun', 'voces.json'), encoding='utf-8'))
filas = []
for per, d in voces.items():
    ops = []
    for i, v in enumerate(d['voces'], 1):
        shutil.copy(os.path.join(OLA, '_comun', v['archivo']), os.path.join(VOZ, os.path.basename(v['archivo'])))
        ops.append('<div class="op"><b>%d · %s</b><audio controls preload="none" src="voces/%s"></audio></div>' % (i, e(v['nombre']), os.path.basename(v['archivo'])))
    filas.append('<div class="voz"><h3>%s</h3><p class="lin">«%s»</p><div class="ops">%s</div></div>' % (QUIEN.get(per, per).capitalize(), e(d['linea']), ''.join(ops)))
for nota in CONF.get('notas_voces', []):   # p. ej. personaje sin voz usable en ElevenLabs → clon de su voz de Grok
    filas.append('<div class="voz"><p class="lin">%s</p></div>' % nota)
anim = seg_total * 4.5 * 0.005
pag = io.open(os.path.join(OLA, '_comun', 'puerta2.html'), encoding='utf-8').read()
pag = (pag.replace('{{OLA}}', e(CONF.get('ola', ''))).replace('{{NAV}}', ''.join('<a href="#%s">%s</a>' % (c[:2], c[:2]) for c, _ in BATCHES)).replace('{{SECCIONES}}', ''.join(secciones)).replace('{{VOCES}}', ''.join(filas)).replace('{{NKF}}', str(n_kf))
       .replace('{{ANIM}}', 'US$%.0f' % anim).replace('{{ANIM30}}', 'US$%.0f' % (anim * 1.3)).replace('{{SEG}}', str(seg_total)))
io.open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(pag)
print('ok', n_kf, 'keyframes', seg_total, 's Grok', round(anim, 2), 'USD · faltan:', faltan)
