"""Loopback-only demonstration. Use fictional sample tickets, not customer data."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from serviceflow import route, BOOKS
import json
class Handler(BaseHTTPRequestHandler):
    def respond(self, code, body, mime):
        self.send_response(code)
        self.send_header("Content-Type",mime)
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=="/":
            self.respond(200,Path(__file__).with_name("index.html").read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/runbooks":
            self.respond(200,json.dumps(BOOKS).encode(),"application/json")
        else:
            self.respond(404,b"Not found","text/plain")
    def do_POST(self):
        if self.path!="/triage":
            return self.respond(404,b"Not found","text/plain")
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=10000: raise ValueError()
            data=json.loads(self.rfile.read(n))
            ticket=data["ticket"]
            if not isinstance(ticket,str) or len(ticket)>2500: raise ValueError()
            self.respond(200,json.dumps(route(ticket)).encode(),"application/json")
        except (ValueError,KeyError,TypeError):
            self.respond(400,b'{"error":"Enter a fictional ticket up to 2500 characters."}',"application/json")
if __name__=="__main__":
    print("ServiceFlow demo: http://127.0.0.1:8765",flush=True)
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
