# Cómo montamos los flows de Klaviyo — instrucciones para otro Claude

> Para: el Claude que tiene que montar los 5 flows de email de una marca nueva, igual que los
> hicimos tres veces en Agencia (canela UK, ajo UK y Marca4 Chile, ago-sep 2026).
> Este archivo es tu briefing. Léelo entero antes de tocar nada. Todo lo de aquí lo probamos
> en vivo; las trampas de la sección 6 nos costaron horas.

> **Nota del plugin (17-nov-2026).** Copia de `D:\CarpetaAnterior\KLAVIYO_PAQUETE\INSTRUCCIONES_KLAVIYO.md`
> (03-nov-2026), sin cambios de fondo. En el plugin las rutas cambian: `exporta_flows.py` e
> `importa_flows.py` → `scripts/paquete/`; `referencia_marca4/*.py` → `scripts/marca4/`;
> `export_marca4_cl/` → `assets/export_marca4_cl/`; `BRIEF_FOTOS.md`, `CLASIFICACION.md` y
> los `ESTADO.md` → `references/ejemplos/`. La key ya no se lee de un .txt fijo: `--key RUTA.txt`
> o la variable `KLAVIYO_API_KEY`. El paso a paso con los comandos del plugin está en
> `montar-flows.md`.

---

## 0 · Lo que hay en esta carpeta

| archivo | qué es |
|---|---|
| `INSTRUCCIONES_KLAVIYO.md` | esto |
| `export_marca4_cl/` | **la estructura completa de los 5 flows que tenemos en vivo** (Marca4 Chile), exportada por API el 03-nov-2026 |
| `export_marca4_cl/ESTRUCTURA_FLOWS.md` | el árbol legible de cada flow: trigger, filtros, esperas, splits, asunto y preview de cada correo |
| `export_marca4_cl/flows/<id>.json` | la definición cruda de cada flow (lo que devuelve la API) |
| `export_marca4_cl/templates/<flow>/E<n>__<tpl>.html` | el HTML de los 22 correos, tal cual los ve el lector |
| `export_marca4_cl/ids_referenciados.json` | listas y métricas que usan los flows, con NOMBRE (para re-mapearlas en otra cuenta) |
| `exporta_flows.py` | exporta flows de cualquier cuenta (solo lee) |
| `importa_flows.py` | recrea los flows exportados en otra cuenta (ensayo por defecto; `--crear` escribe y los deja en **draft**) |
| `referencia_marca4/` | los scripts reales que usamos para Marca4: `transforma_vp.py` (el motor de cambio de marca), `crea_plantillas_vp.py`, `crea_flows_vp.py`, `sube_imgs_vp.py`, `enciende_vp.py`, `compositor_vp.py` + `composiciones_vp.py` (imágenes), `BRIEF_FOTOS.md`, `CLASIFICACION.md`, `ESTADO.md` (el cierre de Marca4) |

Los scripts de `referencia_marca4/` tienen rutas de nuestra máquina (`D:/CarpetaAnterior/...`).
Son el **molde**, no se corren tal cual: cópialos, cambia rutas, marca, paleta y textos.

---

## 1 · Los 5 flows (la estructura que funciona)

22 correos en total. Detalle completo en `export_marca4_cl/ESTRUCTURA_FLOWS.md`.

| flow | trigger | filtro de entrada | correos | ritmo |
|---|---|---|---|---|
| **Welcome** | se suma a la lista «Email List» (el popup) | nunca compró (Placed Order = 0, de siempre) | 7 | E1 cupón al instante → 12 h → split «¿abrió?»: si NO abrió, reenvío del cupón a 1 día y se une a la serie; luego historia, bestsellers, prueba social, «tu 10% vence mañana», cada 1-2 días. Al final marca `Completed Welcome Series = true` |
| **Carrito abandonado** | métrica «Checkout Started» (Shopify) | no compró desde que entró al flow | 4 | 5 min → 3 h → 6 h (aquí el cupón 10%) → 23 h «últimas horas» |
| **Browse abandonment** | métrica «Viewed Product» | no inició checkout ni compró, y no pasó por el flow en 30 días | 1 | 2 h |
| **Post compra** | métrica «Placed Order» (Shopify) | — | 8 | 5 min → split por nº de compras: **1ª compra** (gracias → 3 d envío → 25 d a las 11:00 regalo 5%) · **2ª compra** (volviste → 3 d envío → 25 d cross-sell) · **3+** (VIP 10% permanente → 33 h envío) |
| **Winback** | métrica «Placed Order» | no volvió a comprar desde que entró | 2 | 75 días → 15 días |

Códigos de descuento que usan los correos (se crean en Shopify, 10% storewide, una vez por
cliente): uno de **bienvenida**, uno de **carrito**, `VIP10` (cliente de 3+ compras) y uno de
**gracias 5%** (post compra). En Marca4 fueron `MARCACLUB10`, `MARCA410`, `VIP10`, `GRACIAS5`.

---

## 2 · ¿Se puede exportar la estructura? Sí

Klaviyo no tiene botón de «exportar flow», pero la API sí lo da:

```
GET https://a.klaviyo.com/api/flows/<id>/?additional-fields[flow]=definition
headers: Authorization: Klaviyo-API-Key <key> · revision: 2025-07-15 · accept: application/vnd.api+json
```

Devuelve el flow entero: trigger, filtros, cada acción (`send-email`, `time-delay`,
`conditional-split`, `update-profile`) con sus enlaces, y en cada correo el `template_id`, el
asunto, el preview y el remitente. El HTML de cada correo sale de `GET /api/templates/<template_id>/`.

`exporta_flows.py` hace las dos cosas y además traduce los ids a nombres:

```bash
python exporta_flows.py --key mi_key.txt --out export_mimarca FLOW_ID1 FLOW_ID2 ...
python exporta_flows.py --key mi_key.txt --out export_mimarca --todos
```

Y `importa_flows.py` hace el camino de vuelta en otra cuenta (ver sección 4, paso 6).

---

## 3 · Antes de empezar: lo que tienes que pedirle al usuario

1. **Una API key privada de Klaviyo** de la cuenta destino, con permisos de escritura en
   *Flows, Templates, Images* y de lectura en *Lists, Metrics, Segments*. Guárdala en un .txt fuera
   del proyecto y léela desde ahí; **nunca la pegues dentro de un script ni de un archivo
   que se comparta.**
2. **Que Shopify esté conectado a esa cuenta Klaviyo** (si no, no existen las métricas
   «Placed Order» / «Checkout Started» / «Viewed Product» y el importador se para).
3. **La lista del popup** (en nuestro caso «Email List»).
4. **Marca, dominio, remitente** (`contacto@<dominio>`): el buzón **tiene que existir** antes de
   encender, porque es el reply-to y el correo que sale en el FAQ de los correos. Mirar el DMARC del
   dominio (`p=none` deja enviar sin problemas).
5. **Producto, promesa, garantía, envío, cifras de prueba social** (las que ya declara la PDP; no
   inventar cifras), paleta de color, logo en PNG.
6. **Los 4 códigos de descuento** (o permiso para crearlos en Shopify).
7. **¿Encender o dejar en draft?** Por defecto: draft. Encender es decisión del usuario.

---

## 4 · El proceso, paso a paso

### Paso 1 · Exportar la base
Exporta los flows que vas a clonar (los de esta carpeta, o los de la cuenta del usuario si ya tiene
unos parecidos) con `exporta_flows.py`. Lee `ESTRUCTURA_FLOWS.md` y los HTML. Identifica:
- cada **enlace** (dominio, rutas, Instagram, `/discount/CODIGO`),
- cada **color** de marca del HTML,
- cada **imagen** (todas viven en `ejemplo.com/company/<cuenta>/images/<id>...`),
- cada **texto de marca/producto/promesa** y cada **código** de descuento.

**Mira las imágenes, no solo el HTML.** El mensaje del producto vive DENTRO de los JPEG
(titulares, sellos, «envío gratis», cifras). Auditar el HTML da cero menciones del producto viejo
aunque cada correo lo grite en las fotos. Haz una hoja de contacto de todas las imágenes y
clasifícalas una por una (ver `referencia_marca4/CLASIFICACION.md`).

### Paso 2 · Las imágenes nuevas
Las imágenes de correo **no son fotos: son foto + tipografía** (a veces 12-20 textos).
- Solo se **genera la foto** (nosotros: nano banana / gpt-image en Higgsfield, con el envase como
  imagen de referencia; en el MCP de Higgsfield el rol es `image_references`, y hay que mandar
  `medias`, si no ignora la referencia).
- **La capa de texto se compone en código** (PIL + Montserrat): nítida, copy exacto, paleta exacta.
  Ver `compositor_vp.py` y `composiciones_vp.py`. Montserrat **no tiene ★**: dibujar las estrellas
  como polígono.
- Cada imagen nueva conserva el **papel y el tamaño** de la que reemplaza (mismo sitio en el correo).
- Registro: **STOCK FELIZ** — gente sonriendo, luz limpia, casa luminosa, de la edad y el país del
  cliente. Es al revés que en los anuncios (allí lo documental); en un correo se quiere calidez de
  marca. Ver `BRIEF_FOTOS.md`.
- Logos: revisa los PNG del cromo (cabecera y pie). En la plantilla vieja eran de otras marcas y,
  como son blancos sobre transparente, en una hoja de contacto se ven negros y se escapan.
- Subir al CDN de Klaviyo: `POST /api/images/` multipart (`file`, `name`, `hidden=false`).
  **Límite 5 MB** → lado máx. 1200-1400 px, JPG calidad ~88. Guarda un `mapa_imgs.json`
  `{id_viejo(8 chars): url_nueva}` (ver `sube_imgs_vp.py`).

### Paso 3 · Transformar las plantillas
Un motor de 4 pasadas verificables (ver `transforma_vp.py`):
1. **ENLACES**: dominios de otras marcas → el nuevo; Instagram; rutas que no existen en la tienda
   nueva (comprobar cada una con un GET: p. ej. `/pages/contacto` daba 404 y era `/pages/contact`);
   URLs rotas heredadas (`comdiscount`, `htthttps`); correo de contacto.
2. **PALETA**: cada hex viejo → el nuevo (mayúsculas y minúsculas).
3. **IMÁGENES**: regex sobre la URL de cloudfront por id → url nueva.
4. **COPY**: primero los **códigos** (contienen la marca), después la **marca**, después la
   **promesa** (el deseo del producto), garantía, envío. Ojo con un código partido por una etiqueta
   (`MARCA<span>CLUB10</span>`): se cose con regex conservando la etiqueta.

Y una función **`comprueba()`** con una lista de **PROHIBIDOS** (marca vieja, producto viejo,
códigos viejos, rutas viejas) + «0 enlaces a otros dominios» + «0 imágenes sin sustituir».
**No se crea ninguna plantilla hasta que las 22 den cero fallos.**

Además, cambia lo que la marca nueva hace distinto y que haría mentir al correo: si el envío ya es
gratis siempre, un «te sumamos envío gratis» es falso; la garantía y las cifras tienen que ser las
de la PDP.

### Paso 4 · Asuntos y previews
Los asuntos/previews **no están en la plantilla**, están en la definición del flow. Escribe uno por
correo (en Marca4: el diccionario `CORREOS` de `crea_flows_vp.py`). Se pueden usar variables
(`{{ first_name|default:'Hey' }}`).

### Paso 5 · Códigos y remitente
Crear en Shopify los códigos que nombran los correos (10%, storewide, una vez por cliente).
Remitente igual en los 22: `Marca <contacto@dominio>`.

### Paso 6 · Crear plantillas y flows
Dos caminos, el mismo resultado:

**A · con `importa_flows.py`** (genérico):
```bash
# ensayo: resuelve listas/métricas por nombre en la cuenta destino y comprueba que hay HTML para cada correo
python importa_flows.py --key key_destino.txt --export export_marca4_cl --html html_transformados \
    --textos textos.json --prefijo "MARCA CL" --from-email correo@ejemplo.com --from-label "Marca"
# de verdad
python importa_flows.py ... --crear
```
`--html` apunta a una carpeta con la misma estructura que `export_.../templates` pero con los HTML ya
transformados. `textos.json` = `{"<flow_id>/E1": {"subject_line": "...", "preview_text": "..."}}`.
Si una lista/métrica no se resuelve sola, pásala con `--mapa ids.json` `{"id_origen": "id_destino"}`.

**B · con los scripts de Marca4** (`crea_plantillas_vp.py` y `crea_flows_vp.py` adaptados).

La receta por dentro, por si tienes que hacerlo a mano:
- Plantilla: `POST /api/templates/` con `editor_type: "CODE"` y el `html`.
- Flow: `POST /api/flows/` con `{name, definition}` donde la definición es la exportada con:
  - cada acción: `id` → **`temporary_id`** (los `links` y `entry_action_id` ya usan ese valor);
  - `time-delay` con `unit` distinto de `days`: **quitar** `delay_until_weekdays` y `delay_until_time`;
  - `send-email`: `template_id` nuevo, **quitar `message.id`**, asunto/preview/remitente nuevos;
  - ids de lista y métricas re-mapeados a los de la cuenta destino.
- Inmediatamente: `PATCH /api/flows/<id>/` `{"status": "draft"}` y **GET para verificar**.

### Paso 7 · Auditar LAS COPIAS, no tus plantillas
Al crear el flow Klaviyo **copia** cada plantilla y le da un id nuevo. Las que ve el lector son esas
copias. Re-exporta los flows recién creados con `exporta_flows.py` y corre `comprueba()` sobre los
HTML exportados: 22/22 limpias, 0 prohibidos, 0 dominios ajenos, 0 imágenes viejas.
Mira a ojo en móvil al menos un correo por flow (Klaviyo → preview, o «send test»).

### Paso 8 · Encender (solo cuando el usuario lo diga)
`PATCH /api/flows/<id>/` `{"status": "live"}` para cada uno y GET para verificar (`enciende_vp.py`).
Antes: que no haya OTROS flows vivos con el mismo trigger (si no, el cliente recibe dos bienvenidas).
Los viejos se dejan en `draft`, **no archivados**, para poder revertir; guarda su estado previo.

---

## 5 · Detalles técnicos de la API

- **`revision: 2025-07-15`**. Con `2024-10-15` el `additional-fields[flow]=definition` da error.
- Cabeceras: `Authorization: Klaviyo-API-Key <key>`, `revision`, `accept: application/vnd.api+json`,
  y `content-type: application/vnd.api+json` en POST/PATCH. Cuerpo en UTF-8.
- 429 = rate limit: esperar unos segundos y reintentar (los scripts ya lo hacen).
- Usa la **API con la key**, no el MCP de Klaviyo, salvo que confirmes que el MCP está conectado a
  ESA cuenta: en nuestro caso el MCP apuntaba a otra cuenta y daba 404 sobre plantillas que existían.

---

## 6 · Las trampas, por orden de daño

1. **`POST /api/flows` los deja LIVE**, aunque la respuesta diga `draft`. El GET inmediato ya dice
   `live`. Si el trigger sirve, **empieza a enviar**. Por eso: decide el trigger ANTES de crear y
   haz el PATCH a draft en el mismo script, justo después del POST.
2. **Klaviyo copia las plantillas al crear el flow y las copias quedan read-only** (PATCH da 404).
   Auditar las que creaste no sirve; y para corregir algo hay que arreglar la plantilla suelta y
   **recrear el flow**. Por eso todo tiene que estar limpio ANTES.
3. **El texto del producto vive en las imágenes**, no en el HTML (ver paso 1).
4. **Las imágenes nuevas suben al MISMO CDN que las viejas**: un comprobador que distinga viejo de
   nuevo por el host da falsos positivos. Pásale la lista de ids válidos (`VALIDOS` en
   `crea_plantillas_vp.py`).
5. **Los flows clonados heredan el trigger del original.** Si conviven dos marcas/países en la misma
   cuenta, apunta el trigger a la lista/segmento correcto o duplicarás envíos.
6. **Enlaces sin el locale correcto**: en una tienda con varios mercados (p. ej. `/en-uk/`) un enlace
   sin el prefijo lleva al lector a otro idioma y otra moneda, incluidos los `/discount/CODIGO`.
   En los correos de canela UK había 241 enlaces así, más 17 a otras marcas y 2 URLs rotas.
7. **Windows / shell**: los heredocs de bash rompen las barras invertidas de los regex (`\1` →
   `\x01`): escribe los scripts con la herramienta de escribir archivos, no con `cat <<EOF`. En
   PowerShell, `Get-Content -Raw` + `ConvertTo-Json` serializa mal el HTML (da 400): leer con
   `[System.IO.File]::ReadAllText` o, mejor, hacerlo en Python. Los JSON con BOM se leen con `utf-8-sig`.
8. Los bloques `{% if feeds.|index:N %}` que vienen en algunas plantillas renderizan vacío (feed de
   productos sin nombre). Es heredado e inofensivo; si se quiere mostrar producto, hay que crear el
   feed en Klaviyo.

---

## 7 · Cómo se entrega

Al terminar, deja un `ESTADO.md` en la carpeta de trabajo como el de
`referencia_marca4/ESTADO.md`: tabla de flows (nombre, id, nº de correos, base de la que salió),
triggers, códigos, remitente, qué se cambió respecto del original y por qué, trampas nuevas, y lo que
queda abierto (encender, buzón, preview en móvil). Ids siempre, y estado verificado por GET, no por
lo que respondió el POST.
