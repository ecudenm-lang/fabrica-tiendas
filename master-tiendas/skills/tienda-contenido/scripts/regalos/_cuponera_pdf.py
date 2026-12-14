# -*- coding: utf-8 -*-
"""Maqueta la CUPONERA de Marca4 («Cuponera del Buen Ver») y la imprime a PDF.

QUE ES
  Un ebook-regalo con forma de libro de cupones: ofertas y beneficios reales de tiendas y
  servicios de Chile, agrupados por categoria, con la oferta grande, la condicion, como se
  cobra y la fecha en que se verifico. El texto (los cupones) vive en
  `_cuponera_contenido.py`; aqui solo la maqueta, como en el ebook de la rutina.

DECISIONES DE MAQUETA
  · A5, la paleta del envase (verde #0E5348, crema, acento calendula) y la misma serif del
    ebook de la rutina: los dos regalos tienen que parecer de la misma casa.
  · Cada cupon es un TICKET: talon izquierdo con la cifra grande y perforado punteado,
    cuerpo con tienda / condicion / como cobrarlo / vigencia. Dos por pagina.
  · La fecha de verificacion va EN CADA cupon, no solo en la portadilla: las ofertas
    cambian y el lector tiene que ver de un vistazo cuan fresca es.
  · Cupones con codigo escrito llevan el codigo en caja monoespaciada; los que se cobran
    con carnet, app o en caja, llevan la instruccion en su lugar.
  · Se imprime con Chrome headless y `--user-data-dir` temporal (no toca el perfil).
"""
import base64
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from _cuponera_contenido import (CATEGORIAS, FECHA_VERIFICACION, INTRO, MARCA,   # noqa
                                 SUBTITULO, TITULO, AVISO)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, 'assets', 'regalos_vp')
PORTADA = os.path.join(DEST, 'VP_cuponera_portada.png')
FRASCO = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_duo.png')
LOGO_BLANCO = os.path.join(RAIZ, 'assets', 'logo', 'marca4_logo_blanco.png')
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
       background:%(crema)s; font-size:10pt; line-height:1.55; }
.pag { width:148mm; min-height:210mm; padding:14mm 13mm 15mm; position:relative;
       break-after:page; }
.pag:last-child { break-after:auto; }

/* portada compuesta */
.cover { padding:0; background:%(verde)s; color:%(crema)s; display:flex;
         flex-direction:column; justify-content:space-between; }
.cover .top { padding:16mm 14mm 0; }
.cover .kicker { font-size:8.5pt; letter-spacing:.34em; text-transform:uppercase;
                 color:%(acento)s; margin:0 0 6mm; }
.cover h1 { font-size:34pt; line-height:1.02; margin:0 0 5mm; font-weight:normal;
            letter-spacing:-.01em; }
.cover h1 b { font-weight:bold; color:#fff; }
.cover .sub { font-style:italic; font-size:12.5pt; color:#CFE3DC; margin:0 0 6mm;
              max-width:96mm; line-height:1.4; }
.cover .sellos { display:flex; gap:3mm; flex-wrap:wrap; margin:0 0 4mm; }
.cover .sello { border:1px solid #6FA294; border-radius:20mm; padding:1.2mm 4mm;
                font-size:8pt; letter-spacing:.1em; text-transform:uppercase; color:#DDEBE6; }
.cover .prod { position:relative; height:88mm; }
.cover .prod img.f { position:absolute; right:10mm; bottom:14mm; height:78mm; }
.cover .prod .tick { position:absolute; left:14mm; bottom:22mm; width:52mm;
                     background:%(crema)s; color:%(verde)s; border-radius:2mm;
                     padding:4mm 5mm; transform:rotate(-4deg);
                     box-shadow:0 4mm 8mm rgba(0,0,0,.28); }
.cover .prod .tick .big { font-size:22pt; font-weight:bold; line-height:1; }
.cover .prod .tick .s { font-size:8pt; letter-spacing:.12em; text-transform:uppercase;
                        margin-top:1.5mm; }
.cover .prod .tick .d { position:absolute; left:0; right:0; top:-1.2mm; height:2.4mm;
                        background:radial-gradient(circle, %(verde)s 1.1mm, transparent 1.2mm)
                        0 0/4mm 2.4mm repeat-x; }
.cover .base { padding:5mm 14mm 9mm; border-top:1px solid #3E7A6E; display:flex;
               justify-content:space-between; align-items:center; font-size:8pt;
               letter-spacing:.2em; text-transform:uppercase; color:#CFE3DC; }
.cover .base img { height:6.5mm; }

/* portadilla e intro */
.num { font-size:8.5pt; letter-spacing:.28em; color:%(acento)s; margin:0 0 3mm;
       text-transform:uppercase; }
h2 { font-size:19pt; line-height:1.2; color:%(verde)s; margin:0 0 2mm; letter-spacing:.005em; }
h2 + .rule { width:100%%; height:1px; background:#DED5C6; margin:0 0 6mm; }
p { margin:0 0 3.2mm; text-align:justify; hyphens:auto; }
b, strong { color:%(verde)s; }
ul { margin:0 0 4mm; padding-left:0; list-style:none; }
li { position:relative; padding-left:7mm; margin:0 0 2.4mm; text-align:justify; }
li:before { content:''; position:absolute; left:1.5mm; top:2.3mm; width:2.4mm;
            height:2.4mm; border-radius:50%%; background:%(verde)s; }
.caja { background:#F1EADC; border-left:3px solid %(acento)s; padding:4.5mm 6mm;
        margin:5mm 0; break-inside:avoid; }
.caja .t { font-size:8.5pt; letter-spacing:.2em; text-transform:uppercase;
           color:%(verde)s; margin:0 0 2mm; }
.caja p { margin:0; font-size:9.4pt; text-align:left; }

/* indice */
.indice li { padding-left:0; }
.indice li:before { display:none; }
.indice .fila { display:flex; align-items:baseline; gap:2mm; }
.indice .cap { color:%(verde)s; }
.indice .pts { flex:1; border-bottom:1px dotted #C9BFAE; transform:translateY(-1mm); }
.indice .n { color:#9A9086; font-size:9pt; }

/* separador de categoria */
.sep { background:%(verde)s; color:%(crema)s; display:flex; flex-direction:column;
       justify-content:center; padding:20mm 16mm; }
.sep .num { color:%(acento)s; }
.sep h2 { color:#fff; font-size:27pt; margin:0 0 5mm; }
.sep p { color:#CFE3DC; text-align:left; font-size:11pt; font-style:italic; hyphens:none; }
.sep .cnt { margin-top:10mm; font-size:8.5pt; letter-spacing:.2em; text-transform:uppercase;
            color:#9CC4B8; }

/* el cupon */
.cupon { display:flex; background:#fff; border:1px solid #D9CFBF; border-radius:2.2mm;
         margin:0 0 5mm; break-inside:avoid; min-height:74mm; max-height:86mm; overflow:hidden;
         box-shadow:0 1.2mm 3mm rgba(43,39,36,.08); position:relative; }
.cupon .talon { flex:0 0 36mm; background:%(verde)s; color:%(crema)s; display:flex;
                flex-direction:column; justify-content:center; align-items:center;
                text-align:center; padding:4mm 3mm; position:relative; }
.cupon .talon .cifra { font-size:24pt; font-weight:bold; line-height:1; color:#fff;
                       letter-spacing:-.02em; }
.cupon .talon .cifra.chica { font-size:15pt; line-height:1.1; }
.cupon .talon .u { font-size:7.6pt; letter-spacing:.14em; text-transform:uppercase;
                   margin-top:2mm; color:#CFE3DC; line-height:1.3; }
.cupon .talon .cat { position:absolute; top:3mm; left:0; right:0; font-size:6.6pt;
                     letter-spacing:.22em; text-transform:uppercase; color:%(acento)s; }
/* perforado: circulos del color del fondo mordiendo el borde del talon */
.cupon .perf { flex:0 0 0; position:relative; }
.cupon .perf:before { content:''; position:absolute; top:0; bottom:0; left:-1.2mm;
                      width:2.4mm;
                      background:radial-gradient(circle, %(crema)s 1mm, transparent 1.1mm)
                      0 0/2.4mm 4mm repeat-y; }
.cupon .cuerpo { flex:1; padding:4.5mm 5.5mm 4mm 6mm; display:flex; flex-direction:column; }
.cupon .tienda { font-size:13pt; font-weight:bold; color:%(verde)s; line-height:1.15;
                 margin:0 0 1mm; }
.cupon .oferta { font-size:9.8pt; margin:0 0 2.6mm; text-align:left; line-height:1.4; }
.cupon .fila { display:flex; gap:2.5mm; font-size:8.6pt; margin:0 0 1.8mm; text-align:left;
               line-height:1.4; }
.cupon .fila .k { flex:0 0 21mm; color:%(acento)s; letter-spacing:.1em;
                  text-transform:uppercase; font-size:7.2pt; padding-top:.5mm; }
.cupon .fila .v { flex:1; }
.cupon .codigo { display:inline-block; font-family:Consolas,'Courier New',monospace;
                 font-size:10pt; font-weight:bold; letter-spacing:.14em; color:%(verde)s;
                 background:#EEF4F2; border:1px dashed %(verde)s; padding:1.2mm 3.5mm;
                 border-radius:1.2mm; margin:.5mm 0 1mm; }
.cupon .pie { margin-top:auto; padding-top:2.2mm; border-top:1px dotted #D9CFBF;
              display:flex; justify-content:space-between; gap:3mm; font-size:7pt; color:#8E857B;
              letter-spacing:.06em; }
.cupon .pie span:last-child { white-space:nowrap; }
.cupon .pie .url { max-width:56mm; overflow:hidden; text-overflow:ellipsis;
                   white-space:nowrap; }
.cupon.casa { border-color:%(acento)s; }
.cupon.casa .talon { background:%(acento)s; }
.cupon.casa .talon .u { color:#fff4e3; }
.cupon.casa .talon .cat { color:%(verde)s; }

.pie-pag { position:absolute; left:14mm; right:14mm; bottom:8mm; display:flex;
           justify-content:space-between; font-size:7.4pt; color:#9A9086;
           letter-spacing:.12em; }
.nota { font-size:8.6pt; color:#6A625B; text-align:left; margin:0 0 5mm; }
""" % {'tinta': TINTA, 'crema': CREMA, 'verde': VERDE, 'acento': ACENTO}


def cupon(c, cat):
    """c: dict con tienda, cifra, unidad, oferta, condicion, como, codigo, vigencia, url."""
    cls = 'cupon casa' if c.get('casa') else 'cupon'
    cifra_cls = 'cifra chica' if len(c['cifra']) > 6 else 'cifra'
    filas = []
    if c.get('condicion'):
        filas.append('<div class="fila"><div class="k">Condición</div>'
                     '<div class="v">%s</div></div>' % c['condicion'])
    como = c.get('como', '')
    if c.get('codigo'):
        como = '<span class="codigo">%s</span><br>%s' % (c['codigo'], como)
    if como:
        filas.append('<div class="fila"><div class="k">Cómo cobrarlo</div>'
                     '<div class="v">%s</div></div>' % como)
    if c.get('vigencia'):
        filas.append('<div class="fila"><div class="k">Vigencia</div>'
                     '<div class="v">%s</div></div>' % c['vigencia'])
    return (
        '<div class="%s"><div class="talon"><div class="cat">%s</div>'
        '<div class="%s">%s</div><div class="u">%s</div></div><div class="perf"></div>'
        '<div class="cuerpo"><div class="tienda">%s</div><div class="oferta">%s</div>%s'
        '<div class="pie"><span class="url">%s</span><span>verificado %s</span></div>'
        '</div></div>'
        % (cls, cat, cifra_cls, c['cifra'], c.get('unidad', ''), c['tienda'], c['oferta'],
           ''.join(filas), c.get('url', ''), c.get('verificado', FECHA_VERIFICACION)))


def pie(derecha):
    return '<div class="pie-pag"><span>%s</span><span>%s</span></div>' % (MARCA.upper(), derecha)


def html():
    partes = ['<!doctype html><meta charset="utf-8"><style>%s</style><body>' % CSS]

    # 1 · portada (generada si existe; si no, compuesta en HTML)
    if os.path.exists(PORTADA):
        partes.append('<div class="pag cover" style="padding:0;display:block;background:#fff">'
                      '<img src="%s" style="width:148mm;height:210mm;object-fit:contain;'
                      'display:block"></div>' % img64(PORTADA))
    else:
        total = sum(len(c['cupones']) for c in CATEGORIAS)
        partes.append(
            '<div class="pag cover"><div class="top"><div class="kicker">Regalo exclusivo '
            'para clientes Marca4</div><h1>%s</h1><div class="sub">%s</div>'
            '<div class="sellos"><span class="sello">%d cupones</span>'
            '<span class="sello">Chile</span><span class="sello">Edición %s</span></div>'
            '</div><div class="prod"><div class="tick"><div class="d"></div>'
            '<div class="big">%d</div><div class="s">cupones y beneficios</div></div>'
            '<img class="f" src="%s"></div><div class="base"><img src="%s">'
            '<span>ejemplo.com</span></div></div>'
            % (TITULO, SUBTITULO, total, FECHA_VERIFICACION, total, img64(FRASCO),
               img64(LOGO_BLANCO)))

    # 2 · como usar
    partes.append('<div class="pag"><div class="num">Antes de empezar</div>'
                  '<h2>Cómo usar esta cuponera</h2><div class="rule"></div>%s%s</div>'
                  % (INTRO, pie('Cómo usar esta cuponera')))

    # 3 · indice
    filas = ''.join(
        '<li><div class="fila"><span class="cap">%d &nbsp; %s</span><span class="pts"></span>'
        '<span class="n">%d cupones</span></div></li>' % (i, c['titulo'], len(c['cupones']))
        for i, c in enumerate(CATEGORIAS, 1))
    partes.append('<div class="pag"><div class="num">Índice</div><h2>Lo que hay dentro</h2>'
                  '<div class="rule"></div><ul class="indice">%s</ul>%s</div>'
                  % (filas, pie(TITULO)))

    # 4 · categorias: separador + cupones de dos en dos
    for i, c in enumerate(CATEGORIAS, 1):
        partes.append('<div class="pag sep"><div class="num">Capítulo %d</div><h2>%s</h2>'
                      '<p>%s</p><div class="cnt">%d cupones</div></div>'
                      % (i, c['titulo'], c['bajada'], len(c['cupones'])))
        cs = c['cupones']
        for j in range(0, len(cs), 2):
            partes.append('<div class="pag">%s%s</div>'
                          % (''.join(cupon(x, c['corto']) for x in cs[j:j + 2]),
                             pie(c['titulo'])))

    # 5 · aviso final
    partes.append('<div class="pag"><div class="num">Letra chica</div><h2>Aviso</h2>'
                  '<div class="rule"></div>%s%s</div>' % (AVISO, pie('Aviso')))
    partes.append('</body>')
    return ''.join(partes)


def main():
    os.makedirs(DEST, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='vpcup_')
    fhtml = os.path.join(tmp, 'cuponera.html')
    with open(fhtml, 'w', encoding='utf-8') as f:
        f.write(html())
    salida = os.path.join(DEST, 'VP_cuponera_buen_ver.pdf')
    perfil = os.path.join(tmp, 'perfil')
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
           '--user-data-dir=' + perfil, '--no-pdf-header-footer',
           '--print-to-pdf=' + salida, 'file:///' + fhtml.replace('\\', '/')]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8',
                       errors='replace', timeout=300)
    if not os.path.exists(salida):
        print('FALLO\n%s\n%s' % (r.stdout[-500:], r.stderr[-500:]))
        return
    print('  %s  %.1f KB' % (os.path.basename(salida), os.path.getsize(salida) / 1024))
    shutil.copy2(fhtml, os.path.join(DEST, '_cuponera.html'))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
