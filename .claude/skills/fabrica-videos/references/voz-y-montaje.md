# Voz, tiempos, montaje, render y verificación

Contenido: 1 · Tres modos de voz · 2 · Tiempos · 3 · Remotion · 4 · Música · 5 · Render · 6 · Verificación

## 1 · Tres modos de voz (según la referencia)

**A · El personaje habla a cámara** (Pixar, doctor, ranchero, villano): la voz es la de Grok (la línea entre comillas en el
prompt, labio sincronizado). Si la referencia tiene UNA sola voz, todas las tomas pasan por `sts.py --voz <id>`:
- Mauricio `94zOad0g7T7K4oa7zhDq` para narrador/héroe · Lázaro `ePriEYH8pb97Fpb15Xij` para monstruo.
- Una palabra con acento raro («zanahorías»): NO regenerar en Grok (el STS copia la prosodia y repite el error). Esa toma
  se genera por TTS de ElevenLabs y se pega.
- El STS no cambia el acento: si el acento está mal, TTS de cero con la voz correcta.
- «Tono fuera de ±12 %» da falsos positivos en Grok (cambia la entonación, no la voz). Medir el hablante con resemblyzer:
  0,93-0,97 = misma voz; solo bajo ~0,85 vale rehacer.

**B · Narrador en off, nadie habla** (VSL de mecanismo, endoscopio): `narrador.py` — Luis Casiano `ziigB5Dny14v5lDIHo0x`,
Eleven v3, etiqueta `[energetic, fast-paced documentary narration]`, el guion ENTERO en UNA toma, SIN atempo (el usuario
rechazó «se acelera mucho»). Si en la ref los personajes no hablan, los nuestros tampoco.

**C · Voz nueva elegida de oído** (monstruo, señora): `muestras_voz.py` con 4-8 voces → página con reproductores →
el usuario elige. Voces aprobadas: MX narrador Eduardo `W6Z2FAa578IKOGSVo2sA` (speed 1,05) · MX mujer Gabiyoya
`iBGVhgcEZS6A5gTOjqSJ` · CL Angela `prblQcKOdF08ozhxP2mk` · AR Sofía `h60rOzgfLmYsntfqgGu2`.

Trampas de TTS: ElevenLabs corta frases pegadas al borde del archivo (poner `<break>` al FINAL, nunca al INICIO: mete
sílabas de relleno). Cifras y siglas FONÉTICAS en el guion («siete mil quinientos», «ese-alil-cisteína»).
Ritmo objetivo: ~3,9 palabras/s en tomas habladas; el narrador v3 ~2,6 está bien. **Velocidad pareja por toma; nunca
«atempo por pedacito».**

## 2 · Tiempos (`tiempos.py`)

Scribe de cada toma → silencio de cabeza 0,15 s → corte 0,3 s tras la última palabra del guion (si Grok repitió, en la
primera vez) → velocidad pareja 0,95-1,12x → cadena de voz → 30 fps CFR 1080×1920 en `remotion/public/clips/`.
Escribe `remotion/src/tiempos.json` = `{beats:[{id, ini, dur, palabras:[[texto, ini, fin]]}]}`.
**Lee los AVISOS** que imprime (palabras que faltan, dijo de más, clip horizontal).
B-roll mudo: a 1,0x, entero, desde el primer cuadro (el usuario rechazó el b-roll a 1,3x y los cuadros congelados).

## 3 · Remotion (`assets/molde_remotion/`)

- `lib.ts`: `w('P05','placa')` = segundo global de esa palabra. **Todo lo gráfico entra en la PALABRA que lo nombra.**
- `Subs.tsx` (estándar): Montserrat 800-900, blanco con borde negro, la palabra que se dice en amarillo `#FFD60A`, 3-4
  palabras / ≤18 caracteres por trozo. `REEMPLAZOS` devuelve cifras fonéticas a número. **Debajo del mentón, nunca sobre
  una cara ni la boca de la mascota** (y ≈ 1450-1600 según formato).
- `Pro.tsx`: Badge, Callout, Rotulo (texto del hook, quieto desde el cuadro 1 con `estatico`), Tachado, Sello, Stepper,
  Precio. En calcos «nativos» el usuario pidió POCO Remotion: persona, b-roll, subtítulos, hook y sticker de oferta.
- Zona segura de Reels: nada importante sobre y 290, bajo y 1250, ni en x > 930 entre y 900-1500.
- Cortes secos, en cuadros enteros; nada que se desvanezca sobre el plano siguiente. Ningún plano de < 1 s entre escenas.

## 4 · Música

- En `_musica/`: `lugubre.mp3` (bajo el problema / villano) y `esperanza.mp3` (desde que aparece la solución o el producto).
  `final.py --cambio P13` hace el cruce. Si el usuario trae una canción: una sola pista todo el video.
- 13-16 dB bajo la voz, MEDIDO en LUFS (lo hace `final.py`), con fundidos. Final a -14 LUFS.
- Para separar la música de una referencia: `demucs --two-stems=vocals ref/ref.mp4`.

## 5 · Render

`python <skill>/scripts/final.py --nombre VT_<NOMBRE>_<MARCA>_<PAIS>_v1.mp4 --cambio P13`
- Por tramos: renderiza cada beat aparte y los pega; al corregir algo se pasan SOLO los beats tocados
  (`final.py --nombre …_v2.mp4 P05 P17`). `--todo` para cambios globales (subtítulos, estilo).
- Un render a la vez. Antes, revisar memoria libre. **Nunca decir «está renderizando» sin verificarlo** (proceso vivo o log).
- La salida va a `Descargas`; la versión sube con cada entrega y las anteriores no se borran.

## 6 · Verificación (obligatoria antes de mostrar)

1. Scribe del final ≥ 98 % del guion (`final.py` lo imprime). Si una palabra sale distinta: otra seed o rehacer ese tramo.
2. `tiras.py <video> --zona` a 1 fps y **mirar las hojas de verdad** (con Read). Un cuadro de cada plano corregido.
3. `revisa_cortes.py <video>`: cuadros mezclados entre planos y «PLANO CORTO» (< 1 s). Mirar sus hojas.
4. Ningún plano horizontal estirado, ninguna cara tapada, ningún resto de la marca de la referencia (frasco, idioma, logo).
5. El envase se lee y está en el idioma correcto en cada plano donde aparece.
