"""Dependency-free service health dashboard; synthetic portfolio data only."""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

START = time.monotonic()

def services():
    data = json.loads(Path(os.getenv("STATUS_FILE", "app/services.json")).read_text())
    if not isinstance(data, list) or not data:
        raise ValueError("Expected a nonempty service list")
    for row in data:
        if not isinstance(row, dict) or set(row) != {"name", "status", "owner"}:
            raise ValueError("Invalid service record")
        if not all(isinstance(v, str) and v for v in row.values()):
            raise ValueError("Fields must be nonempty strings")
        if row["status"] not in {"operational", "degraded", "outage"}:
            raise ValueError("Invalid status")
    return data

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        status, kind = 200, "application/json"
        try:
            if path == "/healthz":
                body = '{"alive":true}'
            elif path == "/readyz":
                services()
                body = '{"ready":true}'
            elif path == "/api/services":
                body = json.dumps(services())
            elif path == "/metrics":
                rows = services()
                kind = "text/plain; version=0.0.4"
                body = '# HELP alpineops_services Number of configured services by state.\n# TYPE alpineops_services gauge\n'
                for state in ("operational", "degraded", "outage"):
                    body += 'alpineops_services{state="%s"} %d\n' % (state, sum(r["status"] == state for r in rows))
                body += '# HELP alpineops_uptime_seconds Process uptime.\n# TYPE alpineops_uptime_seconds gauge\nalpineops_uptime_seconds %.2f\n' % (time.monotonic()-START)
            elif path == "/":
                kind = "text/html; charset=utf-8"
                body = Path(__file__).with_name("index.html").read_text()
            else:
                status, body = 404, '{"error":"not found"}'
        except (OSError, ValueError, TypeError):
            status, body = 503, '{"error":"service configuration unavailable"}'
        raw = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

if __name__ == "__main__":
    ThreadingHTTPServer((os.getenv("HOST", "127.0.0.1"), int(os.getenv("PORT", "8080"))), Handler).serve_forever()
