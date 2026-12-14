# -*- coding: utf-8 -*-
"""_revisa_cortes.py — revisión CUADRO A CUADRO de los cortes de un video (la lupa de los «microcortes»).

  python <skill>/scripts/revisa_cortes.py <video.mp4>                 → detecta TODOS los cortes y arma hojas con los cuadros
                                                                          F-3 … F+5 de cada uno (_revision/<video>/cortes_NN.jpg)
  python <skill>/scripts/revisa_cortes.py <video.mp4> --rango 1640 1660 → hoja de un tramo cualquiera, cuadro por cuadro
  opciones: --paso N (con --rango, cada N cuadros) · --umbral X (sensibilidad del detector, por defecto 14)

Por cada corte imprime si hay MEZCLA: cuadros que no son ni el plano que sale ni el que entra sino una combinación
(fundido, un plano que se queda medio transparente, un rótulo que se desvanece encima del siguiente). Se mide así:
A = cuadro F-4 (plano que sale), B = cuadro F+4 (plano que entra); un cuadro X del medio es «mezcla» si se explica
mejor como α·A + (1-α)·B (0,1 < α < 0,9) que como A o como B solos. Eso NO confunde animación con superposición.
Las hojas se miran igual (la medición es una pista; el ojo decide)."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

args = sys.argv[1:]
if not args or args[0].startswith('-'):
    print(__doc__); sys.exit(1)
VID = os.path.abspath(args[0])
def opt(n, d=None, k=1):
    if n in args:
        i = args.index(n); v = args[i + 1:i + 1 + k]; return v if k > 1 else v[0]
    return d
FPS = float(eval(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', VID],
                                capture_output=True, text=True).stdout.strip().split()[0].strip(',')))
OUT = os.path.join(os.path.dirname(VID), '_revision', os.path.splitext(os.path.basename(VID))[0]); os.makedirs(OUT, exist_ok=True)
W, H = 108, 192


def todos(gray=True, w=W, h=H, desde=None, n=None):
    cmd = ['ffmpeg', '-v', 'error']
    if desde is not None: cmd += ['-ss', '%.4f' % (desde / FPS)]
    cmd += ['-i', VID]
    if n: cmd += ['-frames:v', str(n)]
    cmd += ['-vf', 'scale=%d:%d' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'gray' if gray else 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape((-1, h, w) if gray else (-1, h, w, 3))


def hoja(frs, nombre, marcas=None, por_fila=9):
    """frs = lista de números de cuadro; marcas = {cuadro: texto} en rojo."""
    tw, th = 200, 356
    imgs = todos(False, tw, th, desde=frs[0], n=frs[-1] - frs[0] + 1)
    filas = (len(frs) + por_fila - 1) // por_fila
    S = Image.new('RGB', (por_fila * (tw + 2), filas * (th + 2)), 'white')
    for k, f in enumerate(frs):
        im = Image.fromarray(imgs[f - frs[0]]); d = ImageDraw.Draw(im)
        lab = '%d  %.2fs' % (f, f / FPS); d.rectangle((0, 0, 92, 13), fill='black'); d.text((2, 1), lab, fill='yellow')
        if marcas and f in marcas:
            d.rectangle((0, th - 14, tw, th), fill='red'); d.text((2, th - 13), marcas[f], fill='white')
        S.paste(im, ((k % por_fila) * (tw + 2), (k // por_fila) * (th + 2)))
    p = os.path.join(OUT, nombre); S.save(p, quality=86); return p


rango = opt('--rango', k=2)
if rango:
    a, b = int(rango[0]), int(rango[1]); paso = int(opt('--paso', '1'))
    print(hoja(list(range(a, b + 1, paso)), 'rango_%d_%d.jpg' % (a, b))); sys.exit()

V = todos().astype(np.float32)
d = np.r_[0, np.abs(np.diff(V, axis=0)).mean(axis=(1, 2))]
UMB = float(opt('--umbral', '14'))
cortes = []
for i in range(1, len(d)):
    loc = np.median(d[max(1, i - 15):i + 15])
    if d[i] > max(UMB, loc * 4) and (not cortes or i - cortes[-1] > 1): cortes.append(i)


def mezcla(F):
    """cuadros entre F-3 y F+3 que son combinación de A (F-4) y B (F+4)."""
    if F - 4 < 0 or F + 4 >= len(V): return []
    A, B = V[F - 4].ravel(), V[F + 4].ravel(); dAB = B - A; nAB = float(dAB @ dAB) or 1
    malos = []
    for x in range(F - 3, F + 4):
        X = V[x].ravel(); al = float((X - A) @ dAB) / nAB
        if not 0.12 < al < 0.88: continue
        err_mix = np.abs(X - (A + al * dAB)).mean(); err_a = np.abs(X - A).mean(); err_b = np.abs(X - B).mean()
        if err_mix < 0.6 * min(err_a, err_b): malos.append((x, round(al, 2)))
    return malos


# fundidos LENTOS (un plano que se desvanece sobre otro durante varios cuadros) no dan un salto grande: se buscan aparte,
# cuadro por cuadro, con la misma prueba de mezcla contra los cuadros x-5 y x+5; se exige que el cambio sea de pantalla entera
fund = []
for x in range(5, len(V) - 5):
    A, B, X = V[x - 5].ravel(), V[x + 5].ravel(), V[x].ravel(); dAB = B - A; nAB = float(dAB @ dAB) or 1
    if np.abs(dAB).mean() < 7: continue
    al = float((X - A) @ dAB) / nAB
    if not 0.2 < al < 0.8: continue
    em = np.abs(X - (A + al * dAB)).mean(); ea = np.abs(X - A).mean(); eb = np.abs(X - B).mean()
    if em < 0.45 * min(ea, eb): fund.append(x)
for x in fund:
    if not any(abs(x - c) <= 6 for c in cortes): cortes.append(x)
cortes = sorted(set(cortes))
cortes = [c for k, c in enumerate(cortes) if k == 0 or c - cortes[k - 1] > 1]
print('%s · %.0f fps · %d cuadros · %d cortes/fundidos detectados' % (os.path.basename(VID), FPS, len(V), len(cortes)))
# PLANOS CORTOS: un plano de menos de 1 s entre dos cortes se ve como un destello / microcorte (lo que el detector de mezcla
# no ve: cada corte es seco, pero el señor aparece 3 cuadros o 0,4 s entre dos escenas). Lección VT_ESTAFA_MX v6, 08-oct.
cortos = [(a, b) for a, b in zip(cortes, cortes[1:]) if b - a < FPS]
for a, b in cortos: print('  PLANO CORTO cuadros %d-%d (%.2fs, en %.2fs) — revisar' % (a, b - 1, (b - a) / FPS, a / FPS))
hojas, sospechosos = [], []
for n in range(0, len(cortes), 3):
    frs, marcas = [], {}
    for F in cortes[n:n + 3]:
        m = mezcla(F)
        est = 'LIMPIO' if not m else 'MEZCLA en ' + ', '.join('%d(α%.2f)' % x for x in m)
        if m: sospechosos.append(F)
        print('  corte en cuadro %5d (%6.2fs) · salto %.1f · %s' % (F, F / FPS, d[F], est))
        for x in m: marcas[x[0]] = 'mezcla α%.2f' % x[1]
        marcas[F] = marcas.get(F, 'CORTE')
        frs_c = list(range(max(0, F - 3), min(len(V), F + 6)))
        frs += frs_c + [None] * (9 - len(frs_c))
    # una fila por corte
    filas = [frs[k:k + 9] for k in range(0, len(frs), 9)]
    ims = []
    for fila in filas:
        fila = [x for x in fila if x is not None]
        ims.append(Image.open(hoja(fila, '_tmp.jpg', marcas)).copy())
    S = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)), 'white'); y = 0
    for i in ims: S.paste(i, (0, y)); y += i.height
    p = os.path.join(OUT, 'cortes_%02d.jpg' % (n // 3 + 1)); S.save(p, quality=86); hojas.append(p)
os.remove(os.path.join(OUT, '_tmp.jpg'))
print('hojas:', *hojas, sep='\n  ')
print('cortes con mezcla:', sospechosos or 'ninguno'); print('planos cortos (<1 s):', [a for a, _ in cortos] or 'ninguno')
