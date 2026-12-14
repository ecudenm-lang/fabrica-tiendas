# -*- coding: utf-8 -*-
"""Genera el visor HTML de la galeria, con las imagenes embebidas como data URI.

Existe porque el usuario revisa desde el movil y en el chat no ve los ficheros del disco.
Las tres versiones conviven para poder compararlas: JSON (la buena), y las dos anteriores
en crema y en blanco con prompt en prosa.
"""
import base64
import io
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAL = os.path.join(RAIZ, 'assets', 'galeria_vp')

VERSIONES = [
    ('json', 'JSON · blanco', GAL, 'prompt estructurado en JSON, fondo blanco'),
    ('prosa', 'prosa · blanco', os.path.join(GAL, '_blanco_prosa'), 'prompt en prosa, fondo blanco'),
    ('crema', 'prosa · crema', os.path.join(GAL, '_crema'), 'prompt en prosa, fondo crema'),
]

PIEZAS = [
    ('G1_hero', 'Portada', 'frasco y caja, sellos y beneficios'),
    ('G2_beneficios', 'Beneficios clave', 'los seis, con una persona al lado'),
    ('G3_calidad', 'Prueba social', 'reseña y cuatro clientes'),
    ('G4_uso', 'Modo de uso', 'dos sprays al día'),
    ('G5_activo', 'El activo', 'luteína de caléndula y vitamina E'),
    ('G6_formula', 'Fórmula limpia', 'los cuatro sellos'),
    ('G7_ficha', 'Ficha técnica', 'tabla de ingredientes y modo de empleo'),
    ('G8_comparativa', 'Spray vs cápsulas', 'la comparativa de formato'),
]


def dataurl(ruta, ancho=760, q=72):
    im = Image.open(ruta).convert('RGB')
    if im.size[0] > ancho:
        im = im.resize((ancho, int(im.size[1] * ancho / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(), buf.tell()


def main():
    total = 0
    bloques = []
    for slug, titulo, nota in PIEZAS:
        imgs = []
        for vid, _, carpeta, _ in VERSIONES:
            f = os.path.join(carpeta, slug + '.png')
            if not os.path.exists(f):
                continue
            url, n = dataurl(f)
            total += n
            imgs.append('<img class="v v-%s" src="%s" alt="%s" loading="lazy">' % (vid, url, titulo))
        bloques.append(
            '<figure class="pieza">'
            '<figcaption><span class="idx">%s</span><h2>%s</h2><p>%s</p></figcaption>'
            '<div class="marco">%s</div></figure>' % (slug.split('_')[0], titulo, nota, ''.join(imgs)))

    html = PLANTILLA.replace('{{PIEZAS}}', '\n'.join(bloques))
    salida = os.path.join(RAIZ, 'visor_galeria.html')
    io.open(salida, 'w', encoding='utf-8').write(html)
    print('%s · %.1f MB' % (salida, os.path.getsize(salida) / 1048576.0))


PLANTILLA = u"""<title>Galeria Marca4</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;700;800&family=Source+Sans+3:wght@400;600&display=swap">
<style>
:root{
  --verde:#0E5348; --verde-claro:#177A69; --naranja:#E8901A;
  --tinta:#0F1C1A; --suave:#5B706C; --linea:#DCE5E2;
  --fondo:#FFFFFF; --panel:#F3F7F5;
}
:root:not([data-theme="light"]){ @media (prefers-color-scheme: dark){} }
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --verde:#4FCBB2; --verde-claro:#7BE0CB; --naranja:#F2A94A;
    --tinta:#E8F2EF; --suave:#93A9A4; --linea:#20302D;
    --fondo:#0A1412; --panel:#101E1B;
  }
}
:root[data-theme="dark"]{
  --verde:#4FCBB2; --verde-claro:#7BE0CB; --naranja:#F2A94A;
  --tinta:#E8F2EF; --suave:#93A9A4; --linea:#20302D;
  --fondo:#0A1412; --panel:#101E1B;
}
*{box-sizing:border-box}
body{
  background:var(--fondo); color:var(--tinta); margin:0;
  font-family:'Source Sans 3',tienda-xx,-apple-system,sans-serif;
  font-size:16px; line-height:1.55;
}
header{
  padding:28px 20px 20px; border-bottom:1px solid var(--linea);
  position:sticky; top:0; background:var(--fondo); z-index:5;
}
h1{
  font-family:Archivo,tienda-xx,sans-serif; font-weight:800; letter-spacing:-.025em;
  font-size:clamp(26px,7vw,38px); margin:0 0 4px; color:var(--verde); text-wrap:balance;
}
header p{margin:0 0 16px; color:var(--suave); font-size:14px}
.tabs{display:flex; gap:8px; flex-wrap:wrap}
.tab{
  font-family:Archivo,sans-serif; font-weight:700; font-size:12.5px;
  letter-spacing:.04em; text-transform:uppercase;
  padding:8px 14px; border-radius:999px; cursor:pointer;
  border:1px solid var(--linea); background:transparent; color:var(--suave);
}
.tab[aria-pressed="true"]{background:var(--verde); border-color:var(--verde); color:var(--fondo)}
.tab:focus-visible{outline:2px solid var(--naranja); outline-offset:2px}
main{display:flex; flex-direction:column; gap:38px; padding:26px 16px 60px; max-width:820px; margin:0 auto}
.pieza{margin:0}
figcaption{display:flex; align-items:baseline; gap:10px; flex-wrap:wrap; margin-bottom:10px}
.idx{
  font-family:Archivo,sans-serif; font-weight:700; font-size:11px; letter-spacing:.1em;
  color:var(--fondo); background:var(--verde); padding:3px 8px; border-radius:4px;
}
figcaption h2{
  font-family:Archivo,sans-serif; font-weight:700; font-size:19px;
  letter-spacing:-.01em; margin:0; color:var(--tinta);
}
figcaption p{margin:0; color:var(--suave); font-size:14px; flex-basis:100%}
.marco{border:1px solid var(--linea); border-radius:10px; overflow:hidden; background:var(--panel)}
.marco img{display:block; width:100%; height:auto}
.v{display:none}
footer{
  border-top:1px solid var(--linea); padding:22px 20px 44px; max-width:820px; margin:0 auto;
  color:var(--suave); font-size:14px;
}
footer b{color:var(--tinta); font-weight:600}
</style>

<header>
  <h1>Galeria Marca4</h1>
  <p>Ocho piezas para la ficha de producto. Toca una version para comparar.</p>
  <div class="tabs" role="group" aria-label="Version">
    <button class="tab" data-v="json" aria-pressed="true">JSON · blanco</button>
    <button class="tab" data-v="prosa" aria-pressed="false">Prosa · blanco</button>
    <button class="tab" data-v="crema" aria-pressed="false">Prosa · crema</button>
  </div>
</header>

<main>{{PIEZAS}}</main>

<footer>
  <p><b>JSON</b> es la buena: el prompt va como especificacion estructurada en vez de un
  parrafo largo. Se nota sobre todo en la ficha tecnica, donde la tabla queda alineada y
  cada sello lleva su propio icono.</p>
  <p>Envase de Mexico, el mismo que ensenan los 53 videos.</p>
</footer>

<script>
(function(){
  var tabs = document.querySelectorAll('.tab');
  function pon(v){
    document.querySelectorAll('.v').forEach(function(i){
      i.style.display = i.classList.contains('v-'+v) ? 'block' : 'none';
    });
    tabs.forEach(function(t){ t.setAttribute('aria-pressed', String(t.dataset.v===v)); });
    try{ localStorage.setItem('vp_version', v); }catch(e){}
  }
  tabs.forEach(function(t){ t.addEventListener('click', function(){ pon(t.dataset.v); }); });
  var guardada = 'json';
  try{ guardada = localStorage.getItem('vp_version') || 'json'; }catch(e){}
  pon(guardada);
})();
</script>
"""

if __name__ == '__main__':
    main()
