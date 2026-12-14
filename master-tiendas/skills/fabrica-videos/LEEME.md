# Fábrica de videos · cómo instalar esta skill

1. Descomprime el zip y deja la carpeta `fabrica-videos` en:
   `C:\Users\<usuario> usuario>\.claude\skills\fabrica-videos\`
   (tiene que quedar `...\.claude\skills\fabrica-videos\SKILL.md`, no una carpeta dentro de otra).
2. Abre Claude Code y dile: **«Lee la skill fabrica-videos y prepara esta PC para hacer videos.»**
   Claude revisa e instala lo que falte (Python, Node, ffmpeg) y te pide tus llaves de **kie.ai** y **ElevenLabs**.
   Las guarda en la PC; no van dentro de la skill.
3. Para hacer un video: **«Calca este anuncio para Marca1 México: [ruta del mp4]»**.
   Claude te va a mostrar el guion, después las imágenes en una página (artifact) para que las apruebes, y recién
   entonces anima y monta. Al final te entrega el mp4 en Descargas con su costo.

Contenido: `SKILL.md` (mapa) · `references/` (cómo usar, conexiones, prompts, voz y montaje, artifacts, marcas) ·
`scripts/` (kie, Grok, Wan, ElevenLabs, tiempos, render, verificación, páginas de revisión) · `assets/` (plan de ejemplo,
molde de Remotion, estilos de la página de revisión).
