# 03 · Contar el corpus sin inflarlo (corpus canónico y Motor v3.1)

Fuentes: `metodo-research-a-spine.md` FASE 3, `motor-v31/readme-otro-producto.md`, `motor-v31/spec-operativo-v31.md`,
`D:\apify\marca3\README.md` (05-jul), `ARCHIVO_MARCA4_DIARIO.md` §0.054, `ARCHIVO_AJO_CANELA.md`
(«Espina corregida»). Scripts: `scripts/corpus/`, `scripts/motor_v31/`.

## La regla: un texto = un registro

El primer extractor del ajo UK recorría cada JSON en profundidad y sumaba **cada campo de texto**: reportó
**23.235 voces donde había 5.565** (17.842 «voces» de Amazon con 376 reseñas en el archivo). Todos los
porcentajes estuvieron mal durante días, y se cayeron tres conclusiones del spine (el olor como gancho, «F
es hueco libre», la sofisticación). **Comprobación obligatoria antes de citar un %:** contar los registros
de la fuente cruda y compararlos con lo que reporta el extractor. Si no cuadran, el extractor multiplica voces.

## Camino A · `corpus_canonico.py` (método ajo UK)

`python scripts\corpus\corpus_canonico.py` → `raw/_corpus.json` + tabla por corpus y fuente.

- Cada fuente declara **sus** campos y emite un texto por registro (`reviewTitle + reviewDescription`,
  `title + body`, `text`…). Las páginas crawleadas (Trustpilot, HealthUnlocked) se parten en bloques por
  saltos de línea (mínimo 80 caracteres) para no contar una página como una voz ni como mil.
- **Tres corpus que no se mezclan nunca:**
  - `deseo` — quien todavía no compró (Reddit, YouTube, TikTok, foros) → va a hooks y ángulos.
  - `objecion` — quien ya compró (reseñas Amazon, Trustpilot) → va al FAQ, no al hook.
  - `mercado` — anunciantes (Meta Ad Library) → **no es voz de cliente**.
- Dedup exacto por los primeros **220** caracteres (el método dice 160; el script usa 220). Marca
  `uk` (marcador de país) y `largo`.
- Los nombres de archivo de entrada están escritos a mano dentro de `main()` (`amazon_reviews_uk.json`,
  `voc_reddit.json`, `meta_ads_uk_garlic.json`…): por marca se cambian.

Medido así, en el ajo: el olor pesaba **20,9 % en objeción y 5,2 % en deseo** → va al final de la página,
nunca al titular. Esa separación deseo/objeción es lo que más cambia la lectura.

## Camino B · Motor v3.1 (`v31_foundation.py` → `v31_docs.py` → síntesis → `validate_v31.py`)

Estructura de trabajo de la marca (así quedó en Marca3 y Marca4):

```
<marca>/
├─ FASE 0 — <producto> <mercado>.md
├─ config/sources.json            tag → (pool, source_type, actor, inputFile, note)
├─ config/inputs/<tag>.json
├─ raw/<tag>.json                 un dump por fuente, el nombre ES el tag
├─ scripts/v31_foundation.py      (copiado y adaptado al nicho)
└─ v3.1/                          salidas
```

### 1. Adaptar `v31_foundation.py` al nicho (lo único que se edita)

Bloques marcados `# MARCA:`:
- **Pools** (`P_VENTA`, `P_INTEL`, `P_COMP`): venta = idioma de lanzamiento = **único que va a copy**;
  inteligencia = mercado maduro (normalmente US) para mecanismo y arbitraje, **nunca copy directo**;
  competidor = claims y reseñas 1-3 ★ del rival, **peso 0** en el PI de deseo.
- **`SRC`**: `tag → (source_type, pool, plataforma)`. Jerarquía de `source_type` y su peso: `RAW_CONFESSION`
  1,0 · `REVIEW` 1,0 · `CREATOR_CONTENT` 0,25 · `COMPETITOR_CLAIM` 0 · `TEAM_SEED` / `INFERENCE` nunca prueba.
  Un caption de creador con ≥2 marcas de promo (`PROMO`: «link en bio», «código», «envío gratis»…) se
  reclasifica a `COMPETITOR_CLAIM`.
- **`THEMES`**: la taxonomía de clusters del nicho, bilingüe, en bloques: síntomas vividos (los mejores
  hooks), enfermedad/miedo, mecanismo/educación, soluciones probadas/competidores, objeciones (`obj_*`),
  deseos (`deseo_*`), identidad (`identidad_*`). Es una lista de palabras por cluster: **mide la hipótesis
  de quien la escribe** (ver el aviso del método en `04`), así que se escribe leyendo el corpus, no antes.

Para sumar un **pool de país** (Chile sobre un research hecho para México) ver `v31_foundation_cl.py`
(07-sep): agrega `P_CL='venta_CL'`, tags `cl/youtube-comments-CL`, `cl/tiktok-comments-CL`,
`cl/ml-reviews-CL_solo_chile` (y manda el resto de reseñas del catálogo `.cl` al pool MX), y un bloque de
clusters propio del país (sistema de salud, quirófano, comprador familiar).

### 2. Correr

```
python scripts\motor_v31\v31_foundation.py <carpeta_marca> <carpeta_marca>\v3.1
python scripts\motor_v31\v31_docs.py <carpeta_marca>\v3.1
```

`v31_foundation.py` hace: ingesta por tag → descarta textos de menos de 4 palabras → dedup por
`(plataforma, md5 de los primeros 200 caracteres normalizados)` → id estable `EV` + 12 hex → idioma
(`langdetect` si está instalado) → **resonancia** = percentil de engagement dentro de la plataforma →
clusters por léxico (multi-etiqueta en `themes`, el primero en `cluster`) → **PI** por pool.

**Fórmula del PI** (transparente, en `PI_SCORES.csv`): `PI = (0,6 × frecuencia_ponderada_norm + 0,4 ×
resonancia_norm) × penalización`, ambas en log y normalizadas a 100; penalización 0,85 si un solo texto
aporta más del 60 % de la resonancia del cluster (`viral_share > 0,6`).

Salidas en `v3.1/`: `evidence_bank.csv` (el banco citable: `id, platform, source_tag, source_type,
market, lang, engagement, res_pct, rating, is_competitor, cluster, themes, url, text`) · `PI_SCORES.csv`
(doble ranking venta/inteligencia) · `_stats.json` · `_pi.json` · `_bank.json` (6 evidencias ancla por
cluster, solo confesión+reseña). `v31_docs.py` escribe `DATA QUALITY REPORT.md`, `CLUSTER_REPORT.md` y
`DOC 14 — Banco de Evidencia Canónico.md`. **Ojo:** `v31_docs.py` tiene un diccionario `LAB` de etiquetas
legibles por cluster del nicho; se reescribe junto con `THEMES`.

### 3. Gate de calidad

Leer `DATA QUALITY REPORT.md` (PASA / PASA-CON-RESERVAS / FALLA): volumen por plataforma, pool, tipo de
fuente e idioma, % de voz real (Marca3 91 %, Hígado 82,8 %), sesgos y huecos. Si falla, se vuelve a
recolectar; no se sintetiza encima.

### 4. Síntesis citada (la hace Claude, guiada por la spec)

Orden de los documentos (Fases 3-9 de `motor-v31/spec-operativo-v31.md`):

```
14 evidencia → B0 producto / B1 competidores (en paralelo) → 15 Avatar (Core 5 + sub-avatares)
→ 18 Deseos de masa → 20 Dolores + Buyer Psychology → 17 Conciencia × Sofisticación + estrategia
→ 19 UMP / UMS / USP (con gate de sustanciación) → 16 Lenguaje, hooks e identidad
→ RECONCILIATION (contradicciones resueltas) → 00 Master Spine (AL FINAL) → 10 Los 5 ángulos + briefs
```

**Regla madre:** ninguna afirmación entra sin ≥1 cita real con su `EV-ID`; `[CITA]` separado de
`[INFERENCIA]`; las citas que van a copy salen **siempre del pool de venta**; la voz del competidor no ancla
ninguna promesa propia; demografía/TAM solo con evidencia, si no `[SIN EVIDENCIA]`.

### 5. Validar y exportar

```
python scripts\motor_v31\validate_v31.py <carpeta_marca>       → v3.1\VALIDATION REPORT.md
python scripts\motor_v31\md2docx.py <carpeta_con_md>            → un .docx por cada .md (python-docx)
python scripts\motor_v31\build_xlsx.py <carpeta_marca>\v3.1        → CONSOLIDADO .xlsx (openpyxl, 7 pestañas)
```

`validate_v31.py` revisa `DOC *.md` de la carpeta y los `.md` de `v3.1/`: EV-IDs citados que no existen en
el banco (**colgantes**), frases residuales de ejecución del LLM («Now let me…», «Here is the document»),
`TEAM_SEED` usado como prueba y documentos que afirman con evidencia sin citar IDs. Veredicto: APROBADO /
CON OBSERVACIONES / REQUIERE CORRECCIÓN. Marca3 cerró con 138/138 citas resueltas.

`build_xlsx.py` es la versión de Marca3 (lee `_pi.json` y `_stats.json` del v3.1; la de
`motor-research-dtc-master` leía el `theme_ranking.json` del motor v3 y ya no sirve). Sus etiquetas
(`LAB`, `DOCS`) y el nombre del archivo de salida son de Marca3: por marca se reescriben.

## Saturación y parada (Motor v3.1)

Por pool, tras cada lote: Spearman ≥ 0,95 en el top 20 de clusters, < 1 % de clusters nuevos en 2 lotes,
≥ 90 % de casi-duplicados en el lenguaje nuevo, ningún cluster con `viral_share > 0,6`. Con los tres
primeros, el pool está saturado. **Regla dura:** si el pool de venta no satura y no queda presupuesto, se
lanza con **cobertura parcial etiquetada** en el DATA QUALITY REPORT; nunca se cierra en falso.

## Errores conocidos

| error | arreglo |
|---|---|
| contar campos en vez de textos (23.235 vs 5.565) | un texto por registro, campos declarados por fuente |
| mezclar reseñas (post-compra) con foros (pre-compra) en un solo denominador | tres corpus separados |
| un pool en inglés usado como voz de copy | solo el pool de venta va a copy |
| `TEAM_SEED` (las hipótesis del equipo) citado como prueba | el validador lo marca |
| docs v3 con citas `[plataforma·engagement]` sin EV-ID | deuda documentada: migrar a EV-ID |
