# Verificar en móvil de verdad (capturas, desbordes, calco contra el original)

La compuerta de la fase 3 son capturas de móvil reales. **Una captura con ventana absurda miente.**

## La herramienta: `scripts/movil/_mide_movil.py`
Chrome headless con `--remote-debugging-port` + `Emulation.setDeviceMetricsOverride` (`mobile:true`,
390×844) y JS por CDP con un cliente WebSocket mínimo propio (no hay librería WS en la máquina).
```
python _mide_movil.py <url> [ancho=390]     # lista los elementos que se salen del viewport
```
Clase reutilizable: `M.Chrome(390, 844)` → `.ve(url, espera)`, `.js(expr)`, `.cmd(metodo, params)`,
`.cierra()`. Cambiar `M.PUERTO` y `M.PERFIL` si corren dos a la vez. Todos los scripts de captura
la importan (`sys.path` apunta a la carpeta `movil/`).

Por qué existe (31-ago): `resize_window` de la extensión de navegador no propaga al viewport (una
vez dejó la ventana en 160×28) y cambiar el ancho por CSS no dispara las media queries. Una
captura `--window-size=390,14000` salió con todo el texto cortado y `scrollWidth` era exactamente 390.

- Desborde real = `scrollWidth > clientWidth` en la caja, no `right > viewport`.
- Los tickers (`features-track`, `itk-track`, `htk__track`) siempre salen como infractores: falso positivo.
- Antes de capturar, **despertar** lazy y scroll-trigger recorriendo la página (scroll de 500-600 px
  con pausa) y volver arriba. El tema deja secciones en `opacity:0`: si un hijo bien estilado sigue
  invisible, mirar el `.shopify-section` padre.
- Releer dos veces con cache-buster (`?cb=<time>`) antes de concluir que un cambio no entró.

## Capturas
- Página completa en trozos: `scripts/calco/_captura.py <url> <prefijo> [trozo_px]`.
- Por sección de una PDP: `scripts/pdp/pdp_v3_marca1/_capturas.py [url] [prefijo]` (filtra por id de sección).
- Por bloque, original vs nuestra: `scripts/calco/_capta_bloques.py <url> <prefijo>`.

## Comparar contra el original (calco)
`scripts/calco/_compara.py [ancho]` y `_compara_pdp.py [ancho] [vista]`: estilos calculados elemento
por elemento (fuente, tamaño, peso, color, fondo, radio, padding…) original vs nuestra; lista las
diferencias más repetidas. El advertorial AR quedó con 713 elementos idénticos. Si el tema pisa
tipografía con `!important` vía variables, `_blinda_css.py` prefija los selectores y fuerza las
propiedades de tipo.

## Aserciones antes de publicar (se verifica con código, no a ojo)
Cada builder se niega a publicar si queda texto prohibido: restos de la plantilla o de otra marca,
otro país, la oferta vieja, `{{IMG`, voseo donde no va, palabras de `marca.json → voz.prohibidos`,
y enlaces que no van a la PDP correcta. El fallo caro (31-ago) lo pilló una aserción: el botón del
home enlazaba al producto de otra marca.

## Lo que se entrega al usuario
Artifact con las capturas de móvil por sección (antes/después si es un cambio) + la lista de
aserciones en verde + URL en vivo. Se espera el OK.
