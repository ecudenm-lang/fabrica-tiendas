---
name: tienda-medicion
description: Fase 5 de Master Tiendas. Deja medida una tienda nueva antes de gastar en anuncios: píxel de Meta verificado con eventos reales, la marca dada de alta en el hub Growth Guide (cuenta, producto, fichas con COGS), TrueProfit con costos, Clarity en las landings y UTMs correctas. Úsala cuando digan «conecta el píxel», «da de alta la marca en el hub», «carga los COGS», «revisa la atribución», «instala Clarity», o cuando la directora master-tiendas mande la fase 5.
---

# Fase 5 · Medición

**Estado: COSECHADO (17-nov-2026).** Scripts reales copiados con secretos fuera (variables de
entorno) y procesos escritos. Los ids siguen escritos dentro de los scripts: están listados en
`references/INVENTARIO.md` con la clave de `marca.json` que les toca. Falta generalizar la
atribución real (está escrita para Marca2).

## Entra
`marca.json → meta.cuenta`, `meta.pixel`, `hub.*`, `producto.cogs_por_pack`, `oferta.packs`,
`destinos`, `utm.plantilla`, `shopify.creds`.

## Sale
- Píxel con PageView, ViewContent, AddToCart, InitiateCheckout y Purchase vistos en un pedido de
  prueba, un solo emisor por canal (sin duplicados).
- La marca medida en una Growth Guide: **propia (kit)** si es marca nueva, o **fila en el hub
  común** si es otra cuenta/país de una marca que ya está. Gasto de la base = Meta al centavo.
- Ficha KPI **con COGS** y `finanzas.roas_equilibrio` calculado con comisión real.
- UTMs en todos los anuncios (afuera del `redirect` en los links `/discount/`).
- Clarity leyendo el paso landing → PDP. Opcional: atribución real, Zigpoll post-compra.

## Pasos

1. **Píxel y dataset** → `references/pixel-y-utm.md` §1. MCP `meta-ads-local`
   (`ads_get_datasets`, `ads_get_dataset_stats`, `ads_get_dataset_quality`). Pedido de prueba en
   móvil. Compras Meta ÷ pedidos Shopify ≈ 0,75-0,85; si pasa de 1, hay duplicado.
2. **Growth Guide.**
   - Marca nueva → `references/growth-guide-kit.md` y la orden de trabajo
     `scripts/growth-guide-kit/INSTALAR.md` (`arma.py` → `supa.py instala/edge/token/sync` →
     `backfill.py` → `verifica.py` → `supa.py cron` → Vercel). No se da por lista hasta que
     `verifica.py` cuadre con Meta.
   - Cuenta nueva en el hub común → `references/hub-growth-guide.md` §4: pausar cron, fila en
     `bz_cuentas`, producto por cuenta (si no es PANDA 7, **tocar `prodDe()` del edge** y desplegar
     con `_deploy_edge.py` desde disco), `reset_date` y archivo si se empieza de 0, ficha KPI,
     primera carga, verificar contra Meta, reactivar cron.
3. **COGS y ROAS de equilibrio** → `references/trueprofit-y-cogs.md`. COGS por pack (landed),
   comisión real de Shopify Payments, BEP = venta / neto antes de ads; ficha Evolve (M, kill día 3
   = 3M, techo Zombie = 0,8M) con `ficha_numeros_uk.py`. TrueProfit: los COGS se cargan en su web
   (el MCP solo lee).
4. **UTMs** → `references/pixel-y-utm.md` §2-3. Auditar con `scripts/utm/_audita.py`, arreglar con
   `_pone_utm.py` (mismo post, `url_tags`). Probar con `curl -sI` cada link `/discount/`.
5. **Clarity** → `references/clarity.md`. Instalar por la app de Shopify; CTAs de landings con
   `utm_campaign=<adv|lp>-<ángulo>`; leer con `scripts/clarity/funnel_report.py` (1 de ~10 requests/día).
6. **Opcional:**
   - Atribución real pedido → anuncio (`references/atribucion-real.md`), cuando Meta y Shopify no cuadran.
   - Zigpoll post-compra (`references/zigpoll.md`).
   - Informe XLSX con la plantilla de Marca2 (`references/informe-xlsx-growth-guide.md`) si lo piden en Excel.
7. Escribir en `marca.json`: `meta.pixel`, `hub.supabase`, `hub.producto_hub`,
   `finanzas.comision_pagos`, `finanzas.roas_equilibrio`. Actualizar `ESTADO.json`.

## Compuertas y reglas

- **Nada de secretos en archivos**: tokens por variable (`META_TOKEN`, `SUPABASE_ACCESS_TOKEN`,
  `SUPABASE_SERVICE_ROLE_KEY`, `VERCEL_TOKEN`, `CLARITY_TOKEN`); el token de Meta del edge vive en
  la tabla `*_secrets` (se carga con `set_token` / `supa.py token`).
- **Edge siempre desde el archivo en disco** (`_deploy_edge.py`, `supa.py edge`). El MCP
  `deploy_edge_function` reemplaza el archivo entero: nunca con placeholder. Verificar ejecutándolo.
- **Pausar el cron antes de cargas grandes.** La app GrowthGuide es compartida (hub + lanzadores):
  con `(#4) Application request limit reached`, leer por el MCP `meta-ads-local`.
- Verificar **en vivo** (Meta, Shopify, la base), no contra la salida de un script.
- Sin COGS no se reporta profit. No se inventa margen.

## Listo cuando
Pedido de prueba visto en Meta, en Shopify y en la Growth Guide; gasto de la base = Meta; ROAS de
equilibrio calculado y escrito en `marca.json`; todos los anuncios encendidos con utm.

## Qué hay adentro

| carpeta / archivo | qué |
|---|---|
| `references/hub-growth-guide.md` | el hub `bz_*`: piezas, edge v22, cron, dashboard, **alta de cuenta/marca**, trampas |
| `references/growth-guide-kit.md` | Growth Guide propia para marca nueva (kit) + lo aprendido en Marca2 |
| `references/pixel-y-utm.md` | píxel/dataset, convención de UTMs, auditoría y arreglo de utm, links `/discount/` |
| `references/trueprofit-y-cogs.md` | COGS, comisión real, BEP, ficha M / kill día 3, TrueProfit |
| `references/atribucion-real.md` | web de atribución real (pedido → anuncio) |
| `references/clarity.md` | Clarity por API: cuota, dimensiones, funnel landing → PDP |
| `references/zigpoll.md` | encuesta post-compra y su análisis |
| `references/informe-xlsx-growth-guide.md` | XLSX por cirugía XML y los 2 bugs de la plantilla |
| `references/contador.md` | web del contador (comparte la base del hub) |
| `references/INVENTARIO.md` | qué se copió, de dónde, ids a parametrizar, secretos reemplazados, qué no se copió |
| `scripts/hub-bz/` | edge `bz-sync`, DDL viva + parche, dashboard plantilla, deploy, herramientas (`_deploy_edge.py`, `_pg.py`, `_registra_vp4.py`, `sync_meta.py`, `calc_bep.py`, `ficha_numeros_uk.py`, `parse_research.py`, `_dump_bz.py`) |
| `scripts/growth-guide-kit/` | kit genérico (`INSTALAR.md`, `arma.py`, `config.ejemplo.json`, `plantillas/`, `herramientas/`) |
| `scripts/atribucion/` | edge `vt-orders`, SQL, web, instalador, backfill |
| `scripts/utm/` | `_audita.py`, `_pone_utm.py` |
| `scripts/clarity/` | `clarity_report.ps1`, `funnel_report.py` |
| `scripts/zigpoll/` | `_analiza.py`, plantilla de encuesta |
| `scripts/reporte-xlsx/` | `build_xml_mx7d.py`, `build_xml.py`, `bz_knowledge.py`, `_transform_7d.py` |
| `scripts/contador/` | referencia: edge `conta-sync`, SQL, web |

Contexto de la casa: `D:\CarpetaAnterior\CLAUDE.md` §4 (hub) y §5 (gotchas, links `/discount/`).
La operación diaria (leer, pausar, Zombie, profit) es `tienda-operacion`.
