# Cómo usar esta skill (para el Claude que trabaja con el editor)

Esto es el paso a paso para que hagas un video de principio a fin sin saltarte nada. Léelo entero la primera vez.
El editor habla en español y puede que no sepa programar: **tú corres todos los comandos**, él aporta la referencia,
las decisiones y los OK. Respóndele siempre en español, corto y concreto.

Contenido: 0 · Primera sesión en la PC · 1 · Arrancar un video · 2 · Paso a paso con comandos · 3 · Cómo hablarle en
cada puerta · 4 · Pedidos típicos a mitad de camino · 5 · Lo que nunca haces · 6 · Si algo falla

---

## 0 · Primera sesión en una PC nueva (una sola vez)

1. Verifica programas: `python --version`, `node --version`, `ffmpeg -version`. Si falta algo, instálalo tú
   (`winget install Python.Python.3.12`, `winget install OpenJS.NodeJS.LTS`, `winget install Gyan.FFmpeg`) y después
   `pip install requests numpy librosa`. Detalle en `conexiones.md §1`.
2. Llaves: verifica `python -c "import os; print(bool(os.environ.get('KIE_API_KEY')), bool(os.environ.get('ELEVENLABS_API_KEY')))"`.
   Si falta alguna, pídesela al editor («pégame tu llave de kie.ai; la guardo en la PC y no la vuelvo a mostrar»),
   guárdala con `setx NOMBRE "valor"` y dile que cierre y abra Claude Code. Nunca la escribas en un archivo ni la repitas.
3. Prueba barata de que todo conecta: una sola imagen con `kf.py` (4 créditos) en una carpeta de prueba. Si da error,
   ve a §6.
4. Elige la carpeta raíz de videos con el editor (en la PC de Usuario es `D:\videos\`). Una carpeta por video,
   nombre en mayúsculas sin espacios ni acentos: `VT_<NOMBRE>_MX`.

## 1 · Arrancar un video: qué preguntar ANTES de gastar

Pregunta solo lo que falte, en un mensaje:
- **¿Cuál es la referencia?** (el mp4 descargado, normalmente en Descargas) y **para qué marca y país**.
- **¿La oferta de hoy?** (cambia seguido; nunca la saques de memoria). Si no la quiere en el video, va solo escasez.
- **¿Hay algún cambio de fondo** respecto a la referencia? (otro avatar, otro formato, sin personaje que hable…)
- Si hay personas reales en cuadro: **¿Higgsfield tiene créditos?** Si no, todo va por kie.

Antes del primer gasto grande dile el estimado: «Son 24 planos: ~110 créditos en imágenes (≈ $0,55) y ~650 en animar
(≈ $3,25)». `jobs.py` y `revision_keyframes.py` te dan los números.

## 2 · Paso a paso con comandos

`SK` = la carpeta de esta skill (p. ej. `C:\Users\<usuario>\.claude\skills\fabrica-videos`). Todos los comandos se corren
**desde la carpeta del video**. Los largos (kf, grok, render) en segundo plano con log, y avisas cuando terminan.

```
# 0 · carpeta del video
mkdir VT_SOY_LA_PLACA_MX && cd VT_SOY_LA_PLACA_MX
copy SK\assets\plan_ejemplo.py plan.py
xcopy /E /I SK\assets\molde_remotion remotion
cd remotion && npm install && cd ..          (o junction de node_modules a un video anterior: conexiones.md §6)

# 1 · desarmar la referencia
python SK\scripts\analiza_ref.py "C:\Users\<usuario>\Downloads\anuncio.mp4"
```
Abre con Read `ref\_guion.txt` y TODAS las hojas `ref\_hojas\hoja_NN.jpg`. Anota: cuántos planos, quién habla
(narrador en off / personaje a cámara / nadie), cuántas voces, estilo, en qué % aparece el producto, cómo cierra,
texto del hook. Esto decide el modo de voz (A, B o C).

```
# 2 · guion → plan.py
```
Arma la tabla «lo de ellos → lo nuestro» y reescribe `plan.py`: `ESTILO`, `PRODUCTO`, personajes, `FICHAS` y una fila
de `ESCENAS` por plano de la ref, en el mismo orden y con la misma cantidad de palabras por plano. La línea en español
(cifras fonéticas), la escena en inglés mostrando lo que dice NUESTRA línea. Reglas de contenido en `marcas.md`;
de prompts en `prompts.md`. Si el guion cambia algo de fondo → **puerta 1**.

```
# 3 · fichas y keyframes
python SK\scripts\kf.py fichas
python SK\scripts\kf.py escenas
```
Mira tú las fichas y cada keyframe (Read de la imagen) antes de mostrarlos: caras iguales, etiqueta exacta con zoom,
manos, texto inventado, que se vea la línea. Rehaz lo malo tú mismo (`kf.py escenas P07`) y solo entonces:

```
python SK\scripts\jobs.py                     (para que la página traiga el estimado de animar)
python SK\scripts\revision_keyframes.py kf_revision.html --titulo "Soy la placa" --bajada "calco de … · 24 planos"
```
Publica `kf_revision.html` con la herramienta Artifact (`artifacts.md`) → **puerta 2**. Espera el OK.
Si pide rehacer: copia los viejos a `kf_v1\`, rehaz solo esos ids, regenera la página con `--previo kf_v1` y republica
con el mismo `file_path` (mismo link).

```
# 4 · animar (solo con el OK)
python SK\scripts\jobs.py
node SK\scripts\grok_lote.mjs jobs.json tomas          (en segundo plano; retoma solo si se corta)
python SK\scripts\tiras.py tomas\ --fps 2
```
Mira las tiras de CADA clip. Problemas típicos en `prompts.md §7`. Si un clip llegó horizontal: borra (mueve a
`tomas\_malas\`) y rehazlo con `set GROK_MODEL=grok-imagine-video-1-5-preview`. Si hay dudas sobre un clip, muéstralo
al editor antes de regenerar.

```
# 5 · voz
modo A, una sola voz:   python SK\scripts\sts.py --voz 94zOad0g7T7K4oa7zhDq
modo B, narrador:       python SK\scripts\narrador.py          (y los clips van mudos: línea vacía en jobs o prompt_mov)
modo C, elegir voz:     python SK\scripts\muestras_voz.py voces.html "línea de prueba" id1:Nombre id2:Nombre …  → Artifact
```

```
# 6 · tiempos e instalación de clips
python SK\scripts\tiempos.py
```
Lee los AVISOS. «No dijo [x]» → rehacer esa toma; «dijo de más» suele estar bien (el corte lo resuelve).

```
# 7 · montaje
```
Edita `remotion\src\Video.tsx`: el molde ya pone los clips secos y los subtítulos. Agrega el hook (Rotulo estático
desde el cuadro 1 si la ref tiene texto arriba), ajusta `SUB_Y` para que quede bajo el mentón, y `REEMPLAZOS` en
`Subs.tsx` para las cifras. Vista rápida: `npx remotion studio src/index.ts` dentro de `remotion\`.
Música: `_musica\lugubre.mp3` y `_musica\esperanza.mp3` (pregúntale al editor cuáles usar si no las tiene).

```
# 8 · render final y verificación
python SK\scripts\final.py --nombre VT_SOY_LA_PLACA_MARCA1_MX_v1.mp4 --cambio P13
python SK\scripts\tiras.py "%USERPROFILE%\Downloads\VT_SOY_LA_PLACA_MARCA1_MX_v1.mp4" --zona
python SK\scripts\revisa_cortes.py "%USERPROFILE%\Downloads\VT_SOY_LA_PLACA_MARCA1_MX_v1.mp4"
```
Mira las hojas de verdad. Scribe ≥ 98 %. Si algo está mal, corrígelo y vuelve a correr `final.py` con `_v2` y SOLO los
beats tocados (`final.py --nombre …_v2.mp4 P05 P17`). Recién entonces → **puerta 3**.

## 3 · Cómo hablarle al editor en cada puerta

**Puerta 1 (guion):** la tabla de traducción y el guion plano por plano (P01 «línea»), corto. «¿Va así o cambias algo?»

**Puerta 2 (keyframes):** el link del artifact + 2-3 líneas: qué revisaste, qué te preocupa («en P09 la mano izquierda
salió rara, la rehice una vez») y el estimado de animar. «¿Les doy OK para animar o rehago alguno?»

**Puerta 3 (video):**
```
Listo: C:\Users\<usuario>\Downloads\VT_SOY_LA_PLACA_MARCA1_MX_v1.mp4 (1:52)
Verifiqué: Scribe 99 % del guion · tiras completas sin caras tapadas · etiqueta en inglés en P13-P24 · -14 LUFS.
Costo: imágenes 132 cr ($0,66) · Grok 702 cr ($3,51) · rehechos 2 keyframes + 1 clip 33 cr ($0,17) · total ≈ $4,34.
```
Si algo quedó dudoso, dilo en una línea. No digas «perfecto» si no lo miraste.

## 4 · Pedidos típicos a mitad de camino

| el editor dice | haces |
|---|---|
| «rehaz el P07» (imagen) | corrige la escena en `plan.py`, copia el actual a `kf_v1\`, `kf.py escenas P07` (el anterior también queda en `kf\P07_v2.png`; el nuevo es `kf\P07.png`), regenera la revisión con `--previo kf_v1` y republica con el mismo `file_path` |
| «el P07 se mueve raro» (clip) | mueve `tomas\P07.mp4` a `tomas\_malas\`, borra su entrada en `tomas\_tasks.json`, ajusta el prompt (`prompts.md §5`), `jobs.py P07` → `grok_lote.mjs` → `sts.py` si aplica → `tiempos.py` → `final.py … P07` |
| «cambia la línea del P12» | cambia `plan.py`; si el plano habla, hay que rehacer la toma (la voz sale de Grok) |
| «los subtítulos tapan la cara» | baja `SUB_Y` en `Video.tsx` → `final.py --nombre …_vN.mp4 --todo` |
| «la música muy fuerte» | `final.py --nombre …_vN.mp4 --bajo 18 --audio` |
| «la voz suena distinta en una toma» | mide antes de rehacer (`voz-y-montaje.md §1`); si es real, STS a la misma voz |
| «hazlo más nativo» | quita gráfica de `Pro.tsx`: quedan persona, b-roll, subtítulos, hook y sticker de oferta |

## 5 · Lo que nunca haces

- Animar sin el OK de la puerta 2, ni publicar o lanzar nada en Meta (eso lo hace Usuario).
- Suavizar el guion por compliance o agregar «consulta a tu médico».
- Inventar la oferta, el precio o un dato médico nuevo (si inventaste una cifra, avísalo en la entrega).
- Borrar archivos del usuario o versiones anteriores.
- Escribir una llave en un archivo, un artifact o el chat.
- Correr dos renders a la vez, o relanzar un render que se cayó por memoria sin avisar.
- Decir que algo está hecho, corriendo o verificado sin haberlo comprobado.

## 6 · Si algo falla

- `Falta la variable de entorno …` → §0 punto 2.
- kie `HTTP 500` → mira si el prompt empieza con `{` o trae algo raro; los 500 no se cobran, reintenta.
- kie `429` → espera un minuto; los scripts ya van a 20 por minuto.
- Grok `FAIL` por contenido → suaviza la escena (ropa, nada de piel/cama), no la línea.
- Scribe raro → borra `tomas\<id>.scribe.json` y repite.
- Remotion «No frame found» → ese clip no pasó por `tiempos.py`.
- Render que no avanza → mira el log; si el candado quedó tomado más de 20 min, `render_tramos.py` lo libera solo.
- Cualquier error que no entiendas después de 2 intentos: para, cuéntale al editor qué pasó y qué probaste.
