# Cómo se opera una cuenta (modelo One-CBO)

Reglas del usuario, repetidas y corregidas varias veces. Valen para todas las marcas.

## 1. Estructura

| campaña | qué lleva | puja |
|---|---|---|
| **ONE CBO** (`meta.campanas.one_cbo`) | todos los batches de prospección; un batch = un adset | LOWEST_COST, presupuesto en la campaña |
| **RT / BOFU** (`meta.campanas.rt`) | estáticos de oferta/código, Most Aware; público ABIERTO (no un público personalizado) | LOWEST_COST |
| **ZOMBIE** (`meta.campanas.zombie`) | anuncios ya probados que el usuario manda ahí; un adset por anuncio (Marca1) o por adset (Marca2) | COST_CAP con techo por adset |

Otras que existen por marca: Marca2 separa CBO **HOMBRES** y CBO **Menopausia**; lo de hombres va a la CBO de hombres.
**Siempre CBO, nunca ABO.** «30 por batch» = CBO con presupuesto 30 × adsets.

## 2. Palancas (las únicas)

- **El presupuesto está en la campaña y Facebook reparte. No se mueve presupuesto entre adsets.**
  No proponer «subirle $ a tal adset».
- Palanca 1: **lanzar batches nuevos** (adsets NUEVOS dentro de la misma CBO, nunca editar el viejo),
  o una campaña nueva cuando hace falta público fresco (frecuencia alta por solape).
- Palanca 2: **pausar SOLO lo que cumple las TRES a la vez**: (a) saturado = frecuencia alta,
  (b) mala expansión = CPMR bajo, (c) no convierte = ROAS bajo. Al pausar, FB reasigna dentro del CBO.
- **Nunca apagar solo por ROAS bajo.** Un creativo que no convierte directo igual mete gente al
  embudo (la compra llega después por RT u otro anuncio). Mientras expanda (frecuencia baja + CPMR
  alto/medio) se queda. Los CPMR altísimos que no venden suelen ser los mejores alimentadores TOF.
- **Un batch sin gasto no perdió: no jugó.**
- Mandar a la **Zombie** solo lo que pide el usuario (`paso-a-zombie.md`).

## 3. Reglas EVOLVE que usa el hub

- 4 etiquetas a los **7 días** (nada antes del día 3): **Breakthrough** (spend winner + KPI winner con
  la campaña creciendo ≥ 20 %), **Spend winner** (se lleva ≥ 67 % — 60-70 % según tramo — del gasto
  de su padre: anuncio contra su adset, adset contra su campaña), **KPI winner** (cumple CPA/ROAS
  objetivo), **Loser** (el resto). Se corrigen a mano si el automático se equivoca.
- Ficha de números: **M** = CPA objetivo; **kill del día 3 = 3 × M** por adset; techo Zombie = 0,8 × M;
  piso de presupuesto por batch = 3 × M (`tienda-medicion/references/trueprofit-y-cogs.md`).
- Hipótesis falsable escrita ANTES del primer dato; el aprendizaje habla del CLIENTE, no del formato.
- Marksman = varios ángulos (imágenes); sniper = un ángulo, varios hooks (videos). Shotgun prohibido.
  Dentro de un adset solo cambia UNA cosa; el copy es uno por adset.

## 4. Lanzar y encender

- Batches nuevos arrancan **06:00 Chile** del día siguiente (Marca1: 06:30 Chile; copias de
  México: 06:00 México) con `start_time` en el adset. `start_time` puesto no gasta antes de hora.
- **«Lanza» = crear Y encender de una**; el preview va en el informe, sin segundo OK.
- Lo que se sube por API se **enciende por API** (la UI rechaza adsets creados por API, error #1870194).
  Orden: campaña → adsets → anuncios.
- Meta NO deja editar `start_time` de un adset cuya hora ya pasó (subcode 1487057, aunque tenga $0):
  se relanza como campaña nueva (`copia-entre-cuentas.md`).
- Cambiar el creativo deja el anuncio PAUSED: verificar estado al final de una edición masiva.
- **Un anuncio rechazado por Meta se queda rechazado**: no se pide revisión ni se relanza.
- Lo que rechaza Meta: nombrar síntoma, incapacidad, consecuencia grave o afirmar que el producto
  ACTÚA sobre el cuerpo (cifras, medicación y método pasan). El compliance lo maneja el usuario.

## 5. Cosas de cada cuenta que parecen alarma y no lo son

- **ONECBO - CORE de Marca2 se apaga sola de noche** (programación del equipo): verla PAUSED de
  madrugada es normal. Se lanza igual (`--activar`) y el adset arranca cuando CORE vuelve. **Nunca
  encender CORE por cuenta propia.**
- Marca2: el equipo publica temas de Shopify sin avisar; un cambio en el tema puede no viajar.
- Cuentas de un BM que se cierra (PANDA CL, 07-nov-2026) quedan en estado 3: todo pasa a otra cuenta
  (`copia-entre-cuentas.md`).

## 6. Límites de la API de Meta

- `(#4) Application request limit reached`: bloquea TODO lo del token de la app (hub + lanzadores
  comparten la app GrowthGuide) y puede tardar horas. Respaldo probado: MCP `meta-ads-local` (otra
  app) crea adsets, anuncios con `asset_feed_spec`, previews y activa.
- `code 17 User request limit`: pasa en un minuto. `(#613)`: 1 escritura cada 30 s sobre el mismo anuncio.
  Los scripts reintentan 60 s en 429/500/503/17/613.
- Cupo por hora app × cuenta = `60 + 400 × anuncios activos`.
