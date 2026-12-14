# -*- coding: utf-8 -*-
"""Comprueba la barra fija del advertorial en movil, en tres momentos del scroll.

POR QUE UNA SONDA Y NO UNA CAPTURA
  Una captura dice que «se ve bien». Lo que hay que saber es otra cosa: si la barra esta
  ESCONDIDA arriba (donde taparia el gancho), VISIBLE en el cuerpo, y otra vez escondida
  sobre la oferta final (donde duplicaria el boton). Eso son tres estados y una foto solo
  ensena uno.

  Ademas el color se lee con getComputedStyle, no a ojo: el tema tiene un hover global que
  pinta los botones del marron de canela, y a ojo un verde correcto y un verde pisado por
  el tema se parecen lo suficiente como para colarse.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _mide_movil import Chrome                                    # noqa: E402

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# El cache-buster va con la hora, NO fijo. La primera version usaba `cb=stk1` a secas y
# a partir de la segunda pasada Shopify servia la version cacheada: la sonda daba por
# bueno el HTML viejo y las medidas no se movian aunque el CSS si hubiera cambiado.
URL = ('https://ejemplo.com'
       '?utm_campaign=vp_cl_batch1&cb=%d' % int(time.time()))

SONDA = """(function(){
  var b=document.getElementById('pcSticky'), f=document.getElementById('pcFinal');
  if(!b) return JSON.stringify({falta:true});
  var r=b.getBoundingClientRect(), a=b.querySelector('a'), ra=a?a.getBoundingClientRect():null;
  var cs=getComputedStyle(b), ca=a?getComputedStyle(a):null;
  return JSON.stringify({
    on: b.classList.contains('on'),
    visible: r.top < innerHeight - 4,          // de verdad dentro de la pantalla
    top: Math.round(r.top), alto: Math.round(r.height),
    ancho: Math.round(r.width), viewport: innerWidth,
    fondo: cs.backgroundColor, filo: cs.borderTopColor, pos: cs.position,
    btn_fondo: ca?ca.backgroundColor:null, btn_color: ca?ca.color:null,
    btn_ancho: ra?Math.round(ra.width):null,
    btn_txt: a?a.textContent.trim():null,
    btn_href: a?a.getAttribute('href'):null,
    finTop: f?Math.round(f.getBoundingClientRect().top):null,
    docAlto: document.documentElement.scrollHeight, y: Math.round(scrollY)
  });
})()"""


def main():
    c = Chrome(ancho=390)
    try:
        c.ve(URL)
        alto = c.js('document.documentElement.scrollHeight')
        # La bandera va EXPLICITA, no deducida del texto de la etiqueta: la primera
        # version buscaba la palabra «ESCONDIDA» dentro del rotulo y el tercer caso decia
        # «ESCONDERSE», asi que daba por fallado un estado que era correcto.
        casos = [('arriba del todo', 0, False),
                 ('a media pagina', int(alto * 0.45), True),
                 ('sobre la oferta final', alto, False)]
        malas = []
        for etiqueta, y, debe_verse in casos:
            c.js('window.scrollTo(0,%d)' % y)
            c.js('new Promise(r=>setTimeout(r,700))')
            d = json.loads(c.js(SONDA))
            if d.get('falta'):
                print('LA BARRA NO ESTA EN EL DOM'); sys.exit(1)
            print('\n── %s   (scrollY %d)' % (etiqueta, d['y']))
            print('   on=%-5s  visible=%-5s  top=%-5d alto=%d  position=%s'
                  % (d['on'], d['visible'], d['top'], d['alto'], d['pos']))
            print('   barra %s · filo %s · ancho %d/%d'
                  % (d['fondo'], d['filo'], d['ancho'], d['viewport']))
            print('   boton «%s» %s sobre %s · %d px'
                  % (d['btn_txt'], d['btn_color'], d['btn_fondo'], d['btn_ancho']))
            if d['visible'] is not debe_verse:
                malas.append('%s: debia %s y esta %s'
                             % (etiqueta, 'verse' if debe_verse else 'esconderse',
                                'visible' if d['visible'] else 'escondida'))
            if d['ancho'] > d['viewport']:
                malas.append('%s: la barra se sale (%d > %d)'
                             % (etiqueta, d['ancho'], d['viewport']))
            if d['btn_fondo'] and 'rgb(14, 83, 72)' not in d['btn_fondo']:
                malas.append('%s: el boton NO es el verde #0E5348, es %s'
                             % (etiqueta, d['btn_fondo']))
            if d['btn_href'] and 'marca4-spray' not in d['btn_href']:
                malas.append('%s: el boton no apunta a la PDP (%s)'
                             % (etiqueta, d['btn_href']))
        print('\n' + '─' * 68)
        if malas:
            for m in malas:
                print('  ✗ %s' % m)
            sys.exit(1)
        print('  ✓ los tres estados correctos, botón en el verde de la casa y a la PDP')
    finally:
        c.cierra()


if __name__ == '__main__':
    main()
