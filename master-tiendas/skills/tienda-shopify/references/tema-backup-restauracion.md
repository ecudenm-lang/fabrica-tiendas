# Temas: cuál tocar, respaldar, publicar y restaurar

Fuentes: `ARCHIVO_MARCA2.md` (tema publicado sin avisar, 04/05-oct; restauración del 12-nov),
`ARCHIVO_MARCA4_CONSTRUCCION.md` (backup_tema y `--revertir`), CLAUDE.md §5.

## 1 · ¿Qué tema estoy tocando?

1. `GET themes.json` y buscar `role == 'main'` (el publicado). **El equipo publica temas sin avisar**: el
   04-oct 23:58 publicaron «Marca2 - Cyber Fase 4 (QA)», copia del anterior con nuestros cambios hasta el
   02-oct; lo que se editó en el tema viejo después dejó de verse.
2. Por eso `scripts/conexion/_cl.py` trae `TEMA = None` → `asset()` resuelve el publicado en cada corrida
   (`tema_main()`). Los scripts que tienen `TEMA = <id>` fijo (los de Marca4 y Marca1) hay que mirarlos
   contra `themes.json` antes de correr.
3. Si se trabaja en un tema SIN publicar (para QA), se mira con `?preview_theme_id=<id>`; una plantilla se
   previsualiza sin asignar con `/products/<handle>?view=<sufijo>`.

## 2 · Respaldar antes de pisar (siempre)

Patrón de la casa, igual en todos los scripts que escriben:

- Leer el asset → escribirlo en `backup_tema\_<clave>_<tema>_<fecha>.json|liquid` (o en una carpeta
  `backup_<AAAAMMDD_HHMMSS>\` con `clave.replace('/', '__')`) → recién ahí `PUT`.
- **Los scripts repetibles leen del respaldo, no del vivo** (`_ctas_kaching.py`, `_ahorro_real_cyber.py`,
  `_pdp_mx.py`): así correrlos dos veces no aplica el cambio dos veces.
- Flags estándar: `--seco` (muestra el diff, no sube), `--revertir`/`--quita`/`restaura` (vuelve al backup).
- Los respaldos son DATOS de la marca: van en `tiendas/<slug>/shopify/backup/`, nunca en el plugin.

## 3 · Editar un template JSON sin romperlo

- `json.loads` → modificar el objeto → `json.dumps(ensure_ascii=False, indent=2)` → `json.loads` de
  validación → PUT. **Nada de `re.sub` sobre el JSON crudo** (se comió comillas y dejó el asset inválido, 30-ago).
- Los templates traen un comentario `/* … */` arriba: separarlo y volver a ponerlo (ver `cuerpo_json()` en
  `scripts/tema_backup_y_masivos/_restaura.py`).
- Reemplazo LITERAL sobre valores de texto, nunca por fragmento ambiguo: un reemplazo por fragmento pisó pregunta
  Y respuesta del drawer de garantía (30-ago).
- `disabled: true` en una sección no se quita escribiendo sus settings: hay que borrar la clave.
- Checkbox con booleanos de Python (`True`), nunca la cadena `'True'` (Shopify la normaliza a `false`; 4-sep, los
  iconos SVG «se reiniciaron solos» por eso).
- TRAMPA (05-oct): si se sube la plantilla justo después de la sección que define un setting nuevo, Shopify bota
  el setting sin error. Reintentar tras unos segundos (`_cyber_col_precios.py` lo hace).

## 4 · Verificar que entró

- Releer el asset DOS veces (la primera lectura tras un PUT puede venir de caché). En el render público, releer
  con cache-buster `?cb=<timestamp>`; el `asset()` de la API **no** admite `?cb=` en la clave (404).
- El render en vivo puede tardar minutos (`CF-Cache=DYNAMIC`). No concluir «el PUT no entró» sin la doble
  lectura.
- Verificar con una **aserción** (ver `qa-movil-aserciones.md`), no a ojo.

## 5 · Restaurar un cambio masivo sin pisar al equipo

`scripts/tema_backup_y_masivos/_restaura.py` (12-nov, Marca2 CL) es el molde:

1. Al publicar se guardan dos copias por archivo: el original (`clave`) y lo que publicamos (`clave.publicado`),
   más un `MANIFIESTO.json` con `tema_id`, `tema`, `archivos` y `paginas`.
   POR CONFIRMAR: `_quita_plazos.py` solo escribe el original; las `.publicado` y el manifiesto de ese backup se
   escribieron en la misma sesión aparte. Un `quita/restaura` genérico debería escribir los tres.
2. Al restaurar, por cada archivo del tema publicado ACTUAL:
   - si `actual == publicado` → vuelve entero al original;
   - si el equipo lo tocó → JSON: se arma el mapa «texto nuestro → texto original» recorriendo los dos árboles
     y se aplica campo a campo; liquid/HTML: se reemplaza trozo a trozo con `difflib` (solo si el trozo aparece
     una vez);
   - si el tema publicado cambió → trabaja sobre el nuevo con las mismas claves.
3. Respalda el estado actual en `restaura_<fecha>\` antes de escribir.
4. `python _restaura.py --seco` primero.

## 6 · Archivos (Files) y el logo

- Subir un archivo: `stagedUploadsCreate` → POST multipart a la URL firmada → `fileCreate`; esperar
  `fileStatus == READY` y `image.url` (patrón en `scripts/rebrand/_sube_logo.py`, `scripts/clonar/_sube_imagenes.py`).
- **Reemplazar una imagen sin cambiar su URL ni su posición**: `fileUpdate` con `originalSource` (sube el nuevo
  binario al MISMO MediaImage). Lo usa `scripts/tema_backup_y_masivos/_fotos.py`; sirve para fotos de galería que
  también se usan en páginas.
- **image_picker en `settings_data.json`**: el 30-ago (Marca4) entró por REST con
  `shopify://shop_images/<nombre>`. El 30-sep (Marca2 AR) el REST dio **422 «must be a valid shopify url»** y
  entró por GraphQL `themeFilesUpsert`, pero SOLO con un nombre de Files sin sufijo uuid: si se re-sube con el
  mismo nombre, Shopify crea `nombre_<uuid>.png` y lo rechaza → `fileDelete` del viejo y subir con el mismo nombre.
