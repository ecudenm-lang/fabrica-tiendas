# -*- coding: utf-8 -*-
"""VoC del EJE ENFERMEDAD por volcado de subreddits, via Arctic Shift.

Por que se reescribe el barrido anterior: `voc_enfermedad_uk.py` buscaba FRASES
en todo Reddit a traves de PullPush. Eso trae dos problemas y los trae juntos:

  · PullPush responde 429 casi siempre y una consulta podia costar diez minutos
    para devolver cero. 16 consultas de 33 en cinco horas;
  · buscar por frase sesga el corpus con las palabras que YO elegi. Si escribo
    "second blood pressure tablet", mido mi propia hipotesis, no la de la gente.

Arctic Shift (el archivo que sustituyo a Pushshift) no busca texto libre en todo
Reddit -- exige acotar por subreddit o autor -- pero VOLCAR una comunidad va a
100 registros cada 3-4 segundos, unas 1.500 lineas por minuto. Asi que se hace al
reves y sale mejor: se baja la comunidad entera y se clasifica en local. Las
capas dejan de depender de como pregunte y pasan a depender de lo que la gente
escribe por su cuenta.

  python voc_reddit_arctic.py            -> raw/voc_arctic.json (+ log y estado)
"""
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAW = r'D:\apify\marca1\raw'  # MARCA: ruta de datos de la marca -> tiendas/<slug>/research/raw
SALIDA = os.path.join(RAW, 'voc_arctic.json')
ESTADO = os.path.join(RAW, 'voc_arctic_estado.json')
API = 'https://ejemplo.com'
UA = {'User-Agent': 'voc-research/1.0'}

# Cuanto bajar de cada comunidad, por flujo (posts y comentarios van aparte).
# Las de la condicion se barren a fondo; las generalistas son enormes y se usan
# solo para tener voz britanica, asi que se les pide menos y se les exige que la
# linea hable de la condicion.
SUBS = [  # MARCA: comunidades + tope por comunidad (propuesta research.comunidades)
    # Medido en la primera pasada (26.851 textos): las comunidades de TEMA dieron
    # 1.003 de los 1.075 textos con marcador britanico. Las generalistas dieron 62
    # entre todas -- r/AskUK, 1 texto util de 2.000 pedidos, porque el filtro de
    # tema descarta casi todo. Volcarlas es tirar tiempo.
    #
    # Y ninguna de las de tema estaba agotada: el tope de 6.000 lo habia puesto yo
    # a ojo, y los COMENTARIOS de r/bloodpressure solo llegaban a junio-2026, dos
    # meses y medio. Los comentarios son justo donde estan las voces. Asi que se
    # sube el tope y se va a fondo donde si hay rendimiento.
    ('bloodpressure',     30000, False),
    ('hypertension',      30000, False),
    ('Cholesterol',       15000, False),
    # agotadas en la primera pasada, se dejan por si el archivo crece:
    ('statins',            3000, False),
    ('highbloodpressure',  2000, False),
    # generalistas: descartadas por rendimiento, no por falta de interes.
    # ('HealthAnxiety', 3000, True), ('AskDocs', 4000, True),
    # ('NHS', 2000, True), ('AskUK', 2000, True),
]

# Marcadores de que quien escribe es britanico. No se descarta nada por no
# tenerlos: se etiqueta, para poder medir el corpus con y sin filtro.
UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots|paracetamol|mmol|stone\b|'  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)
                r'consultant|a&e|prescription charge|holland ?& ?barrett|'
                r'gp surgery|practice nurse)\b', re.I)

# Que la linea trate de lo nuestro. Sirve de filtro en las comunidades
# generalistas y de red de seguridad en las demas.
TEMA = re.compile(r'\b(blood pressure|bp\b|hypertens|systolic|diastolic|'  # MARCA: lexico de la condicion (propuesta research.tema)
                  r'amlodipine|ramipril|lisinopril|losartan|bisoprolol|indapamide|'
                  r'candesartan|cholesterol|statin|atorvastatin|simvastatin|ldl)\b', re.I)

# Las capas. Cada una es un sub-avatar que queremos dimensionar. El orden
# importa: se asigna la primera que encaja, y las mas especificas van antes.
CAPAS = [  # MARCA: capas / sub-avatares del FRENTE (se reescriben por producto y pais)
 ('F_para_otro', re.compile(
   r'\b(my (husband|wife|dad|father|mum|mother|partner|other half)\b.{0,120}'
   r'(blood pressure|bp\b|tablet|statin|pill|medication)'
   r'|(blood pressure|bp\b|statin).{0,120}\bmy (husband|wife|dad|father|mum|mother|partner)\b'
   r'|(he|she) (refuses|will not|won\'t|wont) (take|go|see))', re.I)),
 ('E_colesterol', re.compile(
   r'\b(statin|atorvastatin|simvastatin|rosuvastatin|cholesterol|ldl)\b', re.I)),
 ('A_escalar', re.compile(
   r'\b(second (tablet|medication|drug)|third (tablet|medication|drug)|another (tablet|medication)'
   r'|added? (a|another) (tablet|med|drug)|upped my|increased my dose|dose (was )?increased'
   r'|higher dose|two tablets a day|three tablets|maxed out|max dose'
   r'|do not want (more|another) (tablet|pill)|dont want (more|another) (tablet|pill))\b', re.I)),
 ('C_ansiedad', re.compile(
   r'\b(anxiet|anxious|panic|scared|terrified|frightened|health anxiety|obsess'
   r'|white coat|afraid|worried sick|catastrophi|stroke risk|scared of (a )?stroke)\b', re.I)),
 ('nucleo', re.compile(
   r'\b(just diagnosed|newly diagnosed|diagnosis|gp wants|doctor wants|start(ing)? (on )?medication'
   r'|avoid medication|naturally|lifestyle|without tablets|still high)\b', re.I)),
]


def guarda(ruta, obj):
    """Escribe a un temporal y renombra, para que el archivo bueno no quede nunca
    truncado a medias (sin esto habia una ventana de cientos de milisegundos por
    pagina con los 19 MB del corpus a medio escribir).

    Y con reintentos, porque en Windows `os.replace` es atomico pero NO tolera que
    otro proceso tenga el destino abierto: devuelve WinError 5 y mata el scrape.
    Paso exactamente eso -- el centinela abria el json cada 60 s para contar y en
    una de esas coincidio. Si tras varios intentos sigue bloqueado, se escribe
    encima y se acepta la ventana: perder una pagina es mejor que morirse."""
    tmp = ruta + '.tmp'
    io.open(tmp, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False))
    for i in range(6):
        try:
            os.replace(tmp, ruta)
            return
        except PermissionError:
            time.sleep(0.4 * (i + 1))
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False))
    try:
        os.remove(tmp)
    except OSError:
        pass


def clasifica(t):
    for nombre, pat in CAPAS:
        if pat.search(t):
            return nombre
    return 'otro'


def pide(tipo, par, reintentos=4):
    """422 en Arctic Shift no es un error de la peticion: es "vas rapido". Se
    espera y se reintenta. Todo lo demas se reporta y se sigue."""
    u = (API % tipo) + '?' + urllib.parse.urlencode(par)
    for i in range(reintentos):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90)
            d = json.load(r)
            return d.get('data') if isinstance(d, dict) else d
        except urllib.error.HTTPError as e:
            if e.code in (422, 429, 502, 503):
                time.sleep(8 * (i + 1))
                continue
            print('   HTTP %s en %s %s' % (e.code, tipo, par.get('subreddit')), flush=True)
            return []
        except Exception as e:
            print('   fallo %s %s -> %s' % (tipo, par.get('subreddit'), str(e)[:70]), flush=True)
            time.sleep(6)
    print('   agotado %s r/%s' % (tipo, par.get('subreddit')), flush=True)
    return []


def texto_de(it, tipo):
    if tipo == 'comments':
        return (it.get('body') or '').strip()
    return ((it.get('title') or '') + '\n' + (it.get('selftext') or '')).strip()


def main():
    todo, vistos, estado = [], set(), {}
    if os.path.exists(SALIDA):
        todo = json.load(io.open(SALIDA, encoding='utf-8'))
        vistos = set(x['id'] for x in todo)
        print('reanudando: %d textos' % len(todo), flush=True)
    if os.path.exists(ESTADO):
        estado = json.load(io.open(ESTADO, encoding='utf-8'))

    for sub, tope, exige_tema in SUBS:
        for tipo in ('posts', 'comments'):
            clave = '%s/%s' % (sub, tipo)
            if estado.get(clave, {}).get('fin'):
                print('r/%-18s %-9s (ya)' % (sub, tipo), flush=True)
                continue
            cursor = estado.get(clave, {}).get('cursor')
            traidos = estado.get(clave, {}).get('n', 0)
            t0 = time.time()
            while traidos < tope:
                par = {'subreddit': sub, 'limit': 100, 'sort': 'desc'}
                if cursor:
                    par['before'] = cursor
                lote = pide(tipo, par)
                if not lote:
                    estado.setdefault(clave, {})['fin'] = True
                    break
                for it in lote:
                    t = texto_de(it, tipo)
                    if len(t) < 60 or t in ('[deleted]', '[removed]'):
                        continue
                    if it.get('id') in vistos:
                        continue
                    if exige_tema and not TEMA.search(t):
                        continue
                    vistos.add(it.get('id'))
                    todo.append({
                      'id': it.get('id'), 'sub': sub, 'tipo': tipo,
                      'capa': clasifica(t), 'creado': it.get('created_utc'),
                      'score': it.get('score'), 'uk': bool(UK.search(t)),
                      'tema': bool(TEMA.search(t)), 'texto': t,
                    })
                cursor = lote[-1].get('created_utc')
                traidos += len(lote)
                estado[clave] = {'cursor': cursor, 'n': traidos, 'fin': len(lote) < 100}
                guarda(SALIDA, todo)
                guarda(ESTADO, estado)
                if estado[clave]['fin']:
                    break
                time.sleep(1.5)
            print('r/%-18s %-9s pedidos %5d  utiles acum %6d  %.0fs'
                  % (sub, tipo, traidos, len(todo), time.time() - t0), flush=True)

    from collections import Counter
    print('\nTOTAL %d textos' % len(todo))
    print('por capa :', dict(Counter(x['capa'] for x in todo).most_common()))
    print('marcador UK: %d (%.0f%%)'
          % (sum(1 for x in todo if x['uk']),
             100.0 * sum(1 for x in todo if x['uk']) / max(1, len(todo))))
    print('por sub  :', dict(Counter(x['sub'] for x in todo).most_common()))
    print('guardado en', SALIDA)


if __name__ == '__main__':
    main()
