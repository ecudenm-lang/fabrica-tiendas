# Receptor local: guarda lo que la página manda por POST /<nombre> en _kaching_vivo\
import http.server, os, sys
DEST = r'D:\CarpetaAnterior\bundles-propio\_kaching_vivo'
class H(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Access-Control-Allow-Headers', '*'); self.send_header('Access-Control-Allow-Private-Network', 'true'); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0)); b = self.rfile.read(n)
        nombre = os.path.basename(self.path.strip('/')) or 'sin_nombre.txt'
        open(os.path.join(DEST, nombre), 'wb').write(b)
        self.send_response(200); self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Access-Control-Allow-Private-Network', 'true'); self.end_headers(); self.wfile.write(b'ok')
        print('guardado', nombre, len(b), flush=True)
http.server.HTTPServer(('127.0.0.1', 8765), H).serve_forever()
