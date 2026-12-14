# Artifacts: cómo le mostramos las cosas al usuario

Un artifact es una página web privada en claude.ai que Claude publica con la herramienta **Artifact** y que el usuario
abre con un link. Lo usamos en las tres puertas del proceso porque **el usuario aprueba la imagen o el sonido, no una
descripción.** El editor necesita Claude Code con su sesión de claude.ai (la herramienta Artifact aparece sola).

## Antes de escribir una página nueva

La herramienta pide cargar la skill `artifact-design` antes del primer artifact de la sesión (o pasar por
`action: "quickstart"`, `intent: "other"`). Para las páginas de revisión ya hay generadores con su CSS
(`assets/revision.css`, tema claro/oscuro incluido), así que basta con generarlas y publicarlas.

## Las páginas que hacemos

| cuándo | generador | qué muestra |
|---|---|---|
| keyframes listos (puerta 2) | `revision_keyframes.py kf_revision.html --titulo "…"` | ref a la izquierda, nuestro a la derecha, la línea, quién es, qué hará Grok; reparto; créditos gastados y estimado de animar |
| rehacer algunos keyframes | igual con `--previo kf_v1` (copiar antes las versiones viejas a esa carpeta) | lo que se vio vs lo nuevo, lado a lado |
| elegir una voz | `muestras_voz.py voces.html "línea" id:nombre …` | la misma línea con cada voz, con reproductor |
| clips o videos para comparar | página propia con los mp4 como **assets** (abajo) | reproductores |

## Publicar

```
Artifact  action: publish  file_path: <ruta>/kf_revision.html  icon: "film"
          description: "Keyframes del calco X para aprobar antes de animar"
```
Para actualizar la MISMA página (mismo link) tras rehacer imágenes: volver a generar el HTML en la misma ruta y
publicar con el mismo `file_path`. Ruta distinta = link nuevo.

Después de publicar: dar el link al usuario y **esperar el OK.** No se anima nada sin ese OK.

## Límites que importan

- La página **no puede cargar archivos de afuera** (ni de tu disco ni de kie): las imágenes van dentro en base64. Los
  generadores las achican a JPEG de 300-420 px de ancho. Tope de la página: **16 MB** (el script avisa si pasa de 15).
- Audio corto (muestras de voz) también va en base64 dentro de la página.
- **Video:** no cabe en la página. Va como asset del artifact:
  1. recomprimir a 480p con bitrate = min(650k, 12,5 MB·8/duración) para que ninguno pase de 13 MB:
     `ffmpeg -i in.mp4 -vf scale=-2:854 -c:v libx264 -b:v 600k -maxrate 650k -bufsize 1300k -c:a aac -b:a 96k out.mp4`
  2. **copiar los mp4 al scratchpad de la sesión** (rutas fuera del proyecto/scratchpad piden una llamada por archivo);
  3. la página declara la capability `assets` (cargar antes la skill `artifact-capabilities`);
  4. `Artifact publish` con `url` de la página, `asset: true` y `file_paths: [hasta 25 mp4]`;
  5. las URLs que devuelve (`/_blob/<id>`) se escriben tal cual en el `<video src>` y se republica la página.
- Nada de llaves, tokens ni rutas privadas dentro de una página.
- Los artifacts nacen privados; compartirlos lo decide el usuario.
