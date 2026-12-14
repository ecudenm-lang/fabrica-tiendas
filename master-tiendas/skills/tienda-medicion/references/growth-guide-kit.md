# Growth Guide propia para una marca nueva (el kit)

**Es el camino por defecto para una marca nueva.** El kit instala una Growth Guide completa
(mismo motor Evolve que el hub, portado desde su DDL vivo) en un Supabase y un Vercel **propios**
de la marca. Nada compartido: ni base, ni tablas, ni claves, ni cron. Prefijo de tablas `gg_*`.

- Kit en el plugin: `scripts/growth-guide-kit/` (copia de `D:\CarpetaAnterior\growth-marca2\_kit\growth-guide\`, 20-oct-2026).
- Orden de trabajo paso a paso para Claude: **`scripts/growth-guide-kit/INSTALAR.md`** (leerlo
  entero; es el procedimiento probado). Este documento resume y añade lo aprendido en Marca2.
- Armador del kit desde el código vivo de Marca2: `scripts/growth-guide-kit/_arma_kit_desde_marca2.py`
  (original `growth-marca2\scripts\_arma_kit.py [--zip]`). Si cambia la Growth Guide de Marca2, se
  vuelve a armar el kit. Se niega a terminar si queda un id o una clave nuestra.

Instancia de referencia: **Growth Guide Marca2 Chile** (`https://ejemplo.com`,
Supabase `lsdeiygbpyrbsiujkpzq`, tablas `vt_*`, edge `vt-sync`, cuenta ADC12). Su manual:
`D:\CarpetaAnterior\growth-marca2\LEEME.md` (no copiado: es diario de esa instancia).

## Entra (de `marca.json` y de la persona)

| dato | de dónde | clave `marca.json` |
|---|---|---|
| cuenta publicitaria (sin `act_`), moneda, zona | Ads Manager → configuración | `meta.cuenta`, `marca.moneda`, `marca.zona_horaria` |
| token Meta `ads_read` (mejor usuario del sistema: no vence) | BM → Usuarios del sistema | **nunca en archivo**: `supa.py token <TOKEN>` |
| proyecto Supabase NUEVO (ref + anon key + PAT) | Supabase | `hub.supabase` (ref); PAT en `SUPABASE_ACCESS_TOKEN` |
| productos: clave, label, regex sobre el nombre de campaña, margen bruto | intake | `hub.producto_hub`, `producto.cogs_por_pack` |
| fecha de inicio y campañas a excluir (regex) | la persona | — |
| tramo de gasto Evolve (`0-100k` umbral 0,65; cerca de 100k → 0,60; `100-250k` piso 0,30) | la persona | — |
| clave del dashboard, logo, color | la persona | `identidad.*` |

## Pasos (comandos exactos del kit)

```bash
cd scripts/growth-guide-kit
cp config.ejemplo.json config.json        # llenar
python arma.py                            # escribe salida/ (sql, edge, web) + salida/_secretos.json (NO se comparte)
python herramientas/supa.py instala       # SQL 01,02,03,04,05,06,08,09,10 (el 07 = cron, al final)
python herramientas/supa.py edge          # despliega gg-sync
python herramientas/supa.py token <TOKEN_META>
python herramientas/supa.py sync 3        # debe dar rows > 0 y sin meta_error
python -u herramientas/backfill.py        # histórico por semanas, resumible
META_TOKEN=<token> python herramientas/verifica.py   # gasto por mes base = Meta. NO decir «listo» hasta que cuadre
python herramientas/supa.py cron          # cada hora al minuto 13, relee 4 días
cd salida/web && npx vercel@latest deploy --prod   # proyecto growth-<marca>
```

Errores del `sync`: `unauthorized` = el secreto de `_secretos.json` no es el de la base (re-correr
`supa.py sql salida/sql/04-config.sql`); 190 = token muerto; 200 o 10 = el token no tiene permiso.
Verificación que no cuadra: mes incompleto = backfill sin terminar; de más = faltan palabras en
`excluir_campanas`; de menos = sobran.

## Convención de nombres que necesita (enseñársela al equipo)

Batch y nivel salen del **nombre del ADSET**: `DD/MM - Batch#NN - Problem Aware | gancho`.
Con «Batch#NN» el sync crea la ficha del batch; ángulo, hipótesis y método los llena el equipo y
lo escrito a mano nunca se pisa.

## Lo aprendido en Marca2 (28-sep a 20-oct-2026) y ya resuelto en el kit

- **ROAS 0, no NULL** cuando gastó sin compras (con NULL el ROAS ponderado salía 4,29 vs 3,73 real).
- **Sin margen no hay profit**: el dashboard no inventa un BEP (Marca3 usaba 1,42 por defecto).
- Meta corta páginas pesadas (código 2 / 1504044): el edge reintenta con 100/50/25 filas.
- Previews solo de anuncios con gasto en 7 días o creados en los últimos 3; demografía 1 vez al día (09 UTC).
- PostgREST corta en 1000 filas: todo se pagina (`fetchAll`, `.range()`).
- RLS en TODAS las tablas; el navegador solo escribe criterio (hipótesis, etiqueta manual, notas).
  Prueba de ataque hecha: criterio 204/201; performance, ids, estado y secretos 401.
- Botón «Sincronizar» = RPC `*_sincronizar(dias)`: la base llama al edge con el secreto (máx. 1 cada 3 min).
- **Inicio fresco** (`10-inicio-fresco.sql`): lo creado antes del corte queda `archivado=true` por
  trigger; se ve con «🗄 Histórico». Para mover el corte, cambiar la fecha y re-correr el SQL.
- Etiqueta Evolve editable a mano (`09-etiqueta-manual.sql`): `etiqueta_final = COALESCE(manual, auto)`.

## Trampas de medición vistas en Marca2 (aplican a cualquier marca)

- **ViewContent duplicado** (desde ~13-jul en ADC12): un segundo emisor de servidor sin deduplicar
  (sospecha: ejemplo.com Connect además de la CAPI de Omega). El adv→PDP del dashboard sale ~2×.
  Las compras NO se duplican. Antes de leer LP→PDP, comparar VC/LPV de la PDP con su histórico.
- **Meta vs Shopify:** compras Meta ÷ pedidos Shopify 0,74-0,83 en Marca2; Meta `1d_click` calza con
  el último clic de Shopify; lo que «infla» es `1d_view` (~18 % de compras). Ver `atribucion-real.md`.
- Los «Spend winner» de campañas con UN solo anuncio son 100 % por definición: decidir si se juzgan solo por KPI.
- Token de usuario de Meta **vence** (el de Marca2 vence 2026-11-14): anotar en `token_vence` y renovar con `supa.py token`.
