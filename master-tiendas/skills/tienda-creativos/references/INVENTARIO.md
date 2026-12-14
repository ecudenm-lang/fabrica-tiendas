# Inventario · tienda-creativos (cosecha 17-nov-2026)

Todo se COPIÓ (los originales siguen sirviendo a marcas vivas y no se tocaron). Rutas relativas a
`skills/tienda-creativos/`. Columna «ids» = constantes escritas a mano que hay que pasar a
`marca.json` (clave de `plantillas/marca.example.json` entre paréntesis). «secreto» = lectura de llave
reemplazada en la copia por variable de entorno.

## Secretos reemplazados (variables de entorno)

| variable | qué es | antes se leía de |
|---|---|---|
| `META_TOKEN` | token de la app GrowthGuide con `ads_management` | `D:\CarpetaAnterior\growth-marca3\secrets\meta-marca3-token.txt` |
| `CLICKUP_TOKEN` | token personal `pk_…` (el de Usuario para Marca2/Marca3) | `D:\CarpetaAnterior\motor-creativos-dtc\.env` (regex) o `motor_config.get_token` |
| `SUPABASE_SERVICE_ROLE` | service role del hub (lectura de `bz_batches`) | `growth-marca3\secrets\supabase-service-role.txt` |
| `KIE_API_KEY` | kie.ai | ya era `process.env` en `kf_gpt25.mjs` |

`scripts/motor/motor_config.py`: `get_token()` mira primero `os.environ` y luego el `.env`; y la raíz de
datos pasó a `MOTOR_HOME` (config.json junto al script). Son los dos únicos cambios de lógica, anotados
en el código. `scripts/motor/env.example` es la plantilla sin valores del repo.

## Método (references/metodo/)

| copiado | origen | para qué |
|---|---|---|
| `README_motor.md`, `RUNBOOK.md`, `HANDOFF.md`, `SPEC_OPERATIVO_motor_v1.md`, `INTERFACE_contrato_research.md`, `casos_README.md` | `D:\CarpetaAnterior\motor-creativos-dtc\` (raíz y `casos\`) | qué es el motor, cómo se corre, decisiones, contrato con research |
| `01_…` a `09_…` (9 docs) | `motor-creativos-dtc\metodo\` (nombres sin «—» ni paréntesis) | el método; el 06 (Excel) es LEGACY |
| `subir-batch-dtc_SKILL.md`, `subir-batch-dtc_SETUP.md` | `motor-creativos-dtc\.claude\skills\subir-batch-dtc\` | la skill del repo (bundle → briefs → ClickUp → Drive) |
| `plantillas/INPUT_Spine_plantilla.md`, `plantillas/bundle.example.json` | `motor-creativos-dtc\plantillas\` | moldes |

## Scripts del motor (scripts/motor/)

| copiado | para qué | ids | secreto |
|---|---|---|---|
| `wf_motor.js`, `wf_baches.js`, `wf_imitaciones.js`, `wf_briefs.js` | generación con Workflow (orquestador y por fase) | — | — |
| `intake.py`, `persist.py`, `motor_config.py`, `md2docx.py`, `build_roadmap.py` (LEGACY), `drive_prep.py` | validar/congelar input, escribir el caso, config, briefs a docx, partir briefs para Drive | — | `motor_config` (ver arriba) |
| `clickup_upload.py`, `clickup_finalize.py`, `clickup_export.py`, `clickup_mcp_bridge.py` | madre + subtareas por REST, coser Drive/brief, texto pegable, puente MCP | lista en `config.local.json` (`clickup.lista`) | vía `get_token` |
| `config.json`, `config.local.example.json`, `env.example`, `requirements.txt` | defaults (5×3, ángulos base), perfil de tienda, plantilla de secretos | — | sin valores |
| `ejemplos/clickup_vp.py`, `ejemplos/clickup_vp_mrk.py` | subir a ClickUp batches ya lanzados (Marca4) desde los JSON de lanzamiento + `bz_batches` | lista `123456789012` (`clickup.lista`), Supabase `bodibguonbtagsvfkhxs` (`hub.supabase`), rutas `D:\apify\marca4\…` | `SUPABASE_SERVICE_ROLE` (los dos), ClickUp por `get_token` |
| `ejemplos/clickup_ajo_uk.py`, `clickup_ajo_finaliza.py`, `clickup_ajo_rebrief.py` | 22 batches ajo UK (1 ángulo × 4 formatos), coser Docs, re-apuntar briefs | lista `123456789012`, rutas | `CLICKUP_TOKEN` (antes `token()` leía el `.env` del repo) |
| `ejemplos/gen_mrk_briefs.py`, `build_briefs_marca3.py`, `finalize_marca3.py`, `finalize_mrk_b6.py` | briefs y finalización de Marca3 canela UK (el único caso end-to-end del motor) | rutas `casos\marca3…`, links de Drive/Docs y listicles UK | `get_token` |

## ClickUp de lanzamiento (scripts/clickup/)

| copiado | origen | para qué | ids | secreto |
|---|---|---|---|---|
| `clickup_lanzado_videos.py` | `D:\apify\marca2\batch_videos_oct\_clickup_lanzado.py` | comentario de lanzamiento + «testeando» (lee `_PLAN_VIDEOS.json`, `_LANZAMIENTO_IDS.json`, `_META_IDS.json`) | texto con cuenta ADC12 y nombres de CBO/landings de Marca2 (`meta.cuenta`, `meta.campanas`, `destinos`) | `CLICKUP_TOKEN` |
| `clickup_lanzado_estaticas.py` | `D:\apify\marca2\batch_rt_oct05\_clickup_lanzado.py` | ídem para estáticas (`_PLAN_RT.json`) | ídem | `CLICKUP_TOKEN` |
| `crea_tarjetas_estaticas.py` | `D:\apify\marca2\batch_rt_oct05\_crea_tarjetas.py` | madre + `E<i>` con la imagen adjunta, estado «launch ad», task_id al plan | lista `123456789012` (`clickup.lista`) | `CLICKUP_TOKEN` |
| `crea_tarjetas_video.py` | `D:\apify\marca2\batch_videos_oct\_crea_tarjetas_224.py` | madre con guion y video adjunto + `V1` | lista `123456789012`, ruta de guiones `D:\videos\VT_GUIONES_PIZARRA_OCT\…`, dict `B` de batches | `CLICKUP_TOKEN` |

## Lanzadores Meta (scripts/meta/)

| copiado | origen | para qué | ids a parametrizar | secreto |
|---|---|---|---|---|
| **`lanza_imagenes.py`** (canónico) | `D:\apify\marca2\batch_estaticas_nov\_lanza_est_nov.py` | estáticas, CBO/destino/página por adset | `ACT` 1234567890123456 (`meta.cuenta`), `PIXEL` 123456789012345 (`meta.pixel`), `PAGINAS` Marca2/Mi Camino/Hombre Sano con sus IG (`meta.pagina_pdp`, `meta.pagina_advertorial`, `meta.instagram`), país CL (`marca.pais`), `START`/`FECHA` (`meta.hora_arranque`), prefijo `marca2_` y `utm_campaign=marca2_b` (`utm.plantilla`) — marcados `# MARCA:` | `META_TOKEN` |
| **`lanza_videos.py`** (canónico) | `D:\apify\marca2\batch_videos_oct\_lanza_videos.py` | videos, con `--sube` y `--recrea` | los mismos que arriba | `META_TOKEN` |
| `cupo.py` | `D:\videos\_cupo.py` | leer el cupo de la Graph API antes de cargar (`--espera`) | cuentas campana1 1234567890123456 y UK-ADC37 123456789012345 (`meta.cuenta`) | `META_TOKEN` |
| `variantes/videos_mx_marca1/_lanza.py` | `D:\apify\marca1\lanzamiento_pizarras\_lanza.py` | videos Marca1 #78-#143 | PANDA 7 123456789012345, píxel 123456789012345, página 123456789012345, país MX | `META_TOKEN` |
| `variantes/estaticas_una_cbo/_lanza_cyber.py`, `_lanza_estaticas_sep.py` | `D:\apify\marca2\batch_cyber_oct\`, `batch_estaticas_sep\` | antecesores del canónico (una CBO/página/destino) | ADC12, píxel, página Marca2 + IG | `META_TOKEN` |
| `variantes/bof_descuento/_lanza.py`, `_lanza_rt.py`, `_lanza_b142.py`, `_edita_799.py` | `D:\apify\marca1\lanzamiento_bofu\` | BOF con `/discount/`, RT de ganadores con mismo creative_id, promo con end_time, cambio de precio en anuncios vivos | PANDA 7, píxel, página Comunidad, campaña RT 123456789012345678 (`meta.campanas.rt`), `BAJADAS` (ruta de Descargas), `GEN` | `META_TOKEN` (`_edita_799.py` lo toma de `_lanza.py`, que importa como módulo) |
| `variantes/bof_descuento/marca4/_lanza_cbo_cl.py`, `_lanza_bof_cl.py` | `D:\apify\marca4\scripts\` | campaña One-CBO nueva con hora desde Graph y cupo vigilado; BOF con VISION10 | campana1 1234567890123456, píxel MARCA3 1234567890123456, página 1234567890123456, campaña 123456789012345678, rutas de assets | `META_TOKEN` |
| `variantes/nativos_estratega/_lanza_nativos.py`, `_arma_plan.py`, `FICHAS.md` | `D:\apify\marca2\nativos_estratega\` | nativos de Estratega (4×3, CBO propia, sus nombres) | ADC12, píxel, página Nosotras 1234567890123456 + IG 12345678901234567 | `META_TOKEN` |
| `variantes/nativos_dlg/_lanza_dlg.py` | `D:\apify\marca1\lanzamiento_nativos_dlg\` | relanzar nativos desde un backup en cuenta nueva (`--ajusta`, `--verifica`) | DLG 123456789012345, píxel, página Comunidad + IG 12345678901234567, `BACKUP` ruta | `META_TOKEN` |
| `variantes/copia_entre_cuentas/_copia_cuenta.py`, `_copia_a_panda5.py`, `_relanza_6am.py`, `_campanas_on_off.py`, `_arranque_6am.py`, `_lanza_dlg_164.py`, `_lanza_dlg_buenfin.py` | `D:\apify\marca1\lanzamiento_panda5\` | copiar campañas activas a otra cuenta, arranques a hora fija, batch suelto copiando adset de referencia, BOF Buen Fin | PANDA 7 / DLG / PANDA 5, campañas y adsets de referencia, top-10 Zombie, página Marca1 123456789012345 + IG 12345678901234567, rutas de piezas y videos | `META_TOKEN` (en `_copia_cuenta.py` y `_copia_a_panda5.py`; los demás lo importan de `_copia_cuenta`) |
| `variantes/multi_cuenta_ar/_lanza_canciones_ar.py`, `_lanza_canciones_madrid.py`, `_lanza_c4_1111.py`, `_lanza_marca2_ar.py` | `D:\apify\marca2\argentina\lanzamiento_videos\`, `lanzamiento\` | misma tanda en varias cuentas; primera ola AR | PANDA 4, MADRID 4/2, CUENTA 4, píxel AR 1234567890123456, página 1234567890123456 | `META_TOKEN` |
| `variantes/campana_nueva/_lanza_presale.py`, `lanza_one_cbo_ajo_uk.py` | `D:\apify\marca2\presale\`, `D:\videos\` | campaña nueva desde cero | ADC12 / UK-ADC37 123456789012345, píxeles, páginas | `META_TOKEN` |

## Estáticos (scripts/estaticos/ y references/estaticos/)

| copiado | origen | para qué | ids / rutas | secreto |
|---|---|---|---|---|
| `pizarra/_arma_piz.py`, `_piz_tomas.json`, `kf_gpt25.mjs` | `D:\videos\VP_PIZ\` | pizarras 17.1/A con GPT Image 2.5 en kie | ruta del frasco `D:/apify/marca4/assets/mockup_mx/MX_frasco.png` (`producto.envase_ref`) | `KIE_API_KEY` (ya era env) |
| `pizarra/_hf_pizarra_C_v4.py` | `D:\videos\` | molde original de la pizarra (ajo UK), con su porqué | rutas de salida; hace `sys.path.insert(0, 'D:/videos')` para importar `_ensambla`/`_pouch_block`: desde el plugin correrlo con `PYTHONPATH=scripts/estaticos/comun` | Higgsfield CLI (login local, sin llave en el script) |
| `comun/_arregla_pouch.py`, `_bloques_ajo.json`, `_ensambla.py`, `_pouch_block.py` | `D:\videos\` | arreglar envase editando; bloques inmutables de prompt; bloque de pouch reforzado + runner Higgsfield de 8 hilos | pouch y deletreos del ajo UK (`producto.texto_envase`), `POUCH_ID` = id de media del pouch en Higgsfield (`producto.envase_ref`), ruta del CLI por `HOME` | Higgsfield CLI |
| `nativos/genera_nativos.py`, `nativos/nativos_v2.py` | `D:\apify\marca1\nativos\` | fotos N/C/D por sub-avatar; copies de nativos | ruta del CLI `C:\Users\<usuario>\AppData\Roaming\npm\higgsfield.cmd` | Higgsfield CLI |
| `bof/_SPEC_BOFU_VT.json`, `bof/_prompts.py`, `bof/_799.py`, `bof/_arma_artifact.py` | `D:\apify\marca1\bofu\` (y `gen\_prompts.py`) | spec BOF, requests Higgsfield, edición de precios, página de revisión | oferta y bolsa de Marca1 (`oferta`, `producto`); `_799.py` importa `_kf` desde `D:\videos\VT_CALCO_GOTA_MX` (usar el `kf.py` de `fabrica-videos`); `_prompts.py` necesita `_hf_media.json` (ids de media de Higgsfield, estado, no copiado) | — |
| `references/estaticos/GUIA_Native_Statics_Machine.md`, `GUIA_FOTOS_NATIVOS.md`, `HALLAZGOS_NATIVOS.md`, `BANCO_NATIVOS.md`, `BOF_VP_a_Marca1.md` | `D:\apify\marca1\nativos\`, `bofu\_VP_BOF_A_MARCA1.md` | guías y banco de nativos; lectura BOF | rutas a imágenes locales que no se copiaron | — |

## Documentación nueva (escrita en esta cosecha)

`references/lanzamiento-meta.md`, `variantes-lanzador.md`, `reglas-meta.md`, `clickup.md`,
`motor-creativos.md`, `estaticos.md`, `plantillas/_PLAN_imagenes.example.json`,
`plantillas/_PLAN_videos.example.json`, este inventario.

## NO copiado (y por qué)

| qué | por qué |
|---|---|
| `motor-creativos-dtc\.env`, `config.local.json`, `C:\Users\<usuario>\.claude.json`, `growth-marca3\secrets\*` | secretos |
| `bofu\gen\_put_f.py` | contiene URLs firmadas de S3 con session token de Higgsfield |
| `_LANZAMIENTO_IDS*.json`, `_META_IDS*.json`, `_HASHES.json`, `_IDS_*.json`, `_CARDS.json`, `_cards\`, `_clickup_*_ids.json`, `_PREVIEWS*.txt`, `_FUENTE_*.json`, `_ZOMBIE_IDS.json`, `_hf_media.json`, `_requests.json`, `_results.json`, `_VERIFICACION.json` | estado de lanzamientos/generaciones de una marca (ids vivos), no plantilla |
| `_PLAN*.json` reales de Marca2/Marca1 (y sus `_antes_*`/`.bak`) | son el estado e historia de cada marca; en su lugar van las plantillas `_PLAN_*.example.json`. Para ver uno real: `D:\apify\marca2\batch_videos_oct\_PLAN_VIDEOS.json`, `D:\apify\marca1\lanzamiento_pizarras\_PLAN.json` |
| `motor-creativos-dtc\casos\*` | datos de cliente (Spine, briefs, bundles), gitignored en el repo |
| `motor-creativos-dtc\skills\master-spine\` | es el contrato del Spine (research) → skill `tienda-research` |
| `_lanza_antes_*.py`, `_clickup_lanzado.bak_*.py`, `batch130\_lanza_marca2*.py` (v1-v3), `batch_rt_oct05\_lanza_rt.py` (idéntico a `_lanza_cyber.py` salvo el plan), `_lanza_dlg_153/156/158.py` (mismo método que `_164`), `lanzamiento_videos\_lanza_videos_ar.py` (base reemplazada por `_lanza_canciones_ar.py`), `_arranque_dlg.py` (subconjunto de `_arranque_6am.py`), `_crea_tarjeta_219.py` (variante de `_224`) | versiones anteriores o redundantes |
| Marca4 `_lanza_cbo_cl2.py`, `_lanza_batch14.py`, `_lanza_piz.py`, `_lanza_mrk.py`, `_lanza_cbo_mx.py` | misma receta que `_lanza_cbo_cl.py`; quedan en `D:\apify\marca4\scripts\` como consulta |
| `zombie\_pasa_zombie.py`, `_baja_bid.py`, `nativos_estratega\_pasa_zombie.py`, `_separa_genero_c4.py`, `_cbo_canciones_ar.py` | operación diaria → skill `tienda-operacion` |
| `batch_videos_oct\_transcribe.py`, `kf.py`/`grok_*`/montaje | video → skill `fabrica-videos` |
| `nativos\build_*.py`, `contenido_adv_v2.py`, `fix_*.py`, `sube_*.py`, `METODO_FOTOS_REALISTAS.md`, `_galeria_codex.py`, `_arregla_envase.py` | advertoriales, PDP, galería y fotos de tienda → skill `tienda-contenido` |
| `nativos\crea_campana*.py`, `sube_fotos_meta.py`, `build_plan_lanzamiento.py` (ago, ajo UK) | lanzadores viejos del ajo UK reemplazados por la familia actual; quedan como consulta |
| `D:\videos\sube_C_v3.py` (subidor ajo UK citado en ARCHIVO_AJO_UK) | no revisado en esta cosecha: POR CONFIRMAR si aporta algo distinto de `lanza_one_cbo_ajo_uk.py` |
| `D:\Iteracion\documentos\` (frameworks de estrategia creativa, .docx) | fuera del alcance (docx); citados en `motor-creativos.md` |
| imágenes, videos, zips, hojas de contacto, logs, `__pycache__` | regla del plugin: solo código y docs |
