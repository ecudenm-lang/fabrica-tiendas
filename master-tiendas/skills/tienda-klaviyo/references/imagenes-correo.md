# Imágenes de los correos (fotos + compositor + subida al CDN)

Lo hicimos dos veces completo: **ajo UK** (25-ago-2026, 21 imágenes, $1,02) y **Marca4 CL**
(5-sep, 12 fotos 12/12 a la primera + 21 composiciones + 3 logos = 24 archivos en el CDN).
Moldes: `scripts/marca4/compositor_vp.py`, `composiciones_vp.py`, `sube_imgs_vp.py`.
Ejemplos: `ejemplos/CLASIFICACION_ajo_uk.md`, `ejemplos/BRIEF_FOTOS_ajo_uk.md`,
`assets/fotos_input_ajo_uk_kie.json`.

## La idea que cambia la herramienta

Las imágenes de correo **no son fotos: son foto + tipografía** (a veces 12-20 textos), y el
mensaje del producto vive dentro del JPEG. Generarlas enteras con un modelo es pedirle lo que no
sabe hacer (techo legible ≈ nueve elementos de texto). Por eso:

- **solo se genera la foto**, sin texto («No text anywhere in the image»);
- **la capa de texto se compone en código** (PIL + Montserrat Black/ExtraBold/Bold): nítida, copy
  exacto, paleta exacta;
- **objetos de marca (bolsa, caja) dibujados en PIL salen toscos** al lado de una foto (ajo
  25-ago): esos también se generan como foto.

## Paso 1 · Clasificar (hoja de contacto)

Bajar todas las imágenes del export, mirarlas una por una y clasificarlas. Grupos que usamos:

| grupo | qué es | cómo se rehace |
|---|---|---|
| cromo | logos de cabecera y pie, spacers | PNG nuevos del MISMO tamaño. Ojo: son blancos sobre transparente y en una hoja de contacto se ven NEGROS; en la base VP eran 3 de Marca3 y 1 de Marca1 |
| A · solo tipografía | «¿Alguna duda?», «Tu carrito», «Tu 10% vence mañana», FAQ, «5 cosas» | 100 % en código, 0 créditos |
| B · marca, foto + tipo | en camino, VIP, personas como tú, +10.000 | foto nueva + tipo recompuesto |
| C · producto y mensaje | hero, envío gratis, lo más elegido, carrito por cerrarse | foto con el envase por referencia + tipo nuevo; aquí está el trabajo |

Cada imagen nueva conserva **el papel y el tamaño** de la que reemplaza (mismo sitio en el correo).
Anotar también los errores del original que NO se copian (ajo: «free shipping on packs of two»
cuando era gratis siempre, «4.8» cuando era 4,7, «12.400» con punto europeo en UK).

## Paso 2 · Brief de fotos (registro STOCK FELIZ)

Decisión del usuario: **al revés que en los anuncios**. Gente sonriendo, luz limpia, casa
luminosa, de la edad y el país del cliente (VP: chilenos 50-70; ajo: británicos 50-70). Constante de estilo:

```
bright airy commercial photography, soft diffused daylight, clean uncluttered background,
warm and optimistic, genuine relaxed smile, shallow depth of field, high key,
professional lifestyle photography, sharp and polished
```

Si alguien «corrige» estas fotos con el `STYLE` documental de los anuncios, las rompe. Nada de
tensiómetros ni cajas de pastillas: en el correo mete miedo. Dejar espacio vacío del lado donde irá el texto.

## Paso 3 · Generar las fotos

Dos vías probadas:

- **Marca4 (5-sep): MCP de Higgsfield, nano banana**, envase por referencia. El rol es
  **`image_references`** y hay que mandar **`medias`**; sin `medias` el prompt «the reference image»
  se ignora en silencio (4 tiradas perdidas). 12/12 OK a la primera.
- **Ajo UK (25-ago): kie, nano-banana-2 a 2K**, lote `assets/fotos_input_ajo_uk_kie.json`
  (formato `n`, `aspect_ratio`, `kf_prompt`, `kf_ref_urls`), envase por URL pública del CDN de la
  tienda. Runner: el de keyframes kie de la fábrica de videos (cuál exactamente: POR CONFIRMAR).
  204 créditos ≈ $1,02. **2K y no 1K a propósito**: aquí lo limpio es el objetivo.

Reglas: el envase SIEMPRE por referencia **y deletreando la etiqueta completa** en el prompt
(«reproduce the label EXACTLY» + referencia falló 2 de 4 veces, siempre por un carácter:
«GMD Free», «Cordiovascular», «Food Supplement + 30 Softgels»). Si una sale mal, se re-tira ESA.

**Verificación a ojo de cada pieza** (lo hace un agente que espera, baja y mira; regla de la
casa). Catálogo de fallos cazados: dos relojes en la misma persona, dedos flotando sin brazo,
el envase de detrás igual de nítido que el de delante, letras inventadas en la etiqueta.

## Paso 4 · Componer

Copiar `compositor_vp.py` y `composiciones_vp.py` a `W/` y cambiar: `FUENTES` (Montserrat:
`D:/CarpetaAnterior/assets/fonts` en la máquina original), la paleta (constantes de color), `DEST`,
`FOTOS`, `LOGO`, `LOGO_B`, `PIE` y el texto de cada función (`a1`…`c9`, una por pieza).

```bash
python W/composiciones_vp.py     # escribe W/finales/*.jpg|png
```

Trampas: **Montserrat no tiene ★** (sale un cuadrado): las estrellas van como polígono
(`estrella()` / `estrellas()`). Nada de texto pegado al borde (`bloque()` con ancho máximo).
Si el titular se monta sobre el sujeto: sujeto a un lado, texto al otro sobre campo liso; si el
relleno del campo deja una **costura vertical** (foto con viñeteado), estirar la primera columna
de la propia foto (ajo, C7). Paleta del ajo tras verlas: titular en el color del envase, el
acento reservado a UNO por pieza.

Mirar las finales en una hoja de contacto antes de subir.

## Paso 5 · Subir al CDN de Klaviyo

Molde `sube_imgs_vp.py`: diccionario `MAPA` = `{id_viejo(8 primeros chars del uuid): archivo}`
(dos ids pueden apuntar al mismo archivo; cada archivo se sube una vez).

```bash
python W/sube_imgs.py     # POST /api/images/ multipart: file, name, hidden=false
```

- **Límite 5 MB**: lado máximo 1200-1400 px, JPG calidad ~88.
- Sale `mapa_imgs.json` `{"mapa": {id_viejo: url_nueva}, "papeles": {id_viejo: archivo}}`
  (ejemplo real: `assets/ejemplos_mapas_vp/mapa_imgs.json`).
- Las nuevas quedan en el MISMO CDN (`ejemplo.com/company/<cuenta>/images/`) que
  las viejas: el comprobador necesita la lista de ids válidos (`VALIDOS`), no el host.

## Alternativa: imágenes en Shopify Files

Para un correo suelto (Marca2 CL «nuevo envase», 13-nov) las imágenes se subieron a **Archivos de
Shopify** en vez del CDN de Klaviyo (`scripts/correo_suelto/_sube_imgs.py`: `stagedUploadsCreate` →
POST multipart → `fileCreate` → esperar `READY`; guarda `urls.json`). Ver `correos-sueltos-y-listas.md`.
