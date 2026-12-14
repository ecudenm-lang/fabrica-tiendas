# Motor de creativos: del spine al batch

El motor (repo AGENCIA `motor-creativos-dtc`, instalado en `D:\CarpetaAnterior\motor-creativos-dtc`)
convierte el **Spine** de la marca + 2-5 **guiones ganadores del competidor** (+ banco VoC opcional)
en N batches de M anuncios, con un brief de producción por pieza y la tarjeta de ClickUp. Su regla
núcleo: **imitar ganadores probados y re-anclarlos al Spine, con paridad emocional en cada escena.**

El método completo está copiado en [`metodo/`](metodo/):

| doc | para qué |
|---|---|
| [README_motor.md](metodo/README_motor.md), [RUNBOOK.md](metodo/RUNBOOK.md), [HANDOFF.md](metodo/HANDOFF.md) | qué es, cómo se corre end-to-end, decisiones y backlog |
| [SPEC_OPERATIVO_motor_v1.md](metodo/SPEC_OPERATIVO_motor_v1.md) | fases, schemas y criterios de «hecho bien» |
| [INTERFACE_contrato_research.md](metodo/INTERFACE_contrato_research.md) | el contrato de entrada (Spine, scripts ganadores, VoC con ids `EVxxxx`) |
| 01 Bache · 02 Clasificación · 03 Imitación · 04 Brief · 05 Compliance · 06 Roadmap (LEGACY) · 07 Técnicas de guion y hook · 08 Entregable ClickUp · 09 Iteración | el método, uno por archivo |
| [subir-batch-dtc_SKILL.md](metodo/subir-batch-dtc_SKILL.md) + [_SETUP.md](metodo/subir-batch-dtc_SETUP.md) | la skill del repo: bundle → briefs (8 columnas literales + un prompt IA por escena) → ClickUp en `idea` → Drive → coser links |
| [plantillas/INPUT_Spine_plantilla.md](metodo/plantillas/INPUT_Spine_plantilla.md), [bundle.example.json](metodo/plantillas/bundle.example.json) | moldes de entrada y del bundle |

## Cómo se corre desde el plugin

Scripts en [`scripts/motor/`](../scripts/motor/). Diferencia con el repo: `config.json` vive junto a
los scripts y **los datos van a `MOTOR_HOME`** (poner la carpeta de la marca, p. ej.
`D:\FabricaTiendas\tiendas\<slug>\creativos`): ahí se escriben `casos/`, y ahí se buscan `.env` y
`config.local.json`. Los tokens pueden ir en el entorno (`CLICKUP_TOKEN`): `motor_config.get_token`
mira primero `os.environ` y después el `.env`. Requisitos: `pip install -r requirements.txt`
(openpyxl, python-docx).

```
set MOTOR_HOME=D:\FabricaTiendas\tiendas\<slug>\creativos
copy scripts\motor\config.local.example.json %MOTOR_HOME%\config.local.json   (y llenarlo: clickup_list_id, clickup_status=idea, drive_parent_folder_id, producto, spine_path)

# Fase 0 · intake: valida el Spine y congela el snapshot (exit 2 = falta un obligatorio → vuelve a research)
python scripts\motor\intake.py --producto "<Producto>" --spine <SPINE.json|.md con bloque json> --scripts <ganadores.md> [--voc <voc.md>] --spine-version v1 --autor Claude

# Fases 1·2·4 · generación (lo corre Claude con la herramienta Workflow, solo si el usuario la pidió)
Workflow({ scriptPath: 'scripts/motor/wf_motor.js', args: { spinePath, scriptsPath, vocPath, product, adsPerBatch: 3, focos? } })
#   granular: wf_baches.js → wf_imitaciones.js → wf_briefs.js
#   sin Workflow: el mismo contenido se genera a mano o con agentes, respetando los schemas del SPEC

# Persistir el bundle
python scripts\motor\persist.py --bundle %MOTOR_HOME%\casos\<slug>\bundle.json [--docx]

# Fase 3 · ClickUp
python scripts\motor\clickup_upload.py --bundle … --start-num <siguiente libre> --status idea [--dry-run]
#   (o clickup_mcp_bridge.py render/register si la lista solo admite la cuenta del usuario por MCP)
python scripts\motor\drive_prep.py --bundle … --briefs-dir … --start-num N --outdir …   (un Doc por pieza)
#   carpetas y Docs en Drive con el conector de Google Drive
python scripts\motor\clickup_finalize.py --bundle … --config finalize_<n>.json --start-num N
```

Defaults en `config.json`: 5 batches × 3 anuncios, awareness «Problem Aware», mayoría imitación, y
los 5 ángulos base (núcleo, objeción, villano, prueba, cabeza de playa).

## Cómo se usa DE VERDAD (no idealizar)

- El motor corrió end-to-end para **Marca3 canela UK** (BATCH #1-#6: estáticos por formato y video
  Marksman, con `build_briefs_marca3.py`, `gen_mrk_briefs.py`, `finalize_*.py` — ver
  `scripts/motor/ejemplos/`). En **ajo UK** se usó la forma de tarjeta pero con un script propio
  (`clickup_ajo_uk.py`), porque allí 1 batch = 1 ángulo × 4 formatos y la fuente era el hub, no un bundle.
- En **Marca1 y Marca2** (oct-nov) el día a día es otro: el batch nace de una tarjeta del equipo
  (Thomas, en «launch ad», con brief y copy), de una idea del usuario («calca este anuncio») o de
  Estratega (nativos desde su Notion). Claude escribe el copy desde el brief si falta, produce (estáticos
  o `fabrica-videos`), lanza y comenta. El motor queda para **arrancar una marca desde su spine**
  (primera ola de 3-5 batches de ángulos distintos) y para cuando se quiera un brief completo.
- Clasificación del batch: **ganador propio a multiplicar = Iteration** (skill
  `anthropic-skills:perspective-shift`: mismo esqueleto, otro narrador); **referencia de competencia =
  Imitation** (default; metodo/03); **concepto nuevo desde el spine = Ideation** (skill
  `anthropic-skills:breakthrough-ad-generator`).
- Reglas de creativos: no inventarlas. Fuentes en orden: curso Evolve completo
  (`D:\CarpetaAnterior\growth-marca3\redesign\curso_full\`), Playbook SM, Golden Rules & Formatos,
  SOPs de ClickUp, y metodo/04. Formatos de video = los de Evolve (5.8 y 12.8). Catálogo de formatos
  del board gethookd 360723: `D:\CarpetaAnterior\ARCHIVO_HERRAMIENTAS.md`.
- Biblioteca de frameworks (villano, valence emocional, perspective-shift, fascinations, identidad
  reclamada): `D:\Iteracion\documentos\` (docx, fuera del plugin).

## Hipótesis y lectura

Cada batch lleva una **hipótesis falsable escrita ANTES del primer dato**, y el aprendizaje habla del
CLIENTE, no de «ganó porque es video». Cuando dos batches se leen uno contra otro (p. ej. #119 contra
#118, formato vs formato con el mismo ángulo), se anota en la `_nota` del plan y en la tarjeta. La
lectura diaria es de `tienda-operacion`.
