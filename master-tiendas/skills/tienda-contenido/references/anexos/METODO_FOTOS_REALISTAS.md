# MÉTODO · Fotos que parecen reales (no stock, no anuncio)
### Receta para nativos y advertoriales · derivada de 250 fotos de ganadores · 2026-08-15

---

## EL HALLAZGO QUE ORIGINA TODO

Ripeamos **250 imágenes de 220 nativos activos** de la competencia en el nicho presión/corazón (Gethookd + TrendTrack). Al mirarlas una por una:

> **Ninguna de las 250 era foto de producto.** Cero pouch sobre fondo blanco, cero packshot de estudio, cero tipografía de marca, cero badges de descuento.

Todas eran una de cinco cosas: **la escena que narra el copy**, un **POV de celular**, un **post personal que no parece anuncio**, **evidencia científica**, o **curiosidad cultural**.

Ese es el trabajo de la foto en un nativo: **que el ojo empiece a leer antes de que suba la guardia.** Si parece un anuncio, ya perdió.

---

## 1. EL MODELO

**`gpt_image_2`** vía el CLI de Higgsfield. `quality: high`, `resolution: 2k`.

```bash
higgsfield generate create gpt_image_2 \
  --prompt "<PROMPT + STYLE>" --aspect_ratio 1:1 \
  --quality high --resolution 2k --json
```

⚠️ **Nunca nano_banana** para esto: no aguanta el realismo documental y se inventa la letra pequeña de las etiquetas.
⚠️ En Windows hay que invocar `C:\Users\<usuario>\AppData\Roaming\npm\higgsfield.cmd` desde Python (`subprocess` no encuentra el shim sin extensión).
⚠️ El parámetro es `--aspect_ratio` con guion bajo, no `--aspect-ratio`.

---

## 2. LA CONSTANTE `STYLE` — se concatena a TODOS los prompts

```
Candid documentary photograph, shot on a consumer phone camera.
Available natural light only, no studio lighting, no flash.
Slightly imperfect framing, mild handheld tilt, ordinary depth of field.
Real lived-in British home, authentic UK details (UK three-pin sockets,
electric kettle, sash or uPVC window, British newspapers, mugs of tea).
White British people. Muted realistic colour, no colour grading, no filter.
Absolutely no text, no captions, no watermarks, no logos, no graphic overlays.
Must not look like an advertisement or stock photography.
```

### Las 3 frases que hacen el 80% del trabajo

| Frase | Por qué |
|---|---|
| `shot on a consumer phone camera` + `available natural light only` | Mata el look de stock de una. Sin esto salen fotos perfectas — y perfecto = anuncio. |
| `slightly imperfect framing, mild handheld tilt` | La imperfección deliberada. Es lo que hace que un POV parezca que lo tomó una persona de verdad. |
| `Must not look like an advertisement or stock photography` | Negativo explícito. Los modelos están entrenados con montañas de stock; si no se lo prohíbes, se van ahí por defecto. |

### Adaptación por país
Cambiar solo el bloque de detalles locales:
- **UK:** enchufes de 3 patas, hervidor eléctrico, ventana de guillotina/uPVC, £, mmHg, tazas de té
- **US:** enchufes americanos, cafetera de goteo, mosquiteras, $
- **MX/LATAM:** enchufes tipo A, tortillero, ventana con protección, $ MXN

---

## 3. EL PROMPT DE CADA FOTO — 4 capas

Ejemplo real (**D01**, la del cajón de suplementos):

| # | Capa | Texto |
|---|---|---|
| 1 | **Encuadre** | *"Top-down view into an open kitchen drawer in a British home."* |
| 2 | **Los objetos, uno por uno** | *"a beetroot capsules tub, a magnesium bottle, a CoQ10 bottle three-quarters full, and four white plastic garlic capsule bottles."* |
| 3 | **⭐ El detalle humano** | *"Some lids off. Dust in the corners of the drawer. A hand at the edge of frame holding the drawer open."* |
| 4 | **La luz** | *"Morning window light falling across it."* |

### La capa 3 es la que decide

El polvo en las esquinas. El CoQ10 a tres cuartos. La mano en el borde del encuadre.
**Son los detalles que convierten una foto genérica en una escena que alguien vivió.**

Es exactamente el *show, don't tell* del copy (EVOLVE 6.15) aplicado a la imagen: no pidas "un cajón desordenado" — enumera qué hay dentro y en qué estado está.

**Prueba rápida:** si tu prompt se podría usar para vender cualquier producto de la categoría, le falta capa 3.

---

## 4. RATIOS POR ARQUETIPO

| Arquetipo | Ratio | Ejemplo |
|---|---|---|
| Escena del copy · evidencia científica | **1:1** | el cajón, el colapso en la cocina, la cuadrícula de arterias |
| POV de celular · post personal | **3:4** | la mano con el tensiómetro, la contraetiqueta |
| Horizontal ambiental | **3:2** | los dos corredores, los tobillos, la consulta |

---

## 5. OPERATIVA

- **Límite del plan Higgsfield: 8 jobs simultáneos.** Superarlo devuelve `rate_limit_reached`. Usar un bucle que mantenga la cola llena (`run.py drive`).
- **Delegar espera/descarga/verificación a un agente**, nunca hacer polls bloqueantes en el chat.
- ⚠️ **Bug a vigilar:** si el job lleva imagen de referencia (`--image`), la respuesta de `generate get` incluye también la URL de **entrada**. Coger la URL del resultado, nunca la última del texto. Guarda de seguridad: si el archivo bajado pesa exactamente lo mismo que la referencia, es la de entrada.
- **Optimizar antes de subir a Shopify:** 1280px máx, JPEG q84 progresivo. Las 25 pasaron de 130 MB a 5,1 MB sin pérdida visible.

---

## 6. LOS 5 CRITERIOS DE RECHAZO

Al verificar cada imagen generada, se descarta si:

1. **Parece anuncio o stock** — luz de estudio, sonrisas posadas, fondo blanco, composición perfecta.
2. **Tiene texto, letreros o logos legibles** — salvo que la etiqueta del producto deba verse fiel a una referencia.
3. **No es del país correcto** — enchufes, casa, prensa, gente.
4. **Anatomía deforme** o el objeto clave está mal (un tensiómetro que no parece un tensiómetro).
5. **No muestra lo que pide el brief.**

Máximo 2 reintentos por imagen ajustando el prompt en el defecto concreto.

---

## ⚠️ HONESTIDAD SOBRE LA VALIDACIÓN

Este método está validado **a ojo**: las fotos se parecen a las de los nativos que llevan 230 días corriendo en la competencia. **No está validado con datos de conversión propios** — todavía no sabemos si venden más que stock. Eso lo dirá el test.
