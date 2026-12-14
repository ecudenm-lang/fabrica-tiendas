# -*- coding: utf-8 -*-
"""Mide el layout de una página a ancho de MÓVIL de verdad, sin tocar el Chrome del usuario.

POR QUE HIZO FALTA ESTO
  La PDP se desborda a lo ancho en el teléfono y a ojo no se sabe QUÉ elemento lo provoca.
  Las dos vías fáciles no sirven:
    · `resize_window` de la herramienta de navegador no propaga al viewport en este Chrome
      —lo dejó una vez en 160x28 y hubo que arreglarlo a mano—;
    · cambiar el ancho por CSS (`zoom`, `style.width`) **no dispara las media queries**, así
      que se mide otra página, no la del móvil.

  Chrome headless sí renderiza a 390 px de verdad, pero solo sabe sacar capturas. Para
  ejecutar JS dentro hace falta el protocolo DevTools, que va por WebSocket, y en esta
  máquina no hay ninguna librería de WS. Así que va aquí un cliente mínimo: el handshake es
  un GET con `Upgrade`, y las tramas de texto del cliente van enmascaradas. Con eso basta
  para `Runtime.evaluate`, que es lo único que se necesita.

LO QUE DEVUELVE
  Los elementos cuyo borde derecho se sale del viewport, ordenados por cuánto se salen, con
  su etiqueta, sus clases y su ancho. El primero de la lista es el culpable; los demás
  suelen ser sus padres arrastrados.
"""
import base64
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PUERTO = 9333
PERFIL = os.path.join(os.environ.get('TEMP', '.'), 'vp_cdp')


# ── WebSocket mínimo, solo lo que pide CDP ──────────────────────────────────────
class WS(object):
    def __init__(self, url):
        m = re.match(r'ws://([^:/]+):(\d+)(/.*)', url)
        host, puerto, ruta = m.group(1), int(m.group(2)), m.group(3)
        self.s = socket.create_connection((host, puerto), timeout=30)
        clave = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((
            'GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\n'
            'Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
            'Sec-WebSocket-Version: 13\r\n\r\n' % (ruta, host, puerto, clave)).encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            buf += self.s.recv(4096)
        self.resto = buf.split(b'\r\n\r\n', 1)[1]

    def envia(self, texto):
        datos = texto.encode('utf-8')
        cab = bytearray([0x81])
        n = len(datos)
        if n < 126:
            cab.append(0x80 | n)
        elif n < 65536:
            cab.append(0x80 | 126)
            cab += struct.pack('>H', n)
        else:
            cab.append(0x80 | 127)
            cab += struct.pack('>Q', n)
        mask = os.urandom(4)
        cab += mask
        self.s.sendall(bytes(cab) + bytes(b ^ mask[i % 4] for i, b in enumerate(datos)))

    def _lee(self, n):
        while len(self.resto) < n:
            trozo = self.s.recv(65536)
            if not trozo:
                raise IOError('conexion cerrada')
            self.resto += trozo
        out, self.resto = self.resto[:n], self.resto[n:]
        return out

    def recibe(self):
        while True:
            cab = self._lee(2)
            op = cab[0] & 0x0F
            n = cab[1] & 0x7F
            if n == 126:
                n = struct.unpack('>H', self._lee(2))[0]
            elif n == 127:
                n = struct.unpack('>Q', self._lee(8))[0]
            cuerpo = self._lee(n)
            if op == 1:
                return cuerpo.decode('utf-8', 'replace')
            if op == 8:
                raise IOError('cerrado por el otro lado')


class Chrome(object):
    def __init__(self, ancho=390, alto=844):
        self.p = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
             '--remote-debugging-port=%d' % PUERTO, '--user-data-dir=' + PERFIL,
             '--window-size=%d,%d' % (ancho, alto), 'about:blank'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        objetivo = None
        for _ in range(60):
            time.sleep(0.5)
            try:
                v = json.loads(urllib.request.urlopen(
                    'https://127.0.0.1:%d/json/list' % PUERTO, timeout=3).read())
                paginas = [t for t in v if t['type'] == 'page']
                if paginas:
                    objetivo = paginas[0]
                    break
            except Exception:
                pass
        if not objetivo:
            raise SystemExit('Chrome no levanto el puerto de depuracion')
        self.ws = WS(objetivo['webSocketDebuggerUrl'])
        self.id = 0
        self.cmd('Page.enable')
        self.cmd('Runtime.enable')
        self.cmd('Emulation.setDeviceMetricsOverride',
                 {'width': ancho, 'height': alto, 'deviceScaleFactor': 2,
                  'mobile': True})

    def cmd(self, metodo, params=None):
        self.id += 1
        mio = self.id
        self.ws.envia(json.dumps({'id': mio, 'method': metodo, 'params': params or {}}))
        while True:
            m = json.loads(self.ws.recibe())
            if m.get('id') == mio:
                return m.get('result', {})

    def ve(self, url, espera=9):
        self.cmd('Page.navigate', {'url': url})
        time.sleep(espera)

    def js(self, expr):
        r = self.cmd('Runtime.evaluate',
                     {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
        if 'exceptionDetails' in r:
            raise RuntimeError(json.dumps(r['exceptionDetails'])[:300])
        return r['result'].get('value')

    def cierra(self):
        try:
            self.p.terminate()
        except Exception:
            pass


SONDA = r"""
(() => {
  const W = document.documentElement.clientWidth;
  const fuera = [];
  document.querySelectorAll('*').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    const sobra = Math.round(r.right - W);
    if (sobra > 2) fuera.push({
      sobra,
      w: Math.round(r.width),
      left: Math.round(r.left),
      tag: el.tagName.toLowerCase(),
      cls: (el.className || '').toString().slice(0, 70),
      id: el.id || '',
      hijos: el.children.length,
      txt: (el.textContent || '').trim().slice(0, 40)
    });
  });
  fuera.sort((a, b) => b.sobra - a.sobra || a.w - b.w);
  return JSON.stringify({
    viewport: W,
    scrollW: document.documentElement.scrollWidth,
    bodyW: Math.round(document.body.getBoundingClientRect().width),
    total: fuera.length,
    peores: fuera.slice(0, 24)
  });
})()
"""


def main():
    url = (sys.argv[1] if len(sys.argv) > 1 else
           'https://ejemplo.com')
    ancho = int(sys.argv[2]) if len(sys.argv) > 2 else 390
    c = Chrome(ancho=ancho)
    try:
        c.ve(url)
        d = json.loads(c.js(SONDA))
        print('viewport %d · scrollWidth %d · body %d · %d elementos se salen'
              % (d['viewport'], d['scrollW'], d['bodyW'], d['total']))
        for e in d['peores']:
            print('  +%-4d ancho %-4d left %-5d %-8s %-46s %s'
                  % (e['sobra'], e['w'], e['left'], e['tag'],
                     (e['cls'] or e['id'])[:46], e['txt'][:34]))
    finally:
        c.cierra()


if __name__ == '__main__':
    main()
