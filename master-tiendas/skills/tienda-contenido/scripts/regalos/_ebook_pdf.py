# -*- coding: utf-8 -*-
"""Maqueta el ebook «Rutina de Cuidado Ocular» y lo imprime a PDF.

POR QUE HTML + CHROME Y NO reportlab
  El libro es tipografia: jerarquia, viudas, tablas, cajas. En HTML eso se controla con
  CSS y se ve igual que en pantalla; en reportlab hay que colocar cada caja a mano. Chrome
  esta instalado en esta maquina y `--print-to-pdf` respeta `@page`, asi que sale un PDF
  con tamano de pagina real y saltos limpios.

  Se lanza con `--user-data-dir` a una carpeta temporal: asi no toca el perfil del usuario
  ni la sesion que tiene abierta.

DECISIONES DE MAQUETA
  · **A5 (148x210 mm)**, que es formato de libro y se lee bien en telefono, que es donde
    se va a abrir.
  · Paleta del envase: verde `#0E5348`, crema `#FAF6EE`, acento caleandula `#E8901A`.
  · Serif para todo el cuerpo (Georgia): un ebook de rutina se lee seguido, y la serif
    cansa menos que la sans en parrafo largo.
  · La portada va como PAGINA ENTERA con la ilustracion generada, sin texto encima — el
    texto ya esta dibujado en ella.
  · Cada capitulo abre en pagina nueva (`break-before`), que es lo que hace que parezca un
    libro y no un documento.
"""
import base64
import glob
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from _ebook_contenido import CAPITULOS, MARCA, SUBTITULO, TITULO   # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTADA = os.path.join(RAIZ, 'assets', 'regalos_vp', 'VP_ebook_portada.png')
DEST = os.path.join(RAIZ, 'assets', 'regalos_vp')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

VERDE = '#0E5348'
VERDE_CLARO = '#177A69'
CREMA = '#FAF6EE'
TINTA = '#2B2724'
ACENTO = '#E8901A'


def img64(ruta):
    with open(ruta, 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()


CSS = """
@page { size: 148mm 210mm; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family: Georgia,'Times New Roman',serif; color:%(tinta)s;
       background:%(crema)s; font-size:10.2pt; line-height:1.62; }
.pag { width:148mm; min-height:210mm; padding:19mm 16mm 16mm; position:relative;
       break-after:page; }
.pag:last-child { break-after:auto; }

/* portada: la ilustracion ocupa la pagina entera, sin nada encima */
.cover { padding:0; background:#000; display:flex; align-items:center;
         justify-content:center; }
.cover img { width:100%%; height:210mm; object-fit:contain; display:block; }

/* portadilla */
.portadilla { display:flex; flex-direction:column; justify-content:center;
              text-align:center; }
.portadilla h1 { font-size:26pt; line-height:1.15; color:%(verde)s; margin:0 0 6mm;
                 letter-spacing:.01em; }
.portadilla .sub { font-style:italic; font-size:12pt; color:#6A625B; margin:0 0 14mm; }
.portadilla .marca { font-size:9pt; letter-spacing:.34em; color:%(verde)s; }
.filete { width:26mm; height:2px; background:%(acento)s; margin:0 auto 14mm; }

h2 { font-size:19pt; line-height:1.2; color:%(verde)s; margin:0 0 2mm;
     letter-spacing:.005em; }
.num { font-size:8.5pt; letter-spacing:.28em; color:%(acento)s; margin:0 0 3mm;
       text-transform:uppercase; }
h2 + .rule { width:100%%; height:1px; background:#DED5C6; margin:0 0 7mm; }
h3 { font-size:11.5pt; color:%(verde)s; margin:7mm 0 2mm; }
p { margin:0 0 3.4mm; text-align:justify; hyphens:auto; }
b, strong { color:%(verde)s; }

ul { margin:0 0 4mm; padding-left:0; list-style:none; }
li { position:relative; padding-left:7mm; margin:0 0 2.6mm; text-align:justify; }
li:before { content:''; position:absolute; left:1.5mm; top:2.4mm; width:2.4mm;
            height:2.4mm; border-radius:50%%; background:%(verde)s; }

.caja { background:#F1EADC; border-left:3px solid %(acento)s; padding:5mm 6mm;
        margin:5mm 0; break-inside:avoid; }
.caja .t { font-size:8.5pt; letter-spacing:.2em; text-transform:uppercase;
           color:%(verde)s; margin:0 0 2mm; }
.caja p { margin:0; font-size:9.6pt; text-align:left; }

.cita { font-style:italic; font-size:12pt; line-height:1.5; color:%(verde)s;
        text-align:center; margin:7mm 6mm; }

.ej { display:flex; gap:5mm; margin:0 0 4mm; break-inside:avoid; }
.ej .n { flex:0 0 30mm; }
.ej .n .t { font-weight:bold; color:%(verde)s; font-size:10pt; }
.ej .n .d { font-size:8.4pt; color:%(acento)s; letter-spacing:.08em; }
.ej .c { flex:1; font-size:9.6pt; text-align:left; }

table { width:100%%; border-collapse:collapse; margin:4mm 0 5mm; font-size:9.1pt;
        break-inside:avoid; }
th { background:%(verde)s; color:%(crema)s; text-align:left; padding:2.2mm 3mm;
     font-size:8.4pt; letter-spacing:.08em; text-transform:uppercase; font-weight:normal; }
td { padding:2.1mm 3mm; border-bottom:1px solid #E4DBCB; vertical-align:top; }
tr:nth-child(even) td { background:#F4EEE2; }
td:last-child { white-space:nowrap; }

.faq { margin:0 0 4.5mm; break-inside:avoid; }
.faq .q { font-weight:bold; color:%(verde)s; margin:0 0 1.4mm; }
.faq .a { margin:0; font-size:9.7pt; text-align:left; }

.reg table { font-size:8pt; }
.reg td { height:7mm; }
.reg .lbl { width:34mm; font-size:8.6pt; }

.indice li { padding-left:0; }
.indice li:before { display:none; }
.indice .fila { display:flex; align-items:baseline; gap:2mm; }
.indice .cap { color:%(verde)s; }
.indice .pts { flex:1; border-bottom:1px dotted #C9BFAE; transform:translateY(-1mm); }

.pie { position:absolute; left:16mm; right:16mm; bottom:9mm; display:flex;
       justify-content:space-between; font-size:7.6pt; color:#9A9086;
       letter-spacing:.12em; }
""" % {'tinta': TINTA, 'crema': CREMA, 'verde': VERDE, 'acento': ACENTO}


def esc(t):
    return t


def render_bloques(bloques):
    out = []
    for tipo, val in bloques:
        if tipo == 'p':
            out.append('<p>%s</p>' % esc(val))
        elif tipo == 'h3':
            out.append('<h3>%s</h3>' % esc(val))
        elif tipo == 'cita':
            out.append('<div class="cita">%s</div>' % esc(val))
        elif tipo == 'lista':
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % esc(x) for x in val))
        elif tipo == 'caja':
            t, c = val
            out.append('<div class="caja"><div class="t">%s</div><p>%s</p></div>'
                       % (esc(t), esc(c)))
        elif tipo == 'ej':
            t, d, c = val
            out.append('<div class="ej"><div class="n"><div class="t">%s</div>'
                       '<div class="d">%s</div></div><div class="c">%s</div></div>'
                       % (esc(t), esc(d), esc(c)))
        elif tipo == 'faq':
            q, a = val
            out.append('<div class="faq"><div class="q">%s</div><p class="a">%s</p></div>'
                       % (esc(q), esc(a)))
        elif tipo == 'tabla':
            cab, filas = val
            th = ''.join('<th>%s</th>' % esc(c) for c in cab)
            tr = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % esc(c) for c in f)
                         for f in filas)
            out.append('<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
                       % (th, tr))
        elif tipo == 'registro':
            dias = ['L', 'M', 'X', 'J', 'V', 'S', 'D']
            filas = ['Mañana (3 min)', 'Pantalla 20-20-20', 'Compresa tibia',
                     'Ejercicios', 'Cómo terminó la vista']
            th = '<th></th>' + ''.join('<th>%s</th>' % d for d in dias * 4)
            cuerpo = ''
            for f in filas:
                cuerpo += ('<tr><td class="lbl">%s</td>%s</tr>'
                           % (f, '<td></td>' * 28))
            out.append('<div class="reg"><table><thead><tr>%s</tr></thead>'
                       '<tbody>%s</tbody></table></div>' % (th, cuerpo))
    return ''.join(out)


def html():
    partes = [('<!doctype html><meta charset="utf-8"><style>%s</style><body>' % CSS)]

    # 1 · portada
    if os.path.exists(PORTADA):
        partes.append('<div class="pag cover"><img src="%s"></div>' % img64(PORTADA))

    # 2 · portadilla
    partes.append(
        '<div class="pag portadilla"><h1>%s</h1><div class="filete"></div>'
        '<div class="sub">%s</div><div class="marca">%s</div></div>'
        % (TITULO.upper(), SUBTITULO, MARCA.upper()))

    # 3 · indice
    filas = ''.join(
        '<li><div class="fila"><span class="cap">%d &nbsp; %s</span>'
        '<span class="pts"></span></div></li>' % (i, t)
        for i, (t, _) in enumerate(CAPITULOS, 1))
    partes.append('<div class="pag"><div class="num">Índice</div>'
                  '<h2>Lo que hay dentro</h2><div class="rule"></div>'
                  '<ul class="indice">%s</ul>'
                  '<div class="pie"><span>%s</span><span>%s</span></div></div>'
                  % (filas, MARCA.upper(), TITULO))

    # 4 · capitulos
    for i, (titulo, bloques) in enumerate(CAPITULOS, 1):
        partes.append(
            '<div class="pag"><div class="num">Capítulo %d</div><h2>%s</h2>'
            '<div class="rule"></div>%s'
            '<div class="pie"><span>%s</span><span>%s</span></div></div>'
            % (i, titulo, render_bloques(bloques), MARCA.upper(), titulo))

    partes.append('</body>')
    return ''.join(partes)


def main():
    os.makedirs(DEST, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='vpbook_')
    fhtml = os.path.join(tmp, 'libro.html')
    with open(fhtml, 'w', encoding='utf-8') as f:
        f.write(html())
    salida = os.path.join(DEST, 'VP_ebook_rutina_cuidado_ocular.pdf')
    perfil = os.path.join(tmp, 'perfil')

    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
           '--user-data-dir=' + perfil,           # no toca el perfil del usuario
           '--no-pdf-header-footer',
           '--print-to-pdf=' + salida,
           'file:///' + fhtml.replace('\\', '/')]
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=300)
    if not os.path.exists(salida):
        print('FALLO\n%s\n%s' % (r.stdout[-500:], r.stderr[-500:]))
        return
    print('  %s  %.1f KB' % (os.path.basename(salida), os.path.getsize(salida) / 1024))
    shutil.copy2(fhtml, os.path.join(DEST, '_libro.html'))
    print('  html de trabajo en _libro.html')
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
