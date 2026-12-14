# -*- coding: utf-8 -*-
"""Transcribe los videos de Chile que tuvieron gasto real, para leer a QUIEN le hablan.

POR QUE SOLO ALGUNOS
  De los 50 anuncios con gasto, **el top 10 se llevo el 96,4%** y solo 18 registraron alguna
  compra. Transcribir los 50 seria pagar CPU por leer 30 anuncios que nunca corrieron. Se
  transcriben los que superan el umbral de gasto — por defecto CLP 250.000, que son once y
  cubren practicamente todo el presupuesto.

PARA QUE
  No para subtitular: para sacar **avatar y sub-avatar** de lo que YA existe, antes de hacer
  el research en serio. La pregunta que contesta cada transcript es a quien le habla el
  anuncio y con que promesa — que es lo que el titular solo insinua.

COMO
  `faster-whisper` con **large-v3** en CPU int8, que es lo que ya usa la casa
  (`D:\\CarpetaAnterior\\scripts\\whisper_segments.py`) y que ya esta descargado en el cache de
  HF, asi que no baja nada. Se extrae antes el audio a **wav 16 kHz mono** con ffmpeg: es lo
  que el modelo quiere y evita que decodifique el video entero por su cuenta.

  Sin `word_timestamps` a proposito — aqui no hace falta el tiempo por palabra, solo el
  texto, y quitarlo es bastante mas rapido.

  Va con `python -u` y a un log, que es la regla de la casa para todo proceso largo: sin
  log se trabaja a ciegas mirando la fecha de un fichero.
"""
import io
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

os.environ.setdefault('HF_HOME', r'D:\CarpetaAnterior\assets\hf_cache')
os.environ.setdefault('HF_HUB_CACHE', r'D:\CarpetaAnterior\assets\hf_cache')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(RAIZ, 'assets', 'videos_mx')  # MARCA: carpeta de videos propios de la marca
DEST = os.path.join(VID, '_transcripts')
MINIMO = 250000          # CLP de gasto para entrar  # MARCA: umbral de gasto en marca.moneda
MODELO = 'large-v3'


def selecciona():
    d = json.load(io.open(os.path.join(VID, '_METRICAS.json'), encoding='utf-8'))
    filas = d['videos'] if 'videos' in d else [v for k, v in d.items()
                                               if not k.startswith('_')][0]
    sel = [f for f in filas if f['gasto_clp'] >= MINIMO]
    sel.sort(key=lambda f: -f['gasto_clp'])
    return sel


def audio(mp4, wav):
    if os.path.exists(wav):
        return wav
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp4,
                    '-ac', '1', '-ar', '16000', '-vn', wav],
                   capture_output=True, check=True)
    return wav


def main():
    os.makedirs(DEST, exist_ok=True)
    sel = selecciona()
    total = 0.0
    for f in sel:
        p = os.path.join(VID, f['fichero'])
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                            'format=duration', '-of', 'csv=p=0', p],
                           capture_output=True, text=True)
        f['dur'] = float(r.stdout.strip() or 0)
        total += f['dur']
    print('%d videos · %.0f s de audio en total (%.1f min)'
          % (len(sel), total, total / 60))
    for f in sel:
        print('   %-13s %5.0f s  gasto %10s  roas %.2f'
              % (f['ad_name'], f['dur'], '%d' % f['gasto_clp'], f['roas']))

    from faster_whisper import WhisperModel
    print('\ncargando %s (CPU int8)...' % MODELO, flush=True)
    t0 = time.time()
    modelo = WhisperModel(MODELO, device='cpu', compute_type='int8')
    print('  listo en %.0f s\n' % (time.time() - t0), flush=True)

    salida = {}
    for i, f in enumerate(sel, 1):
        nom = f['ad_name'].replace(' ', '_')
        dst = os.path.join(DEST, nom + '.txt')
        if os.path.exists(dst):
            salida[f['ad_name']] = io.open(dst, encoding='utf-8').read()
            print('%2d/%d  %-13s ya estaba' % (i, len(sel), f['ad_name']), flush=True)
            continue
        t0 = time.time()
        wav = audio(os.path.join(VID, f['fichero']), os.path.join(DEST, nom + '.wav'))
        segs, _ = modelo.transcribe(wav, language='es', vad_filter=True, beam_size=5)
        texto = ' '.join(s.text.strip() for s in segs).strip()
        io.open(dst, 'w', encoding='utf-8').write(texto)
        try:
            os.remove(wav)
        except OSError:
            pass
        salida[f['ad_name']] = texto
        print('%2d/%d  %-13s %5.0f s de video -> %5d caracteres en %.0f s'
              % (i, len(sel), f['ad_name'], f['dur'], len(texto), time.time() - t0),
              flush=True)

    io.open(os.path.join(DEST, '_TODOS.json'), 'w', encoding='utf-8').write(
        json.dumps(salida, ensure_ascii=False, indent=1))
    print('\n%d transcripts en %s' % (len(salida), os.path.relpath(DEST, RAIZ)))


if __name__ == '__main__':
    main()
