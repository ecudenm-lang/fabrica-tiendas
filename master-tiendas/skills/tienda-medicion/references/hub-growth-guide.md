# El hub · Growth Guide Evolve (instancia `bz_*`)

El hub es un dashboard de anuncios de Meta con las reglas de la formación EVOLVE (4 etiquetas,
batches, hit rate, semáforo, bitácora, CRO, research). Vive en un proyecto Supabase con tablas
`bz_*`, se llena con la edge `bz-sync` y se mira en un HTML estático publicado en Vercel.

Hoy (17-nov-2026) el hub es de **Marca1 en PANDA 7**. Antes fue de canela (campana1), del ajo UK
(UK-ADC37) y de Marca4 CL: nada se borró, se archivó. Hay **dos formas** de medir una marca:

| caso | qué se usa | doc |
|---|---|---|
| la marca entra al hub común (misma base `bz_*`, mismo dashboard) | este documento, §4 «Alta de una cuenta o marca» | aquí |
| la marca tiene su propia Growth Guide (base, dashboard y cron propios, como Marca2) | el kit `scripts/growth-guide-kit/` | `growth-guide-kit.md` |

Regla para elegir: **marca nueva de verdad → kit** (una base por marca, nada compartido, RLS
cerrado). **Otra cuenta o país de una marca que ya está en el hub → fila en `bz_cuentas`.**

---

## 1. Piezas y dónde están

| pieza | en el plugin | original |
|---|---|---|
| edge `bz-sync` (Deno) | `scripts/hub-bz/edge/bz-sync/index.ts` | `D:\CarpetaAnterior\growth-marca3\edge\bz-sync\index.ts` |
| deploy del edge desde disco | `scripts/hub-bz/herramientas/_deploy_edge.py` | `growth-marca3\vp\_deploy_edge.py` |
| SQL por la Management API | `scripts/hub-bz/herramientas/_pg.py` (`python _pg.py bz "<sql>"` o `-f archivo.sql`) | `growth-marca2\scripts\_pg.py` |
| DDL vivo del hub (28-sep) | `scripts/hub-bz/sql/ddl_bz_vivo_2026-09-28.sql` (tablas, índices, RLS, funciones, vistas, triggers, grants) | `growth-marca2\_bz_ref\ddl_bz.sql`, volcado con `_dump_bz.py` |
| SQL original del white-label (16-jul) | `scripts/hub-bz/sql/01-schema.sql`, `02-vistas.sql`, `03-permisos.sql` | `growth-marca3\build\` |
| dashboard | `scripts/hub-bz/web/dashboard.plantilla.html` (`__PW__`, `__SUPABASE_ANON_KEY__`) | `growth-marca3\build\dashboard-marca3.html` |
| publicar el dashboard | `scripts/hub-bz/deploy.sh` | `growth-marca3\deploy.sh` |
| sync local / backfill largo | `scripts/hub-bz/herramientas/sync_meta.py` | `growth-marca3\sync_meta.py` |
| BEP por mercado | `scripts/hub-bz/herramientas/calc_bep.py` | `growth-marca3\calc_bep.py` |
| ficha de números (M, kill día 3) | `scripts/hub-bz/herramientas/ficha_numeros_uk.py` | `growth-marca3\ficha_numeros_uk.py` |
| sembrar batches/anuncios a mano | `scripts/hub-bz/herramientas/_registra_vp4.py` | `growth-marca3\vp\_registra_vp4.py` |
| cargar research al hub | `scripts/hub-bz/herramientas/parse_research.py` | `growth-marca3\parse_research.py` |
| volcar el DDL (solo lectura) | `scripts/hub-bz/herramientas/_dump_bz.py` | `growth-marca2\scripts\_dump_bz.py` |
| config del white-label (histórico) | `scripts/hub-bz/marca.config.plantilla.json` | `growth-marca3\marca.config.json` |

Diseño y specs del rediseño Evolve (no copiados, son docs largos): `D:\CarpetaAnterior\growth-marca3\redesign\`
(`BLUEPRINT.md`, `spec_M1_M12…`, `spec_M9_M11_M13_operacion.md`, `curso_full\` = las 244 lecciones).

## 2. Cómo funciona

- **Base:** Supabase `bodibguonbtagsvfkhxs` (MARCA: `hub.supabase`). Tablas clave:
  `bz_ad_perf` (anuncio × día), `bz_creative_registry` (ficha por anuncio: producto, nivel,
  batch, destino, preview, `archivado`), `bz_batches`, `bz_campaign_daily`, `bz_ad_demo`
  (edad/sexo/región/país), `bz_kpi_config` (ficha KPI por producto), `bz_cuentas`, `bz_status`
  (`reset_date`, `last_sync`, `last_error`…), `bz_secrets` (`meta_token`, `sync_secret`,
  `service_role`, y los del contador), `bz_research_*`, `bz_landings`, `bz_tests`, `bz_learnings`.
  Vistas que lee el dashboard: `bz_ads_daily`, `bz_growth_guide`, `bz_adsets`, `bz_gg_v2`,
  `bz_hit_rate_v2`, `bz_semaforo_adsets`, `bz_alertas`.
- **Edge `bz-sync` v22** (desplegada el 07-oct-2026; **verificado el 17-nov con
  `get_edge_function`: el contenido desplegado es idéntico al `index.ts` copiado**). Por cada
  cuenta de `bz_cuentas` con `activa = true` lee insights por anuncio y por día (ventana 7d_click
  + 1d_view), hace upsert en `bz_ad_perf` y `bz_creative_registry`, snapshot de campañas
  (gasto + presupuesto), demografía, y crea sola la ficha mínima de cada batch (`metodo =
  'sin_definir'`, `angulo = '(sin definir)'`, `fecha_lanzamiento` = primer día con gasto).
  Piso de la ventana: `bz_status.reset_date`. `body.account` fuerza una sola cuenta;
  `{"since","until"}` = backfill; `{"days": N}` = incremental (1-14); `{"set_token": "EAA…"}`
  guarda el token de Meta en `bz_secrets.meta_token`.
- **Producto de cada fila:** `prodDe()`. Para **PANDA 7** (constante `PANDA7`) el producto sale
  del **país al final del nombre de la campaña** (`ONE CBO | MX` → `Marca1MX`; `| CL`,
  `| USA`, `| ESP`, `| PR`, `| ALL`; sin país = MX). Para cualquier otra cuenta, por los
  `match` de `PRODS` (texto en el nombre de campaña).
- **Batch:** `batchDe()` lee «BATCH #NN», «BATCH CL N», «Batch#NN» o el adset-anuncio de la Zombie
  «VT_B58-…». La ficha es única por **(cuenta, producto, número)**.
- **Nivel de conciencia:** prefijo del anuncio (`U`, `PR`, `SO`, `AN`) o palabras en adset/anuncio
  («Problem Aware», «Most Aware»…). Lo escrito a mano en `producto` y `nivel_conciencia` **no se pisa**
  (desde v19 el calculado null cae al valor previo).
- **Embudo:** `link_clicks`, `landing_page_views`, `content_views`, `adds_to_cart` guardan **0 por
  defecto** (la fila existe solo si entregó: ausencia = cero real). Las métricas de video quedan
  **NULL a propósito** en estáticos.
- **Cron:** job `bz-sync-cloud` (jobid 3), `7 * * * *` (minuto 7 de cada hora), `{"days": 8}`.
  El secreto del cron se lee de `bz_secrets` dentro del propio SQL (nunca va escrito en el job).
  En la misma base corre `conta-sync` al minuto 23 (ver `contador.md`).
- **Dashboard:** HTML único, lee Supabase directo con la llave anon (`var SB_URL`, `var SB_KEY`).
  La clave `var PW` es **cosmética** (está en el JS); lo que protege es RLS. Publicado en
  `https://ejemplo.com` (proyecto Vercel `vercel-deploy`, scope `trueprofit`).
  Clave actual en `CLAUDE.md` §4 (no se copia aquí).

## 3. Comandos

```bash
# variables (nunca en archivos del plugin)
export SUPABASE_ACCESS_TOKEN=sbp_...        # Management API (deploy del edge, SQL)
export SUPABASE_SERVICE_ROLE_KEY=eyJ...     # REST con permisos (registra, sync local)
export META_TOKEN=EAA...                    # solo para scripts locales; el edge lo lee de bz_secrets
export VERCEL_TOKEN=...                     # deploy.sh

python scripts/hub-bz/herramientas/_deploy_edge.py           # despliega index.ts DESDE DISCO
python scripts/hub-bz/herramientas/_pg.py bz "select * from bz_status"
bash   scripts/hub-bz/deploy.sh                              # sube el dashboard (antes: reemplazar __PW__ y __SUPABASE_ANON_KEY__)
python -u scripts/hub-bz/herramientas/sync_meta.py --desde 2026-10-01 --hasta 2026-10-07   # backfill local
```

Sincronizar a demanda: botón «⇄ Sincronizar Meta» del dashboard, o POST al edge con el header
`x-sync-secret` (valor en `bz_secrets.sync_secret`). **Ojo:** en el hub el botón lleva el secreto
escrito en el JS (en la plantilla quedó `__SYNC_SECRET__`); para una instalación nueva usar el patrón
del kit (RPC `*_sincronizar()` que llama al edge desde la base). Ver aviso en `INVENTARIO.md`.

Antes de publicar la plantilla hay que reemplazar `__PW__`, `__SUPABASE_ANON_KEY__` y `__SYNC_SECRET__`
en una copia de trabajo (nunca en el plugin).

## 4. Alta de una cuenta o marca en el hub (receta)

Probada el 07-oct-2026 al pasar el hub a Marca1 (PANDA 7) y antes con UK-ADC37 (25-ago) y
Marca4 (02-sep). Orden:

1. **Pausar el cron** si viene una carga grande: `select cron.alter_job(3, active := false);`
   (el cupo de la app de Meta es `60 + 400 × anuncios activos` por hora por app × cuenta; el hub,
   Marca1 y los lanzadores de Marca2 **comparten la app GrowthGuide**).
2. **Token:** que el token de `bz_secrets.meta_token` vea la cuenta (`GET /act_<id>?fields=name`).
   Si está caído (error 190), renovarlo con `{"set_token": "<nuevo>"}` al edge.
3. **Fila en `bz_cuentas`:**
   ```sql
   insert into bz_cuentas(account_id, nombre, moneda, zona, negocio, activa, es_default, nota)
   values ('<act sin act_>', '<nombre>', 'USD', 'America/Mexico_City', '<BM>', true, true, '<fecha y por qué>')
   on conflict (account_id) do update set activa = excluded.activa, es_default = excluded.es_default;
   update bz_cuentas set es_default = false where account_id <> '<act>';   -- si pasa a ser la default
   ```
   Para sacar una cuenta del sync: `activa = false` (no se borra).
4. **Producto por cuenta.** Si la cuenta es PANDA 7, el país del nombre de campaña ya resuelve.
   **Si es otra cuenta, hay que tocar el edge**: añadir su id a la lógica de `prodDe()` (o un
   `match` en `PRODS`) y desplegar con `_deploy_edge.py`. Sin eso las filas entran con
   `product = NULL` y no las ve ni el motor de 4 etiquetas ni el semáforo.
   **OJO (abierto al 17-nov):** DLG - MX `123456789012345` está pendiente de alta y `prodDe()`
   solo aplica la regla del país a `PANDA7`: al dar de alta DLG hay que extender esa condición.
5. **Reset y archivo** (si el hub cambia de frente y se quiere «empezar de 0»):
   `update bz_status set value = 'AAAA-MM-DD' where key = 'reset_date';` y marcar lo viejo
   `archivado = true` en `bz_creative_registry` (y `estado = 'cerrada'` en sus `bz_batches`).
   Nada se borra; se ve con «🗄 Todas» / la vista de archivo.
6. **Ficha KPI con COGS** en `bz_kpi_config` (una por producto: `precio`, `costo_producto`,
   `envio_pagado`, `margen_bruto`, `breakeven_roas`, `scaling_roas`, `roas_objetivo`, `cpa_target`,
   `aov`, `moneda`, `notas`). **Sin COGS el dashboard usa BEP 1,0.** Cómo calcular: `trueprofit-y-cogs.md`.
   Si el producto tiene BEP fijo, también va en `PRODS[].bep` del edge.
7. **Primera carga:** POST al edge con `{"since": "<reset>", "until": "<hoy>"}` (o `sync_meta.py`
   por tramos; el edge corta a ~150 s). Verificar: **gasto del hub = gasto de Meta al centavo** en
   el mismo rango (el 07-oct: 565 filas, 115 anuncios, 39 batches, $3.616,79 = Meta exacto).
8. **Dashboard:** si cambia la marca visible, ajustar título, dominio de las landings, producto
   default y `var PW` en el HTML; publicar con `deploy.sh`. Validar el JS antes:
   extraer el `<script>` y `node --check`.
9. **Reactivar el cron:** `select cron.alter_job(3, active := true);`.
10. Anotar en `marca.json`: `hub.supabase`, `hub.producto_hub` (ej. `Marca1MX`), cuenta.

## 5. Trampas que ya mordieron

- **`deploy_edge_function` del MCP REEMPLAZA el archivo entero.** Mandar un placeholder dejó
  `bz-sync` roto (25-ago). Se despliega SIEMPRE con `_deploy_edge.py` leyendo `index.ts` de disco,
  y se comprueba **ejecutándolo**, no mirando que diga ACTIVE.
- **Management API detrás de Cloudflare: 403 «error code: 1010» sin User-Agent.** Los scripts
  mandan `User-Agent: curl/8.4.0`.
- **El edge solo da de alta anuncios que ya tienen métricas** (recorre insights, no la estructura).
  Recién lanzado = invisible hasta que gaste; si hace falta antes, sembrar con `_registra_vp4.py`
  (copy y ids salen de los MISMOS JSON que crearon los anuncios, no se retranscribe).
- **El upsert manda el objeto entero:** un campo calculado null borraba lo escrito a mano (arreglado
  en v19 con `PREV`). Cualquier campo nuevo del registro debe seguir el mismo patrón.
- **Filtrar por cuenta en CADA fuente**: `bz_ads_daily`, `bz_growth_guide`, `bz_adsets`,
  `bz_batches`. Las vistas con CTE largo se renombran a `*_base` y se envuelven (no se reescriben).
  Columnas nuevas de vista **al final** (`create or replace` no deja insertar en medio).
- **«No hay dato» ≠ «cero»:** LP→PDP pinta 0 en rojo cuando hay clics y no hay llegadas, guion cuando no hay clics.
- **Supabase-js sin `.range()` trae máximo 1000 filas** (aprendido en Marca2; el dashboard pagina).
- **% de gasto del motor de 4 etiquetas:** anuncio contra SU adset, adset contra SU campaña (umbral 0,67).
- **Cron cada 5 min se comía el cupo de la app** (10-sep): quedó cada hora. Con la app al tope
  `(#4)`, leer por el MCP `meta-ads-local`.
- **Token Meta caído = hub congelado sin aviso visible** (pasó del 15-sep al 07-oct). Revisar
  `bz_status.last_error` y la fecha de vencimiento.
- La DDL del 28-sep no trae los cambios del 07-oct que se hicieron por SQL directo (fichas
  `Marca1MX/CL`, archivado del 07-oct, y el CHECK de `bz_batches.metodo` que admite
  `'sin_definir'`, sin el cual el edge v22 no puede crear fichas de batch). Verificado en vivo el
  17-nov y guardado en `scripts/hub-bz/sql/04-parche-2026-10-07.sql`: correrlo DESPUÉS de la DDL
  si se recrea el hub. Antes de recrear de cero, volcar otra vez con `_dump_bz.py`.

## 6. Qué mirar cada día en el hub

Pestaña ⚡ Evolve (etiquetas y hit rate), 🎯 Operar (semáforo, decisiones del día, informe por
anuncio, demografía), 🖥️ CRO (landings, LP→PDP). La lectura y las decisiones se hacen con
`tienda-operacion`.
