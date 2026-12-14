# -*- coding: utf-8 -*-
"""ola.py — convierte la tabla TOMAS de un batch (sniper: ganchos H1a…/H2a…/H3a… + cuerpo P01…) en lo que leen los
scripts de la fábrica: ESCENAS, kf(), HABLAN, MOV, DUR_MUDO. Lo importan los plan.py de cada batch.
NOMBRE (cómo se nombra cada ficha en el prompt), PRODUCTOS (fichas que son objetos) e IDIOMA salen de plan_comun.py.

Cada toma es un dict:
  id     'H1a' (gancho 1, plano a) · 'P05' (cuerpo)
  ref    de dónde se calca: '<id anuncio>:P07' (trazabilidad, va al artifact de revisión)
  habla  ficha del personaje que habla A CÁMARA (voz de Grok + STS)             · o None
  vo     ficha de la voz en off sobre un plano mudo (TTS ElevenLabs aparte)       · o None
  linea  lo que se dice, en el español del mercado (cifras fonéticas: «doscientos dólares»)
  escena la imagen, en inglés, mostrando lo que dice NUESTRA línea
  en     fichas que aparecen en cuadro: personajes y objetos (PRODUCTOS)
  set    ficha del lugar (set maestro) o None
  sup    texto en pantalla (lo pone Remotion, nunca el modelo de imagen)
  mov    movimiento del clip mudo · dur segundos del clip mudo (6 por defecto)
  comp   ruta a un cuadro de la referencia para usar SOLO como composición (solo Pixar o b-roll sin producto)"""
import os
from plan_comun import NOMBRE, PRODUCTOS
try:
    from plan_comun import IDIOMA
except ImportError:
    IDIOMA = 'Mexican Spanish'

AQUI = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(os.path.dirname(AQUI), 'refs')
FICHAS_COMUN = os.path.join(AQUI, 'fichas')


def ref_frame(anuncio, plano):
    return os.path.join(REFS, anuncio, 'ref', plano + '.jpg')


def ficha(nombre):
    """Ruta de la ficha: primero la del batch (fichas/), si no la común."""
    local = os.path.join(os.getcwd(), 'fichas', nombre + '.png')
    return local if os.path.exists(local) else os.path.join(FICHAS_COMUN, nombre + '.png')


def arma(TOMAS, ESTILO):
    escenas, hablan, mov, dur = [], set(), {}, {}
    por_id = {t['id']: t for t in TOMAS}
    for t in TOMAS:
        quien = t.get('habla') or ('vo:' + t['vo'] if t.get('vo') else '')
        escenas.append((t['id'], quien, t.get('linea', ''), t['escena']))
        if t.get('habla'):
            hablan.add(t['habla'])
        else:
            mov[t['id']] = t.get('mov', 'Clear continuous natural action in the scene; the camera makes a slow handheld push-in.')
            dur[t['id']] = t.get('dur', 6)

    def kf(pid, quien, linea, escena):
        t = por_id[pid]
        refs, partes = [], []
        if t.get('comp'):
            refs.append(t['comp'])
            partes.append('Reference image %d is ONLY a guide for composition, camera angle and framing; redraw everything new '
                          'and do not copy any person, text, logo or product from it.' % len(refs))
        if t.get('set'):
            refs.append(ficha(t['set']))
            partes.append('Reference image %d is the location: keep the same room, furniture and light.' % len(refs))
        for f in t.get('en', []):
            refs.append(ficha(f))
            partes.append('Reference image %d is %s.' % (len(refs), NOMBRE.get(f, f)))
        if not any(f in NOMBRE and f not in PRODUCTOS for f in t.get('en', [])):
            partes.append('There are NO people and no faces in the frame unless the scene says hands.')
        prompt = ' '.join(partes) + ' Follow this exact scene. ' + escena + ' ' + ESTILO
        return {'prompt': prompt, 'refs': refs, 'res': '1K'}

    return escenas, kf, sorted(hablan), mov, dur


FIJO_MUDO = 'Mouth closed, nobody talks, no dialogue, no music. No new people or objects appear. No text on screen.'


def movimiento(TOMAS, ACCION, VOCES):
    """prompt_mov para jobs.py cuando en el batch hablan VARIOS personajes (cada uno con su voz fija)."""
    import math
    por_id = {t['id']: t for t in TOMAS}

    def prompt_mov(pid, quien, linea, escena):
        t = por_id[pid]
        q = t.get('habla')
        if q and linea:
            otros = 'Everyone else in the scene keeps their mouth closed and moves only slightly.'
            p = '%s %s %s It says in Mexican Spanish: "%s" Only this character speaks. Normal talking speed. No background ' \
                'music. No captions. No text on screen.' % (ACCION[q], otros, VOCES[q], linea)
            return p, max(6, min(15, math.ceil(len(linea.split()) / 2.6 + 1.3)))
        return '%s %s' % (t.get('mov', 'Clear continuous natural action; slow handheld push-in.'), FIJO_MUDO), t.get('dur', 6)
    return prompt_mov
