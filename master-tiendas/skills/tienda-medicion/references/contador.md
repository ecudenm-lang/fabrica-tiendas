# Web del contador (referencia: comparte la base del hub)

`https://ejemplo.com` (Vercel `conta-meta`, scope `trueprofit`): gasto de Meta por tienda y
cuenta, por día y mes, con export Excel/CSV. **No es medición de anuncios**: es para contabilidad.
Se copia como referencia porque vive en la MISMA base del hub (`bodibguonbtagsvfkhxs`, tablas
`conta_*`) y su cron corre en el mismo pg_cron (minuto 23, el hub va al 7).

Código en `scripts/contador/` (original `D:\CarpetaAnterior\contabilidad-ads\`):
`edge/conta-sync/index.ts` (v8), `sql/schema.sql` + `003…010`, `web/index.html`, `_deploy_edge.py`,
`_llama.py [--backfill]`, `_backfill_campanas.py desde <ids>`, `_sb.py`, `deploy.sh`.

Lo que hay que saber si se toca:
- Datos con el usuario del sistema «Contabilidad» del BM Descuentados (app «Contable», solo
  `ads_read`, no vence). Token en la variable `CONTA_META_TOKEN` (como secreto de la función).
- Sumar una cuenta: asignarla al usuario del sistema + conectar la app en el BM DUEÑO (si no, error
  #200 «owner has NOT grant ads_read»); el sync la da de alta solo; backfill de a una cuenta y un mes
  (el edge corta a 150 s). Asignar activos al usuario del sistema por API lo bloquea el modo auto: lo hace el usuario en la UI.
- **Tienda por URL** (regla del usuario 01-oct): el gasto se guarda por CAMPAÑA × día; cada campaña
  toma el dominio más repetido en los links de sus anuncios. Orden: `tienda_manual` > URL > `conta_tramos` por fecha > tienda de la cuenta.
- La web es estática con la llave publishable y solo llama a la RPC `conta_datos(clave, desde, hasta)`;
  las tablas `conta_*` no tienen políticas. Esa app de Meta es v26: `?ids=` prohibido.
- 10-nov: las 5 PANDA dejaron de leerse el 06-nov (cierre del BM PANDA CL); se sumaron DLG - MX,
  CUENTA 4 - PESO ARGENTINO y Mex 1.

Detalle completo: `D:\CarpetaAnterior\ARCHIVO_HERRAMIENTAS.md` § «Web del contador».
