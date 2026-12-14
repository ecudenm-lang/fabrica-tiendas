# Reglas de la casa (todas las marcas)

Salen de correcciones del usuario y de errores que costaron plata. Si una regla cambia, se
cambia aquí y queda para todas las marcas.

## Trabajo
- **Verificar en vivo.** Lo que devuelve un agente o un script se comprueba contra la tienda o
  la cuenta. Un id o un flag sacado de memoria se verifica antes de usarlo.
- **Compuertas antes de gastar**: spine, piezas y keyframes en un artifact, flows a live. Si
  una decisión tiene dos direcciones, se confirma antes de producir 40 piezas.
- **El compliance lo maneja el usuario.** El material va en bruto; no se recortan claims por cuenta propia.
- **Cargas masivas por script**, resumibles y con los ids guardados después de cada paso. Nada de MCP uno por uno.
- Cada video o lote entregado lleva su **costo desglosado**.
- Responder siempre en español.

## Meta (One-CBO)
- El presupuesto vive en la campaña y Facebook reparte. No se mueve presupuesto entre adsets.
- Palancas: lanzar batches nuevos y pausar lo saturado + caro + sin conversión. **Nunca apagar solo por ROAS bajo.**
- Un batch = un adset; dentro solo cambia UNA cosa; un copy por adset. Siempre CBO, nunca ABO.
- Imágenes = marksman, videos = sniper, shotgun prohibido. Regla 3-2-2.
- Arranque 06:00 del día siguiente, adsets nuevos. **«Lanza» = crear y encender**, con el preview en el informe.
- Lo creado por API se enciende por API (la UI rechaza esos adsets con el error #1870194).
- Lo que Meta rechaza se queda rechazado: no se apela ni se relanza.

## Copy
- Beneficio primero, ingrediente después. Agresivo, sin hedging.
- Las frases del cliente salen del spine, con su fuente.

## Imágenes
- Prompt en JSON de una línea, con el prefijo «Follow this image specification exactly: » (si empieza por `{` da HTTP 500).
- Deletrear el texto del envase; 2K cuando hay letra. Prohibir un hueco no lo vacía: se dicta lo que va.
- Una instrucción en MAYÚSCULAS con dos puntos se imprime en la imagen.
- «Mujer de sesenta» sale de 40: nombrar canas y arrugas.
- Premium = profundidad (textura, sombra, producto rompiendo el marco, bokeh), no «minimal».
- Dos estilos que no se mezclan: **UGC imperfecto** (persona limpia + foto mal tomada, una sola
  imperfección de cámara, nunca el dedo en el lente) y **documental**.
- Quitar el fondo de algo que existe: `rembg`. Lo generado: sobre magenta + croma con supresión de spill.
- Lotes de imágenes: un agente genera y otro verifica a ojo.

## Video
- Todo en la skill `fabrica-videos` (calcar plano por plano, keyframes aprobados antes de
  animar, Grok y no Kling, voz por STS, subtítulos karaoke fuera de la cara).
