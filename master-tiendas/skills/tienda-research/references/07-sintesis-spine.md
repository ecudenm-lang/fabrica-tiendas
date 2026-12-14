# 07 · Síntesis: del dato al Master Spine (y la compuerta)

Fuentes: `metodo-research-a-spine.md` FASES 8-9, manual de research Agencia (16-nov), skill `master-spine`
del motor de creativos (`D:\CarpetaAnterior\motor-creativos-dtc\skills\master-spine\SKILL.md`, 10-ago),
`motor-v31/spec-operativo-v31.md`, `ARCHIVO_AJO_CANELA.md` (spine v3 y final, 20-21 ago). Ejemplos
terminados en `ejemplos/`. Scripts: `scripts/spine/`.

## 0. Antes de escribir: verificar el producto EN VIVO (FASE 8)

Descargar la página de producto y leer lo que afirma **hoy** (no lo que dice la memoria): ingrediente,
proceso, dosis/uso, número de estudios, **garantía con sus condiciones exactas**, envío, número de reseñas,
precio, SKU. Buscar **contradicciones**: claims del copy que la página no respalda (claims huérfanos),
la misma promesa contada distinto entre puente y PDP, datos nuevos, urgencia/descuentos que mete el tema.
Ejemplo real: la página del ajo decía garantía de 60 días y en el FAQ 45 (FASE 0, 14-ago). Cada estadística
se verifica **hasta la fuente original**; sin fuente, no se usa (vale doble para lo que diga una IA).

## 1. Las ocho capas, en este orden (obligatorio)

```
1 Producto      2 Core research   3 Avatares       4 Objeciones y FAQs
5 Ad copy       6 Phrase bank     7 Visual ideas   8 Competidores
```

«Si empiezas por los avatares, inventas gente; si empiezas por el copy, escribes lo que a ti te suena bien.»
Más una sección que casi nadie tiene: **desventajas competitivas** (por dónde te van a atacar, escrito para
contestarlo dentro del anuncio).

Cómo quedó en la práctica el del ajo UK (`ejemplos/MASTER_SPINE_ajo_uk_2026-08-20.md`, 11 partes): Producto
(verdades verificadas en vivo, promesa temporal, desventajas) · Deseo (escalera del «¿por qué?», dónde NO
está) · Awareness y sofisticación (mensajes quemados) · Avatares (core, capas medidas, fichas) · Creencias
(capa 1 de la enfermedad, capa 2 del producto) · Mecanismo y autoridad · Objeciones y razones de compra ·
Competencia y posición · Oferta y urgencia · Banco de frases · Reglas de ejecución (mapa capa → página,
reglas del batch, tests por pieza, huecos declarados).

En el Motor v3.1 el mismo contenido sale en documentos: DOC 15 avatar, 16 lenguaje/hooks, 17 conciencia ×
sofisticación, 18 deseos, 19 UMP/UMS/USP, 20 dolores y psicología, 10 los 5 ángulos, y el **DOC 00** al final
(ejemplo: `ejemplos/DOC00_master_spine_marca4_CL_2026-09-07.md`, Chile comparado con México).

## 2. Campos obligatorios (sin ellos no se puede escribir un brief)

| campo | formato |
|---|---|
| Awareness | `NIVEL: [x] — porque [evidencia del research]` |
| Sofisticación | `NIVEL: [1-5] — porque [evidencia]` + la jugada (1 claim directo · 2 agrandar · 3 mecanismo nuevo · 4 agrandar el mecanismo · 5 identificación) |
| Deseo core | empieza con «quiere…», bajado por la escalera del «¿por qué?» hasta uno de los 6 instintos (salud, estatus, sexo, comodidad, control, pertenencia) |
| Sub-avatar | deseo heredado **+ al menos una capa** del Core 5 (deseos, experiencias, emociones, comportamientos, demografía AL FINAL). Por comportamiento, no por edad |
| Mecanismo | 4 campos: qué es · qué hace explicado para un niño de 12 años · **¿lo usa un competidor? (sí/no + evidencia)** · cómo iría en un titular |
| Autoridad | nivel (1/2/3) + tipo + **la frase exacta** |
| Creencia | «está segura de que ___» + origen + APOYAR / ROMPER |
| Objeción | textual + «¿cómo hacemos para ___?» + solución o `pendiente` |
| Mensajes quemados | las frases que ya dicen los competidores, con su % |

Filtros que decantan lo demás:
- **Mecanismo nuevo**: si está en los anuncios activos de dos o más competidores, es el estándar → se
  amplifica (ajo UK: «las 7 puertas», `ARCHIVO_AJO_CANELA.md`).
- **Prueba de contraste**: un titular para el sub-avatar A y otro para B con el mismo producto. Si no cambia,
  no son dos sub-avatares.
- **Tres etiquetas para todo dato**: verificado / hipótesis / falta. Una suposición sin marcar se vuelve un
  hecho falso en tres semanas.
- **Declarar los huecos**: un hueco escrito es información; tapado con una suposición es una bomba.
- **Chequeo de creencias**: un ángulo que contradice una creencia APOYAR se descarta o reescribe.
- Concepto ≠ ángulo (el concepto mira al producto; el ángulo, a la persona). Regla de 1: un avatar, un deseo,
  un mensaje por anuncio, y la misma idea en la landing.

**Test de aceptación:** «¿alguien más puede escribir tres ideas de anuncio leyendo esto, sin preguntarte
nada?». Si no, el spine no está terminado.

## 3. Las dos formas del mismo veredicto

1. **`SPINE.md`** (o `00 — Master Spine.md`): narrativo, para leer y decidir. Incluye la **nota de acceso
   honesta** (cobertura por canal, % del corpus con marcador de país, lo NO minado y por qué).
2. **`spine.json`**: el contrato estructurado que consume el motor de creativos. Esquema en
   `scripts/spine/spine.schema.json`, esqueleto en `scripts/spine/spine.template.json`. Campos:
   `producto, spine_version, target_market{lang,country}, avatar_nucleo, deseo_masivo_1 ("Quiero…"),
   emocion_troncal, mecanismo{tipo UMP|UMS|USP, nombre, explicacion, lexico_prohibido[]}, villano, prueba[],
   objecion_raiz, awareness, compliance{...}, _faltantes[]`.
   Colapsos deterministas (de la skill `master-spine`): mecanismo = el que **lidera** según la sofisticación
   (3-4 → UMP); awareness = el nivel dominante y, si dos quedan a ≤10 puntos, **el menor**; un solo
   `avatar_nucleo` (los sub-avatares van al `.md`); nada se inventa: lo que no tiene sustento va `null` y a
   `_faltantes` (y el handoff a creativos queda bloqueado).
   `compliance` se llena como **contexto** (regla de la casa: lo maneja el usuario), no como filtro.
3. **`ANGULOS.json`** (contrato del plugin, lo leen `tienda-contenido` y `tienda-creativos`). No existía como
   archivo en las marcas: se armaba a mano desde el DOC 10 o la parte de ángulos del spine. Forma propuesta
   (POR CONFIRMAR con el usuario):
   ```json
   [{"id": "C1", "sub_avatar": "C · miedo a lo que hace donde no se ve", "deseo": "quiere…",
     "creencia": "está segura de que…", "awareness": "Problem Aware", "hook_semilla": "…",
     "cita_respaldo": {"texto": "…", "canal": "reddit", "link": "…", "fecha": "…"},
     "destino_sugerido": "advertorial | pdp | listicle", "estado": "hipótesis"}]
   ```

## 4. ✋ Compuerta

El spine se muestra en un **artifact** (página) y se espera el OK del usuario. Sin spine aprobado no se
escribe copy ni se gastan créditos de imagen. Así se hizo en el ajo UK (artifact HTML con clases `part,
deck, box, chip, stat, tbl, q, why, field`) y en canela UK (Master Spine v4.1 → v4.3 como artifact).

Como el HTML del artifact vivía en el scratchpad (temporal), se pasa a texto en disco:
```
python scripts\spine\spine_a_md.py <spine.html> <SPINE.md>
```
`spine_a_md.py` conoce las clases de ESA plantilla; si el spine se rehace con otra, hay que revisarlo.

## 5. Después del OK

- El spine es **vivo**: cada aprendizaje de un test lo actualiza y los batches nuevos salen de la versión
  actual (versionar `spine_version`).
- En las marcas con hub (Growth Guide), el spine se cargaba a las tablas de research
  (`bz_research_*`, `bz_spine_notas`) para ver avatares, ángulos y citas junto al rendimiento: eso es de la
  skill `tienda-medicion`.
- Con el spine aprobado se puede correr el **fit de ganadores** de la competencia (`05`, §6) para elegir
  qué calcar en la fase 6.

## 6. Los prompts del motor (pilar 1) — dónde están

La primera tarea del manual es correr **seis prompts** antes de mirar datos (salen hipótesis, no verdades):
1 Investigación integral del mercado (EAM Comprehensive Market Research) · 2 Sofisticación del mercado ·
3 Avatar core y sub-avatares (Evolve Avatar Training + Multiple $100k Avatar) · 4 Mapa de deseos (Desire
Overview + Identifying Mass Desires) · 5 Psicología del comprador (Buyer Psychology Analyzer) · 6 Extracción de
identidad. **Están en `references/prompts-motor/`** (convertidos a `.md` el 17-nov-2026 desde
`D:\apify\motor-research-dtc-master\`, donde los formatos venían cruzados: el «2) .docx» era texto y el
«7) .txt» era un PDF). El «Buyer Psychology Analyzer» no estaba entre esos archivos: si aparece, va como
`5b-psicologia-del-comprador.md`. Se corren en orden, rellenando los datos de `FASE0.md`, y lo que sale
son HIPÓTESIS para contrastar con el corpus.
