# -*- coding: utf-8 -*-
"""Puerta 1 de la ola: una página con los guiones de todos los batches (lo de ellos → lo nuestro), las fichas y los sets.
Batches y textos: ola.json · fichas, etiquetas (QUIEN) y uso (USO): plan_comun.py.
Salida: <ola>/_puerta1/index.html + img/. Uso: python -u _comun/revision_guiones.py"""
import html, importlib.util, io, json, math, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _rutas import OLA, CONF  # noqa: E402
import plan_comun  # noqa: E402
OUT = os.path.join(OLA, '_puerta1'); IMG = os.path.join(OUT, 'img')
os.makedirs(IMG, exist_ok=True)
BATCHES = [(b['carpeta'], b['titulo'], b['nivel']) for b in CONF['batches']]
QUIEN = getattr(plan_comun, 'QUIEN', {})


def mini(src, dst, w):
    if not os.path.exists(dst):
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', src, '-vf', 'scale=%d:-2' % w, '-q:v', '4', dst])
    return 'img/' + os.path.basename(dst)


def carga(carpeta):
    sys.path.insert(0, os.path.join(OLA, '_comun'))
    spec = importlib.util.spec_from_file_location('plan_' + carpeta, os.path.join(OLA, carpeta, 'plan.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


e = html.escape
secciones, total_seg, total_kf, resumen = [], 0, 0, []
for carpeta, titulo, nivel in BATCHES:
    m = carga(carpeta)
    doc = (m.__doc__ or '').strip().split('\n')
    filas, seg_grok, dur_video = [], 0, {'H': {}, 'P': 0}
    for t in m.TOMAS:
        anuncio, planos = t['ref'].split(':')
        p0 = re.match(r'P\d+', planos).group(0)
        fr = os.path.join(OLA, 'refs', anuncio, 'ref', p0 + '.jpg')
        img = mini(fr, os.path.join(IMG, '%s_%s.jpg' % (anuncio, p0)), 180) if os.path.exists(fr) else ''
        linea = t.get('linea', '')
        if t.get('habla'):
            tipo = 'a cámara · ' + QUIEN.get(t['habla'], t['habla'])
            s = max(6, min(15, math.ceil(len(linea.split()) / 2.6 + 1.3)))
            d = len(linea.split()) / 2.6 + 0.6
        elif t.get('vo') and linea:
            tipo = 'voz en off · ' + QUIEN.get(t['vo'], t['vo']); s = t.get('dur', 6); d = max(len(linea.split()) / 2.6 + 0.4, 2.5)
        else:
            tipo = 'sin voz (b-roll)'; s = t.get('dur', 6); d = 2.5
        seg_grok += s
        if t['id'][0] == 'H':
            dur_video['H'][t['id'][:2]] = dur_video['H'].get(t['id'][:2], 0) + d
        else:
            dur_video['P'] += d
        en = ', '.join(x.replace('_', ' ') for x in t.get('en', []))
        filas.append('<tr class="%s"><td class="id">%s</td><td>%s<div class="ref">%s</div></td><td class="tipo">%s</td>'
                     '<td class="linea">%s%s</td><td class="esc">%s<div class="en">%s</div></td></tr>' % (
                         'gancho' if t['id'][0] == 'H' else '', t['id'], '<img src="%s">' % img if img else '', e(t['ref']), e(tipo),
                         '«%s»' % e(linea) if linea else '<span class="mudo">—</span>',
                         '<div class="sup">EN PANTALLA: %s</div>' % e(t['sup']) if t.get('sup') else '',
                         e(t['escena']), ('en cuadro: ' + e(en)) if en else ''))
    filas.append('<tr><td class="id">fin</td><td></td><td class="tipo">cierre fijo</td><td class="linea">%s</td><td></td></tr>' % e('Producto sobre fondo oscuro + logo %s + «%s» (Remotion, sin generar)' % (
        CONF.get('marca', ''), ' '.join(CONF.get('cierre', {}).get('titulo', [])))))
    cr = seg_grok * 4.5
    total_seg += seg_grok; total_kf += len(m.TOMAS)
    durs = ' · '.join('%s ≈ %.0f s' % (h, dur_video['P'] + v + 2) for h, v in sorted(dur_video['H'].items()))
    resumen.append((titulo, nivel, len(m.TOMAS), durs, cr))
    secciones.append('<section id="%s"><h2>%s <span class="niv">%s</span></h2><p class="doc">%s</p><p class="meta">%d tomas · '
                     'duración por gancho: %s · animar ≈ %d s de Grok ≈ %.0f cr (US$%.2f)</p><table><thead><tr><th>toma</th>'
                     '<th>de la referencia</th><th>voz</th><th>lo nuestro (línea)</th><th>lo que se ve (prompt)</th></tr></thead>'
                     '<tbody>%s</tbody></table></section>' % (carpeta[:2], e(titulo), e(nivel), '<br>'.join(e(x) for x in doc),
                                                             len(m.TOMAS), e(durs), seg_grok, cr, cr * 0.005, ''.join(filas)))

FICHAS = [f for f in plan_comun.FICHAS if os.path.exists(os.path.join(OLA, '_comun', 'fichas', f + '.png'))]
USO = getattr(plan_comun, 'USO', {})
fichas = ''.join('<figure><img src="%s"><figcaption><b>%s</b><br>%s</figcaption></figure>' % (
    mini(os.path.join(OLA, '_comun', 'fichas', f + '.png'), os.path.join(IMG, 'ficha_%s.jpg' % f), 360), f.replace('_', ' '), USO.get(f, ''))
    for f in FICHAS)
kf_cr = total_kf * 4 * 1.3
anim_cr = total_seg * 4.5 * 1.3
tabla_res = ''.join('<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td><td>US$%.2f</td></tr>' % (t, n, k, d, c * 0.005) for t, n, k, d, c in resumen)
pagina = io.open(os.path.join(OLA, '_comun', 'puerta1.html'), encoding='utf-8').read()
pagina = (pagina.replace('{{RESUMEN}}', tabla_res).replace('{{FICHAS}}', fichas).replace('{{SECCIONES}}', ''.join(secciones))
          .replace('{{KF}}', '%d keyframes ≈ US$%.2f' % (total_kf, kf_cr * 0.005))
          .replace('{{ANIM}}', '%d s de Grok ≈ US$%.2f' % (total_seg, anim_cr * 0.005))
          .replace('{{MARCA}}', e(CONF.get('marca', ''))).replace('{{OLA}}', e(CONF.get('ola', '')))
          .replace('{{LEAD}}', e(CONF.get('lead_puerta1', '')))
          .replace('{{NAV}}', ''.join('<a href="#%s">%s</a>' % (c[:2], c[:2]) for c, _, _ in BATCHES))
          .replace('{{NOTAS}}', ''.join('<li>%s</li>' % n for n in CONF.get('notas_puerta1', [])))
          .replace('{{TOTAL}}', 'US$%.0f-%.0f' % ((kf_cr + anim_cr) * 0.005, (kf_cr + anim_cr) * 0.005 + 6)))
io.open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(pagina)
print('ok', total_kf, 'tomas', total_seg, 's Grok', round((kf_cr + anim_cr) * 0.005, 2), 'USD')
