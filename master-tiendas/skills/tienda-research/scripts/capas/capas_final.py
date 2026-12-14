# -*- coding: utf-8 -*-
"""Medicion definitiva de las capas del ajo UK sobre el volcado terminado.

Corrige tres fallos de las corridas anteriores, y por eso este es el script que
vale:

  1. ARENA. Medir sobre todo el volcado inflaba E, porque yo habia elegido volcar
     r/Cholesterol -- alli E es el 63% por definicion del sub. Se mide en la arena
     NEUTRAL: las comunidades de presion, donde las nueve capas pueden aparecer.
  2. AMPLITUD PAREJA. El patron de E era una palabra suelta (`cholesterol`) contra
     frases exactas para A. Ahora cada capa lleva un lexico de tamaño parecido.
  3. ETIQUETADO MULTIPLE. Antes se asignaba la primera capa que encajaba y en
     orden, asi que E se comia los textos que tambien hablaban de miedo. Un texto
     puede pertenecer a varias capas, como en la vida.

Lo que mide es VOLUMEN DE CONVERSACION, no intencion de compra ni tamaño de
mercado. Reddit tira joven (71% por debajo de 40 en los que declaran edad) y la
demografia va al final del Core 5, medida en Meta.

  python capas_final.py            -> reports/CAPAS_FINAL.md
"""
import collections
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAW = r'D:\apify\marca1\raw'  # MARCA: ruta de datos de la marca -> tiendas/<slug>/research/raw
REPORTS = r'D:\apify\marca1\reports'  # MARCA: tiendas/<slug>/research/reports
FUENTE = next((a for a in sys.argv[1:] if a.endswith('.json')),
              os.path.join(RAW, 'voc_arctic.json'))

UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots|mmol|stone\b|consultant|a&e)\b', re.I)  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)
PRESION = ('bloodpressure', 'hypertension', 'highbloodpressure')  # MARCA: comunidades de la CONDICION = arena neutral (propuesta research.comunidades)

CAPAS = {  # MARCA: capas / sub-avatares del FRENTE (se reescriben por producto y pais)
 'C · miedo a lo que hace donde no se ve':
   r"\b(anxiet|anxious|panic|scared|terrified|frightened|afraid|worried|worry|"
   r"stroke|heart attack|kidney|organ|damage|dying|die)",
 'H · el farmaco me hace algo':
   r"\b(side effect|dizzy|dizziness|ankles? (are )?swollen|swelling|cough|"
   r"exhausted|fatigue|brain fog|cramp|palpitation)",
 'B · hago todo bien y no baja':
   r"\b(eat (healthy|clean|well)|exercise|running|gym|lost weight|losing weight|"
   r"low sodium|cut salt|dash diet|athlete|marathon|healthy weight|"
   r"still high despite|does ?n[o']?t make sense|no idea why|doing everything)",
 'G · no entiendo mi lectura':
   r"\b(never understood|do ?n[o']?t understand|is this normal|are these normal|"
   r"dodgy reading|different every|fluctuat|accurate|white coat|first reading|"
   r"readings all over|what do these mean)",
 'D · probe de todo y nada funciono':
   r"\b(supplement|beetroot|beet ?root|hibiscus|magnesium|coq10|hawthorn|garlic|"
   r"celery seed|potassium|nattokinase|tried everything|did ?n[o']?t work|"
   r"nothing works|waste of money)",
 'nucleo · recien diagnosticado':
   r"\b(just diagnosed|newly diagnosed|new diagnosis|diagnosed with|gp wants|"
   r"doctor wants|starting medication|start medication|avoid medication|"
   r"without medication|naturally|lifestyle change)",
 'F · lo compro para el/ella':
   r"\b(my (husband|wife|dad|father|mum|mother|partner|son|daughter)|"
   r"he (refuses|wo ?n[o']?t|will not)|she (refuses|wo ?n[o']?t|will not))",
 'E · colesterol y estatinas':
   r"\b(statin|atorvastatin|simvastatin|rosuvastatin|cholesterol|ldl|lipid)",
 'A · otra pastilla mas':
   r"\b(second (tablet|med|pill|drug)|third (tablet|med|pill)|another (tablet|med|pill)|"
   r"add(ed|ing)? (a )?(second|another|third)|increase(d)? (my |the )?dose|dose increase|"
   r"upped|higher dose|max(ed)? dose|two meds|three meds|multiple medications|"
   r"more tablets|more pills)",
}
P = {k: re.compile(v, re.I) for k, v in CAPAS.items()}

# Que hay de verdad en el cajon del sub-avatar D, por menciones. Nuestra listicle
# nombraba "garlic, beetroot, CoQ10, magnesium, hawthorn" -- y el orden real es
# otro, con el potasio arriba y sin aparecer en la pagina.
CAJON = [('potasio', r'potassium'), ('magnesio', r'magnesium'),
         ('remolacha', r'beet ?root|beet juice'), ('hibisco', r'hibiscus'),
         ('ajo', r'garlic'), ('vitamina D', r'vitamin d\b'),
         ('omega 3', r'omega ?3|fish oil'), ('CoQ10', r'coq ?10|coenzyme'),
         ('nattokinasa', r'nattokinase'), ('espino blanco', r'hawthorn'),
         ('semilla de apio', r'celery seed')]
# Sofisticacion real del lector: conoce la categoria del ajo anejado?
CATEG = [('aged garlic', r'aged garlic'), ('garlic extract', r'garlic extract'),
         ('kyolic (marca lider)', r'kyolic'), ('odourless', r'odou?rless'),
         ('allicin', r'allicin'), ('SAC / s-allyl', r's-allyl|\bs\.?a\.?c\.?\b')]


def main():
    d = json.load(io.open(FUENTE, encoding='utf-8'))
    arena = [x for x in d if x['sub'] in PRESION]
    uk = [x for x in arena if UK.search(x['texto'])]
    T = ' \n'.join(x['texto'] for x in arena).lower()

    L = ['# Capas del ajo UK — medicion final', '',
         'Volcado de Reddit por Arctic Shift: **%d textos** en total, **%d** en la '
         'arena neutral (comunidades de presion), **%d** con marcador britanico.'
         % (len(d), len(arena), len(uk)), '',
         'Mide VOLUMEN DE CONVERSACION, no intencion de compra. La demografia va al '
         'final del Core 5 y sale de Meta.', '',
         '## Tamaño de cada capa', '',
         '| capa | arena | % | solo UK | % |', '|---|---|---|---|---|']
    filas = []
    for k in CAPAS:
        a = sum(1 for x in arena if P[k].search(x['texto']))
        u = sum(1 for x in uk if P[k].search(x['texto']))
        filas.append((a, k, u))
    for a, k, u in sorted(filas, reverse=True):
        L.append('| %s | %d | %.1f%% | %d | %.1f%% |'
                 % (k, a, 100.0 * a / len(arena), u, 100.0 * u / max(1, len(uk))))
    sin = sum(1 for x in arena if not any(P[k].search(x['texto']) for k in CAPAS))
    L += ['', '_Sin ninguna capa: %d (%.1f%%). Etiquetado multiple, asi que las '
          'columnas suman mas de 100._' % (sin, 100.0 * sin / len(arena)), '']

    L += ['## Que hay de verdad en el cajon (capa D)', '',
          '| suplemento | menciones |', '|---|---|']
    for et, pat in sorted(CAJON, key=lambda x: -len(re.findall(x[1], T))):
        L.append('| %s | %d |' % (et, len(re.findall(pat, T))))

    L += ['', '## Sofisticacion: conoce la categoria del ajo anejado?', '',
          '| termino | menciones |', '|---|---|']
    for et, pat in CATEG:
        L.append('| %s | %d |' % (et, len(re.findall(pat, T))))
    L += ['', '`white coat`: **%d** menciones — la creencia mas nombrada del corpus.'
          % len(re.findall(r'white coat', T)), '']

    io.open(os.path.join(REPORTS, 'CAPAS_FINAL.md'), 'w', encoding='utf-8').write('\n'.join(L))

    print('arena %d | UK %d\n' % (len(arena), len(uk)))
    print('%-40s %15s %14s' % ('capa', 'arena', 'solo UK'))
    for a, k, u in sorted(filas, reverse=True):
        print('  %-38s %6d %5.1f%%  %5d %5.1f%%'
              % (k, a, 100.0 * a / len(arena), u, 100.0 * u / max(1, len(uk))))
    print('\nsin capa: %d (%.1f%%)' % (sin, 100.0 * sin / len(arena)))
    print('\nreports\\CAPAS_FINAL.md')


if __name__ == '__main__':
    main()
