# -*- coding: utf-8 -*-
"""Blinda el CSS trasplantado contra el tema de la tienda.

El tema pone `font-family`, `font-weight` y `color` con !important sobre p/div/span/h*, con selectores
de hasta (0,1,1). Aqui: a) cada selector del CSS original se prefija con `.va3.va3` (0,2,0 extra) y
b) las propiedades TIPO reciben !important, tambien en los style="" en linea. El resto de la cascada
interna del bloque no se toca (los inline siguen ganando a las clases en lo que no es tipografia)."""
import re
TIPO = {'border-radius', 'font-family', 'font-weight', 'color', 'letter-spacing', 'font', 'font-style', 'text-transform', '-webkit-text-fill-color'}
PRE = '.va3.va3'


def _parte(s, sep):
    out, buf, par, com = [], '', 0, None
    for ch in s:
        if com:
            buf += ch
            if ch == com: com = None
            continue
        if ch in '"\'': com = ch; buf += ch; continue
        if ch == '(': par += 1
        elif ch == ')': par -= 1
        if ch == sep and par == 0: out.append(buf); buf = ''
        else: buf += ch
    out.append(buf); return out


def _decls(cuerpo):
    out = []
    for d in _parte(cuerpo, ';'):
        if ':' not in d: 
            if d.strip(): out.append(d)
            continue
        p, v = d.split(':', 1)
        if p.strip().lower() in TIPO and '!important' not in v: v = v.rstrip() + ' !important'
        out.append(p + ':' + v)
        limpio = v.replace('!important', '').strip()
        if p.strip().lower() == 'font-family' and 'var(' not in limpio and limpio not in ('inherit', 'initial', 'unset'):
            out.append('--font-body-family-override:' + limpio); out.append('--font-body-family:' + limpio)
        if p.strip().lower() == 'font-weight' and 'var(' not in limpio and limpio not in ('inherit', 'initial', 'unset'):
            out.append('--font-weight-regular:' + limpio)
    return ';'.join(out)


def _sel(s):
    r = []
    for x in _parte(s, ','):
        x = x.strip()
        if not x: continue
        if re.match(r'^(:root|html|body)\b', x): x = re.sub(r'^(:root|html|body)', PRE, x)
        else: x = PRE + ' ' + x
        r.append(x)
    return ', '.join(r)


def css(txt):
    txt = re.sub(r'/\*[\s\S]*?\*/', '', txt); out = []; i = 0; n = len(txt)
    while i < n:
        j = txt.find('{', i)
        if j < 0: out.append(txt[i:]); break
        pre = txt[i:j]
        k, prof = j + 1, 1
        while k < n and prof:
            prof += txt[k] == '{'; prof -= txt[k] == '}'; k += 1
        cuerpo = txt[j + 1:k - 1]; p = pre.strip()
        # un @import o similar antes del primer selector
        m = re.match(r'^((?:\s*@(?:import|charset)[^;]+;)*)([\s\S]*)$', pre)
        cab, p = m.group(1), m.group(2).strip()
        if p.startswith('@media') or p.startswith('@supports') or p.startswith('@container'):
            out.append(cab + p + '{' + css(cuerpo) + '}')
        elif p.startswith('@'):
            out.append(cab + p + '{' + cuerpo + '}')
        else:
            out.append(cab + _sel(p) + '{' + _decls(cuerpo) + '}')
        i = k
    return ''.join(out)


def html(h):
    h = re.sub(r'(<style[^>]*>)([\s\S]*?)(</style>)', lambda m: m.group(1) + css(m.group(2)) + m.group(3), h)
    h = re.sub(r'(\sstyle=")([^"]*)(")', lambda m: m.group(1) + _decls(m.group(2)) + m.group(3), h)
    return h
