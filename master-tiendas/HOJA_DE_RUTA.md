# Hoja de ruta · de esqueleto a sistema

v0.1 (17-nov-2026): estructura, contrato `marca.json`, `ESTADO.json`, 8 skills, 9 agentes,
conocimiento común.

**v0.2 (17-nov-2026, cosecha):** 1.485 archivos y 23 MB. Cada skill trae sus scripts reales y
sus procesos escritos en `references/` (con `INVENTARIO.md`). `biblioteca/` trae la PDP base
(producto `marca2-pdp-nueva` = plantilla `product.marca2-pdp-2-1` de Chile, versión con plazos
en `chile/_con_plazos/`) y un catálogo de 95 advertoriales y listicles ordenado por pedidos de
120 días. Escaneo de llaves limpio. **Los scripts siguen con ids de su marca de origen
(`# MARCA:`) y nada se probó en vivo desde el plugin.**

## Decisiones por tienda → ya son reglas dentro de las skills
Motor de research, proveedor de imagen (Higgsfield / kie / Codex según saldo), Kaching e
Intelligems en la PDP, secciones de confianza, advertorial de arranque y Growth Guide propia o hub.
Las decide el Claude que monta cada tienda: tabla en `skills/master-tiendas/SKILL.md`
§ «Decisiones que se toman en cada tienda». Los 7 prompts del motor de Evolve ya están en
`skills/tienda-research/references/prompts-motor/`.

## Lo que todavía le falta a la skill (contenido, no decisiones)
- Shopify: el **script de clonado de tema entre tiendas** (instructivo en `tienda-shopify/references/clonar-tema.md`); scripts del branding del checkout y de la creación de códigos (hoy solo están las mutaciones explicadas).
- Klaviyo: formularios/popups y campañas (no existen en la casa).
- Research: el «Buyer Psychology Analyzer» no estaba entre los prompts; scripts de gethookd y de Zigpoll que no quedaron en disco.
- Contenido: el script que partía un advertorial en `adv_parts.json` (receta reconstruida, POR CONFIRMAR).
- Biblioteca: las piezas de la tienda `tienda-xx` (cerrada) no tienen dato de rendimiento.
- Todos los scripts: pasar de ids de la marca de origen (`# MARCA:`) a leer `marca.json` (sprints de abajo).

## Fuera del plugin (encontrado de paso, sin tocar)
- El dashboard del hub publicado trae el `sync_secret` en claro: rotarlo y pasar al patrón por RPC del kit.
- `profit.py` de Marca1 suma como USD desde el 08-nov, cuando la tienda ya está en MXN, y además lee PANDA 7 en vez de DLG.
- Dos páginas rotas en Chile: `adv3-chile-cyber` (producto que no existe) y `adv-coag` (manda a otro producto y publica restos de borrador).

## Decisiones tomadas
- **17-nov · PDP base** = la plantilla `marca2-pdp-nueva` de Marca2 Chile y Argentina, en su
  versión arreglada (`biblioteca/pdp-base/`).
- **17-nov · Advertoriales y listicles**: biblioteca grande de todo lo usado en todas las marcas,
  ordenada por rendimiento real y con varias versiones (`biblioteca/CATALOGO.md`). Los mejores
  pasan a ser las plantillas del tema madre.

- **28-nov · Dónde corre**: en un **tarro** (contenedor o servidor propio), con agentes de
  principio a fin. Claude decide (por API); los agentes open source ejecutan. Ver § «El tarro».

## El tarro (28-nov, dirección del usuario)

Reparto: **Claude decide, los agentes open source ejecutan, los scripts hacen el trabajo.**
- Cerebro: Claude por API corriendo el plugin tal cual (Claude Agent SDK = Claude Code como
  librería, lee `skills/` y `agents/` sin reescribirlos). Directora, estratega, copy, compuertas,
  verificación y decisiones de Meta.
- Manos: agentes/modelos open source para lo mecánico y masivo (clasificar corpus, traducir,
  crons de sync e informes). Reciben un brief y devuelven un resultado que Claude verifica.
- Memoria: `tiendas/<slug>/` (marca, ESTADO, DIARIO) dentro del tarro, versionado en git.

Lo que cambia para correr sin humanos:
1. **Compuertas ✋** → las juzga un agente con rúbrica (`auditor-qa`). Recomendado: dejar una
   aprobación humana de un clic solo antes de gastar en Meta, hasta que el sistema se gane la confianza.
2. **Siempre humano** (ningún agente puede): crear y pagar la tienda, KYC de Shopify Payments,
   dominio, apps por OAuth, BM/píxel/cuenta publicitaria, DNS del remitente de Klaviyo → `CHECKLIST_HUMANO.md`.
3. **Rutas de Windows**: 240 de 515 scripts tienen `D:\` o `C:\` escrito → pasan a rutas
   relativas a `MASTER_TIENDAS_HOME` (el tarro será Linux).
4. **Ids de marca**: 73 archivos con `# MARCA:` → leer `marca.json` deja de ser opcional.
5. **Navegador**: 13 scripts usan Chrome/CDP y Kaching solo se edita por Chrome → navegador
   headless con sesión guardada; Kaching es el paso más frágil.
6. **Llaves**: variables de entorno o bóveda del tarro, una por marca (cierra la decisión abierta 2).
7. **Video pesado** (LaMa, demucs, render): en el tarro, uno a la vez; idealmente con GPU.

Sprint 0 (antes del 1): Dockerfile, rutas relativas, llaves por entorno y un `correr.py <slug> <fase>`
que lanza la directora por el Agent SDK.

## Decisiones abiertas
1. **Tema madre completo**: la PDP ya está decidida. Falta definir si el resto del tema (home,
   header, footer, carrito) también sale de Marca2 o de otro.
2. **Para quién**: ¿solo Agencia o también para entregar? Cambia cómo se manejan llaves y tokens.
3. **Dónde vive**: en el tarro (decidido 28-nov); falta elegir qué agentes open source y qué
   servidor. El código, en un repo git privado.

## Sprints

| # | qué | listo cuando |
|---|---|---|
| 1 | `scripts/comun/` (marca, conexiones, estado) + `scripts/shopify/clona_tema.py` + `asercion.py` + preparar el tema madre con huecos `{{MARCA_*}}` | se clona el tema madre a una tienda de desarrollo y la aserción pasa |
| 2 | Klaviyo: mover `KLAVIYO_PAQUETE` a `scripts/klaviyo/` leyendo `marca.json` | ensayo en seco contra la cuenta de Marca4 sin diferencias |
| 3 | Research: `apify_run`, Arctic Shift y canónico genéricos + prueba del agente estratega | spine de un producto de prueba en menos de 2 h |
| 4 | Contenido: `build_pagina.py` genérico (advertorial, listicle, dudas) | se regenera `adv-pared` de Marca1 desde un JSON y queda idéntico |
| 5 | Creativos: `lanza.py` genérico + ClickUp + mover `fabrica-videos` adentro del plugin | `--seco` de un batch real de Marca1 sin diferencias con el lanzador viejo |
| 6 | Medición y operación: `alta_hub.py`, `profit.py`, informe diario | informe de un día de Marca1 igual al que se hace hoy |
| 7 | **Piloto**: una tienda nueva de punta a punta | se mide el tiempo total y cuántas veces intervino un humano |

Cada sprint se valida contra una marca VIVA en modo `--seco` antes de usarse con una nueva.
Eso prueba que la versión genérica hace lo mismo que la que ya funciona.

## Evals (opcional, después del piloto)
`claude plugin eval` sobre casos como «arma el intake de X» o «clona el tema a Y», para que
los cambios a las skills no rompan lo que ya funciona.
