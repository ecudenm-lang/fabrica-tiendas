# Verificar, auditar, encender (y apagar)

Orden real: crear en draft → **verificar estructura y trigger** → **auditar las copias** → preview
en móvil → ✋ OK del usuario → encender → GET. Scripts: `scripts/auditoria/verifica_flows.py`,
`scripts/auditoria/auditoria_final.py` (los dos del ajo UK, 25-ago-2026) y
`scripts/marca4/enciende_vp.py` (Marca4, 9-sep). Todos leen la key de `KLAVIYO_API_KEY`.

## 1 · Verificar estructura y trigger (antes de encender)

`verifica_flows.py` (copiarlo a `W/` y cambiar las rutas de `mapa_plantillas.json` y
`mapa_flows.json`, `ORIG` = flow nuevo → original, `ESPERADOS` = nº de correos 7/4/1/8/2):

```bash
python W/verifica_flows.py
```

Para cada flow imprime: estado, nº de `send-email` contra lo esperado, si las plantillas son las
nuevas, si el **trigger heredado** es igual al del original (y el trigger en crudo) y el asunto de
cada correo.

**Por qué va primero:** cada flow clonado HEREDA el trigger de su original. Si se enciende con el
trigger de otra marca/país, manda correos a la audiencia equivocada y eso no se deshace. Es el
único riesgo real de todo el trabajo. Triggers de nuestra base (cuenta `KLV017`): lista «Email List»
`KLV023` · «Checkout Started» `KLV070` · «Viewed Product» `KLV041` · «Placed Order» `KLV051`
(los de otra cuenta se re-mapean por nombre). Si conviven dos marcas/países en la misma cuenta,
apuntar el trigger a la lista o segmento propio.

**POR CONFIRMAR:** el flow apunta a las COPIAS de las plantillas (ids nuevos), así que la línea
«plantillas del ajo: n de n» puede marcarlas como ajenas aunque estén bien. La prueba que vale es
la auditoría de las copias (paso 2).

## 2 · Auditar LAS COPIAS (no tus plantillas)

Al crear un flow Klaviyo **copia** cada plantilla, le da id nuevo y la deja **read-only** (PATCH
da 404). El lector ve esas copias. Auditar las 22 que creaste no prueba nada (en el ajo, el
comprobador las marcó «de canela» porque no reconocía los ids).

Dos maneras, las dos usadas:

- **`auditoria_final.py`** (ajo UK): comprueba que los flows VIEJOS estén en draft, que los
  nuevos estén en el estado esperado (el script espera `live`: cambiarlo a `draft` si se audita antes
  de encender), baja el HTML de cada copia y busca `PROHIBIDO` + enlaces sin el locale (`/en-uk/`).
  Ajustar `CANELA` (viejos), `AJO` (nuevos), `PROHIBIDO` y el patrón de dominio.
- **Re-exportar y comprobar** (Marca4, la que dice `INSTRUCCIONES_KLAVIYO.md` §4 paso 7):
  ```bash
  python SK/scripts/paquete/exporta_flows.py --out W/export_nuevos ID1 ID2 ID3 ID4 ID5
  ```
  y correr `comprueba(html, VALIDOS)` de `W/transforma.py` sobre cada
  `W/export_nuevos/templates/*/*.html`.

Meta: **22/22 limpias**, 0 términos prohibidos, 0 enlaces a otros dominios, 0 imágenes viejas,
0 enlaces sin locale (si la tienda tiene mercados).

Si algo sale sucio: arreglar la plantilla SUELTA y **recrear el flow** (las copias no se editan).

## 3 · Ver los correos

Por API está todo verificado, pero falta verlo renderizado: al menos un correo por flow en móvil
(Klaviyo → preview o «send test»). Quedó abierto en el ajo y en VP; hacerlo antes de pedir el OK.
El MCP de Klaviyo sirve para esto (`render_email_template`, `create_template_preview_send_job`)
**solo si está conectado a ESA cuenta** (en la nuestra no lo estaba: 404).

## 4 · ✋ Compuerta del usuario

El usuario ve los correos y dice «enciende». Antes de encender, confirmar:
- el **buzón del remitente existe** (VP esperó del 5 al 9-sep por `correo@ejemplo.com`);
- **no hay otros flows vivos con el mismo trigger** (si no, dos bienvenidas). Los viejos se dejan en
  `draft`, **no archivados**, y se guarda su estado previo en un JSON para poder revertir (ajo:
  `_canela_estado_previo.json`).

## 5 · Encender / apagar

Molde `enciende_vp.py` (lee `mapa_flows.json` nombre → id; cambiar la ruta):

```bash
python W/enciende.py --live     # PATCH status=live a los 5 + GET de cada uno
python W/enciende.py --draft    # los 5 a draft (revertir)
```

Imprime el estado REAL tras el GET y avisa `!!! NO CAMBIO`. A mano:
`PATCH /api/flows/<id>/` `{"data":{"type":"flow","id":"<id>","attributes":{"status":"live"}}}`.

Tras encender: GET de la lista de flows de la cuenta y confirmar que la marca nueva es la única
dueña de sus triggers (VP 9-sep: 5/5 live, los otros 15 de la cuenta en draft).

## Historia que justifica el orden

- **Ajo UK, 25-ago:** los 5 flows nacieron `live` (el POST respondió draft, el GET ya decía live).
  Salió bien porque el trigger heredado era el correcto y canela estaba apagada, pero el orden fue
  el equivocado: si el trigger no sirve, sale enviando. Desde ahí, PATCH a draft en el mismo script.
- **Marca4, 5-sep:** creados y bajados a draft al instante; encendidos el 9-sep con OK del
  usuario y buzón creado.
- **Canela UK, 11-ago:** se encendieron con el trigger heredado de los flows en español y quedó
  pendiente apuntarlos a una lista UK (ver `historial-cuentas.md`).
