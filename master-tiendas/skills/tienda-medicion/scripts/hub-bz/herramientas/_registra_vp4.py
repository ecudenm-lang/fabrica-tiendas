# -*- coding: utf-8 -*-
"""Siembra BATCH15 y BATCH16 (Marksman heroe/villano Pixar, sniper: 3 hooks + cuerpo) en el hub.
Son ITERACIONES de los angulos de BATCH1 (es la edad, avatar VP1) y BATCH2 (el quirofano, avatar VP2):
el angulo y el avatar se leen de esas filas de bz_batches, no se inventan. Copy, enlaces y ad_ids salen de
los MISMOS JSON que crearon los anuncios (`_AD_COPIES_B1x.json` + `_LANZAMIENTO_IDS_B1x.json`).
Idempotente por notacion/ad_id.  Uso: python -u _registra_vp4.py"""
import io, json, sys, urllib.request, urllib.error, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = 'https://PROYECTO.supabase.co/rest/v1'
KEY = os.environ['SUPABASE_SERVICE_ROLE_KEY']  # SECRETO
BOF = r'D:\apify\marca4\assets\bof_cl'
CAMP = '123456789012345678'; CUENTA = '1234567890123456'; FECHA = '2026-09-10'


def req(method, path, body=None, params='', prefer='return=representation'):
    d = json.dumps(body, ensure_ascii=False).encode('utf-8') if body is not None else None
    r = urllib.request.Request(BASE + path + params, data=d, method=method,
                               headers={'apikey': KEY, 'Authorization': 'Bearer ' + KEY,
                                        'Content-Type': 'application/json', 'Prefer': prefer})
    try:
        with urllib.request.urlopen(r) as f:
            return json.loads(f.read().decode('utf-8') or '[]')
    except urllib.error.HTTPError as e:
        print('HTTP', e.code, path, e.read().decode('utf-8')[:400]); raise


PADRE = {15: 1, 16: 2, 17: 1, 18: 2, 19: 2, 20: 3, 21: 2}
NUMS = [int(a) for a in sys.argv[1:] if a.isdigit()] or [15, 16]   # batch nuevo -> batch cuyo angulo/avatar itera
HIP = {
 21: ('HIPOTESIS: el mismo guion, copy y destino de BATCH16 con una EJECUCION visual mejor (todo animado en Pixar: 27 cortes con movimiento en vez de 14 fotos con zoom; voces de banco Johnny/Daniela por STS) mejora el hold y el paso a PDP. Se lee CONTRA BATCH16: SE CONFIRMA SI: con gasto real su CPA es menor o igual que el de BATCH16 y su hold supera al de BATCH16. SE TIRA SI: recibe gasto y su CPA supera el breakeven Y el de BATCH16. Entre los 3 anuncios solo cambia el hook.'),
 20: ('HIPOTESIS: el avatar YA DIAGNOSTICADO (el de BATCH3, el CPA mas bajo de la cuenta, $22) responde a un formato de AUTORIDAD COMPARATIVA: el oftalmologo Pixar le pone nota del 1 al 10 a lo que el paciente ya usa (dieta, lentes azules, gotas, capsulas de luteina, inyecciones, cirugia) y Marca4 saca 10 por la ruta de entrega, sin atacar inyecciones ni cirugia. SE CONFIRMA SI: con gasto real su CPA queda bajo el breakeven ($26,63) y a la altura de BATCH3. SE TIRA SI: recibe gasto y su CPA supera el breakeven Y el de BATCH3. Entre los 3 anuncios solo cambia el hook (R0: la nota / la bolsa de mis pacientes con DMAE / no gastes un peso mas); ranking, copy y destino identicos.'),
 19: ('HIPOTESIS: el angulo del quirofano contado como EXPERIENCIA en primera persona (Eliana, 66, Pixar: la fecha, el bono PAD, el prestamo de la hija, el 42% de ojo seco, el control previo) convierte igual o mejor que el mismo angulo dicho por la Catarata/Luteina (BATCH16) y que el doctor (BATCH14), con el mismo advertorial. SE CONFIRMA SI: con gasto real su CPA queda bajo el breakeven ($26,63) y su paso a PDP iguala o supera al de BATCH16. SE TIRA SI: recibe gasto y su CPA supera el breakeven Y el de BATCH16. Entre los 3 anuncios solo cambia el hook (la fecha / el 42% por la amiga / hay que esperar a que madure); cuerpo y copy identicos.'),
 17: ('HIPOTESIS: el mismo hook y el mismo mensaje del angulo «es la edad» funcionan como PIZARRA (imagen) igual o mejor que como video heroe/villano, a menor CPM. Se lee CONTRA BATCH15 (mismo copy, mismo destino): SE CONFIRMA SI: con gasto real su CPA es menor o igual que el de BATCH15. SE TIRA SI: recibe gasto y su CPA supera el breakeven Y el de BATCH15. Entre las 3 piezas solo cambia el hook.'),
 18: ('HIPOTESIS: el angulo del quirofano como PIZARRA (bisturi vs spray, nervios cortados, cristalino que madura) convierte igual o mejor que el video heroe/villano de BATCH16, con el mismo copy y destino. SE CONFIRMA SI: con gasto real su CPA es menor o igual que el de BATCH16. SE TIRA SI: recibe gasto y su CPA supera el breakeven Y el de BATCH16.'),
 15: ('HIPOTESIS: el angulo «es la edad» (el que mas gasta hoy con el 3_2, ROAS 1,99) aguanta una EJECUCION distinta: villano '
      'personificado (Hambruna Macular) + heroina (Luteina) en Pixar, mismo guion beat por beat. SE CONFIRMA SI: con gasto real '
      '(>=3xM) su hold y su paso a PDP igualan o superan al 3_2 y el CPA queda bajo breakeven. SE TIRA SI: recibe gasto y su hold '
      'cae por debajo del 3_2 (el dibujo animado no retiene a 55-75) o el CPA supera el breakeven con el mismo advertorial. '
      'Lo que separa entre los 3 anuncios es SOLO el hook (sintoma de apertura: borroso / luces / celular).'),
 16: ('HIPOTESIS: el angulo del quirofano (SO3 24, el que mejor pasa a PDP) contado por la CATARATA como villano y la Luteina como '
      'heroina convierte igual o mejor que la paciente en primera persona, porque el villano personifica lo que el lector ya teme '
      '(la fecha, el 42% de ojo seco, el «hay que esperar a que madure»). SE CONFIRMA SI: con gasto real su paso a PDP supera el 50% '
      'y el CPA queda bajo breakeven. SE TIRA SI: recibe gasto y su paso a PDP queda bajo el de SO3 24 con el mismo advertorial. '
      'Entre los 3 anuncios solo cambia el hook.'),
}
MEMO_QUE = {
 21: '3 videos Pixar 9:16 (2:16-2:22): BATCH16 rehecho. Mismos 17 keyframes hablados (Catarata/Luteina), 27 cortes NUEVOS en Pixar (anatomia 3D y casa) animados con Grok mudo de 6 s, anclados a palabra/frase por Scribe; 3 tomas habladas regrabadas (V3 fecha, V3 ojoseco, cierre H7+8 con Marca4); STS Johnny (villano) y Daniela (heroina); musica villano->heroe; titular rojo/blanco sin pastilla. D:/videos/VP_MRK_Q2/.',
 20: '3 videos Pixar 9:16 (2:02): el Dr. Rojas a camara rankea 7 items con tarjeta de nota (3/2/4/5/7/6 y Marca4 10). Keyframes GPT Image 2.5 desde el maestro del doctor, clips Grok hablados (kie), voz Rodrigo (chileno, ElevenLabs STS; la palabra «zanahorias» injertada desde TTS), subs karaoke, headline 4 s, musica Interstellar. D:/videos/VP_RANK/.',
 19: '3 videos Pixar 9:16 (2:40-2:53): Eliana (66, Maipu) cuenta su experiencia en primera persona; hooks = la fecha / el 42% por la amiga operada / hay que esperar a que madure; cuerpo compartido (el video del doctor, la luteina en spray, semanas 1-4, el control previo, la fecha cancelada). Detalles del research CL (bono PAD 1.700.000, lista de espera, FONASA 25 de 300 mil, gotas para siempre). Keyframes GPT Image 2.5 (31 tomas, 1K), clips Grok en kie (mudos + hablados), voz unica Regina (ElevenLabs TTS + STS sobre Grok), musica Einaudi Experience. D:/videos/VP_EXP/.',
 17: '3 pizarras 1:1 a 2K (GPT Image 2.5 en kie): pregunta con el villano dentro, ojo en corte con flecha entre dos sitios, dos etiquetas, cierre, mano con el frasco. Los 3 hooks de BATCH15.',
 18: '3 pizarras 1:1 a 2K (GPT Image 2.5 en kie): bisturi vs spray, nervios cortados con X, cristalino mes 1/6/12. Los 3 hooks de BATCH16.',
 15: '3 videos Pixar 9:16 (~150 s): Hambruna Macular dice la letania de sintomas del 3_2 en primera persona; la Luteina dice el resto del 3_2 casi literal. 15 cutaways (fotorreal + anatomia) sobre la heroina. Keyframes GPT Image 2.5 (kie 1K), clips Grok con voz nativa.',
 16: '3 videos Pixar 9:16 (~150 s): la Catarata (proteina amontonada en el cristalino) abre con la fecha / el 42% ojo seco / «hay que esperar a que madure»; la Luteina cuenta el cuerpo de SO3 24. 14 cutaways. Keyframes GPT 2.5, clips Grok por Higgsfield (kie caido).',
}
CV = {
 21: 'Heroe/villano Pixar 3D v2: Catarata y Luteina hablan a camara; cada beat con corte animado (orden con la fecha, focos en estrellas, cristalino saliendo con los nervios, tres cristalinos madurando, capsulas en el intestino, spray en el parpado, lampara de hendidura, orden tachada, packshot con la Luteina). D:/videos/VP_MRK_Q2/.',
 20: 'Pixar 3D «ranking del doctor»: el mismo Dr. Rojas del advertorial y de BATCH19, siempre a camara en su consulta, un item por toma en la mano o sobre el escritorio, tarjeta grafica de nota arriba (numeros compuestos en PIL, no por el modelo). D:/videos/VP_RANK/.',
 19: 'Pixar 3D «Mi experiencia»: protagonista humana (Eliana), hija Carola, amiga Mirta, Dr. Rojas en Pixar; la Catarata y la Luteina aparecen mudas en los insertos del ojo. Narracion en primera persona con voz unica (Regina), tomas a camara con labio (Grok+STS), subs karaoke, headline 3 s. D:/videos/VP_EXP/.',
 17: 'Pizarra real en pared, molde 17.1/A de la casa, marcadores teal y negro, frasco MX real en la mano (image-to-image). D:/videos/VP_PIZ/.',
 18: 'Pizarra real en pared, molde 17.1/A de la casa, marcadores teal y negro, frasco MX real en la mano (image-to-image). D:/videos/VP_PIZ/.',
 15: 'Heroe/villano Pixar 3D: villano «Hambruna Macular» (criatura oscura en la macula) y heroina «Luteina» (gota dorada con capa). Grok i2v con la linea entre comillas (voz nativa), subs karaoke, headline rojo/blanco en toma 1, musica villano->heroe, cutaways fotorreal ancladas por palabra. D:/videos/VP_MRK/.',
 16: 'Heroe/villano Pixar 3D: villano «Catarata» (proteina amontonada dentro del cristalino) y la misma «Luteina». Grok 1.5 por Higgsfield (techo 15 s, tomas partidas y pegadas), subs karaoke, headline, musica villano->heroe, cutaways. D:/videos/VP_MRK_Q/.',
}

padres = {b['batch_number']: b for b in req('GET', '/bz_batches', params='?producto=eq.Marca4CL&batch_number=in.(1,2,3)&select=id,batch_number,angulo,angulo_id,avatar_id,concepto')}
bat_ex = {b['notacion']: b for b in req('GET', '/bz_batches', params='?producto=eq.Marca4CL&select=id,notacion')}
AVN = {a['id']: a['codigo'] for a in req('GET', '/bz_research_avatares', params='?producto=eq.Marca4CL&select=id,codigo')}
k = 0
for n in NUMS:
    doc = json.load(io.open(BOF + r'\_AD_COPIES_B%d.json' % n, encoding='utf-8'))
    ids = json.load(io.open(BOF + r'\_LANZAMIENTO_IDS_B%d.json' % n, encoding='utf-8'))
    p = padres[PADRE[n]]; nota = doc['adset']
    if nota in bat_ex:
        bid = bat_ex[nota]['id']
        req('PATCH', '/bz_batches', dict(adset_id=ids['adset']), '?id=eq.%s' % bid)
    else:
        r = req('POST', '/bz_batches', dict(batch_number=n, producto='Marca4CL', concepto=nota.split(' - ', 1)[1], angulo=p['angulo'],
                angulo_id=p['angulo_id'], avatar_id=p['avatar_id'], metodo=('marksman' if n in (17, 18) else 'sniper'), notacion=nota,
                memo_por_que=('Los hooks de BATCH%d como PIZARRA: imagen vs video del mismo angulo con copy y destino iguales.' % (n - 2)) if n in (17, 18) else (('Iteracion del angulo de BATCH2 con otra EJECUCION: la EXPERIENCIA en primera persona (Eliana) en vez del villano personificado. Mismo advertorial; copy en primera persona calcado del guion.') if n == 19 else ('Iteracion del angulo de BATCH3 (ya diagnosticado, DMAE, agrega esto a tus inyecciones) con otra EJECUCION: ranking con autoridad del doctor Pixar. Mismo advertorial general; copy calcado del ranking.') if n == 20 else ('Iteracion de BATCH16 con la MISMA idea, copy y destino: solo cambia la ejecucion visual (todo animado) y las voces.') if n == 21 else ('Iteracion del angulo de BATCH%d con otra EJECUCION (heroe/villano Pixar, el formato Marksman de la casa) para separar angulo de ejecucion: mismo guion, mismo advertorial, mismo copy.' % PADRE[n])),
                memo_que=MEMO_QUE[n], memo_como='Un copy para los 3 (plantilla del banco TOP 3 por awareness); dentro del adset solo cambia el HOOK del video. Destino: advertorial con utm, sin codigo.',
                hipotesis=HIP[n], autor='claude', formato=doc.get('_formato', 'video 9:16'), fecha_lanzamiento=FECHA,
                campaign_id=CAMP, adset_id=ids['adset'], naming_verificado=True, estado='viva', account_id=CUENTA))
        bid = r[0]['id']
    print('  batch %s -> %s (angulo «%s», avatar %s)' % (nota, bid, p['angulo'], AVN.get(p['avatar_id'])))
    for nombre, ad_id in ids['ads'].items():
        payload = dict(ad_id=ad_id, ad_name=nombre, campaign_id=CAMP, campana='Marca4 CL - ONE CBO - videos',
                       adset_id=ids['adset'], adset_name=nota, account_id=CUENTA, producto='Marca4CL', archivado=False,
                       batch_id=bid, batch=nota, avatar_id=p['avatar_id'], angulo_id=p['angulo_id'], avatar=AVN.get(p['avatar_id']), angulo=p['angulo'],
                       concepto=nota.split(' - ', 1)[1], nivel_conciencia='PA' if n == 15 else 'SA', formato=doc.get('_formato', 'video 9:16'), tipo_ad=('imagen' if n in (17, 18) else 'video'), ad_type='iteration',
                       tipo_creacion='Iteración', bof_por_diseno=False, contenido_visual=CV[n],
                       guion=doc['headline'], hook_verbatim=nombre.split('_', 2)[-1], copy_creativo=doc['message'],
                       tipo_destino='advertorial', destino_url=doc['link'].split('ejemplo.com')[1].split('?')[0],
                       destino_detalle='%s · CTA %s · sin codigo' % (doc['link'], doc['cta']),
                       fecha_lanzamiento=FECHA, apuesta_claude=HIP[n] + ' Pieza: ' + nombre, apuesta_claude_ts=FECHA + 'T05:00:00Z',
                       estado='activo', ad_status='PENDING_REVIEW')
        req('POST', '/bz_creative_registry', payload, '?on_conflict=ad_id', 'return=representation,resolution=merge-duplicates')
        k += 1
print('\n2 batches · %d anuncios sembrados' % k)
