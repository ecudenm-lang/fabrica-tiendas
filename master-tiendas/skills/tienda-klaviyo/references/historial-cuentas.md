# Historial: cuentas Klaviyo, flows montados y lecciones con fecha

Foto al 17-nov-2026 sacada de los archivos. **Antes de usar un id, verificarlo en vivo** (GET).

## Cuentas

| cuenta | de quién | cómo se entra | ojo |
|---|---|---|---|
| `KLV017` | Marca3 / Marca4 (canela ES y UK, ajo UK, Marca4 CL) | API con key privada (antes `D:\CarpetaAnterior\tools\klaviyo_key.txt`, en el plugin `KLAVIYO_API_KEY`) | **el MCP de Klaviyo NO es esta cuenta** (404 en plantillas reales) |
| `KLV028` | Marca2 Chile / NML | el MCP de Klaviyo conectado | aquí viven «NML \| Post-Purchase Flow» `KLV074`, la lista `KLV005` y el borrador `KLV010` |

Marca1 MX y Marca2 Argentina: **no se encontró trabajo de Klaviyo** en los archivos (POR CONFIRMAR si tienen cuenta).

## Flows montados en `KLV017`

| tanda | fecha | flows (Welcome · Carrito · Browse · PostPurchase · Winback) | estado conocido |
|---|---|---|---|
| canela ES («Marca1 World (clone)») | antes de ago-2026 | `KLV011` · `KLV025` · `KLV027` · `KLV066` · `KLV019` | base de VP; en draft al 9-sep |
| canela UK (EN) | 11-ago | `KLV016` · `KLV046` · `KLV002` · `KLV068` · `KLV063` | live 11-ago → **draft 25-ago** |
| ajo UK (EN) | 25-ago | `KLV064` · `KLV032` · `KLV044` · `KLV037` · `Xnqxde` | nacieron live → **draft 2-sep** (un chileno ya no recibe correo del ajo) |
| **Marca4 CL (ES)** | 5-sep | `KLV056` · `KLV061` · `KLV043` · `KLV030` · `KLV072` | draft 5-sep → **live 9-sep** (es la base exportada en `assets/export_marca4_cl`, 03-nov) |

Triggers de la cuenta: lista «Email List» `KLV023` · «Checkout Started» `KLV070` · «Viewed Product»
`KLV041` · «Placed Order» `KLV051`. Remitentes: `correo@ejemplo.com` (UK) y
`Marca4 <correo@ejemplo.com>` (VP, DMARC `p=none`).

Códigos: UK `WELCOME10`, `MARCA310`, `VIP10`, `THANKS5` (tienda `tienda-xx`, REST price_rule) ·
VP `MARCACLUB10`, `MARCA410`, `VIP10`, `GRACIAS5`.

## Lecciones, por fecha

| fecha | lección |
|---|---|
| 11-ago | `additional-fields[flow]=definition` exige `revision: 2025-07-15`. Receta de clonado (`temporary_id`, fuera `delay_until_*` si no son días, fuera `message.id`). PowerShell serializa mal el HTML (400) y deja BOM. Los clones heredan el trigger del original: en UK quedó pendiente apuntarlo a una lista UK |
| 25-ago | **En canela UK, los 22 correos en inglés enlazaban sin `/en-uk/`**: el lector caía en la tienda en español y dólares, también por `/discount/CODIGO`. 241 enlaces corregidos + 17 a otras marcas + 2 URLs rotas (`comdiscount`, `htthttps`) |
| 25-ago | El mensaje del producto vive DENTRO de los JPEG; las imágenes son foto + tipo; objetos de marca en PIL salen toscos; registro STOCK FELIZ (al revés que en anuncios) |
| 25-ago | `POST /api/flows` deja los flows LIVE aunque responda draft. Klaviyo copia las plantillas (read-only): auditar las copias. Las imágenes nuevas van al mismo CDN: el comprobador necesita ids válidos |
| 25-ago | El envase del ajo declaraba 30 softgels vs garantía 60 días → los correos y la oferta 1+1 cuadran esa promesa. Mirar el envase al escribir el correo |
| 2-sep | El MCP de Klaviyo apunta a la cuenta de Marca2 (`KLV028`), no a `KLV017` |
| 5-sep | `generate_image_batch` de Higgsfield: rol `image_references` y mandar `medias`. Montserrat sin ★. Heredocs de bash rompen `\1`. Código partido por etiqueta (`MARCA1<span>CLUB10</span>`) se cose con regex sin tocar el espacio de dentro de la etiqueta (la 1ª versión dejó `<spanstyle=…>`) |
| 5-sep | Cambiar lo que haría mentir al correo: envío ya gratis → «te sumamos envío gratis» sale; garantía y cifras = las de la PDP |
| 7-sep | Códigos: restringido a producto no aplica sobre Kaching; `combinesWith.productDiscounts=true`; `startsAt` en UTC |
| 9-sep | Encender solo con el buzón del remitente creado. Correo de la tienda Shopify (`shop.email`) no se cambia por API: a mano en Configuración → Datos de la tienda |
| 03-nov | Paquete genérico `KLAVIYO_PAQUETE` (exportador, importador, instrucciones) |
| 13-nov | Correo suelto con imágenes en Shopify Files; lista desde Shopify+Shipit con datos de clientes fuera del repo |

## Abiertos que heredó la operación

- Preview a ojo en móvil de un correo por flow (VP y ajo): nunca quedó registrado como hecho.
- Bloques `{% if feeds.|index:N %}` vacíos: crear un feed en Klaviyo si se quiere mostrar producto.
- Marca4: «Klaviyo por país» (MX/CO/UY) quedó en la lista de pendientes del 22-sep.
- Marca2 CL: el E1 del post compra (`KLV047`) dice «24/48H» en una imagen mientras la tienda está «sin plazos».
