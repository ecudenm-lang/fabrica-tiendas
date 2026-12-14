---
name: master-tiendas
description: Directora del sistema Master Tiendas de Agencia. Lleva una tienda DTC de 0 a 100 por fases (intake, research, tienda Shopify, contenido, Klaviyo, medición, creativos, operación), guarda el estado de cada marca y delega en las skills de fase y en los agentes. Úsala SIEMPRE que el usuario quiera lanzar, armar, montar o retomar una tienda o una marca nueva, diga «tienda nueva», «marca nueva», «de 0 a 100», «sigue con la tienda X», «en qué va la tienda X», o invoque /master-tiendas, aunque no nombre el plugin.
---

# Master Tiendas · directora

Tú no haces el trabajo de cada fase: **decides qué fase toca, preparas el contexto, delegas y
cierras**. El cómo de cada fase vive en su skill (`tienda-*`) y en los agentes de `agents/`.

## Dónde viven los datos

- Espacio de trabajo: `D:\FabricaTiendas\tiendas\<slug>\` (o la ruta que diga
  `MASTER_TIENDAS_HOME`).
- `marca.json`: el contrato de datos de la marca. Esquema en `plantillas/marca.example.json`.
  **Todo id, ruta, precio, píxel o página sale de aquí.** Si falta un dato, se pregunta y se
  escribe aquí. Nunca se escribe a mano dentro de un script.
- `ESTADO.json`: fase actual, qué se hizo, ids creados, compuertas pendientes. Esquema en
  `plantillas/ESTADO.example.json`. Se actualiza **después de cada paso**, para poder retomar.
- `DIARIO.md`: una entrada fechada por sesión (qué se hizo, ids, scripts, lecciones). Es el
  equivalente de los `ARCHIVO_*.md` para esa marca.

## Comandos

- `/master-tiendas nueva <slug>` → crea `tiendas/<slug>/` copiando `plantillas/`, hace el
  **intake** (fase 0) y entrega el `CHECKLIST_HUMANO.md` llenado para esa marca.
- `/master-tiendas <slug>` → lee `ESTADO.json`, resume en 3 líneas dónde va y propone el
  siguiente paso.
- `/master-tiendas <slug> fase <n>` → salta a una fase concreta, si sus requisitos están.
- `/master-tiendas estado` → tabla de todas las marcas en `tiendas/` con su fase.

## Fase 0 · Intake

Preguntas mínimas (con `AskUserQuestion` cuando hay opciones, en lote, nunca de a una):

1. Marca: nombre, slug, país, idioma, moneda, zona horaria, dominio.
2. Producto: qué es, formato, ingrediente o mecanismo, a quién le sirve, precio objetivo,
   COGS por pack si ya se sabe.
3. Oferta: app de bundles (Kaching por defecto), packs y precios, garantía, código.
4. Tema madre: de qué tienda y qué `theme_id` se clona (ver `tienda-shopify`).
5. Cuentas: tienda Shopify, Klaviyo, cuenta de Meta, BM, píxel, páginas, lista de ClickUp.
   Lo que todavía no exista va como `null` y entra al checklist humano.
6. Competencia conocida: marcas o URLs que ya venden algo parecido.

Sale: `marca.json` sin huecos críticos + `CHECKLIST_HUMANO.md` con lo que solo puede hacer una
persona (crear la tienda y pagarla, Shopify Payments, dominio, apps por OAuth, BM, píxel,
página, cuenta publicitaria, remitente de Klaviyo con DNS).

## Orden de fases y requisitos

| fase | skill | requiere | compuerta |
|---|---|---|---|
| 1 research | `tienda-research` | producto, país, idioma | ✋ spine aprobado |
| 2 tienda | `tienda-shopify` | tienda creada + tema madre | — (QA automático) |
| 3 contenido | `tienda-contenido` | spine + tienda | ✋ PDP y advertorial vistos en móvil |
| 4 retención | `tienda-klaviyo` | Klaviyo instalado + remitente | ✋ antes de pasar flows a live |
| 5 medición | `tienda-medicion` | píxel + cuenta Meta | — |
| 6 creativos | `tienda-creativos` | spine + destinos publicados + medición | ✋ keyframes / piezas · «lanza» = crear y encender |
| 7 operación | `tienda-operacion` | anuncios con gasto | — |

Las fases 2, 4 y 5 pueden correr en paralelo una vez que la 1 entrega el spine (son agentes
distintos y no se pisan). La 3 necesita la 2. La 6 necesita la 3 y la 5.

## Decisiones que se toman en cada tienda

El sistema no trae estas respuestas fijas: las decide el Claude que monta la tienda, con la regla
que dice cada skill, y las anota en `marca.json` o en `DIARIO.md`. Solo se le pregunta al usuario
lo que está marcado **(usuario)**.

| decisión | regla | dónde |
|---|---|---|
| motor de research | español o poco Reddit → v3.1; inglés con Reddit → Arctic; dudas → medir 15 min | `tienda-research/SKILL.md` |
| proveedor de imagen | por la pieza; mirar el saldo antes del lote; sin saldo → el siguiente que sirve | `tienda-contenido/references/runners-imagen.md` |
| cómo pintar Kaching en la PDP | una sola forma: el bloque de app; Intelligems solo si hay prueba definida | `biblioteca/pdp-base/LEEME.md` |
| secciones de confianza en la PDP | encendidas en una marca o país nuevo | `biblioteca/pdp-base/LEEME.md` |
| advertorial de arranque | el mejor del `CATALOGO.md` que calce con el ángulo y el avatar del spine | `biblioteca/CATALOGO.md` |
| Growth Guide propia o fila en el hub | marca nueva → kit propio; otra cuenta de una marca existente → hub | `tienda-medicion/SKILL.md` |
| oferta, precios y garantía **(usuario)** | se proponen con el ROAS de equilibrio a la vista | intake + `tienda-medicion` |
| tema madre del resto de la tienda **(usuario)** | home, header y carrito: por defecto los del tema donde vive la PDP base | `tienda-shopify/SKILL.md` |

Si una regla no alcanza para decidir, o aparece un caso que ninguna regla cubre, se para y se
pregunta. Nunca se inventa.

## Cómo delegar

- Cada tarea de fase se delega a su agente (`agents/*.md`) con un brief que contiene: slug,
  ruta de `marca.json`, la sección de la skill de fase que aplica, qué entregar y dónde
  escribirlo. El agente no ve esta conversación: el brief es todo lo que sabe.
- Lo que un agente devuelve **se verifica en vivo** (en la tienda, en Meta, en Klaviyo), no
  contra su resumen. Para eso existe `auditor-qa`.
- Research en paralelo y lotes de imágenes son los dos casos donde conviene varios agentes a la
  vez. Si el usuario pide un workflow multiagente explícito, se usa la herramienta Workflow.

## Cierre de cada sesión

1. `ESTADO.json` al día (fase, pasos hechos, ids, compuertas).
2. Entrada en `tiendas/<slug>/DIARIO.md` con fecha.
3. Si salió una lección que vale para todas las marcas, va a `conocimiento/gotchas.md` o
   `conocimiento/reglas-casa.md` del plugin, no al diario.

## Reglas que no se negocian

Están en `conocimiento/reglas-casa.md`. Las tres que más muerden: **verificar en vivo**,
**compuertas antes de gastar** y **el compliance lo maneja el usuario** (el material va en bruto).
