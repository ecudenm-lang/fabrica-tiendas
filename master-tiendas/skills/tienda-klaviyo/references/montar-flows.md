# Montar los 5 flows de una marca nueva (paso a paso con el plugin)

Cómo lo hicimos de verdad tres veces: **canela UK** (11-ago-2026), **ajo UK** (25-ago) y
**Marca4 Chile** (5-sep, encendido 9-sep). El briefing completo con las trampas es
`INSTRUCCIONES_KLAVIYO.md` (léelo entero primero); este archivo es la versión operativa con las
rutas del plugin. Ejemplos de cierre: `ejemplos/ESTADO_marca4_cl.md` y `ejemplos/ESTADO_ajo_uk.md`.

Convenciones de este archivo:
- `SK` = `<plugin>/skills/tienda-klaviyo` · `W` = `tiendas/<slug>/klaviyo/` (carpeta de trabajo de la marca).
- Los scripts de `scripts/marca4/` son **moldes**: se copian a `W`, se cambian rutas, marca,
  paleta y textos (todo lo marcado `# MARCA:`) y se corren desde ahí. Nunca se corren tal cual.

---

## 0 · Antes de tocar nada (lo que hay que pedir)

| qué | de dónde (`marca.json`) | si falta |
|---|---|---|
| API key PRIVADA de Klaviyo de la cuenta destino (escritura Flows, Templates, Images; lectura Lists, Metrics, Segments) | fuera del plugin: variable `KLAVIYO_API_KEY` o un .txt fuera del proyecto | checklist humano |
| Shopify conectado a esa cuenta Klaviyo (sin esto no existen «Placed Order», «Checkout Started», «Viewed Product») | `klaviyo.cuenta` | checklist humano |
| la lista del popup (en nuestras cuentas: «Email List») | `klaviyo.lista_principal` | preguntar |
| remitente `Marca <contacto@dominio>` y **el buzón existe** (es reply-to y sale en el FAQ) | `klaviyo.remitente`, `marca.dominio` | checklist humano |
| DMARC del dominio (con `p=none` envía sin problema) | — | mirar el DNS |
| promesa, garantía, envío, cifras de prueba social **de la PDP** (no se inventan) | `oferta`, `producto` | leer la PDP en vivo |
| paleta y logo PNG | `identidad.paleta`, `identidad.logo` | preguntar |
| los 4 códigos de descuento o permiso para crearlos | `oferta.codigo_descuento` (+ ver `codigos-descuento-shopify.md`) | preguntar |
| ¿draft o live al terminar? | — | **por defecto draft** |

Poner la key en la sesión (PowerShell): `$env:KLAVIYO_API_KEY = Get-Content RUTA\klaviyo_key.txt`
· (bash): `export KLAVIYO_API_KEY=$(cat RUTA/klaviyo_key.txt)`.

**Comprobar a qué cuenta apunta el MCP de Klaviyo antes de usarlo.** En nuestro caso el MCP
conectado era otra cuenta (Marca2 Chile / NML, `KLV028`) y daba 404 sobre plantillas que sí
existían en `KLV017`. Para los flows: **siempre la API con la key**.

---

## 1 · Exportar la base y leerla

La base por defecto son los 5 flows de Marca4 CL que ya están en
`SK/assets/export_marca4_cl/` (exportados el 03-nov-2026; 22 correos 7/4/1/8/2). Si la cuenta
destino ya tiene flows parecidos, exportar los suyos (solo lee):

```bash
python SK/scripts/paquete/exporta_flows.py --out W/export_base --todos
python SK/scripts/paquete/exporta_flows.py --out W/export_base KLV056 KLV061   # solo esos
```

Sale `flows/<id>.json` (definición cruda), `templates/<flow>/E<n>__<tpl>.html` (la COPIA que ve el
lector), `ids_referenciados.json` (listas/métricas con NOMBRE) y `ESTRUCTURA_FLOWS.md` (árbol legible).

Leer `ESTRUCTURA_FLOWS.md` y los HTML y anotar: cada **enlace** (dominio, rutas, Instagram,
`/discount/CODIGO`), cada **color**, cada **imagen** (`ejemplo.com/company/<cuenta>/images/<id>`),
cada **texto de marca/producto/promesa** y cada **código**.

**Mirar las imágenes, no solo el HTML.** El mensaje del producto vive dentro de los JPEG. Hacer
una hoja de contacto y clasificarlas una por una (molde: `ejemplos/CLASIFICACION_ajo_uk.md`).
Truco con la base Marca4: el papel de cada imagen de `export_marca4_cl` sale de invertir
`SK/assets/ejemplos_mapas_vp/mapa_imgs.json` (url nueva → id viejo → archivo `A1_duda.jpg`, `C2_hero.jpg`…).

## 2 · Imágenes nuevas → `imagenes-correo.md`

Fotos generadas (registro STOCK FELIZ) + capa de tipo compuesta en código + logos de cromo, y
subida al CDN de Klaviyo con `mapa_imgs.json`. Sin esto no se transforma nada.

## 3 · Transformar las 22 plantillas

Copiar `SK/scripts/marca4/transforma_vp.py` a `W/transforma.py` y cambiar:
- `DOMINIO`, `MARCAS_AJENAS` (añadir el dominio de la base: con la base VP, `https://ejemplo.com`),
  `INSTAGRAM_VIEJO`, `RUTAS` (cada ruta comprobada con un GET en la tienda nueva: `/pages/contacto` daba
  404 y era `/pages/contact`), `ROTAS`, `CORREO`;
- `PALETA` viejo → nuevo;
- `imagenes()`: el regex lleva la cuenta de ORIGEN de las imágenes (`KLV017`);
- `COPY`: primero **códigos** (contienen la marca), después **marca**, después **promesa/deseo**,
  garantía, envío; y la regex del código partido por etiqueta (`MARCA<span>CLUB10</span>`);
- `PROHIBIDO`: marca vieja, producto viejo, códigos viejos, rutas viejas, cifras viejas.

Cambiar también lo que haría mentir al correo (fecha 5-sep): si el envío ya es gratis siempre,
«te sumamos envío gratis 48 h» pasa a otra cosa (en VP: «90 días para decidir»); garantía y cifras = las de la PDP.

Comprobar con el molde `crea_plantillas_vp.py` (copiado a `W/`, apuntando `BASE`, la carpeta de
entrada y el prefijo del nombre `VP CL`):

```bash
python W/crea_plantillas.py            # ensayo: transforma + comprueba las 22; escribe tpl_<marca>/
```

**Compuerta técnica:** no se crea ninguna plantilla hasta que las 22 den **0 fallos** (prohibidos,
enlaces a otros dominios, imágenes sin sustituir). `VALIDOS` = ids de imágenes nuevas (salen de
`mapa_imgs.json`); sin eso el comprobador da falsos positivos porque las nuevas viven en el mismo CDN.

## 4 · Asuntos y previews

No están en la plantilla: van en la definición del flow. Uno por correo (en VP, el diccionario
`CORREOS` de `crea_flows_vp.py`; con el importador, un `textos.json`
`{"<flow_id>/E1": {"subject_line": "...", "preview_text": "..."}}`). Variables válidas:
`{{ first_name|default:'Hey' }}`. Copy agresivo, sin hedging (regla de la casa).

## 5 · Códigos y remitente → `codigos-descuento-shopify.md`

Remitente igual en los 22: `Marca <contacto@dominio>`.

## 6 · Crear plantillas y flows (en draft)

Antes: **decidir el trigger**. Los flows clonados heredan el trigger del original y
`POST /api/flows` los deja **LIVE** aunque la respuesta diga draft. Mirar que no haya otro flow
vivo con el mismo trigger y, si conviven dos marcas/países en la cuenta, apuntar a la lista o
segmento correcto.

**Camino A · importador genérico** (re-mapea listas/métricas por nombre, crea plantillas CODE,
crea el flow y lo baja a draft en el mismo paso; escribe `mapa_import.json` en el directorio actual):

```bash
cd W
python SK/scripts/paquete/importa_flows.py --export SK/assets/export_marca4_cl \
    --html W/html_transformados --textos W/textos.json \
    --prefijo "MARCA PAIS" --from-email correo@ejemplo.com --from-label "Marca"      # ensayo
python SK/scripts/paquete/importa_flows.py ... --crear                                    # escribe
```
`--html` = misma estructura que `export_.../templates` (`<flow_id>/E<n>__<tpl>.html`) pero
transformada. Si una lista/métrica no se resuelve por nombre: `--mapa ids.json` `{"id_origen": "id_destino"}`.
`--solo ID1,ID2` para importar algunos. **POR CONFIRMAR:** `importa_flows.py` se escribió el 03-nov
para el paquete y no consta que se haya corrido con `--crear` contra una cuenta real; la receta
que implementa sí se usó tres veces. Correr primero el ensayo y revisar la salida.

**Camino B · moldes de Marca4** (el que se usó de verdad): `crea_plantillas_vp.py --crear`
(crea las 22 como `VP CL <FLOW>-E<n>`, escribe `mapa_plantillas.json`) y luego
`crea_flows_vp.py` (ensayo) → `crea_flows_vp.py --crear` (lee `def/def_<id>.json` = la respuesta
cruda del GET del flow base, que es el mismo formato que `export_.../flows/<id>.json`; hace PATCH a
draft y GET; escribe `mapa_flows.json`).

La receta por dentro (por si hay que hacerlo a mano):
- plantilla: `POST /api/templates/` con `editor_type: "CODE"` y el `html`;
- flow: `POST /api/flows/` `{name, definition}`; en cada acción `id` → `temporary_id`; `time-delay`
  con `unit` ≠ `days` pierde `delay_until_weekdays` y `delay_until_time`; `send-email`: `template_id`
  nuevo, **sin `message.id`**, asunto/preview/remitente nuevos; ids de lista y métricas re-mapeados;
- en el acto: `PATCH /api/flows/<id>/` `{"status": "draft"}` y **GET para verificar**.

## 7 · Auditar las COPIAS y verificar triggers → `encendido-y-auditoria.md`

## 8 · ✋ Compuerta del usuario y encendido → `encendido-y-auditoria.md`

## 9 · Cierre

`W/ESTADO.md` como `ejemplos/ESTADO_marca4_cl.md`: tabla de flows (nombre, id, nº correos,
base), triggers, códigos, remitente, qué cambió respecto del original y por qué, trampas nuevas y
lo abierto (encender, buzón, preview en móvil). Ids siempre, estado verificado por GET. Los ids
nuevos van a `marca.json → klaviyo.flows` y a `ESTADO.json`.

## Detalles de la API (los que muerden)

- `revision: 2025-07-15`. Con `2024-10-15` el `additional-fields[flow]=definition` da error.
- Cabeceras: `Authorization: Klaviyo-API-Key <key>`, `revision`, `accept: application/vnd.api+json`;
  en POST/PATCH `content-type: application/vnd.api+json`. Cuerpo UTF-8.
- 429 = rate limit: esperar y reintentar (los scripts ya lo hacen).
- Windows: los heredocs de bash rompen `\1` de los regex → scripts con la herramienta Write.
  PowerShell `Get-Content -Raw` + `ConvertTo-Json` serializa mal el HTML (400): hacerlo en Python.
  JSON con BOM → `utf-8-sig`.
- Los bloques `{% if feeds.|index:N %}` heredados renderizan vacío (feed sin nombre): inofensivo.
