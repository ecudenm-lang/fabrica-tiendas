# -*- coding: utf-8 -*-
"""sts.py — pasa las tomas de Grok por speech-to-speech de ElevenLabs para que TODAS tengan la misma voz
(misma entonación, mismos tiempos, mismo labio). Correr desde la carpeta del video.
  python <skill>/scripts/sts.py --voz <voice_id> [P01 P02 …]
El original queda en tomas/_grok/<id>.mp4 (nunca se borra); el audio convertido en _sts/<id>_voz.mp3 (caché: no se repaga).
Borra la caché de Scribe de esa toma para que tiempos.py la vuelva a medir.
OJO: el STS copia la prosodia. NO sirve para arreglar un acento ni una palabra mal dicha: eso se rehace por TTS (ver voz.md)."""
import json, os, sys, uuid, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import llave, ff, dur

args = sys.argv[1:]
if '--voz' not in args:
    print(__doc__); sys.exit(1)
i = args.index('--voz'); VOZ = args[i + 1]; del args[i:i + 2]
TOM = 'tomas'; ORIG = os.path.join(TOM, '_grok'); TMP = '_sts'
os.makedirs(ORIG, exist_ok=True); os.makedirs(TMP, exist_ok=True)


def sts(wav):
    b = uuid.uuid4().hex
    campos = {'model_id': 'eleven_multilingual_sts_v2', 'remove_background_noise': 'false',
              'voice_settings': json.dumps({'stability': 0.5, 'similarity_boost': 0.9, 'style': 0.0, 'use_speaker_boost': True})}
    cuerpo = b''.join(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, k, v)).encode() for k, v in campos.items())
    cuerpo += ('--%s\r\nContent-Disposition: form-data; name="audio"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n' % b).encode()
    cuerpo += open(wav, 'rb').read() + ('\r\n--%s--\r\n' % b).encode()
    r = urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-speech/%s?output_format=mp3_44100_192' % VOZ, data=cuerpo,
                               headers={'xi-api-key': llave('ELEVENLABS_API_KEY'), 'Content-Type': 'multipart/form-data; boundary=' + b})
    for _ in range(4):
        try:
            return urllib.request.urlopen(r, timeout=300).read()
        except urllib.error.HTTPError as e:
            print('  HTTP', e.code, e.read()[:200], flush=True)
            if e.code < 500 and e.code != 429: raise
        except Exception as e:
            print('  reintento', e, flush=True)
    raise SystemExit('falló el STS')


tomas = sorted(f[:-4] for f in os.listdir(TOM) if f.endswith('.mp4'))
tomas += [f[:-4] for f in os.listdir(ORIG) if f.endswith('.mp4') and f[:-4] not in tomas]
for n in sorted(set(tomas)):
    if args and n not in args:
        continue
    src = os.path.join(ORIG, n + '.mp4')
    if not os.path.exists(src):
        os.replace(os.path.join(TOM, n + '.mp4'), src)
    hecho = os.path.join(TMP, '%s_%s.mp3' % (n, VOZ[:6]))
    if not os.path.exists(hecho):
        wav = os.path.join(TMP, n + '.wav'); ff('-i', src, '-vn', '-ac', '1', '-ar', '44100', wav)
        open(hecho, 'wb').write(sts(wav))
    D = dur(src)
    ff('-i', src, '-i', hecho, '-map', '0:v:0', '-map', '1:a', '-c:v', 'copy', '-af', 'apad', '-t', '%.3f' % D,
       '-c:a', 'aac', '-b:a', '192k', os.path.join(TOM, n + '.mp4'))
    for x in ('.scribe.json', '.wav', '.scribe.wav'):
        if os.path.exists(os.path.join(TOM, n + x)): os.remove(os.path.join(TOM, n + x))
    print('voz', n, '%.1f s' % D, flush=True)
