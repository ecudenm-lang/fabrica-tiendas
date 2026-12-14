# -*- coding: utf-8 -*-
"""Convierte el Master Spine (HTML del artifact) a un .md legible en disco.

Existe porque el spine final se escribio como artifact y el HTML vivia en el
scratchpad de una sesion, que es temporal. El HTML se conserva tal cual y este
script saca la version de texto para poder buscar, diffear y citar sin abrir el
navegador.

  python spine_a_md.py <entrada.html> <salida.md>

No es un convertidor general: conoce las clases de ESTA plantilla (part, deck,
box, chip, stat, tbl, q, why, field...). Si el spine se rehace con otra
plantilla, hay que mirarlo otra vez.
"""
import io
import os
import re
import sys
from html import unescape

sys.stdout.reconfigure(encoding='utf-8')


def inline(h):
    """Deja el texto de un fragmento con el enfasis pasado a markdown."""
    h = re.sub(r'<br\s*/?>', ' ', h)
    h = re.sub(r'<(strong|b)\b[^>]*>(.*?)</\1>', lambda m: '**%s**' % m.group(2).strip(), h, flags=re.S)
    h = re.sub(r'<(em|i)\b[^>]*>(.*?)</\1>', lambda m: '*%s*' % m.group(2).strip(), h, flags=re.S)
    h = re.sub(r'<code\b[^>]*>(.*?)</code>', lambda m: '`%s`' % m.group(1).strip(), h, flags=re.S)
    h = re.sub(r'<a\b[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
               lambda m: '[%s](%s)' % (m.group(2).strip(), m.group(1)), h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    h = unescape(h)
    h = h.replace(' ', ' ')
    h = re.sub(r'[ \t\n]+', ' ', h).strip()
    # el enfasis vacio que dejan los spans decorativos
    h = h.replace('****', '').replace('**  **', ' ')
    return h


def celda(h):
    t = inline(h)
    return t.replace('|', '\\|')


def tabla(bloque):
    filas = []
    for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>', bloque, flags=re.S):
        cs = re.findall(r'<(t[hd])\b[^>]*>(.*?)</\1>', tr, flags=re.S)
        if cs:
            filas.append([celda(c[1]) for c in cs])
    if not filas:
        return []
    cap = re.search(r'<caption\b[^>]*>(.*?)</caption>', bloque, flags=re.S)
    out = []
    if cap:
        out.append('_%s_' % inline(cap.group(1)))
        out.append('')
    ancho = max(len(f) for f in filas)
    filas = [f + [''] * (ancho - len(f)) for f in filas]
    # si el HTML traia thead, la primera fila es cabecera; si no, la inventamos
    cabecera = '<th' in bloque
    if cabecera:
        cab, cuerpo = filas[0], filas[1:]
    else:
        cab, cuerpo = [''] * ancho, filas
    out.append('| ' + ' | '.join(cab) + ' |')
    out.append('|' + '|'.join(['---'] * ancho) + '|')
    for f in cuerpo:
        out.append('| ' + ' | '.join(f) + ' |')
    out.append('')
    return out


def convierte(html):
    # el cuerpo util empieza en el h1
    i = html.find('<h1')
    cuerpo = html[i:] if i > 0 else html
    cuerpo = re.sub(r'<(style|script)\b[^>]*>.*?</\1>', '', cuerpo, flags=re.S)
    # El indice de anclas no sirve en markdown, y ademas se tragaba el <h2> de la
    # primera parte: el <p> del deck abria antes del <nav> y cerraba despues del
    # encabezado, asi que "Producto" acababa dentro del parrafo. Fuera antes de parsear.
    cuerpo = re.sub(r'<nav\b[^>]*>.*?</nav>', '', cuerpo, flags=re.S)

    out = []
    # se recorre el HTML por bloques de nivel superior, en orden de aparicion
    patron = re.compile(
        r'<h1\b[^>]*>(?P<h1>.*?)</h1>'
        r'|<h2\b[^>]*>(?P<h2>.*?)</h2>'
        r'|<h3\b[^>]*>(?P<h3>.*?)</h3>'
        r'|<h4\b[^>]*>(?P<h4>.*?)</h4>'
        r'|<table\b[^>]*>(?P<tabla>.*?)</table>'
        r'|<pre\b[^>]*>(?P<pre>.*?)</pre>'
        r'|<(?P<lt>ul|ol)\b[^>]*>(?P<lista>.*?)</(?:ul|ol)>'
        r'|<p\b[^>]*class="[^"]*\bdeck\b[^"]*"[^>]*>(?P<deck>.*?)</p>'
        r'|<p\b[^>]*>(?P<p>.*?)</p>'
        # Ojo con estos dos: el `.*?` NO puede cruzar un <div> anidado. Cuando podia,
        # la caja de "Las tres etiquetas" (que lleva divs dentro) se estiraba hasta
        # tragarse el <h2> de la parte 01 y "Producto" desaparecia del indice. Si una
        # caja anida divs ya no casa aqui, y su contenido lo recogen los <p> de dentro,
        # que para markdown sale mejor.
        r'|<div\b[^>]*class="[^"]*\bstat\b[^"]*"[^>]*>(?P<stat>(?:(?!<div)[\s\S])*?)</div>'
        r'|<div\b[^>]*class="[^"]*\bbox\b[^"]*"[^>]*>(?P<box>(?:(?!<div)[\s\S])*?)</div>'
        # .why es el "por que va aqui" de cada parte, .k la clave de un par
        # clave/valor, y hay <caption> que la plantilla pone FUERA del <table>.
        # Los tres se perdian: cuatro citas del curso se quedaban en el HTML.
        r'|<span\b[^>]*class="[^"]*\bwhy\b[^"]*"[^>]*>(?P<why>(?:(?!<span)[\s\S])*?)</span>'
        r'|<span\b[^>]*class="[^"]*\bk\b[^"]*"[^>]*>(?P<k>(?:(?!<span)[\s\S])*?)</span>'
        r'|<caption\b[^>]*>(?P<cap>.*?)</caption>',
        flags=re.S)

    vistos = set()
    for m in patron.finditer(cuerpo):
        g = m.lastgroup
        val = m.group(g)
        if g == 'h1':
            out += ['# %s' % inline(val), '']
        elif g == 'h2':
            out += ['', '## %s' % inline(val), '']
        elif g == 'h3':
            out += ['', '### %s' % inline(val), '']
        elif g == 'h4':
            out += ['', '#### %s' % inline(val), '']
        elif g == 'deck':
            t = inline(val)
            if t:
                out += ['> %s' % t, '']
        elif g == 'p':
            t = inline(val)
            if t:
                out += [t, '']
        elif g == 'tabla':
            out += tabla(val)
        elif g == 'pre':
            out += ['```', unescape(re.sub(r'<[^>]+>', '', val)).strip(), '```', '']
        elif g == 'lista':
            marca = '1.' if m.group('lt') == 'ol' else '-'
            for li in re.findall(r'<li\b[^>]*>(.*?)</li>', val, flags=re.S):
                t = inline(li)
                if t:
                    out.append('%s %s' % (marca, t))
            out.append('')
        elif g == 'stat':
            # la caja de cifra son dos spans: .n con el numero (ya en <strong>) y
            # .lab con la etiqueta. Envolverlo todo en ** daba '****87.992** textos**'.
            n = re.search(r'class="[^"]*\bn+\b[^"]*"[^>]*>(.*?)</span>', val, flags=re.S)
            lab = re.search(r'class="[^"]*\blab\b[^"]*"[^>]*>(.*?)</span>', val, flags=re.S)
            if n and lab:
                t = '**%s** — %s' % (inline(n.group(1)).strip('*'), inline(lab.group(1)))
            else:
                t = inline(val)
            if t and t not in vistos:
                out += ['- %s' % t]
                vistos.add(t)
        elif g == 'box':
            t = inline(val)
            if t:
                out += ['> %s' % t, '']
        elif g == 'why':
            t = inline(val)
            if t:
                out += ['_%s_' % t, '']
        elif g == 'k':
            t = inline(val)
            if t:
                out += ['**%s**' % t]
        elif g == 'cap':
            t = inline(val)
            if t and ('_%s_' % t) not in out:
                out += ['_%s_' % t, '']

    txt = '\n'.join(out)
    txt = re.sub(r'\n{3,}', '\n\n', txt)
    return txt.strip() + '\n'


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    ent, sal = sys.argv[1], sys.argv[2]
    html = io.open(ent, encoding='utf-8').read()
    md = convierte(html)
    io.open(sal, 'w', encoding='utf-8').write(md)
    print('%s -> %s' % (os.path.basename(ent), os.path.basename(sal)))
    print('  %d caracteres, %d lineas, %d tablas, %d secciones'
          % (len(md), md.count('\n') + 1, md.count('\n|---'), md.count('\n## ')))


if __name__ == '__main__':
    main()
