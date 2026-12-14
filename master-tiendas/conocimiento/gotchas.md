# Gotchas que muerden (todas las marcas)

Cada uno costó al menos una tanda. Cuando aparezca uno nuevo, va aquí con fecha.

## Tema Shopify
- `richtext` da 422 si no va envuelto en `<p>`: leer el CUERPO del 422.
- `disabled: true` no se quita escribiendo settings.
- Los checkbox van como booleanos de Python, no `'True'` (Shopify normaliza la cadena a `false`).
- Nada de `re.sub` sobre el JSON de un template.
- El sticky apunta a la sección por NÚMERO.
- Secciones en `opacity: 0` por scroll-trigger: nada dentro se ve.
- `loading="lazy"` + `height: 100%` deja la imagen en 0 y nunca carga (`despierta()` en `accent_fix`).
- Un `transform` en un ancestro rompe `position: fixed`: colgar del body.
- Los colores viejos también viven en `rgba()`, en pseudo-elementos y en fallbacks `var(--x, #hex)` de snippets.
- El home vive en `templates/index.json`, no en los settings globales.
- El texto de compra vive en 3 sitios: sticky, buy box y drawer (este depende del locale).
- **Caché**: releer dos veces con cache-buster antes de concluir que un PUT no entró.
- El equipo puede publicar temas sin avisar: mirar `themes.json` antes de editar el publicado.
- `/pages/*` sirve el idioma y la moneda por defecto; otro idioma solo por su prefijo de locale (`/en-uk/`).

## Links de descuento
- `/discount/CÓDIGO?redirect=…`: el 302 conserva SOLO el path de `redirect`. Las utm van
  AFUERA: `/discount/X?redirect=%2Fproducts%2Fy&utm_source=…`.

## Carrito y checkout
- Para limpiar pruebas: `/cart/change.js` de la línea propia, **nunca `/cart/clear.js`**.
- Kaching manda el pack en dos líneas y Shopify Analytics pierde ese ATC (Meta lo cuenta bien).
- Shop Pay en la API: el wallet es `SHOPIFY_PAY`; REST no lo trae, GraphQL `CardPaymentDetails.wallet` sí.

## Meta
- `(#4) Application request limit reached` bloquea todo lo del token de la app y puede tardar
  en soltar. Respaldo: el MCP `meta-ads-local` (otra app) crea, previsualiza y activa.
- `code 17 User request limit` pasa en un minuto. `(#613)` = una escritura cada 30 s sobre el mismo anuncio.
- Video por `graph-video.facebook.com`; `video_data` exige miniatura (ffmpeg a los 2 s).
- `ObjectStorySpecRedundant` = quitar `image_url` si va `image_hash`.
- Cambiar el creative deja el anuncio PAUSED.
- Rechazos: nombrar un síntoma, una incapacidad o una consecuencia grave, o afirmar que el producto
  ACTÚA sobre el cuerpo. Cifras, medicación y método pasan.

## Hub (Supabase)
- Pausar el cron antes de cargas grandes. Cupo = `60 + 400 × anuncios activos` por hora y por app×cuenta.
- El deploy del edge por MCP REEMPLAZA: nunca un placeholder. Deploy desde el archivo en disco.

## Generación
- kie: ~20 tareas por lote (429 «call frequency»); los 500 no se cobran; si cae, Higgsfield.
- Higgsfield CLI no sube `.jpg` (SignatureDoesNotMatch); con 2 rutas locales, parsear el array y tomar la ÚLTIMA `result_url`.

## Shell y Python (Windows)
- Los heredocs de bash expanden `\n`, `\t`, `\uXXXX`: los JSON y scripts con barras se escriben con la herramienta Write.
- `python -u` y log en procesos largos; `io.open(encoding='utf-8')` y `ensure_ascii=False`.
- No matar `python` en bloque. Reintentos con techo.
- Windows no distingue mayúsculas en rutas: «C5 VP» y «C5 Vp» se pisan.
