# Etiqueta cada creativo (formato, angulo, subavatar, fase) y agrega metricas
import json, io, collections, sys
GV = json.load(io.open('_grupos_tx.json', encoding='utf-8'))
GI = {g['id']: g for g in json.load(io.open('_grupos_img.json', encoding='utf-8'))}
AI = json.load(io.open('_analisis_img.json', encoding='utf-8'))
# (clave en el nombre del anuncio, formato, angulo, subavatar)
TV = [
    ('COÁGULO', 'Historia del vecino + doctor japonés', 'Muerte súbita por coágulo; la aspirina no lo previene', 'Hombre 50+ que se cree sano y teme caer de golpe'),
    ('LA ADVERTENCIA', 'Historia del vecino + doctor japonés', 'Muerte súbita por coágulo; la aspirina no lo previene', 'Hombre 50+ que se cree sano y teme caer de golpe'),
    ('TIMELINE PRESION | C3', 'Línea de tiempo día a día', 'Óxido nítrico: lo que pasa del día 1 al 30', 'Hombre hipertenso 50+ (y la esposa que lo ve apagado)'),
    ('TIMELINE PRESION | C8', 'Relato de la esposa', 'La esposa nota que algo anda mal', 'Esposa que ve al marido apagado'),
    ('MUJER QUE LO NOTA', 'Relato de la esposa', 'La esposa nota que algo anda mal', 'Esposa que ve al marido apagado'),
    ('CONVERTIDOR', 'VSL con analogía curiosa', 'Convertidor catalítico: el ajo envejecido cambia la molécula; el ajo barato no sirve', 'Curioso / el que ya probó ajo barato'),
    ('MEDICO AUTORIDAD', 'Doctor suave (con advertencias)', 'Complemento natural cardiovascular', 'Preventivo general'),
    ('CORAZÓN MORIBUNDO | C5', 'Línea de tiempo día a día', 'Limpia la placa como el óxido de una tubería', 'Miedo al infarto / quiere limpiar arterias'),
    ('CORAZÓN MORIBUNDO | C1', 'Cirujano que habla', 'Los corazones que saco me dicen quién va a necesitarme', 'Miedo al infarto / quiere limpiar arterias'),
    ('VULNERABILIDAD PECHO', 'Testimonio de evento cardíaco', 'Sobreviví a un evento cardíaco; escáner de calcio', 'Susto cardíaco / miedo al infarto'),
    ('TESTIMONIO CARDIACO', 'Testimonio de evento cardíaco', 'Sobreviví a un evento cardíaco; escáner de calcio', 'Susto cardíaco / miedo al infarto'),
    ('TRANSFORMACIÓN CORAZÓN', 'Línea de tiempo día a día', 'Fibrina y placa; contra estatinas y anticoagulantes', 'Medicado que teme los efectos secundarios'),
    ('CASCADA PASTILLAS', 'VSL voz en off', 'Cuatro medicamentos y nada mejora; disuelve el calcio', 'Polimedicado cansado de sumar pastillas'),
    ('PILLY', 'Animación con personaje (la pastilla)', 'La pastilla solo gana tiempo; el ajo trabaja donde ella no llega', 'Hipertenso medicado que sigue igual'),
    ('SOY MARCA1', 'Animación con personaje (el producto)', 'El calcio se pega en las arterias; yo voy directo a la pared', 'Adulto 50+ preocupado por sus arterias'),
    ('DISFUNCIÓN', 'Línea de tiempo día a día', 'Disfunción eréctil = flujo; vuelve en semanas', 'Hombre con disfunción eréctil'),
    ('VT_B68', 'VSL doctor en voz (intimidad)', 'Desde la pastilla de la presión ya no se le para', 'Hombre medicado con disfunción eréctil'),
    ('VT_B69', 'Pixar intimidad', 'Desde la pastilla de la presión ya no se le para', 'Hombre medicado con disfunción eréctil'),
    ('OBSERVACIÓN', 'Voz en off suave', 'Constancia / cuidado proactivo', 'Preventivo que ya se cuida'),
    ('SERENO', 'Voz en off suave', 'Constancia / cuidado proactivo', 'Preventivo que ya se cuida'),
    ('EXPERTO', 'Voz en off suave', 'Constancia / cuidado proactivo', 'Preventivo que ya se cuida'),
    ('CONFESIÓN', 'Relato en primera persona', 'Constancia / cuidado proactivo', 'Preventivo que ya se cuida'),
    ('3 ETAPAS', 'Voz en off', 'Las etapas del daño de la presión', 'Hipertenso que no se cuida'),
    ('El Rojo', 'VSL con analogía curiosa', 'El rojo no existe (curiosidad pura)', 'Curioso'),
    ('vsl-monos', 'Fábula animada (monos)', 'Arterias tapadas; ya probó de todo natural; búscale los meses a la bolsa', 'Hombre MX 50+ que no quiere quedar pegado a la pastilla y ya probó remedios'),
    ('vsl-pixar', 'Fábula animada (Pixar humano)', 'Arterias tapadas; ya probó de todo natural; búscale los meses a la bolsa', 'Hombre MX 50+ que no quiere quedar pegado a la pastilla y ya probó remedios'),
    ('vsl-musical', 'Canción animada (monos)', 'Arterias tapadas; 24 meses', 'Hombre MX 50+ que no quiere quedar pegado a la pastilla y ya probó remedios'),
    ('vsl-gatos', 'Fábula animada (gatos)', 'Arterias tapadas; ya probó de todo natural', 'Hombre MX 50+ que no quiere quedar pegado a la pastilla y ya probó remedios'),
    ('mismo-ajo', 'Dos finales (comparación)', 'El mismo ajo: crudo o sin tiempo vs envejecido 24 meses', 'El que ya probó ajo y no le funcionó'),
    ('corazon-voxel', 'Animación con personaje (el corazón)', 'Tu corazón te reclama', 'Hipertenso medicado que sigue alto'),
    ('pizarra', 'Pizarra animada', 'Segunda pastilla / el ajo crudo no llega / en silencio', 'Hipertenso medicado que sigue alto'),
    ('vsl-cemento', 'VSL de mitos', 'El huevo no era; lo que estorba es el cemento en la pared', 'El que ya dejó el huevo/la sal y sigue alto'),
    ('vsl-podcast', 'Podcast doctor-paciente', 'El huevo nunca fue el problema', 'El que ya dejó el huevo/la sal y sigue alto'),
    ('vsl-tapon', 'Caricatura (el colesterol habla)', 'El tapón en la arteria; la pastilla solo gana tiempo', 'Hombre 58 que se ve sano'),
    ('doctor - TRES', 'Doctor + gráficos', 'Tres causas, tu pastilla ataca una', 'Hipertenso medicado que sigue alto'),
    ('chat', 'Chat de WhatsApp', 'Doctor, la presión no me baja', 'Hipertenso medicado que sigue alto'),
    ('ugc denuncia', 'UGC denuncia', 'Esto es una estafa: bolsas sin meses ni SAC', 'El que ya probó ajo y no le funcionó'),
    ('ugc timeline', 'UGC línea de tiempo', 'Si tomas ajo envejecido 1 semana, 2, 1 mes…', 'Hipertenso que se mide en casa'),
    ('doctor modelo', 'Doctor + modelo 3D', 'Los remedios caseros no llegan a la sangre; el ajo envejecido sí', 'El que toma remedios caseros (ajo crudo, jamaica, betabel)'),
]


def tagv(g):
    n = ' '.join(a['nombre'] for a in g['ads'])
    for k, f, an, sa in TV:
        if k in n:
            return f, an, sa
    if any(a['adset'].startswith('BATCH 11#') for a in g['ads']):
        return 'Doctor japonés (Dr. Yamamoto)', 'El losartán no toca el estrés oxidativo', 'Medicado que sigue en 150-160'
    return '?', '?', '?'


def fase(d):
    if d < '2026-06-20': return '1 · 28-may a 19-jun: VSL importados'
    if d < '2026-08-01': return '2 · 20-jun a jul: miedo + personajes cortos'
    if d < '2026-09-15': return '3 · ago a 14-sep: intimidad y piezas propias'
    return '4 · 15-sep a oct: fábulas, mecanismo MX, denuncia'


rows = []
for g in GV:
    f, an, sa = tagv(g)
    rows.append(dict(tipo='video', id=g['id'], nombre=g['ads'][0]['nombre'], formato=f, angulo=an, subavatar=sa, fase=fase(g['primer']),
                     primer=g['primer'][:10], spend=g['spend'], compras=g['compras'], valor=g['valor'],
                     dur=g['transcripts'][0][1] if g['transcripts'] else 0, thru=g['thru'], impr=g['impr'], p25=g['p25'], atc=g['atc'], clics=g['clics'],
                     videos=g['videos'], adset=max(g['ads'], key=lambda a: a['spend'])['adset']))


def famimg(x, g):
    a = (x.get('angulo', '') + ' ' + x.get('subavatar', '') + ' ' + (x.get('texto_imagen') or '')).lower()
    ad = ' '.join(t['adset'] for t in g['ads']).upper()
    if 'BOFU' in ad or 'BATCH #19' in ad or 'CL 2' in ad: return 'Oferta / garantía (BOFU)'
    if 'BATCH #18' in ad or 'CL 1' in ad: return 'Fórmula: SAC + sin olor + resultado en 30 días'
    if 'erec' in a or 'disfunci' in a or 'sildenafil' in a: return 'Disfunción eréctil'
    if 'NATIVO' in ad: return 'Nativo: foto del tensiómetro'
    if 'original' in a or 'imitaci' in a or 'verificar' in a or 'comprueba' in a: return 'Es el original / se comprueba'
    if 'bajé' in a or '/78' in a or 'querida pastilla' in a: return 'Prueba: números que bajaron / carta a la pastilla'
    if 'pastilla' in a: return 'La pastilla no basta'
    if 'infarto' in a or 'bomba' in a or 'derrame' in a or 'estrangul' in a or 'consecuencias' in a: return 'Miedo: infarto / bomba de tiempo'
    return 'Placa en las arterias (mecanismo / plazos)'


for x in AI:
    g = GI[x['id']]
    nat = 'NATIVO' in ' '.join(t['adset'] for t in g['ads']).upper()
    rows.append(dict(tipo='nativo' if nat else 'imagen', id=x['id'], nombre=g['ads'][0]['nombre'], formato=x.get('formato'), angulo=famimg(x, g),
                     angulo_det=x.get('angulo'), subavatar=x.get('subavatar'), fase=fase(g['primer']), primer=g['primer'][:10],
                     spend=g['spend'], compras=g['compras'], valor=g['valor'], texto=x.get('texto_imagen'), archivo=g['archivos'][0] if g['archivos'] else '',
                     nivel=x.get('nivel_conciencia'), adset=max(g['ads'], key=lambda a: a['spend'])['adset']))
json.dump(rows, io.open('_tabla.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def agg(key, filt):
    d = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if not filt(r): continue
        x = d[r[key]]; x[0] += r['spend']; x[1] += r['compras']; x[2] += r['valor']; x[3] += 1
    for k, v in sorted(d.items(), key=lambda x: -x[1][1]):
        print('  %7.0f %5.0f CPA %5.1f ROAS %.2f n%2d  %s' % (v[0], v[1], v[0] / max(v[1], 1), v[2] / max(v[0], 1), v[3], k))


print('sin etiqueta:', [r['nombre'] for r in rows if r['formato'] == '?'])
for t, k in [('video', 'angulo'), ('video', 'formato'), ('video', 'subavatar'), ('video', 'fase'), ('imagen', 'angulo'), ('imagen', 'formato'), ('imagen', 'fase')]:
    print('##', t, k)
    agg(k, lambda r: r['tipo'] == t or (t == 'imagen' and r['tipo'] == 'nativo'))
