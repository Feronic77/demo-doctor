from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import doctor as doctor

ASSETS = {"/", "/index.html", "/app.js", "/style.css", "/motion.css", "/motion.js"}


def run_demo(tool, data):
    if tool != "doctor" or not isinstance(data, dict):
        raise ValueError("Invalid input or endpoint.")
    name = {"ready": "demo.json", "missing": "broken.json"}.get(data.get("sample"))
    if name is None:
        raise ValueError("Choose a sample project.")
    findings = doctor.inspect(ROOT / "example" / name)
    return {"findings": findings, "passed": not findings}

class Handler(SimpleHTTPRequestHandler):
    def reply(self, status, value):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ASSETS:
            self.send_error(404)
        else:
            super().do_GET()

    def do_POST(self):
        if self.headers.get("Host") != "127.0.0.1:8013" or self.headers.get(
            "Origin", "http://127.0.0.1:8013"
        ) != "http://127.0.0.1:8013":
            self.reply(403, {"error": "Open the local workbench at http://127.0.0.1:8013."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 48_000 or self.headers.get_content_type() != "application/json":
                raise ValueError("Expected a small JSON request.")
            payload = json.loads(self.rfile.read(length))
            tool = self.path.removeprefix("/api/")
            if tool == self.path:
                raise ValueError("Unknown endpoint.")
            value = run_demo(tool, payload)
        except (ValueError, TypeError) as error:
            self.reply(400, {"error": str(error)})
        else:
            self.reply(200, value)


if __name__ == "__main__":
    handler = partial(Handler, directory=Path(__file__).resolve().parent)
    with ThreadingHTTPServer(("127.0.0.1", 8013), handler) as server:
        print("Demo Doctor is ready at http://127.0.0.1:8013", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
