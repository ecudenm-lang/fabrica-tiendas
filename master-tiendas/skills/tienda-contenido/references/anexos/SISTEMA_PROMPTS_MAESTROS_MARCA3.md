# SISTEMA DE PROMPTS MAESTROS — MARCA3
_Motor unificado para generar estáticos de buena calidad de forma repetible. Fusiona los 3 bancos:_
- **Banco de ÁNGULOS** (qué dice): `BANCO_PLANTILLAS_ESTATICAS_MARCA3.md` (14 ángulos) + `D:\fotosaut`
- **Banco de ESTILOS** (cómo se ve): `BANCO_ESTILOS_MARCA3.md` (E1–E34)
- **KIT DE MARCA** (lo fijo): pouch `D:\videos\assets\pouch\MOCKUP.png`, paleta, reglas de color
- Método: **full IA + elegir la mejor** (generar 3-4, quedarse con la buena) con Higgsfield CLI `nano_banana_2`.

---

## 1. LA IDEA: un prompt = 6 bloques (3 fijos + 3 variables)
Todo prompt maestro se arma con la MISMA estructura. Lo que da **calidad estable** es que la mitad de los bloques NUNCA cambian. Lo que da **variedad** es que la otra mitad son slots.

```
[B1 FORMATO+CALIDAD]  ← CONSTANTE (casi siempre igual)
[B2 ESTILO]           ← SLOT: uno de E1–E34
[B3 PRODUCTO]         ← CONSTANTE (bloque de marca, literal)
[B4 MENSAJE]          ← SLOT: ángulo + variables (titular/beneficios/cita)
[B5 SISTEMA DE MARCA] ← CONSTANTE (paleta y reglas de color)
[B6 REGLAS/NEGATIVOS] ← CONSTANTE (calidad, sin compliance)
```

### Los 3 bloques CONSTANTES (cópialos siempre igual)
**B3 PRODUCTO (literal, va en todo prompt con pouch):**
> `the exact Marca3 'Canela de Ceilan' pouch from the reference image, reproduce the pouch label EXACTLY, do not rewrite or alter any text on the pouch`
_(referencia: `--image D:\videos\assets\pouch\MOCKUP.png`. Excepción: E4 notas y E34 diario NO llevan pouch.)_

**B5 SISTEMA DE MARCA (literal):**
> `warm cream and cinnamon-brown palette with gold accents; color rule: red = problem/villain, green = correct/solution; clean legible Spanish typography`

**B6 REGLAS/NEGATIVOS (literal):**
> `professional high-quality ad, sharp legible text, no compliance or legal disclaimer line, no distorted or misspelled text, no duplicate logos, no watermark`

### Los 3 bloques SLOT (lo que cambias)
- **B1 FORMATO:** `Static ad, 1:1, 2k.` (o `vertical 9:16` para story). Casi constante.
- **B2 ESTILO:** la frase de dirección de arte del estilo elegido (E1–E34) — ya está redactada en `BANCO_ESTILOS_MARCA3.md`.
- **B4 MENSAJE:** el ángulo + tus variables. Del banco de ángulos. Aquí van `[TITULAR]`, `[BENEFICIOS]`, `[CITA]`, `[OFERTA]`, etc.

---

## 2. LA PLANTILLA MAESTRA (rellenar y disparar)
```
Static ad, [FORMATO 1:1 / 9:16].
[B2 — pega aquí la frase de ESTILO del banco E##, con sus [VARIABLES] de escena resueltas].
Feature [B3 PRODUCTO literal].
[B4 — MENSAJE: titular en español "[TITULAR]"; y según ángulo: bullets/cita/oferta].
[B5 SISTEMA DE MARCA literal].
[B6 REGLAS/NEGATIVOS literal].
```
Comando:
```
higgsfield generate create nano_banana_2 --wait --aspect_ratio 1:1 --resolution 2k \
  --image "D:\videos\assets\pouch\MOCKUP.png" \
  --prompt "<plantilla rellena>"
```

---

## 3. LA MATRIZ: ESTILO × ÁNGULO
El prompt maestro nace de cruzar **un estilo (E##)** con **un ángulo (banco plantillas)**. No todos combinan; guía rápida:

| Ángulo (qué dice) | Estilos que mejor le calzan (cómo se ve) |
|---|---|
| benefits / producto | E1, E8, E13-callouts, E18, E3 |
| comparison | E6 split, E15 tabla, E13 versus, E31 glucómetro, E9 semáforo |
| testimonial | E17 lifestyle, E14 reseña, E5 carta, E4 notas |
| educational / mecanismo | E7 pizarra, E16 mecanismo, E1 rayos-X, E30 3D, E29 órgano glow |
| press / autoridad | E5 tipográfico, E3 dato, E25 cartoon-médico |
| offer / urgency | E10 premium dorado, E18 producto plana, E33 escasez, E8 |
| social_proof | E14 reseñas, E17 testimonial |
| problema (órganos/riesgo) | E29 hero+glow, E11 anatómico, E2 acuarela, E23 mascota, E26 icon-grid, E9 semáforo |

**Regla mental:** el ÁNGULO decide el bloque B4 (mensaje); el ESTILO decide el bloque B2 (arte). Un mismo mensaje se puede vestir con 3-4 estilos distintos = 3-4 variantes para testear.

---

## 4. PROTOCOLO DE ITERACIÓN (full IA + elegir la mejor)
1. **Arma el prompt maestro** (estilo × ángulo × variables).
2. **Dispara 3-4** (con `--wait`, uno por uno o en background; variar la seed = variar mínimamente el wording o el label). Nano Banana no tiene seed manual, así que la variedad sale de tirar varias.
3. **Filtra por calidad** (regla dura): descarta si el pouch tiene la etiqueta rota, si hay typos en titulares, o si la composición está desbalanceada. Quédate con 1.
4. **Si ninguna sirve → itera UN bloque a la vez:**
   - ¿Texto/etiqueta roto? → refuerza B3/B6 ("reproduce label EXACTLY", "sharp legible text") o baja cantidad de texto en B4.
   - ¿Composición pobre? → cambia B2 (otro estilo) o especifica posición ("pouch bottom-right, headline top").
   - ¿No pega el mensaje? → reescribe B4, más corto.
   - Nunca cambies 3 cosas a la vez: no sabrías qué lo arregló.
5. **Guarda el prompt que funcionó** junto al estilo como "prompt validado".

**Tasa de acierto esperada** (para saber cuántas tirar):
- Template-grade (E7, E12, E4, E14, E17, E9, E6, comparison/tablas): **1-2 tiros**.
- Hero (E30, E29, E1, E11, E2): **3-4 tiros y elegir**.
- Con texto guionizado (E14 reseñas, UGC): dictar quién dice qué (ver receta UGC en [[marca3-estaticos-nanobanana]]).

---

## 5. EJEMPLOS INSTANCIADOS (para copiar el patrón)

**Ej. A — Ángulo `comparison` × Estilo E6 (split espejo):**
```
Static ad, 1:1, 2k. Left half: two stacked photorealistic shots of the same person at a bathroom mirror, top tired with cool tone and a RED gauge, bottom vibrant with warm tone and a GREEN gauge, Spanish captions "Antes" / "Después". Right half: two-tone Spanish headline "MISMO CONTROL. SIN COMPLICARTE.", the exact Marca3 'Canela de Ceilan' pouch from the reference image, reproduce label EXACTLY do not rewrite pouch text, 3 green check bullets "Ceilán 12:1 / Con MCT / 1 al día", star-rating badge. Warm cream and cinnamon-brown palette with gold accents, red=problema green=correcto, clean legible Spanish. Professional high-quality ad, no compliance line, no distorted text, no duplicate logos.
```

**Ej. B — Ángulo `educational` × Estilo E7 (pizarra):**
```
Static ad, 4:5, 2k. Photo of a real whiteboard on a wall, hand-drawn brown marker diagram of a body with the liver and a dripping tap, hand-lettered Spanish headline "¿POR QUÉ SUBE TU AZÚCAR DE NOCHE?" and caption "La canela de Ceilán actúa en la raíz." A real hand holds the exact Marca3 pouch from the reference image, reproduce label EXACTLY, marker pens on the tray, "Garantía 60 días" stamp. Warm cinnamon palette, red/green accents, legible Spanish. Authentic educational UGC feel, no compliance line, no distorted text.
```

**Ej. C — Ángulo `offer` × Estilo E33 (escasez-almacén):**
```
Static ad, 1:1, 2k. A hand holds the exact Marca3 'Canela de Ceilan' pouch from the reference image in the foreground, reproduce label EXACTLY; behind, a warehouse shelf full of the same product, softly blurred. Conversational Spanish headline "Hicimos de más. 2+1 gratis hasta vaciar la bodega." and a round badge "2+1 GRATIS". Warm cream/brown palette, gold accents, legible Spanish. Authentic, real-inventory feel, no compliance line, no distorted text.
```

---

## 6. CÓMO SE ITERA EL PRODUCTO EN VOLUMEN
- **Definir un batch = una lista de {estilo, ángulo, variables}.** Cada fila → un prompt maestro → 3-4 tiros → 1 elegida.
- **Nombrado:** `hf_[Angulo]_[E##]_[nn].png` (ej. `hf_comparison_E6_01.png`).
- **Reusar prompts validados:** cuando una combinación sale buena, se congela el prompt y solo se cambian las `[VARIABLES]` de mensaje para la próxima. Eso es la "iteración barata": mismo chasis, distinto mensaje.
- **Estilos particulares (one-off):** los hero (E29/E30/E2/E11) no se prometen 1-shot; se marcan como "generar 4 y elegir". No son la columna vertebral: la columna son los template-grade.

---

## Resumen operativo
- **Constantes** (B3 producto, B5 marca, B6 reglas) = garantía de calidad, se copian igual siempre.
- **Slots** (B1 formato, B2 estilo, B4 mensaje) = variedad infinita.
- **Un prompt maestro = un ESTILO × un ÁNGULO**, rellenando variables.
- **Iterar = tirar 3-4, elegir 1, y si falla cambiar un solo bloque.**
- Los bancos ya existentes son las **fuentes de los slots**: estilos (B2) del banco de estilos, mensajes (B4) del banco de ángulos.
