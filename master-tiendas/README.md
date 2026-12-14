# Master Tiendas · Agencia

Plugin de Claude Code para llevar una tienda DTC **de 0 a 100**: desde el brief de la marca
hasta anuncios corriendo y la operación diaria. Junta en un solo sistema lo que hicimos a mano
con Marca1, Marca2 y Marca4.

> **Estado: v0.1 = ESQUELETO (17-nov-2026).** La estructura, el contrato de datos y las fases
> están definidos. Los scripts todavía viven en las carpetas de cada marca, con ids escritos a
> mano. Cada skill de fase tiene la sección «Fuentes a generalizar» con lo que hay que convertir
> en herramienta genérica. El plan de trabajo está en `HOJA_DE_RUTA.md`.

## La idea en una línea

**Lo que cambia entre marcas está en datos. Lo que no cambia es conocimiento y herramientas.**

| capa | dónde | qué |
|---|---|---|
| Conocimiento | `conocimiento/` y cada `skills/*/SKILL.md` | métodos, reglas de la casa, gotchas. Igual para todas las marcas |
| Herramientas | `scripts/` | scripts que reciben `--marca <slug>` y leen `marca.json`. **Nunca un id escrito a mano** |
| Agentes | `agents/` | especialistas con rol, herramientas y reglas propias |
| Datos de marca | `<espacio>/tiendas/<slug>/` (fuera del plugin) | `marca.json`, `ESTADO.json`, research, assets, logs |

El plugin es código y se comparte. Los datos de cada marca se quedan en el espacio de trabajo
(`D:\FabricaTiendas\tiendas\<slug>\` por defecto) y nunca se suben con el plugin.

## Las fases

```
0 INTAKE ─► 1 RESEARCH ─► 2 TIENDA ─► 3 CONTENIDO ─► 4 RETENCIÓN ─► 5 MEDICIÓN ─► 6 CREATIVOS ─► 7 OPERACIÓN
 marca.json   ✋ spine     tema madre   ✋ PDP/adv     Klaviyo        píxel/hub     ✋ keyframes     loop diario
                                                                                   ✋ lanzar
```

| fase | skill | agentes | sale |
|---|---|---|---|
| 0 intake | `master-tiendas` (directora) | — | `marca.json`, `ESTADO.json`, checklist humano |
| 1 research | `tienda-research` | investigador ×N, estratega | corpus, spine, avatares, ángulos, objeciones |
| 2 tienda | `tienda-shopify` | arquitecto-tienda, auditor-qa | tema clonado y adaptado, Markets, checkout, oferta |
| 3 contenido | `tienda-contenido` | copywriter, disenador, verificador-visual | PDP, galería, reseñas, advertoriales, listicle |
| 4 retención | `tienda-klaviyo` | klaviyo | 5 flows en draft → live, códigos de descuento |
| 5 medición | `tienda-medicion` | auditor-qa | píxel verificado, hub, TrueProfit con COGS, Clarity |
| 6 creativos | `tienda-creativos` + `fabrica-videos` | estratega, copywriter, disenador, verificador-visual, media-buyer | batches en ClickUp, estáticos, videos, anuncios en Meta |
| 7 operación | `tienda-operacion` | media-buyer | lectura diaria, Zombie, iteración, informe de profit |

✋ = **compuerta**: se para y se espera el OK del usuario. Lo que se lanza se enciende de una
(«lanza» = crear + encender).

## Instalar

En desarrollo, sin instalar:

```
claude --plugin-dir D:\FabricaTiendas\master-tiendas
```

Instalado (en cualquier PC, apuntando a esta carpeta o a un repo git con ella):

```
/plugin marketplace add D:\FabricaTiendas\master-tiendas
/plugin install master-tiendas@agencia
```

## Arrancar una marca

```
/master-tiendas nueva <slug>
```

La directora crea `tiendas/<slug>/` a partir de `plantillas/`, hace el intake y entrega el
checklist de lo que tiene que hacer un humano (crear la tienda, pagar, apps OAuth, BM de Meta).
Después cada sesión empieza con `/master-tiendas <slug>`: lee `ESTADO.json` y sigue en la fase
que toque.

## Mapa de carpetas

```
master-tiendas/
├─ .claude-plugin/        plugin.json + marketplace.json
├─ skills/
│  ├─ master-tiendas/     directora: fases, estado, compuertas, cómo delegar
│  ├─ tienda-research/
│  ├─ tienda-shopify/
│  ├─ tienda-contenido/
│  ├─ tienda-klaviyo/
│  ├─ tienda-medicion/
│  ├─ tienda-creativos/
│  ├─ fabrica-videos/     la fábrica de videos completa (calcos, kie, Grok, ElevenLabs, Remotion)
│  └─ tienda-operacion/
├─ agents/                9 especialistas
├─ conocimiento/          reglas de la casa, gotchas, conexiones (genéricos, sin ids)
├─ plantillas/            marca.example.json, ESTADO.example.json, CHECKLIST_HUMANO.md
├─ biblioteca/            PDP base (marca2-pdp-nueva arreglada) + catálogo de advertoriales y listicles por rendimiento
├─ scripts/               herramientas COMUNES a todas las fases (marca, conexiones, estado)
└─ HOJA_DE_RUTA.md        qué falta para pasar de esqueleto a sistema
```

Cada skill de fase trae lo suyo adentro:

```
skills/tienda-<fase>/
├─ SKILL.md               el mapa: pasos, compuertas, qué hay adentro
├─ references/            cómo lo hacemos DE VERDAD, proceso por proceso (+ INVENTARIO.md)
└─ scripts/               los scripts reales, copiados de las marcas (sin secretos)
```

Los scripts se copiaron de las marcas vivas el 17-nov-2026 **tal como estaban**: los ids de
Marca1, Marca2 o Marca4 siguen adentro y cada `INVENTARIO.md` dice qué clave de
`marca.json` los va a reemplazar. Los originales no se movieron. Llaves y tokens: reemplazados
por variables de entorno (`conocimiento/conexiones.md`).
