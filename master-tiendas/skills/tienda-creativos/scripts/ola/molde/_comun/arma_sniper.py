# -*- coding: utf-8 -*-
"""arma_sniper.py — montaje SNIPER de un batch: instala TODAS las tomas una vez y escribe una línea de tiempo por gancho.
Correr DESDE la carpeta del batch (después de grok_lote + sts):
  python -u ../_comun/arma_sniper.py instala            → remotion/public/clips/*.mp4 + remotion/src/_base.json
  python -u ../_comun/arma_sniper.py variante H1        → remotion/src/tiempos.json = H1* + P* + FIN
  python -u ../_comun/arma_sniper.py refresca           → relee rótulos/posiciones/subtítulos del plan sin rehacer clips
Qué hace «instala»:
  · tomas HABLADAS (habla=…): las pasa por tiempos.py de la fábrica (Scribe, corte tras la última palabra, velocidad pareja).
  · tomas en OFF (vo=… con línea): clip mudo de Grok + su TTS (_audio/tts_<id>.mp3); dura la voz + 0,35 s (mín. 2 s); si el clip
    no alcanza se ralentiza hasta 1,4x y, si aún falta, se congela el último cuadro.
  · batch con narrador (narrador.py): el cuerpo usa _voz/voz.wav cortado por plano según _voz/tiempos.json.
  · tomas MUDAS sin línea: se recortan a CORTE_MUDO s (los planos de b-roll de la referencia duran 1,5-3 s).
  · FIN: cierre de 2,6 s (lo dibuja Video.tsx con remotion/src/cierre.json ← ola.json «cierre»).
Copia Video.tsx del molde sniper y los archivos del cierre a remotion/: la ficha del producto (ola.json «producto_ficha»)
y el logo blanco de la marca (tiendas/<slug>/marca/logo_blanco.png)."""
import difflib, importlib.util, io, json, os, re, shutil, subprocess, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _rutas import SK, COMUN, TIENDA, CONF  # noqa: E402
sys.path.insert(0, SK)
from comun import dur  # noqa: E402

_spec = importlib.util.spec_from_file_location('plan_batch', os.path.join(os.getcwd(), 'plan.py'))
plan = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(plan)
PUB = os.path.join('remotion', 'public', 'clips'); SRC = os.path.join('remotion', 'src')
BASE = os.path.join(SRC, '_base.json')
CORTE_MUDO, FIN_DUR = 2.6, 2.6
VOZ = 'highpass=f=80,lowpass=f=11000,deesser,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.5,loudnorm=I=-16:TP=-1.5'
VF = 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920'
TOMA = {t['id']: t for t in plan.TOMAS}


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + list(a), check=True)


def clip_con_audio(src, audio, d_audio, a_ini=None, out=None, minimo=2.0, cola=0.35):
    """Video mudo de Grok + audio externo. Devuelve la duración final."""
    D = max(minimo, d_audio + cola)
    dv = max(0.5, dur(src) - 0.4)
    vel = 1.0
    if dv < D:
        vel = max(1.0 / 1.4, dv / D)                      # setpts = PTS / vel  → vel < 1 ralentiza
    vf = 'setpts=PTS/%.4f,tpad=stop_mode=clone:stop_duration=%.2f,%s' % (vel, max(0.0, D - dv / vel) + 0.1, VF)
    ain = ['-ss', '%.3f' % a_ini, '-t', '%.3f' % d_audio] if a_ini is not None else []
    ff('-i', src, *ain, '-i', audio, '-map', '0:v:0', '-map', '1:a:0', '-t', '%.3f' % D, '-vf', vf,
       '-af', '%s,apad' % VOZ, '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-g', '15',
       '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', out)
    return round(D, 3), vel


def molde():
    """Video.tsx del molde sniper + cierre.json + imágenes del cierre (producto y logo blanco)."""
    shutil.copy(os.path.join(COMUN, 'remotion_sniper', 'Video.tsx'), os.path.join(SRC, 'Video.tsx'))
    cierre = dict({'titulo': ['Garantía', 'de por vida'], 'sub': [], 'acento': '#FFD60A', 'fondo': '#0d1114'}, **CONF.get('cierre', {}))
    io.open(os.path.join(SRC, 'cierre.json'), 'w', encoding='utf-8').write(json.dumps(cierre, ensure_ascii=False, indent=1))
    pub = os.path.join('remotion', 'public')
    os.makedirs(pub, exist_ok=True)
    prod = os.path.join(COMUN, 'fichas', CONF.get('producto_ficha', 'producto') + '.png')
    logo = os.path.join(TIENDA, 'marca', 'logo_blanco.png')
    for src, dst in ((prod, 'fin_producto.png'), (logo, 'logo_blanco.png')):
        if not os.path.exists(src):
            raise SystemExit('falta %s (el cierre lo necesita)' % src)
        shutil.copy(src, os.path.join(pub, dst))


def instala():
    molde()
    # 1) habladas por tiempos.py (jobs.json temporal: las tomas no habladas van con texto vacío = clip mudo)
    jobs = json.load(io.open('jobs.json', encoding='utf-8'))
    shutil.copy('jobs.json', '_jobs_completo.json')
    io.open('jobs.json', 'w', encoding='utf-8').write(json.dumps(
        [dict(j, texto=j['texto'] if TOMA[j['n']].get('habla') else '') for j in jobs], ensure_ascii=False, indent=1))
    try:
        subprocess.run([sys.executable, '-u', os.path.join(SK, 'tiempos.py')], check=True)
    finally:
        shutil.copy('_jobs_completo.json', 'jobs.json')
    beats = {b['id']: b for b in json.load(io.open(os.path.join(SRC, 'tiempos.json'), encoding='utf-8'))['beats']}
    # 2) narrador (narrador.py): tiempos por plano
    narr = json.load(io.open(os.path.join('_voz', 'tiempos.json'), encoding='utf-8')) if os.path.exists(os.path.join('_voz', 'tiempos.json')) else None
    orden_narr = [p for p, (x, y) in (narr or {}).get('planos', {}).items() if y > x]
    for t in plan.TOMAS:
        n = t['id']; src = os.path.join('tomas', n + '.mp4'); out = os.path.join(PUB, n + '.mp4')
        if t.get('habla') or not os.path.exists(src):
            continue
        en_narr = narr and n in narr['planos'] and narr['planos'][n][1] > narr['planos'][n][0]   # [0,0] = no está en la narración
        if en_narr:                                            # cuerpo con narrador: voz única cortada por plano
            a, b = narr['planos'][n]
            k = orden_narr.index(n)
            sig = narr['planos'][orden_narr[k + 1]][0] if k + 1 < len(orden_narr) else b + 0.4
            d_audio = sig - a
            D, vel = clip_con_audio(src, os.path.join('_voz', 'voz.wav'), d_audio, a_ini=a, out=out, minimo=1.6, cola=0.0)
            pal = [[w, round(s - a, 3), round(e - a, 3)] for w, s, e in narr['palabras'] if a - 0.01 <= s < sig]
        elif t.get('vo') and t.get('linea'):
            js = json.load(io.open(os.path.join('_audio', 'tts_%s.json' % n), encoding='utf-8'))
            D, vel = clip_con_audio(src, os.path.join('_audio', 'tts_%s.mp3' % n), js['dur'], out=out)
            pal = js['palabras']
        else:                                                  # b-roll mudo sin línea
            D = round(min(t.get('corte', CORTE_MUDO), max(0.5, dur(src) - 0.4)), 3); vel = 1.0
            ff('-ss', '0.2', '-i', src, '-t', '%.3f' % D, '-map', '0:v:0', '-an', '-vf', VF, '-c:v', 'libx264', '-crf', '16',
               '-pix_fmt', 'yuv420p', '-g', '15', out)
            pal = []
        beats[n] = {'id': n, 'dur': D, 'palabras': pal}
        print('%-4s %5.2fs  %s%s' % (n, D, 'off' if pal else 'mudo', '' if vel == 1.0 else ' (%.2fx)' % (1 / vel)), flush=True)
    beats['FIN'] = {'id': 'FIN', 'dur': FIN_DUR, 'palabras': [], 'sup': ''}
    marca(beats)
    falta = [t['id'] for t in plan.TOMAS if t['id'] not in beats]
    io.open(BASE, 'w', encoding='utf-8').write(json.dumps({'beats': beats}, ensure_ascii=False, indent=1))
    print('instaladas', len(beats) - 1, 'tomas · faltan:', falta)


def n_(w):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode())


def subs_del_guion(pal, linea):
    """Los subtítulos de una toma hablada salen de Scribe y a veces oye mal («lidiana», «Mata a Negro»): se alinean con la
    línea del guion y las palabras distintas se reemplazan por las del guion repartidas en el mismo tramo de tiempo.
    Los números que Scribe escribe en cifras («2 minutos») se dejan en cifras."""
    gu = linea.split()
    if not pal or not gu:
        return pal, []
    out, cambios = [], []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, [n_(w[0]) for w in pal], [n_(w) for w in gu], autojunk=False).get_opcodes():
        oido = pal[a1:a2]
        if op == 'equal':                                      # misma palabra: se escribe como en el guion («negro», no «Negro»)
            out += [[g, w[1], w[2]] for g, w in zip(gu[b1:b2], oido)]
        elif op == 'delete' or (op == 'replace' and all(n_(w[0]).isdigit() for w in oido)):
            out += oido
        elif op == 'replace':
            s0, e0, nuevas = oido[0][1], oido[-1][2], gu[b1:b2]
            paso = (e0 - s0) / len(nuevas)
            out += [[w, round(s0 + k * paso, 3), round(s0 + (k + 1) * paso, 3)] for k, w in enumerate(nuevas)]
            cambios.append('%s → %s' % (' '.join(w[0] for w in oido), ' '.join(nuevas)))
    return out, cambios


def marca(beats):
    """Rótulo, si es toma hablada, posición del rótulo (plan: sup_y='arriba'|'abajo') y subtítulos corregidos con el guion."""
    for n, b in beats.items():
        if n == 'FIN':
            continue
        t = TOMA[n]
        b['sup'] = t.get('sup', '')
        b['habla'] = bool(t.get('habla'))
        if t.get('sup_y'):
            b['sup_y'] = t['sup_y']
        else:
            b.pop('sup_y', None)
        if t.get('habla') and t.get('linea'):
            b['palabras'], cambios = subs_del_guion(b['palabras'], t['linea'])
            for c in cambios:
                print('subs %s: %s' % (n, c))


def refresca():
    """Sin rehacer clips: vuelve a leer del plan rótulos, posiciones y subtítulos, y copia el molde (Video.tsx + cierre)."""
    molde()
    beats = json.load(io.open(BASE, encoding='utf-8'))['beats']
    marca(beats)
    io.open(BASE, 'w', encoding='utf-8').write(json.dumps({'beats': beats}, ensure_ascii=False, indent=1))
    print('refrescado', BASE)


def variante(h):
    beats = json.load(io.open(BASE, encoding='utf-8'))['beats']
    orden = [t['id'] for t in plan.TOMAS if t['id'].startswith(h)] + [t['id'] for t in plan.TOMAS if t['id'].startswith('P')] + ['FIN']
    lista, ti = [], 0.0
    for n in orden:
        b = dict(beats[n]); b['ini'] = round(ti, 3); ti += b['dur']; lista.append(b)
    io.open(os.path.join(SRC, 'tiempos.json'), 'w', encoding='utf-8').write(json.dumps({'beats': lista}, ensure_ascii=False, indent=1))
    guion = ' '.join(TOMA[n].get('linea', '') for n in orden if n != 'FIN' and TOMA[n].get('linea'))
    io.open(os.path.join(SRC, 'guion_%s.txt' % h), 'w', encoding='utf-8').write(guion)
    print('variante', h, '·', len(lista), 'beats ·', round(ti, 1), 's')


if __name__ == '__main__':
    if sys.argv[1:2] == ['instala']:
        instala()
    elif sys.argv[1:2] == ['refresca']:
        refresca()
    elif sys.argv[1:2] == ['variante']:
        variante(sys.argv[2])
    else:
        print(__doc__)
