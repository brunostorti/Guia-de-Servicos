import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from guide import answer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            return self.send_content(200, "text/html", Path(__file__).with_name("index.html").read_bytes())
        if url.path == "/api/pergunta":
            values = parse_qs(url.query, keep_blank_values=True).get("q", [])
            valid = len(values) == 1 and 0 < len(values[0].strip()) <= 300
            payload = answer(values[0]) if valid else {"error": "Forneça uma pergunta de 1 a 300 caracteres."}
            return self.send_content(200 if valid else 400, "application/json", json.dumps(payload, ensure_ascii=False).encode())
        self.send_content(404, "application/json", b'{"error":"rota inexistente"}')

    def send_content(self, code, mime, body):
        self.send_response(code)
        self.send_header("Content-Type", f"{mime}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--port", type=int, default=8012)
    cli.add_argument("--pergunta")
    opt = cli.parse_args()
    if opt.pergunta is not None:
        print(json.dumps(answer(opt.pergunta), ensure_ascii=False, indent=2))
    else:
        with ThreadingHTTPServer(("127.0.0.1", opt.port), Handler) as server:
            print(f"http://127.0.0.1:{opt.port}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
