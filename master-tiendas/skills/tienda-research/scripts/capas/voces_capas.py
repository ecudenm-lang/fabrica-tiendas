# -*- coding: utf-8 -*-
"""Banco de VOCES por capa, para el ajo UK. La munición del copy.

Por que este script y no mas porcentajes: el corpus de Reddit sirve para oir
COMO habla la gente, no para dimensionar cuanta hay de cada tipo. Reddit es joven
por naturaleza del canal, y la demografia va al final del Core 5 y sale de Meta,
no de aqui. Asi que las proporciones se quedan como señal direccional y lo que se
extrae de verdad son frases textuales.

Un LLM no inventa "I have never understood the numbers". Eso hay que ir a buscarlo.

Criterios de seleccion, en este orden:
  · primera persona (lo que dice de si mismo, no lo que le explica a otro);
  · una experiencia o una emocion concreta, no una pregunta de datos;
  · lo bastante corta para poder usarse como hook tal cual;
  · con marcador britanico cuando se pueda, para el lenguaje (GP, surgery, stone,
    mmol, chemist), y marcada como no-UK cuando no.

  python voces_capas.py            -> reports/voces_capas.md
  python voces_capas.py --ver C    -> ademas imprime las de esa capa
"""
import collections
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
# permite analizar una COPIA mientras el volcado escribe el original
FUENTE_CLI = next((a for a in sys.argv[1:] if a.endswith('.json')), None)
RAW = r'D:\apify\marca1\raw'  # MARCA: ruta de datos de la marca -> tiendas/<slug>/research/raw
REPORTS = r'D:\apify\marca1\reports'  # MARCA: tiendas/<slug>/research/reports

UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots|mmol|stone\b|consultant|a&e|'  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)
                r"holland ?& ?barrett|practice nurse|paracetamol)\b", re.I)

CAPAS = {  # MARCA: capas / sub-avatares del FRENTE (se reescriben por producto y pais)
 'C_miedo': (u'C · miedo a lo que hace donde no se ve',
   r"\b(anxiet|anxious|panic|scared|terrified|frightened|afraid|worried sick|"
   r"stroke|heart attack|kidney|organ damage|dying|silent)"),
 'B_todo_bien': (u'B · hago todo bien y no baja',
   r"\b(eat (healthy|clean|well)|exercise|gym|lost weight|low sodium|cut salt|"
   r"dash diet|fit|athlete|healthy weight|still high despite|makes no sense|"
   r"does ?n[o']?t make sense|no idea why|doing everything)"),
 'G_la_lectura': (u'G · no entiendo mi lectura / no se si el aparato miente',
   r"\b(never understood|do ?n[o']?t understand|what does .{0,20}mean|is this normal|"
   r"are these normal|dodgy reading|different every|fluctuat|accurate|white coat|"
   r"first reading|readings all over)"),
 'D_el_cajon': (u'D · probe de todo y nada funciono',
   r"\b(tried everything|did ?n[o']?t work|does ?n[o']?t work|nothing works|waste of money|"
   r"supplement|beetroot|beet ?root|hibiscus|magnesium|coq10|hawthorn|garlic|celery seed)"),
 'A_escalar': (u'A · otra pastilla mas',
   r"\b(second (tablet|med|pill)|third (tablet|med|pill)|another (tablet|med|pill)|"
   r"increase(d)? (my |the )?dose|dose increase|higher dose|max(ed)? dose|"
   r"do ?n[o']?t want (more|another) (tablet|pill)|more tablets)"),
 'H_efectos': (u'H · el farmaco me hace algo',
   r"\b(side effect|dizzy|dizziness|ankles? (are )?swollen|swelling|cough|"
   r"exhausted|fatigue|brain fog|cramp|palpitation)"),
 'E_colesterol': (u'E · colesterol y estatinas',
   r"\b(statin|atorvastatin|simvastatin|cholesterol|ldl|lipid)"),
 'F_para_otro': (u'F · lo compro para el',
   r"\b(my (husband|wife|dad|father|mum|mother|partner)|he (refuses|wo ?n[o']?t|will not)|"
   r"she (refuses|wo ?n[o']?t|will not))"),
}

# Lo que descarta una frase por muy bien que encaje en la capa.
FUERA = re.compile(r'^\s*(edit|update|deleted|removed|thanks|thank you)\b|http|'
                   r'\bmg\b.{0,6}\bmg\b|^\d+[/\\]\d+\s*$', re.I)
# Marcas de primera persona: es lo que separa una confesion de una explicacion.
YO = re.compile(r"\b(i|i'?m|i'?ve|my|me|mine)\b", re.I)


def frases(t):
    """Parte en frases usables. No se corta por punto a secas: '120/80.' y
    'Dr.' rompen el split ingenuo."""
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'(\d)\.(\d)', r'\1<PT>\2', t)
    for f in re.split(r'(?<=[.!?])\s+', t):
        yield f.replace('<PT>', '.')


def main():
    d = json.load(io.open(FUENTE_CLI or os.path.join(RAW, 'voc_arctic.json'), encoding='utf-8'))
    arena = [x for x in d if x['sub'] in ('bloodpressure', 'hypertension',
                                          'highbloodpressure', 'Cholesterol')]
    pats = {k: re.compile(v[1], re.I) for k, v in CAPAS.items()}
    banco = collections.defaultdict(list)
    for x in arena:
        es_uk = bool(UK.search(x['texto']))
        for f in frases(x['texto']):
            n = len(f)
            if not (40 <= n <= 190) or FUERA.search(f) or not YO.search(f):
                continue
            for k, p in pats.items():
                if p.search(f):
                    banco[k].append((es_uk, x['sub'], f))
                    break

    sal = ['# Banco de voces — ajo UK', '',
           'Frases textuales del volcado de Reddit (%d textos de las comunidades de '
           'presion y colesterol). Primera persona, 40-190 caracteres, una capa por '
           'frase.' % len(arena), '',
           '**Las proporciones de este corpus son señal direccional, no dimensionado:** '
           'Reddit es joven por naturaleza del canal y la demografia va al final del '
           'Core 5, medida en Meta. Lo que vale aqui es el LENGUAJE.', '']
    for k, (titulo, _) in CAPAS.items():
        v = banco[k]
        uk = [x for x in v if x[0]]
        sal.append('\n## %s' % titulo)
        sal.append('\n%d frases, %d con marcador britanico.\n' % (len(v), len(uk)))
        vistas = set()
        # primero las britanicas, que son las que dan el lenguaje
        for es_uk, sub, f in uk + [x for x in v if not x[0]]:
            k2 = re.sub(r'[^a-z]', '', f.lower())[:45]
            if k2 in vistas:
                continue
            vistas.add(k2)
            sal.append('- %s%s `r/%s`' % ('🇬🇧 ' if es_uk else '', f, sub))
            if len(vistas) >= 40:
                break
    io.open(os.path.join(REPORTS, 'voces_capas.md'), 'w', encoding='utf-8').write('\n'.join(sal))

    print('%-38s %8s %8s' % ('capa', 'frases', 'UK'))
    for k, (titulo, _) in CAPAS.items():
        v = banco[k]
        print('  %-36s %6d %8d' % (titulo[:36], len(v), sum(1 for x in v if x[0])))
    print('\nreports\\voces_capas.md')

    if '--ver' in sys.argv:
        pedida = sys.argv[sys.argv.index('--ver') + 1]
        for k in banco:
            if k.startswith(pedida):
                print('\n== %s' % CAPAS[k][0])
                vistas = set()
                for es_uk, sub, f in sorted(banco[k], reverse=True):
                    k2 = re.sub(r'[^a-z]', '', f.lower())[:45]
                    if k2 in vistas:
                        continue
                    vistas.add(k2)
                    print('  %s%s' % ('[UK] ' if es_uk else '     ', f))
                    if len(vistas) >= 22:
                        break


if __name__ == '__main__':
    main()
