---
name: tienda-klaviyo
description: Fase 4 de Master Tiendas. Monta los 5 flows de email de una marca nueva en Klaviyo (Welcome, Carrito abandonado, Browse abandonment, Post compra, Winback) clonando la estructura probada, cambiando la marca en las plantillas (copy, paleta, imágenes, enlaces), creando los códigos de descuento en Shopify y dejándolos en draft hasta el OK. Úsala cuando digan «conecta Klaviyo», «arma los flows», «emails de carrito», «clona los flows a la marca X», o cuando la directora master-tiendas mande la fase 4.
---

# Fase 4 · Retención con Klaviyo

**Estado: COSECHADO (17-nov-2026).** El paquete genérico, los moldes reales de Marca4, la
auditoría del ajo UK, los 22 correos base y los procesos laterales (códigos, correo suelto,
listas) están dentro de la skill. Los moldes todavía llevan ids y rutas de Marca4 marcados
`# MARCA:`: se copian a la carpeta de la marca y se adaptan; aún no leen `marca.json` solos.
Detalle de cada archivo en `references/INVENTARIO.md`.

## Entra
`marca.json → klaviyo.*` (cuenta, remitente, lista principal), `identidad.paleta`, `identidad.logo`,
`oferta`, `marca.dominio`, `shopify.creds`. Klaviyo instalado en la tienda (Shopify conectado) y el
remitente con DNS y buzón creado (checklist humano). Key privada en `KLAVIYO_API_KEY`.

## Sale (en `tiendas/<slug>/klaviyo/`)
- 5 flows en **draft** con sus ids en `mapa_flows.json` (y en `marca.json → klaviyo.flows`).
- Plantillas con la marca aplicada (`mapa_plantillas.json`) e imágenes en el CDN de Klaviyo (`mapa_imgs.json`).
- Códigos de descuento en Shopify (bienvenida, carrito, VIP, gracias).
- Auditoría de las copias: 0 términos de otra marca, 0 enlaces a otros dominios, 0 imágenes viejas.
- `ESTADO.md` de cierre como `references/ejemplos/ESTADO_marca4_cl.md`.

## Pasos

Leer antes `references/INSTRUCCIONES_KLAVIYO.md` entero (las trampas de su §6 costaron horas).
`SK` = esta skill; `W` = `tiendas/<slug>/klaviyo/`.

1. **Preparar** (`references/montar-flows.md` §0): pedir key, lista del popup, remitente con buzón,
   promesa/garantía/envío/cifras de la PDP, paleta, logo, códigos. Confirmar a qué cuenta apunta el
   MCP de Klaviyo: en la nuestra NO era la de los flows → todo por API.
2. **Exportar y leer la base** (`montar-flows.md` §1): por defecto `SK/assets/export_marca4_cl/`
   (5 flows vivos de VP, 22 correos 7/4/1/8/2); o exportar los de la cuenta con
   `python SK/scripts/paquete/exporta_flows.py --out W/export_base --todos`. Mirar las IMÁGENES
   (el mensaje vive en los JPEG) y clasificarlas.
3. **Imágenes** (`references/imagenes-correo.md`): fotos STOCK FELIZ con el envase por referencia
   (Higgsfield `image_references`+`medias`, o kie a 2K) verificadas a ojo; capa de tipo en código
   (`scripts/marca4/compositor_vp.py` + `composiciones_vp.py`); subida con `sube_imgs_vp.py`
   (≤5 MB, 1200-1400 px) → `mapa_imgs.json`.
4. **Transformar las 22 plantillas** (`montar-flows.md` §3): molde `scripts/marca4/transforma_vp.py`
   (enlaces → paleta → imágenes → copy, + `comprueba()`), ensayo con `crea_plantillas_vp.py`.
   Compuerta técnica: **22/22 con 0 fallos** antes de crear nada.
5. **Asuntos y previews** (`montar-flows.md` §4): `CORREOS` de `crea_flows_vp.py` o `textos.json`.
6. **Códigos en Shopify** (`references/codigos-descuento-shopify.md`): `discountCodeBasicCreate`,
   storewide, una vez por cliente, `combinesWith.productDiscounts=true` si hay Kaching, `startsAt` en
   UTC; probar con `scripts/shopify_codigos/_prueba_codigo.py`.
7. **Crear en draft** (`montar-flows.md` §6), con el trigger decidido ANTES (`POST /api/flows` los deja
   LIVE): camino A `scripts/paquete/importa_flows.py` (ensayo → `--crear`) o camino B
   `crea_plantillas_vp.py --crear` + `crea_flows_vp.py --crear`. PATCH a draft y GET en el mismo script.
8. **Verificar y auditar** (`references/encendido-y-auditoria.md`): `scripts/auditoria/verifica_flows.py`
   (trigger heredado, nº de correos, asuntos) y auditoría de **las COPIAS** que cuelgan de los flows
   (`auditoria_final.py` o re-exportar + `comprueba()`). Si algo falla: arreglar la plantilla suelta y
   recrear el flow. Ver un correo por flow en móvil.
9. ✋ **Compuerta**: el usuario ve los correos y da el OK; buzón del remitente creado; ningún otro
   flow vivo con el mismo trigger (los viejos a draft, no archivados, estado previo guardado).
10. **Encender** con el molde `scripts/marca4/enciende_vp.py --live` (revertir con `--draft`) y GET.
11. **Cierre**: `W/ESTADO.md`, ids a `marca.json`/`ESTADO.json`, lección nueva a `historial-cuentas.md`
    o a `conocimiento/gotchas.md` si vale para todas las marcas.

Procesos laterales:
- **Correo suelto** con plantilla CODE propia e imágenes en Shopify Files, y **listas** armadas desde
  pedidos de Shopify (+ Shipit) para importar a Klaviyo: `references/correos-sueltos-y-listas.md`.
  Los CSV de clientes nunca entran al plugin.
- **Qué hay montado hoy** en cada cuenta (ids, triggers, códigos) y las lecciones con fecha:
  `references/historial-cuentas.md`. Verificar en vivo antes de usar un id.

## Listo cuando
5 de 5 flows live verificados por GET, auditoría de las copias limpia, el disparador de cada flow
apuntando a la lista o la métrica correcta de esta tienda y ningún otro flow vivo con el mismo trigger.

## Trampas que más muerden (resumen; detalle en INSTRUCCIONES §6)
1. `POST /api/flows` los deja **LIVE** aunque responda draft → PATCH a draft en el mismo script.
2. Klaviyo **copia** las plantillas al crear el flow y las deja read-only → todo limpio ANTES; auditar las copias.
3. El texto del producto vive **en las imágenes**, no en el HTML.
4. Imágenes nuevas en el **mismo CDN** que las viejas → el comprobador usa ids válidos, no el host.
5. Los clones **heredan el trigger** del original.
6. Enlaces sin el **locale** (`/en-uk/`) llevan a otro idioma y moneda, también los `/discount/`.
7. `revision: 2025-07-15`; scripts con la herramienta Write (los heredocs rompen `\1`); HTML por Python, no PowerShell.

## Qué hay adentro
| carpeta | qué |
|---|---|
| `references/` | `INSTRUCCIONES_KLAVIYO.md` (briefing), `montar-flows.md`, `imagenes-correo.md`, `codigos-descuento-shopify.md`, `encendido-y-auditoria.md`, `correos-sueltos-y-listas.md`, `historial-cuentas.md`, `INVENTARIO.md`; `ejemplos/` con los ESTADO de VP y ajo, brief de fotos y clasificación |
| `scripts/paquete/` | `exporta_flows.py` (solo lee), `importa_flows.py` (ensayo / `--crear` → draft) |
| `scripts/marca4/` | moldes reales: `transforma_vp.py`, `crea_plantillas_vp.py`, `crea_flows_vp.py`, `sube_imgs_vp.py`, `enciende_vp.py`, `compositor_vp.py`, `composiciones_vp.py` |
| `scripts/auditoria/` | `verifica_flows.py`, `auditoria_final.py` (del ajo UK) |
| `scripts/shopify_codigos/` | `_prueba_codigo.py` (+ `_mide_movil.py`), `_codigo_upd.py` |
| `scripts/correo_suelto/` | `_compone.py`, `_sube_imgs.py` (Shopify Files) |
| `scripts/listas/` | `_no_enviados.py`, `_cruza_shipit.py`, `_csv_combinado.py` |
| `assets/export_marca4_cl/` | los 5 flows (JSON) y los 22 HTML base + árbol legible + ids con nombre |
| `assets/` | mapas de ejemplo de VP, lote de prompts de fotos del ajo (kie), correo suelto de Marca2 (con marcadores y final) |

Secretos: la key de Klaviyo va por `KLAVIYO_API_KEY` (o `--key RUTA.txt` fuera del proyecto);
Shipit por `SHIPIT_EMAIL`/`SHIPIT_TOKEN`; Shopify por el helper de `tienda-shopify`.
Conector: la API REST con la key para flows, plantillas e imágenes; el MCP de Klaviyo solo si está
conectado a la cuenta correcta (preview, listas, campañas).
