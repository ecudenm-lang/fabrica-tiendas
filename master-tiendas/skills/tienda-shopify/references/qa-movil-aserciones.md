# QA: medir en móvil de verdad, aserciones y carrito de prueba

Fuentes: `ARCHIVO_MARCA4_CONSTRUCCION.md` («una captura de móvil puede mentir», 31-ago),
`INSTALAR_FUNNEL_AR` §4, `ARCHIVO_MARCA2.md` (capturas lado a lado). Scripts en `scripts/qa_movil/`.

## 1 · Medir en móvil (`_mide_movil.py`)

**Por qué existe:** `resize_window` de la herramienta de navegador no propaga al viewport en este Chrome (una vez
dejó la ventana en 160×28) y cambiar el ancho por CSS no dispara las media queries. Y una captura headless con
`--window-size=390,14000` sin emulación corta el texto a la derecha y parece un desborde que no existe.

El script levanta Chrome headless propio (`--remote-debugging-port`, `--user-data-dir` temporal), aplica
`Emulation.setDeviceMetricsOverride` con `mobile:true` y ejecuta JS por CDP con un cliente WebSocket mínimo
(no hay librería de WS en la máquina). Saca la captura buena con `captureBeyondViewport`.

```
python _mide_movil.py <url> [ancho=390]
```

Devuelve los elementos cuyo borde se sale del viewport, ordenados. **Falsos positivos**: los tickers
(`features-track`, `itk-track`, `htk__track`) siempre salen; son marquesinas dentro de `overflow:hidden`. Lo
que delata un recorte real es `scrollWidth > clientWidth` en la caja, no `right > viewport`.

Como librería (lo usan casi todos los scripts de QA y checkout):

```python
import _mide_movil as M
M.PUERTO = 9361; M.PERFIL = os.path.join(os.environ['TEMP'], 'mi_perfil')   # uno por script: corren en paralelo
c = M.Chrome(390, 844)
c.ve(url, espera=9); c.js('document.title'); c.cmd('Page.captureScreenshot', {...}); c.cierra()
```

`CHROME = C:\Program Files\Google\Chrome\Application\chrome.exe` está escrito arriba (Windows).

## 2 · Capturas y comparación

| script | uso |
|---|---|
| `_captura.py <url> <prefijo> [trozo_px]` | página entera a 390 en trozos; antes recorre la página para despertar lazy y scroll-trigger |
| `_capta_bloques.py <url> <prefijo>` | un PNG por bloque/sección, para armar pares original-vs-nuestra |
| `_compara.py [ancho]` / `_compara_pdp.py [ancho] [vista]` | compara ORIGINAL vs NUESTRA elemento por elemento con estilos calculados (fuente, tamaño, peso, color, fondo, padding…) |
| `_verifica_sticky.py` | barra fija en 3 momentos del scroll (escondida arriba, visible en el cuerpo, escondida sobre la oferta) y color por `getComputedStyle` |
| `_sesiones_shopify.py` | ShopifyQL de sesiones/ATC/checkout por día (cómo se descubrió que Shopify pierde el ATC de Kaching) |

`_capta_bloques.py` y `_compara_pdp.py` importan `_pdp_mapa` (el orden de bloques de la PDP AR, en
`D:\apify\marca2\argentina\scripts\`) y tienen las URLs escritas: parametrizar con la lista de secciones de la
plantilla. Las capturas se muestran al usuario en un artifact, lado a lado a 390 y 1440.

## 3 · Trampas visuales del tema que vuelven

- **Secciones en `opacity:0`** por `scroll-trigger animate--fade-in` cuando la animación no dispara: el hijo está
  bien y no se ve, ni con `style="opacity:1!important"` en línea. Mirar el `.shopify-section` padre. Fix:
  `html body .shopify-section:has(#x){opacity:1!important;transform:none!important;animation:none!important}` +
  lo mismo por JS. El JS del tema borra sus propias clases en cada scroll: usar una clase PROPIA.
- **`loading="lazy"` + `height:100%`** deja la imagen en 0×0 y nunca se pide → `despierta()` en el script de
  `accent_fix` (pone `eager` y reasigna `src`); arreglar en los DOS sitios si una imagen la pinta Liquid y otra
  la inyecta un script.
- Un `transform` en un ancestro rompe `position:fixed`: colgar el sticky del `body`.
- Al abrir drawer/menú el tema pone `overflow-hidden` en el body: el sticky debe ocultarse por CSS con eso.
- Imágenes de una comparativa: alto fijo + `object-fit:contain`, mismo lienzo y misma línea de base.

## 4 · Aserciones (lo que pilla lo caro)

Cada script que publica lleva una lista de PROHIBIDOS y se niega a subir si aparece alguno en lo que va a
publicar (ejemplos reales):

- home Marca4: `#8b4513`, `#ef4a65`, `marca3-c` (pilló el botón al producto de canela);
- PDP MX: «Chile», «24.990», enlace CL (`_pdp_mx.py`, regex `SOBRAS`);
- sin plazos: cualquier `24/48`, `horas hábiles`, `próximas 48` (`_quita_plazos.py`, `assert not quedan`);
- clonado AR: `Marca5`, `Livoria`, el id de CDN de la tienda de referencia;
- precios viejos (`27.990`, `55.980`), garantías de otra marca («30 días», «60 días»), MXN en una tienda CL.

Y después de publicar, `grep` del HTML SERVIDO (con `?cb=`), dos lecturas. Sprint 1: `asercion.py --marca`
genérico que lea los prohibidos de `marca.json` + `{{MARCA_` sin llenar.

## 5 · Carrito de prueba

1. Forzar país con el form `localization` (`country_code=XX`).
2. Elegir el pack con `click()` en el `input[type=radio]` de la barra de Kaching.
3. Agregar, leer `/cart.js` (el drawer puede mostrar estado viejo) y entrar al checkout (scripts de
   `checkout-propio.md` §5). Nunca pagar.
4. Limpiar con `/cart/change.js` SOLO la línea agregada (`line`, `quantity: 0`). **Nunca `/cart/clear.js`.**

## Listo cuando
0 restos en la aserción, `scrollWidth == 390` sin recortes reales, capturas 390/1440 vistas por el usuario,
carrito → checkout con precio, moneda y descuentos correctos.
