---
name: tienda-operacion
description: Fase 7 de Master Tiendas. Operación diaria de una marca ya lanzada: lectura de la One-CBO por batch, qué pausar (saturado + caro + sin conversión), qué pasar a la Zombie, qué iterar, informe de profit contra el ROAS de equilibrio y lectura de embudo por destino. Úsala cuando pregunten «cómo van los anuncios de X», «qué pauso», «pasa a la Zombie», «informe del día», «profit de la semana», o cuando la directora master-tiendas mande la fase 7.
---

# Fase 7 · Operación

**Estado: COSECHADO (17-nov-2026).** Scripts reales copiados (token por `META_TOKEN`) y procesos
escritos. Los ids siguen escritos dentro: listados en `references/INVENTARIO.md` con su clave de
`marca.json`. Falta un informe diario genérico que lea `marca.json` (hoy cada script trae su cuenta).

## Entra
`marca.json → meta.cuenta`, `meta.campanas.*`, `finanzas.roas_equilibrio`, `producto.cogs_por_pack`,
`destinos`, `shopify.creds`. La Growth Guide de la marca funcionando (`tienda-medicion`).

## Modelo (resumen; detalle en `references/modelo-one-cbo.md`)
- El presupuesto vive en la campaña y Facebook reparte. **No se mueve presupuesto entre adsets.**
- Palancas: **lanzar batches nuevos** (adsets nuevos) y **pausar solo lo que es a la vez saturado
  (frecuencia alta) + mala expansión (CPMR bajo) + no convierte**. **Nunca apagar solo por ROAS bajo.**
  Un batch sin gasto no perdió: no jugó.
- Zombie: COST_CAP con techo por adset (0,8 × M), mismo `creative_id`. **Solo lo que pide el usuario.**
- «Lanza» = crear y encender. Rechazado por Meta se queda rechazado. CORE de Marca2 apagada de noche es normal.

## Rutina diaria (informe en artifact)

1. **Números del día** (ayer completo, zona de la cuenta):
   - gasto, compras y ROAS por campaña y por batch desde la Growth Guide (hub `bz_ads_daily` o la
     del kit) o el MCP `meta-ads-local` (`ads_get_ad_entities`) si la app está al tope;
   - **profit real** con `scripts/profit/profit.py <desde>` (Shopify − COGS − comisión − Meta) →
     `references/informe-profit.md`. Comparar contra `finanzas.roas_equilibrio`.
     Meta cuenta de más: decidir con Shopify, no con el panel.
2. **Etiquetas Evolve** de los batches con 7 días (Breakthrough / Spend winner / KPI winner / Loser) y
   batches en día 3 contra el kill (3 × M).
3. **Embudo por destino** → `references/lecturas-embudo.md` §1: clic → visita → PDP (hub), sesión →
   ATC → compra por landing/utm (ShopifyQL), paso landing → PDP (Clarity). Si cae el ATC, mirar
   primero la MEZCLA de anuncios que trae el tráfico antes de culpar a la página.
4. **Fatiga**: frecuencia, CPM en alza, CTR en baja, CPMR. Candidatos a pausar = las tres condiciones.
5. **Propuesta**: pausar X (con las tres razones), Zombie Y (si el usuario lo pidió o lo aprueba),
   iterar Z (batch nuevo; `anthropic-skills:perspective-shift` para multiplicar un ganador).
6. **Se ejecuta solo lo que el usuario aprueba** y se verifica en vivo en la cuenta al final.
7. Anotar en `tiendas/<slug>/DIARIO.md` (ids, decisiones, lecciones).

Se puede programar con `/schedule` o `/loop` una vez que el informe sea estable.

## Operaciones con script

| operación | script | doc |
|---|---|---|
| informe de profit por día | `scripts/profit/profit.py [desde]` | `references/informe-profit.md` |
| pasar anuncios a la Zombie | `scripts/zombie/_pasa_zombie_marca1.py` (un adset por anuncio) · `_pasa_zombie_marca2.py` (un adset por adset) · `--activar` | `references/paso-a-zombie.md` |
| cambiar el techo de toda la Zombie | `scripts/zombie/_baja_bid.py <centavos>` | `references/paso-a-zombie.md` |
| copiar campañas activas a otra cuenta | `scripts/copia-cuentas/_copia_cuenta.py <TAG> [--activar] [--presupuesto N]` | `references/copia-entre-cuentas.md` |
| relanzar con otra hora de arranque | `scripts/copia-cuentas/_relanza_6am.py` | `references/copia-entre-cuentas.md` |
| encender/pausar varias campañas | `scripts/copia-cuentas/_campanas_on_off.py --enciende/--pausa` | `references/copia-entre-cuentas.md` |
| editar anuncios vivos (nueva oferta/precio) | `scripts/edicion-masiva/_edita_799.py [--previews] [--activar]` | `references/edicion-masiva.md` |
| utm a anuncios vivos | `tienda-medicion/scripts/utm/_pone_utm.py` | `tienda-medicion/references/pixel-y-utm.md` |
| informe de creativos de la cuenta | `scripts/lecturas/informe_creativos/` (pipeline de 8 pasos) | `references/lecturas-embudo.md` §2 |
| «por qué cayó la tienda» | `scripts/lecturas/historia_tienda/` | `references/lecturas-embudo.md` §3 |

Todos: `export META_TOKEN=...` antes; resumibles (ids en un JSON junto al script); crean en PAUSED y
encienden con `--activar` (campaña → adsets → anuncios); reintentan 60 s en 429/500/503/17/613.

## Reglas que no se negocian
- Verificar **contra la cuenta en vivo**, no contra la salida del script.
- Cambiar el creativo deja el anuncio PAUSED: revisar el estado al final.
- `start_time` de un adset que ya pasó no se puede editar: campaña nueva.
- Con `(#4) Application request limit reached` en la app GrowthGuide, seguir por el MCP `meta-ads-local`.
- Nunca encender una campaña que el equipo apaga a propósito (CORE de Marca2 de noche).

## Qué hay adentro

| carpeta / archivo | qué |
|---|---|
| `references/modelo-one-cbo.md` | estructura de campañas, palancas, regla de pausa, Evolve, lanzar/encender, límites de la API |
| `references/informe-profit.md` | profit diario real y ROAS de equilibrio; trampa de moneda (MXN desde 08-nov) |
| `references/paso-a-zombie.md` | las dos variantes de Zombie, techo, cómo elegir |
| `references/copia-entre-cuentas.md` | copiar activos a otra cuenta; trampa del `start_time` |
| `references/edicion-masiva.md` | editar anuncios vivos sin perder el post |
| `references/lecturas-embudo.md` | embudo por destino, informe de creativos, historia de la tienda, fatiga |
| `references/INVENTARIO.md` | qué se copió, de dónde, ids a parametrizar, secretos, qué no |
| `scripts/profit/` | `profit.py`, `q.py`, `meta.py`, `_vs.py`, `_ar.py` |
| `scripts/zombie/` | `_pasa_zombie_marca1.py`, `_pasa_zombie_marca2.py`, `_baja_bid.py` |
| `scripts/copia-cuentas/` | `_copia_cuenta.py`, `_relanza_6am.py`, `_arranque_6am.py`, `_campanas_on_off.py` |
| `scripts/edicion-masiva/` | `_edita_799.py` + su dependencia `_lanza.py` |
| `scripts/lecturas/` | `informe_creativos/` (18 scripts + auditoría de landings), `historia_tienda/` (18 scripts) |

Análisis libre de métricas: skill `anthropic-skills:meta-ads-analyzer`. Contexto de la casa:
`D:\CarpetaAnterior\CLAUDE.md` §2 (cómo trabaja el usuario) y §5 (gotchas de Meta).
