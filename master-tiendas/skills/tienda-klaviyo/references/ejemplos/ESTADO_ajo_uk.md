# Flows de Klaviyo del ajo UK · estado

Plan aprobado en `C:\Users\<usuario>\.claude\plans\wondrous-floating-waterfall.md`.

## Hecho

**Fase 0 · canela apagada.** Los 5 flows UK de canela pasados a `draft` y verificado por GET.
Estado previo en `scratchpad\_canela_estado_previo.json` para poder revertir.

| flow | id |
|---|---|
| Welcome UK (EN) | `KLV016` |
| Cart Recovery UK (EN) | `KLV046` |
| Browse Abandonment UK (EN) | `KLV002` |
| Post Purchase UK (EN) | `KLV068` |
| Winback UK (EN) | `KLV063` |

**Fase 1a · las 21 imagenes bajadas y VISTAS una por una.** Clasificacion en
`CLASIFICACION.md`. Originales en `originales_canela\`.

**Fase 1b · 5 imagenes de solo tipografia hechas, cero creditos.**
`A1` any questions · `A2` basket · `A6` welcome expires · `C4` las 5 cosas del ajo (20
elementos de texto, todos nitidos) · `C6` el FAQ del ajo.

**Fase 1c · brief de las 12 fotos escrito** en `BRIEF_FOTOS.md`, con el registro STOCK FELIZ
que pidio el usuario. **Ese registro va al CONTRARIO del metodo de los anuncios** y esta
avisado en el brief: el `STYLE` documental prohibe parecer banco de imagenes, y aqui es justo
lo que se busca. Un correo post-compra no quiere grano de movil, quiere calidez.

## Lo que cambio del plan al mirar las imagenes

1. **El mensaje del producto vive DENTRO de los JPEG.** Mi auditoria del HTML dio cero
   menciones de canela porque *"YOUR BLOOD SUGAR IN BALANCE · True Ceylon Cinnamon"* esta
   rasterizado. Los correos si venden; lo hacen por imagen.
2. **No son 21 fotos: son composiciones foto + tipografia**, y varias llevan 12 y hasta 20
   elementos de texto. Generarlas con un modelo es pedirle justo lo que no sabe hacer (el
   techo legible son NUEVE). La capa de tipo se compone en codigo, la de foto se genera.
3. **Objetos de marca en PIL: no.** Dibuje la bolsa y la caja y quedaron toscas al lado de la
   foto original, ademas de montarse encima del titular. A3/A4/A5 pasan al grupo de foto
   generada.
4. **Paleta unificada tras verlas:** titular en granate `#7D282B` (en dorado se seguia
   leyendo a canela), dorado `#C88A2E` reservado a UN acento por pieza, y nada de texto
   pegado al borde.

## Errores del original que NO se copian

- `FREE SHIPPING ON PACKS OF TWO BOTTLES OR MORE` → en el ajo el envio es gratis en **todos**
  los pedidos, y es tierra virgen (0,4% de la competencia lo menciona). Ya corregido en A2.
- `★ 4.8 out of 5` → el nuestro es **4,7**.
- `OVER 12.400` con punto europeo → en UK va **12,400**.
- Todo `MCT`, `Ceylon`, `cassia`, `12:1`, `cinnamaldehyde`, `blood sugar`.

## Dato nuevo, y contesta una pregunta abierta

El pouch del ajo declara **30 SOFTGELS**, no 60 como el de canela. A una perla al dia, **un
bote es un mes**. O sea que la oferta de entrada actual (una unidad) da **30 dias de producto
contra una garantia de 60**, y las listicles prometen literalmente que *sixty days is long
enough to find out with your own monitor*. El **1+1 gratis** que se planteo cuadra esa
promesa: dos botes = la ventana completa de la garantia. Ya no es una hipotesis.

El pouch tambien trae **e-book gratis** («Recipes for Healthy Blood Pressure») y el sello de
**60-DAY GUARANTEE**: los dos son material para los correos.

**Fase 1d · lote de 12 fotos LANZADO** con `fotos_input.json` (kie, nano-banana-2, **2K**).
El pouch va por referencia desde una URL publica del CDN:
`ejemplo.com/cdn/shop/files/bz_cmp_pouch_v3.png`.

  **Por que 2K y no 1K:** el ancla dice que 1K gana para realismo DOCUMENTAL porque «Pro
  sale demasiado limpio». Aqui lo limpio es el objetivo, asi que la preferencia se invierte
  a proposito. No es un despiste.

**Fase 2a · motor de transformacion escrito y probado** (`transforma.py`). Cuatro pasadas
—enlaces, paleta, imagenes, copy— mas un `comprueba()` que devuelve la lista de fallos.
Probado sobre la plantilla real `KLV031`: **4 fallos antes, 0 despues**. Lo que arreglo en esa
sola plantilla: el dominio `ejemplo.com`, el slug `/pages/contacto`, **10 enlaces** a
`/en-uk/`, 27 valores de color de canela y la imagen.

**Fase 1e · las 12 fotos generadas y verificadas UNA POR UNA.** 12 OK, 0 fallidas, 5
re-tiradas, **204 creditos ~ $1,02**. Estan en `D:ideos-klingssetsjo_mail\` y
`jo_mail_r2\` (las re-tiradas). Verifique yo mismo dos a mano —F08 y F10— y coinciden con
lo que reporto el agente.

  **Los 5 fallos que se cazaron mirandolas, y valen como catalogo:** dos relojes en la misma
  persona (uno en cada muneca) · dos grupos de dedos deformes FLOTANDO en el cielo sin brazo ·
  el pouch de detras igual de nitido que el de delante, sin profundidad · «Food Supplement +
  30 Softgels» con un mas en vez del punto · «GMD Free» y «Cordiovascular».

  **La leccion del pouch quedo anotada en el ancla:** `reproduce the pouch label EXACTLY` mas
  la referencia por URL **no basta**. Fallo en 2 de 4 piezas con pouch y siempre por UN
  caracter. Lo que funciona es **listar los deletreos exactos** en el prompt.

**Fase 1f · LAS 21 IMAGENES TERMINADAS** en `finales\`. 5 de solo tipografia + 16
composiciones de foto + tipo.

  Dos choques de maqueta que vi al revisarlas y corregi: en `C7` el titular se montaba encima
  del pouch y no se leia ninguno de los dos —rehecha con el sujeto a la derecha y el tipo a la
  izquierda sobre campo liso, como el original de canela—, y el relleno de ese campo con color
  plano dejaba una **costura vertical** porque la foto tiene vineteado; se arreglo estirando la
  primera columna de la propia foto.

## TERMINADO · 25-ago

| | |
|---|---|
| canela UK | los 5 flows en `draft`, verificado por GET |
| **ajo UK** | **5 flows en `live`** · Welcome `KLV064` · Cart `KLV032` · Browse `KLV044` · PostPurchase `KLV037` · Winback `Xnqxde` |
| correos | 22 · 7/4/1/8/2 |
| plantillas | 22, **todas limpias**: cero terminos prohibidos, cero enlaces sin `/en-uk/`, **241 enlaces** corregidos |
| imagenes | 21 propias del ajo en el CDN de Klaviyo |
| coste | **$1,02** de fotos. Todo lo demas, cero |

## Dos cosas que salieron distintas de lo planeado

**1 · Los flows nacieron `live`, no en `draft`.** El POST devolvio `draft` en su respuesta
pero el GET inmediato ya decia `live`: Klaviyo los activo al crearlos. Yo habia dicho que
verificaria el trigger ANTES de encender y no me dio la oportunidad. **Verificado despues, y
pasa**: los 5 heredan el trigger de su original, que es lo correcto — la lista UK y las
metricas de TIENDA son las mismas para los dos productos, y como canela quedo apagada, el ajo
es ahora el unico dueno de esos disparadores. Era el diseno elegido. Pero el orden fue el
equivocado y conviene saberlo: **si algun dia se clona un flow cuyo trigger NO sirva, sale
enviando**.

**2 · Auditar mis 22 plantillas no habria servido de nada.** Al crear un flow Klaviyo **copia**
las plantillas y les da ids nuevos, asi que las que salen en los correos no son las que yo
cree. Mi comprobador las marco como «de canela» porque no reconocia los ids. La auditoria
final va contra **las copias que cuelgan de los flows**, que es lo unico que el lector ve.

## Lo que queda abierto

- **El SAC en la etiqueta.** En los correos NO afirmo «SAC declarado en la etiqueta»: el ancla
  lo tiene como inconsistencia abierta (los advertoriales lo dicen, la PDP solo declara 7.500
  mg de EXTRACTO). Si se confirma que la etiqueta lo lleva, se anade y el argumento gana.
- **El Instagram.** El icono se queda pero su enlace apuntaba a `instagram.com/marca2.core`,
  de otra marca. Lo puse a la tienda hasta saber la cuenta real de Marca3.
- **Preview a ojo en movil** de un correo de cada flow. La estructura y el HTML estan
  verificados por API; verlo renderizado en un telefono es lo que falta.
