# Clonar el tema madre a una tienda nueva

**Estado: NO existe todavía un script de clonado tienda→tienda.** Lo que sí existe y está probado:

- la instalación de un funnel (PDP + advertorial) en OTRA tienda con el mismo tema, archivo por archivo
  (`scripts/clonar/INSTALAR_FUNNEL_AR_ejemplo.md`, 23-sep, Marca2 AR);
- la copia de plantillas dentro de una tienda con sustituciones de país y aserción (`_pdp_mx.py`, 15-sep);
- subir imágenes a Files y re-apuntar URLs (`_sube_imagenes.py`), compartir media entre productos
  (`_copia_imgs_pdp_nueva.py`);
- blindar CSS trasplantado contra un tema que impone tipografía (`_blinda_css.py`);
- verificar contra la original con estilos calculados (`qa_movil/_compara.py`, `_compara_pdp.py`, `_capta_bloques.py`).

Abajo, cómo se arma el clonado con esas piezas. **Qué tema es la madre lo decide el usuario** (decisión abierta
en `HOJA_DE_RUTA.md`); la PDP base elegida es `marca2-pdp-nueva` y la extrae otro agente en
`D:\FabricaTiendas\master-tiendas\biblioteca\pdp-base\LEEME.md`. Esta skill no baja esa plantilla.

## 0 · Antes de empezar

- Tienda destino creada, app propia instalada con scopes de temas/archivos/productos (`conexion.md`).
- Saber qué tema base tiene la destino. Si es OTRO tema (no derivado del madre), lo autocontenido viaja
  (secciones con su HTML+CSS+JS dentro de `{% raw %}`), pero **el buy box no**: depende de las secciones del tema
  (`shop-product-details`, `sticky-add-to-cart`, `apps`, snippets `kaching-bundle-v2`, `reviews-slider-pdp`). Paso 0
  del instructivo AR: listar assets y comprobar que existen.

## 1 · Bajar el tema madre (pieza que falta escribir)

Con `_cl.py` sobre la tienda madre:

```python
lista = _cl.rest(shop, tok, 'themes/%s/assets.json' % TEMA_MADRE)['assets']   # claves, content_type, size
for a in lista:
    v = _cl.rest(shop, tok, 'themes/%s/assets.json?asset[key]=%s' % (TEMA_MADRE, quote(a['key'])))['asset']
    # v['value'] (texto) o v['attachment'] (base64, binarios de assets/)
```

Guardar en `tiendas/<slug>/shopify/tema_madre/<clave>` + un manifiesto con tamaños. Respetar el cupo REST
(2 req/s en planes normales: `time.sleep(0.5)` entre llamadas). Alternativa: `shopify theme pull --store <madre>
--theme <id>` (POR CONFIRMAR, no se ha usado en la casa).

## 2 · Crear el tema en la destino y subir

1. `POST themes.json` con `{"theme": {"name": "<Marca> - madre <fecha>", "role": "unpublished"}}` (POR CONFIRMAR:
   o subir un zip del tema por `src`).
2. Subir en ESTE orden (las plantillas referencian secciones y snippets, y si la sección no existe la plantilla
   pierde settings sin avisar; trampa del 05-oct):
   `layout/` → `snippets/` → `sections/` → `assets/` (binarios con `attachment`) → `locales/` →
   `config/settings_schema.json` → `templates/*.json` → `sections/*-group.json` → `config/settings_data.json`.
3. `PUT themes/<id>/assets.json` uno por uno, con reintento con techo y log resumible (ids/claves ya subidas en un
   JSON tras cada paso, como los lanzadores de Meta).

## 3 · Lo que NO viaja con el tema (y cómo se rehace)

| qué | cómo |
|---|---|
| imágenes de `shopify://shop_images/…` en settings y templates | están en Files de la madre: bajar las URLs (`grep -o 'https://cdn.shopify.com/s/files/TIENDA/archivo"]*'` y `shop_images/` en los JSON), subirlas a la destino con `scripts/clonar/_sube_imagenes.py` (JPG q86 1600 px, nombre estable = el de `shop_images`) y reemplazar URL por URL. Las URLs del CDN de la madre funcionan desde otra tienda, pero si la madre borra el archivo, se caen |
| video del hero | igual, con `resource: VIDEO` / `contentType: VIDEO`; la URL buena es el source `SD-480p` |
| galería del producto | es del producto, no de la plantilla: subirla al producto destino (`productos-variantes.md`) |
| plantilla asignada | `PUT /products/<id>.json` con `template_suffix` (previsualizar antes con `?view=<sufijo>`) |
| páginas (advertoriales) | `POST /pages.json` con `template_suffix` y `body_html` íntegro (~70 KB con `<script>` entra). Contenido: skill `tienda-contenido` |
| Kaching | a mano por Chrome (`kaching.md`) |
| checkout (extensiones, branding) | app propia + deploy (`checkout-propio.md`) |
| Markets, moneda, envíos, impuestos, políticas, nombre de tienda | `markets-moneda-envios.md`, `rebrand-tema.md` |
| Klaviyo, píxel, dominio | otras skills / checklist humano |

## 4 · Adaptar (rebrand + país)

- Rebrand: `rebrand-tema.md` (paleta del envase, logo, home, políticas, footer, textos de compra).
- País/idioma: el patrón de `scripts/clonar/_pdp_mx.py`: leer la plantilla de un respaldo, aplicar una tabla de
  sustituciones de país (moneda/precio, enlaces, modismos: pabellón→quirófano, control→revisión, marido→esposo,
  comunas→ciudades), escribir un preview local, listar SOBRAS con una regex y **negarse a publicar** si queda algo
  del país viejo. `python _pdp_mx.py` (ensayo) / `--publicar`.
- CSS trasplantado: si el tema impone `font-family/weight/color` con `!important` vía variables, pasar el CSS por
  `_blinda_css.py` (prefijo `.va3.va3` + `!important` en la tipografía + redefinir la variable del tema). NO
  «limpiarlo»: sin eso los bloques salen con la fuente del tema y títulos negros (medido: 712 elementos con
  estilos idénticos a la referencia).
- Clases que chocan con el tema (`.btn` sale azul): usar clases propias.

## 5 · QA antes de publicar

1. Aserción: el HTML servido (con `?preview_theme_id=` y cache-buster) no contiene marca, dominio, handles,
   precios ni el id de CDN de la madre (`/files/1/<id-madre>/` cuando se quiso independizar). Lista en
   `marca.json` (sprint 1) o a mano.
2. Medición móvil y capturas bloque a bloque contra la madre (`qa-movil-aserciones.md`).
3. Carrito de prueba hasta el checkout: precio y moneda correctos; sin Kaching o sin stock el tema oculta el
   precio (es del tema, no de la plantilla).
4. Publicar el tema solo cuando pasa (`PUT themes/<id>.json` `role: main`), y anotar el id en `ESTADO.json`.

## Lo que hay que escribir (sprint 1)

`scripts/shopify/clona_tema.py --marca <slug> [--seco]`: pasos 1-2 con log resumible + reemplazo de
`shop_images` + aserción de restos; y `asercion.py` genérico. Las piezas de esta carpeta son la referencia.
