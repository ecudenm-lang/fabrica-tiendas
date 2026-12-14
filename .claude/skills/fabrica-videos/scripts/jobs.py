# -*- coding: utf-8 -*-
"""jobs.py — arma jobs.json para grok_lote.mjs desde plan.py (una toma de Grok por plano). Correr desde la carpeta del video.
  python <skill>/scripts/jobs.py [P01 P05 …]
Imprime cuántos segundos se van a pedir y el costo estimado (Grok viejo en kie = 4,5 cr/s, mínimo 6 s).

Por cada escena (id, quien, linea, escena):
  · si la escena tiene línea y quien está en plan.HABLAN → toma HABLADA con la voz de Grok:
      '<ACCION[quien]> <VOZ> It says in Mexican Spanish: "<línea>" <FIJO_HABLA>'
      duración = palabras/2,6 + 1,3 s (6-15). Si sobra tiempo Grok REPITE la frase: el montaje corta igual.
  · si no → clip MUDO: '<MOV[pid] o MOV_DEFECTO> <FIJO_MUDO>', duración plan.DUR_MUDO.get(pid, 6)
plan.py puede definir prompt_mov(pid, quien, linea, escena) -> (prompt, segundos) para armarlo a mano."""
import io, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import carga_plan

plan = carga_plan()
solo = sys.argv[1:]
FIJO_HABLA = getattr(plan, 'FIJO_HABLA', 'Only the character speaks. Normal talking speed. No background music. No captions. No text on screen.')
FIJO_MUDO = getattr(plan, 'FIJO_MUDO', 'Mouth closed, nobody talks, no dialogue, no music. No new people or objects appear. No text on screen.')
HABLAN = set(getattr(plan, 'HABLAN', []))


def dur_habla(linea):
    return max(6, min(15, math.ceil(len(linea.split()) / 2.6 + 1.3)))


jobs = []
for pid, quien, linea, escena in plan.ESCENAS:
    if solo and pid not in solo:
        continue
    img = 'kf/%s.png' % pid
    if hasattr(plan, 'prompt_mov'):
        p, s = plan.prompt_mov(pid, quien, linea, escena)
    elif linea and quien in HABLAN:
        p = '%s %s It says in Mexican Spanish: "%s" %s' % (plan.ACCION[quien], plan.VOZ, linea, FIJO_HABLA)
        s = dur_habla(linea)
    else:
        p = '%s %s' % (getattr(plan, 'MOV', {}).get(pid, getattr(plan, 'MOV_DEFECTO', '')), FIJO_MUDO)
        s = getattr(plan, 'DUR_MUDO', {}).get(pid, 6)
    jobs.append({'n': pid, 'img': img, 'dur': s, 'ar': '9:16', 'texto': linea or '', 'prompt': p.strip()})
    if not os.path.exists(img):
        print('OJO: falta', img)
io.open('jobs.json', 'w', encoding='utf-8').write(json.dumps(jobs, ensure_ascii=False, indent=1))
seg = sum(max(6, j['dur']) for j in jobs)
print('%d clips · %d s · ≈ %.0f cr (≈ $%.2f) en el Grok viejo de kie' % (len(jobs), seg, seg * 4.5, seg * 4.5 * 0.005))
print('Siguiente: node <skill>/scripts/grok_lote.mjs jobs.json tomas')
