"""Serve one file to the YouTube Studio tab on 127.0.0.1 (CORS + private-network headers). usage: serve.py <file> [port]"""
import http.server, sys, os
F = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
class H(http.server.BaseHTTPRequestHandler):
    def cors(self):
        self.send_header('Access-Control-Allow-Origin', 'https://studio.youtube.com')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Access-Control-Allow-Headers', '*')
    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.end_headers()
    def do_GET(self):
        if self.path != '/' + os.path.basename(F): self.send_response(404); self.end_headers(); return
        self.send_response(200); self.cors()
        self.send_header('Content-Type', 'video/mp4'); self.send_header('Content-Length', str(os.path.getsize(F))); self.end_headers()
        with open(F, 'rb') as f:
            while b := f.read(1 << 20): self.wfile.write(b)
http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
