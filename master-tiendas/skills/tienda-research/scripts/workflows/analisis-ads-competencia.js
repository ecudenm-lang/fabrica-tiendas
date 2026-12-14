export const meta = {
  name: 'analisis-ads-tienda2',
  description: 'Recolecta y clasifica por nivel de conciencia los anuncios de Referencia1 y competidores del vaporizador ocular, y propone la Ola 1 de Tienda2',
  phases: [
    { title: 'Recolectar', detail: 'gethookd Referencia1, gethookd competidores, TrendTrack' },
    { title: 'Clasificar', detail: '4 clasificadores que miran cada pieza' },
    { title: 'Analizar', detail: 'ganadores por nivel y propuesta de Ola 1' },
  ],
}

const BASE = 'D:\\Fabricatiendas\\tiendas\\tienda2\\research\\ads\\v1'
const PRODUCTO = `CONTEXTO DEL PRODUCTO (Tienda2, tienda Shopify en Chile, español):
Tienda2 es un vaporizador ocular de mano: copa blanda que se apoya sobre el párpado cerrado y suelta vapor tibio nano-ultrafino a 38–45 °C, 5 minutos al día. Ataca el ojo seco desde su origen (glándulas de Meibomio tapadas, aceite de la lágrima espeso), además de párpados rojos/hinchados, costritas en las pestañas, ardor por pantallas, visión borrosa que va y viene, lagrimeo.
Es un calco de la tienda de referencia REFERENCIA1 (ejemplo.com, México/LatAm, en español; usa varias páginas de Facebook con nombre de persona, p. ej. «Carlos Hernández», «Daniela Moreno», y su ficha es https://ejemplo.com).
Competidores conocidos del MISMO aparato o del mismo ángulo: Competidor1 (ejemplo.com, Argentina, español), Competidor2 (ejemplo.com, US/UK/AU, inglés, el más grande), Zenlivo (ejemplo.com), Beminda (ejemplo.com, España/US, gafas de vapor), The Eye Relief Co (ejemplo.com), Levaa (ejemplo.com, Brasil), Zeyna (ejemplo.com.il), Kitchik (ejemplo.com), Aryxx (ejemplo.com), Halo Steam Wand (ejemplo.com), Merkfy (ejemplo.com, Colombia).`

const REGISTRO = `Cada anuncio es UNA línea JSON (jsonl, UTF-8) con estas claves (null si no hay dato):
{"ref":"gh:<id gethookd>" o "tt:<id trendtrack>", "meta_id", "fuente":"gethookd"|"trendtrack", "marca", "pagina_nombre", "pagina_id", "dominio", "idioma", "paises_audiencia":[], "formato_display":"video"|"image"|"dco"|"carousel", "titulo", "copy", "transcripcion", "landing", "cta", "inicio":"YYYY-MM-DD", "fin", "activo":true|false, "dias_activo", "duplicados", "alcance_ue", "alcance_30d", "gasto_estimado", "perf_score", "share_url", "media_url", "thumb_url", "video_url"}
Escribe con Python (encoding utf-8, ensure_ascii=False). No dupliques refs.`

const RECOLECTAR = [
  { clave: 'gh_referencia1', prompt: `${PRODUCTO}

TAREA: recolectar TODOS los anuncios de Referencia1 en gethookd (herramientas mcp__gethookd__*; cárgalas con ToolSearch).
1. Encuentra todas las páginas/marcas que anuncian ejemplo.com: get_domain_advertisers con el dominio, search_brands «Referencia1», y search_ads con landing_page_domain=ejemplo.com (activos y también status=inactive). Referencia1 usa páginas con nombre de persona: inclúyelas todas.
2. Para cada página, trae sus anuncios con search_ads (brand_id o landing_page_domain, ads_per_brand_limit=0, limit 100, paginando). Junta hasta ~250 anuncios priorizando los de más días activos, más duplicados y mejor performance_score; incluye estáticos y videos.
3. Transcribe los videos (transcribe_ads es gratis; espera con get_transcription_status) y guarda la transcripción en el registro.
4. Guarda el corpus en ${BASE}\\corpus\\gh_referencia1.jsonl.
${REGISTRO}
Créditos: search_ads cuesta ~0,2 por llamada; no gastes más de ~15 créditos de gethookd.
Devuelve la lista de refs guardadas y un resumen corto (páginas encontradas, cuántos videos/estáticos, activos).` },
  { clave: 'gh_competidores', prompt: `${PRODUCTO}

TAREA: recolectar anuncios de los COMPETIDORES en gethookd (herramientas mcp__gethookd__*; cárgalas con ToolSearch). NO incluyas a Referencia1 (lo hace otro agente).
1. Por marca conocida (Competidor1, Competidor2, Zenlivo, Beminda, The Eye Relief Co, Levaa, Zeyna, Kitchik, Aryxx, Halo, Merkfy): search_brands / landing_page_domain, y trae sus mejores anuncios (hasta ~30 por marca; prioriza días activos, duplicados, performance_score y alcance UE). Para Competidor2 y Competidor1 trae hasta ~50.
2. Descubrimiento: search_ads con queries en español e inglés del mismo producto o ángulo («ojo seco vapor», «vaporizador ocular», «vapor tibio párpado», «dry eye steam», «eye steamer», «steam therapy wand», «meibomian gland warm compress»), para encontrar marcas que falten; incluye las que vendan un aparato de vapor/calor para el ojo seco (no gotas ni suplementos).
3. Transcribe los videos (transcribe_ads, gratis) y guarda la transcripción.
4. Guarda el corpus en ${BASE}\\corpus\\gh_competidores.jsonl.
${REGISTRO}
Créditos: no gastes más de ~15 créditos de gethookd.
Devuelve la lista de refs guardadas y un resumen (marcas, cuántos por marca, idiomas).` },
  { clave: 'tt', prompt: `${PRODUCTO}

TAREA: recolectar en TrendTrack (herramientas mcp__claude_ai_Trendtrack__*; cárgalas con ToolSearch) los anuncios con más alcance de ejemplo.com y de los competidores (ejemplo.com, ejemplo.com, ejemplo.com, ejemplo.com, ejemplo.com, ejemplo.com, ejemplo.com.il, ejemplo.com).
1. search_ads con search_in=domain por cada dominio, status=all, sort_by=reach (y una pasada sort_by=longestRunning para ejemplo.com), limit 20 (hasta 2 páginas para ejemplo.com y ejemplo.com). Guarda media URL y thumbnail que vienen en la respuesta.
2. get_landing_page / search_landing_pages para ejemplo.com y ejemplo.com: anota en un archivo ${BASE}\\corpus\\tt_funnels.md a qué páginas mandan los anuncios (ficha, advertorial, listicle) y la oferta que muestran.
3. Guarda los anuncios en ${BASE}\\corpus\\tt.jsonl.
${REGISTRO}
Créditos: TrendTrack cobra por fila; no pases de ~40 llamadas en total.
Devuelve la lista de refs guardadas y un resumen (por dominio: cuántos, el de mayor alcance).` },
]

const RECOLECTA_SCHEMA = {
  type: 'object',
  properties: { refs: { type: 'array', items: { type: 'string' } }, resumen: { type: 'string' } },
  required: ['refs', 'resumen'],
}

phase('Recolectar')
const recogidos = await parallel(RECOLECTAR.map(r => () =>
  agent(r.prompt, { label: 'recolectar:' + r.clave, phase: 'Recolectar', schema: RECOLECTA_SCHEMA })
    .then(x => x ? { ...x, clave: r.clave } : null)))
const okR = recogidos.filter(Boolean)
const refs = [...new Set(okR.flatMap(r => r.refs))]
log(`Corpus: ${refs.length} anuncios (${okR.map(r => r.clave + ' ' + r.refs.length).join(' · ')})`)

const N = 4
const lotes = Array.from({ length: N }, (_, i) => refs.filter((_, j) => j % N === i)).filter(l => l.length)

const CLASIF_SCHEMA = {
  type: 'object',
  properties: { clasificados: { type: 'integer' }, sin_mirar: { type: 'integer' }, notas: { type: 'string' } },
  required: ['clasificados', 'sin_mirar', 'notas'],
}

phase('Clasificar')
const clasif = await parallel(lotes.map((lote, i) => () => agent(`${PRODUCTO}

TAREA: clasificar ${lote.length} anuncios por nivel de conciencia y creatividad. Los registros están en ${BASE}\\corpus\\*.jsonl (gh_referencia1.jsonl, gh_competidores.jsonl, tt.jsonl); te tocan EXACTAMENTE estas refs:
${JSON.stringify(lote)}

MIRA CADA PIEZA, no solo el copy (lo que gana es la pieza): para refs gh: usa mcp__gethookd__get_ad_media (frames="hook"; hasta 4 ads por llamada); para refs tt: baja thumb_url/media_url con Python a ${BASE}\\media\\ y míralo con Read. Usa también la transcripción. Si de verdad no pudiste ver la pieza, marca confianza "baja".

Taxonomía (reglas de master-tiendas/skills/tienda-research/references/05-competencia.md §8):
- nivel_pieza y nivel_copy: unaware · problem_aware · solution_aware · product_aware · most_aware_bof (por lo que se ve/oye primero).
- formato: video_ugc_hablado · video_experto_medico · video_demo_mudo · video_demo_voz · video_historia_drama · video_animacion · video_texto_en_pantalla · video_oferta · estatico_oferta_escena_real · estatico_oferta_grafico · estatico_nativo_foto · estatico_captura_testimonio · estatico_comparacion · estatico_mecanismo_infografia · estatico_producto · estatico_meme · carrusel · otro.
- angulo (principal) y angulos_sec (lista), ajustados a este nicho (p. ej. gotas_no_sirven, pantallas_ardor, parpados_costras, glandulas_meibomio_mecanismo, edad_menopausia, lentes_de_contacto, oftalmologo_recomienda, antes_despues, ritual_relax, regalo, viajes_aire_acondicionado…).
- tipo_gancho: pregunta · afirmación chocante · historia personal · llamado a avatar · demostración visual · oferta · anti-anuncio · noticia/alerta.
- gancho: el gancho literal (primeros segundos o titular) traducido al español.
- avatar, quien_aparece, producto_en_3s (true/false), oferta_en_pieza (true/false), concepto (slug que agrupa el mismo concepto aunque esté en otro idioma), copiable (alta/media/baja para recrear con IA: keyframes nano-banana + animación Grok) + copiable_nota, confianza (alta/media/baja).

Escribe ${BASE}\\clasif\\lote_${i + 1}.jsonl: una línea JSON por anuncio con {"ref", ...todas las claves de la taxonomía}. Devuelve cuántos clasificaste, cuántos sin poder mirar y notas breves.`,
  { label: `clasificar:lote${i + 1}`, phase: 'Clasificar', schema: CLASIF_SCHEMA })))
log(`Clasificados: ${clasif.filter(Boolean).reduce((s, c) => s + c.clasificados, 0)} · sin mirar: ${clasif.filter(Boolean).reduce((s, c) => s + c.sin_mirar, 0)}`)

const ANALISIS_SCHEMA = {
  type: 'object',
  properties: {
    total: { type: 'integer' },
    por_nivel: { type: 'object' },
    hallazgos: { type: 'array', items: { type: 'string' } },
    ola1: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          batch: { type: 'string' }, angulo: { type: 'string' }, nivel: { type: 'string' }, avatar: { type: 'string' },
          cuerpo: { type: 'string' }, ganchos: { type: 'array', items: { type: 'string' } },
          refs_base: { type: 'array', items: { type: 'string' } }, por_que: { type: 'string' },
        },
        required: ['batch', 'angulo', 'nivel', 'cuerpo', 'ganchos', 'refs_base', 'por_que'],
      },
    },
    reservas: { type: 'array', items: { type: 'string' } },
  },
  required: ['total', 'por_nivel', 'hallazgos', 'ola1', 'reservas'],
}

phase('Analizar')
const analisis = await agent(`${PRODUCTO}

TAREA: análisis de competencia y plan de la Ola 1 de Tienda2. Lee ${BASE}\\corpus\\*.jsonl, ${BASE}\\corpus\\tt_funnels.md y ${BASE}\\clasif\\lote_*.jsonl (únelos por "ref"). Método: master-tiendas/skills/tienda-research/references/05-competencia.md §8 y el molde de MyTienda1 en tiendas/prueba-referencia2/research/ads/v2/competencia_v2.md (léelo para copiar estructura y tono).

Reglas de la casa:
- La Ola 1 es SOLO videos unaware y problem_aware. Los BOF (oferta, %, pack) siempre salen arriba en métricas pero van a retargeting: no los pongas en la Ola 1.
- Ganadores DENTRO de cada nivel, agrupados por concepto; mide «ganador» por días activos + duplicados + alcance (UE si hay) y desconfía de piezas recién lanzadas.
- Ola 1 = 4 batches sniper (un ángulo, 1 cuerpo + 3 ganchos) que se puedan CALCAR de piezas ganadoras concretas (refs_base) y recrear con IA (keyframes nano-banana + Grok). Personajes latinos/chilenos. Público Chile, español.
- Marca qué conceptos están saturados (muchas marcas, muchas piezas) y qué huecos hay (nadie lo hace en español/Chile).

Escribe:
- ${BASE}\\competencia_v1.md (informe en español: resumen, por nivel, ganadores por nivel con ref y link share_url/media_url, conceptos saturados, huecos, funnels de Referencia1/Competidor1, plan Ola 1 con 4 batches + reservas, costos de créditos si los reportaron los recolectores).
- ${BASE}\\datos_v1.json (todos los anuncios unidos con su clasificación).
Devuelve el resumen estructurado.`, { label: 'analista', phase: 'Analizar', schema: ANALISIS_SCHEMA, effort: 'high' })

return { recolectores: okR.map(r => ({ clave: r.clave, n: r.refs.length, resumen: r.resumen })), clasificacion: clasif, analisis }
