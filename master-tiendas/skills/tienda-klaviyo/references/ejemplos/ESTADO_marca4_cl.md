# Flows de Klaviyo de Marca4 Chile · estado (9-sep-2026)

**Los 5 flows están EN VIVO desde el 9-sep-2026** (el buzón correo@ejemplo.com ya
existe; encendidos con `enciende_vp.py --live` y verificados por GET, 5/5 live). Estuvieron en
`draft` del 5 al 9-sep. Cuenta Klaviyo `KLV017`. Se encienden con
`python enciende_vp.py --live`.

| flow | id | correos | base (ES de canela) |
|---|---|---|---|
| Welcome CL (ES) - Marca4 | `KLV056` | 7 | KLV011 |
| Carrito Abandonado CL (ES) - Marca4 | `KLV061` | 4 | KLV025 |
| Browse Abandonment CL (ES) - Marca4 | `KLV043` | 1 | KLV027 |
| Post Purchase CL (ES) - Marca4 | `KLV030` | 8 | KLV066 |
| Winback CL (ES) - Marca4 | `KLV072` | 2 | KLV019 |

Triggers heredados (verificados): lista **Email List** `KLV023` · **Checkout Started**
`KLV070` (Shopify) · **Viewed Product** `KLV041` · **Placed Order** `KLV051` (Shopify). Los 15
flows anteriores de la cuenta (canela ES, canela UK, ajo UK) están todos en `draft`, así que al
encender estos, Marca4 será el único dueño de esos disparadores.

## Lo que se hizo

- **Base: los 5 flows en ESPAÑOL de canela** (los «Marca1 World (clone)»), no los del ajo:
  ya traen el copy en español y la estructura de delays/splits.
- **12 fotos** con nano banana vía el MCP de Higgsfield (registro STOCK FELIZ, gente chilena
  50-70, envase MX por `image_references`). **12 de 12 OK a la primera**, etiqueta exacta.
  Están en `fotos/F01..F12.png`.
- **21 composiciones foto + tipo en código** (`composiciones_vp.py`, paleta verde
  `#0E5348` / naranja `#E8901A`) + **3 logos** Marca4 en PNG transparente del mismo tamaño
  que los viejos. En `finales/`. Subidas al CDN de Klaviyo (`sube_imgs_vp.py`,
  `mapa_imgs.json`: 27 ids viejos -> 24 archivos).
- **22 plantillas** transformadas (`transforma_vp.py`: enlaces, paleta, imágenes, copy) y
  creadas como `VP CL <FLOW>-E<n>` (`mapa_plantillas.json`). Auditoría final contra las
  COPIAS que cuelgan de los flows: **22/22 limpias**, 0 términos prohibidos, 0 enlaces a otros
  dominios, 0 imágenes viejas.
- **Códigos nuevos en Shopify** (storewide, 10%, una vez por cliente): **`MARCACLUB10`**
  (bienvenida) y **`MARCA410`** (carrito). Se reusan **`VIP10`** y **`GRACIAS5`**.
- Remitente en los 22: **Marca4 <correo@ejemplo.com>**. DMARC del dominio es
  `p=none`, así que Klaviyo puede enviar con ese from sin rebotes por política.

## Lo que cambió respecto del original de canela

- **Logos**: los 4 PNG de cromo eran Marca3 (3) y Marca1 (1) — se ven negros en una
  hoja de contacto porque son blancos sobre transparente. Los 4 sustituidos.
- **Envío gratis «en packs de dos frascos o más»** -> «a todo Chile, en todos los pedidos».
- **«Te sumamos envío gratis 48 h»** (WINBACK-E2) -> «90 días para decidir»: el envío ya es
  gratis siempre, presentarlo como extra sería mentir.
- **Garantía 60 -> 90 días**, **4,8 sobre 5 / +10.000** (las cifras que ya declara la PDP).
- **Deseo**: «cuidar tu corazón / tu azúcar» -> «cuidar tu vista»; «sin oler a remedio, sin
  pastillas pesadas» -> «sin gotas que arden, sin pastillas»; «nutricionistas» ->
  «especialistas».
- El **Instagram** apuntaba a `marca2.core`: ahora a la tienda. `/pages/contacto` (404 en la
  tienda nueva) -> `/pages/contact` (200).

## Trampas nuevas de esta tanda

1. **`generate_image_batch` sin `medias` ignora la referencia** aunque el prompt diga «the
   reference image». El rol para nano banana es **`image_references`**, no `reference`.
   Cuatro tiradas perdidas.
2. **Montserrat no tiene ★**: sale un cuadrado. Las estrellas van dibujadas como polígono.
3. **Los heredocs de bash mangan las barras invertidas** de los regex (`\1` -> `\x01`):
   los scripts se escriben con el Write tool, no con `cat <<EOF`. Ya estaba en el ancla y
   volvió a morder.
4. **Un código partido por una etiqueta** (`MARCA1<span>CLUB10</span>`) se escapa a un
   replace literal. Se cose con regex conservando la etiqueta y **sin tocar el espacio
   dentro de la etiqueta** (la primera versión dejó `<spanstyle=...>`).
5. **El MCP de Klaviyo NO es esta cuenta** (`render_email_template` da 404 sobre plantillas
   que existen): todo va por la API con la key de `tools\klaviyo_key.txt`.

## Abierto

- **Encenderlos**: `python enciende_vp.py --live` cuando el usuario lo diga.
- **El buzón `correo@ejemplo.com`** tiene que existir antes de encender: es el
  reply-to y el correo del FAQ de los correos.
- Los bloques `{% if feeds.|index:N %}` (feed de productos con nombre vacío) vienen así de
  los originales de canela que corrieron meses; renderizan vacío. Si algún día se quiere
  mostrar producto ahí, hay que crear un feed en Klaviyo y ponerle el nombre.
- Preview a ojo en móvil de un correo por flow (por API está todo verificado; renderizado no).
