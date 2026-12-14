# -*- coding: utf-8 -*-
"""Clasifica las respuestas post-compra de Zigpoll (Marca1 World) por tipo de información y saca el «score» de cada
categoría: menciones, % de quienes respondieron, ticket promedio (USD) y % de recompra. Lee _respuestas.json (pedidos de
Shopify con los customAttributes «Zigpoll: …») y escribe _analisis.json."""
import io, json, re, statistics, sys, unicodedata
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
F = json.load(io.open('_respuestas.json', encoding='utf-8'))
FX = {'USD': 1, 'MXN': 1 / 18.5, 'CLP': 1 / 940, 'EUR': 1.08}  # MARCA: marca.moneda (tipos de cambio a USD)
Q1 = '¿Qué te motivó a comprar con nosotros hoy?'  # MARCA: preguntas de la encuesta post-compra de la marca
Q2 = '¿Por qué nos elegiste a nosotros por encima de otras marcas?'
Q3 = '¿Hubo algo que casi te impidió completar tu compra hoy?'


def n(s):
    return unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()


REC = r'(ya (lo |las |los |e |he |habia |había |use |probe |estoy|compre|es la)|segunda (vez|compra|ves)|2da vez|resurt|se me (acab|termin|esta|estan)|seguir (el |con |probando)|continu|ya termine|llevo \d|primer (envio|paquete|tratamiento)|compras anteriores|comprado (antes|anteriormente|con ustedes)|soy cliente|otra vez|tomando hace|lo estoy (tomando|usando|consumiendo|probando)|ya me tome|hace tres meses|resultados son regular)'
CAT = {
    Q1: [
        ('Presión alta / hipertensión', r'(presi|precio[nm]|precion|hipert|impertenc|tension|tensi.n|losart|lorsat|lozart|enalap|olmesart|ramipril|hipertens)'),
        ('Arterias / circulación / placa', r'(arteri|circula|sircula|corcula|placa|venas|tapad|trombo|coagul|cuaulo|calcific|destap|limpiar)'),
        ('Colesterol / triglicéridos', r'(colest|coleste|colosterol|cholest|triglic|trigli)'),
        ('Corazón / infarto', r'(coraz|cardi|infart|stroke|cateteri|palpita)'),
        ('Dejar o bajar la pastilla', r'(dejar de|dejar la|no seguir|no depender|depender de|no quiero tomar|bajarle al medicamento|bajar la dosis|disminuir la dosis|bajar la cantidad|farmac|efectos secundarios|losartan me provoca|losartan no hace|pastilla de por vida|dejar de tomar|sin dejar de tomar|no me fio de los medicamentos|no tomar mas medicamentos|alterna|complement|coadyuv|agrega)'),
        ('Salud general / prevención', r'(salud|bienestar|sentirme|calidad de vida|estar bien|energia|cuidar|fortalecer|preven|sano)'),
        ('Probar / ver si funciona', r'(probar|prueba|ver si|si funciona|si sirve|curios|comprobar|saber si|verificar|evaluar|calar|salir de la duda|ojala|espero|beneficio de la duda|esperanza|fe |tenerles fe|quiero creer)'),
        ('Recompra / ya le funcionó', REC + r'|(me (ha|a) funcionado|me funciono|me siento (muy )?(mejor|bien)|me he sentido|he notado|buenos resultados|si funciona|me ha resultado|me ayudo|le bajo|bajo de \d)'),
        ('Anuncio / publicidad / información', r'(anunci|publicid|publicacion|facebook|fb|instagram|tiktok|redes|internet|informaci|descripci|explicaci|lo que dice|propuesta|indicaciones|insistencia|vi )'),
        ('Reseñas / testimonios / recomendación', r'(resen|comentari|testimon|recomend|opinion|referenc|experiencias|amig|me lo dijo|lo vio)'),
        ('Oferta / precio / garantía', r'(oferta|promo|precio|2 por 1|2x1|envio gratis|garant|costo|devoluc|no es recurrente|suscri|una sola vez)'),
        ('Natural / sin olor', r'(natural|olor|reflujo|ajo negro|envejecido|envejesido|enviejecido|metodo del ajo|metodo de ajo)'),
        ('Confianza / buen producto', r'(producto|confianza|calidad|seriedad|eficacia|beneficios)'),
        ('Compra para un familiar', r'(mi (mama|madre|papa|padre|esposo|esposa|hijo|suegra|familia)|un familiar|mi esposo|mijo|incluir a mi esposa|de mi madre|mi suegra)'),
    ],
    Q2: [
        ('Publicidad / lo vi en redes', r'(publicid|anunci|publicacion|facebook|fb|instagram|tiktok|apareci|mercadotecnia|insistencia|en el cel|en internet|lo que prometen|que cesen|me llego)'),
        ('Confianza / seriedad / original', r'(confi|seri|segur|fiable|honest|original|legitim|reputaci|fama|sincer|real)'),
        ('Información / explicación / ciencia', r'(informa|explica|descrip|claridad|contenido|procesado|24 meses|forma en que puede actuar|materia|investigaci|causa|raiz|leido|lei y)'),
        ('Reseñas / testimonios / recomendación', r'(resen|reswn|teseñ|comentari|testimon|recomend|referenc|amigo|hermano|gente que conozco|se habla|he escuchado)'),
        ('Calidad / es la mejor', r'(calidad|caludad|la mejor|es la mejor|lo mejor|excelente|buena marca|mejor marca|parece buena|me parecio mejor|por ser buena)'),
        ('Ya lo probé / me funciona', r'(ya (compre|lo|la|he|uso|habia)|me (a|ha) funcionado|he sentido|sentido mejor|vi la mejoria|probe y|soy cliente|experiencia|pedido anterior|ya la habia|lo estoy tomando|lo probe|ayudado)'),
        ('Probar / curiosidad', r'(probar|prueba|curios|ver si|a ver|comprobar|experimentar|primera vez|interesante|verificar|si funciona|intentar|tratar|me interesa|nueva experiencia)'),
        ('No conozco otra / fue la primera', r'(no conozco|no he (visto|analizado|usado|probado|investigado)|unica|primera que|primero que|no se de otras|no e visto|no eh|otro lado|es la que vi)'),
        ('Precio / oferta / garantía', r'(precio|oferta|promoci|descuento|garant)'),
        ('Natural / sin olor / sin efectos', r'(natural|olor|conservadores|efectos secundarios|ardia|estomago|me encanta)'),
        ('No sé / sin razón', r'^(no se|nose|no lo se|n/a|no tengo una razon|prefiero no responder|intuici|corazonada|presentimiento|por fe|no se,|no se solo|me gusta|se ve bien|comprar|mi salud|la salud lo bale)\W*$'),
    ],
    Q3: [
        ('Nada, sin fricción', r'^\W*(no+|nada|ninguna?|ningun motivo|no nada|no,? nada|no todo bien|nop|todo bien|no,? ninguna|no,? ninguno|para nada|hasta el momento no|por el momento no|no ya lo compre|no,? si realice mi pedido|no tod[oa].*|nada me convencieron.*|se ve de confianza|todo muy facil.*|no,? todo muy facil)\W*'),
        ('Duda de que funcione / escepticismo', r'(dud|funcion|milagro|incredul|no creer|veracidad|autenticidad|exceptocismo|esceptic|indecis|real|no me ayude|efectiv|mercadotecnia|estafa|fraude|anuncios|ia|cientific|aprobado|inseguridad|decidirme|lo compro o no|me animaba)'),
        ('Pago / tarjeta / checkout', r'(pago|tarjeta|tc|paypal|american|mercadopago|cuotas|meses sin interes|codigo|aplastar|marcar el paquete|metodo de compra|pagina|app|sistema|datos|robo|duplicar|recarg|automatico)'),
        ('Precio / dinero', r'(precio|cost|dinero|cartera|economic|saldo|caro|oferta)'),
        ('Envío / entrega / tiempo', r'(envio|entrega|llegue|estafeta|tiempo)'),
        ('Contraindicaciones / efectos', r'(contraindic|efectos)'),
    ],
}
SOLO_PRIMERA = {Q3}   # en las objeciones, una respuesta = una categoría (la primera que calce)

res = {}
for q, cats in CAT.items():
    filas = [f for f in F if f['respuestas'].get(q, '').strip()]
    tot = len(filas)
    usd_all = [f['total'] * FX.get(f['moneda'], 1) for f in filas]
    rep_all = [bool(re.search(REC, n(f['respuestas'].get(Q1, '')))) for f in filas]
    out = []
    asignadas = set()
    for nom, rx in cats:
        sel = []
        for i, f in enumerate(filas):
            if q in SOLO_PRIMERA and i in asignadas: continue
            if re.search(rx, n(f['respuestas'][q].strip())):
                sel.append(f); asignadas.add(i)
        if not sel: continue
        usd = [f['total'] * FX.get(f['moneda'], 1) for f in sel]
        rep = sum(bool(re.search(REC, n(f['respuestas'].get(Q1, '')))) for f in sel)
        ejemplos = sorted({f['respuestas'][q].strip().replace('\n', ' ') for f in sel}, key=lambda x: -len(x))
        out.append({'cat': nom, 'n': len(sel), 'pct': round(100 * len(sel) / tot, 1), 'ticket_usd': round(statistics.mean(usd), 1),
                    'recompra_pct': round(100 * rep / len(sel), 1), 'ejemplos': [e for e in ejemplos if 15 < len(e) < 220][:6]})
    sin = [f for i, f in enumerate(filas) if i not in asignadas] if q in SOLO_PRIMERA else \
          [f for f in filas if not any(re.search(rx, n(f['respuestas'][q])) for _, rx in cats)]
    out.sort(key=lambda x: -x['n'])
    res[q] = {'total': tot, 'ticket_usd': round(statistics.mean(usd_all), 1), 'recompra_pct': round(100 * sum(rep_all) / tot, 1),
              'categorias': out, 'sin_clasificar': len(sin), 'sin_clasificar_ej': [f['respuestas'][q].strip()[:120] for f in sin][:40]}
    print('\n==', q, '·', tot, 'resp · ticket $%.1f · recompra %.1f%% · sin clasificar %d' % (res[q]['ticket_usd'], res[q]['recompra_pct'], len(sin)))
    for c in out: print('  %4d  %5.1f%%  $%6.1f  rec %4.1f%%  %s' % (c['n'], c['pct'], c['ticket_usd'], c['recompra_pct'], c['cat']))
# extras: país y fechas
import collections
res['_meta'] = {'pedidos': len(F), 'desde': min(f['fecha'] for f in F), 'hasta': max(f['fecha'] for f in F),
                'paises': collections.Counter(f['pais'] for f in F).most_common(8),
                'monedas': collections.Counter(f['moneda'] for f in F).most_common()}
io.open('_analisis.json', 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1))
print('\n', res['_meta'])
