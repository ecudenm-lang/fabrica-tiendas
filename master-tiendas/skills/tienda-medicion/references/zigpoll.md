# Zigpoll post-compra (voz del cliente pegada al pedido)

- MCP `zigpoll` conectado (cuenta de Marca1 `6a52b8cb4dfdcb3451ae71fe`). Con plan **Standard la API
  está BLOQUEADA** (pide Premium): no se leen respuestas por el MCP.
- **Las respuestas igual se leen desde Shopify:** Zigpoll las escribe en los `customAttributes` del
  pedido como «Zigpoll: <pregunta>». Se bajan con GraphQL `orders { customAttributes }` junto con las
  utm del pedido → cada respuesta queda unida a su anuncio (412 de 584 pedidos unidos al anuncio, 15-oct).

## Encuesta

Plantilla de la encuesta post-compra v2 «Avatares Marca1 (oct 2026)»:
`scripts/zigpoll/zigpoll_postcompra.plantilla.json` (slides con preguntas y respuestas; «¿Dónde nos
conociste?» y abiertas). Se crea con el MCP (`create_poll` / `create_slide`) adaptando textos.

Preguntas abiertas que dan oro (Marca1):
1. ¿Qué te motivó a comprar con nosotros hoy?
2. ¿Por qué nos elegiste a nosotros por encima de otras marcas?
3. ¿Hubo algo que casi te impidió completar tu compra hoy?

## Análisis

`scripts/zigpoll/_analiza.py`: lee `_respuestas.json` (pedidos con sus `customAttributes`), clasifica
cada respuesta por categoría con regex en español sin tildes (presión, arterias, colesterol, corazón,
dejar la pastilla, prevención, probar, recompra, anuncio, reseñas…) y saca por categoría: menciones,
% de quienes respondieron, ticket promedio (USD, FX dentro del script) y % de recompra → `_analisis.json`.
Las categorías son del ajo: **para otra marca se reescriben las regex de `CAT`**.

**POR CONFIRMAR:** el script que bajó `_respuestas.json` de Shopify no quedó en la carpeta; se arma
con el helper de Shopify de la marca (consulta de pedidos con `customAttributes` y utm).

## Para qué se usó

Subavatares que compran (15-oct, `tienda-operacion/scripts/lecturas/informe_creativos/_subavatares.py`)
y el listicle «7 dudas» de Marca1 (objeciones de la pregunta 3; regla del usuario: el copy NO nombra
la objeción literal).
