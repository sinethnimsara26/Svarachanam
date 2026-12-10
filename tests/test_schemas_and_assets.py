import http.server
import json
import os
import socketserver
import subprocess
import threading
import urllib.request
import jsonschema

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_ROOT = os.path.join(REPO_ROOT, "web")


def test_python_jsonschema_validation():
    with open(os.path.join(REPO_ROOT, "schemas", "pack-index.schema.json"), encoding="utf-8") as f:
        idx_schema = json.load(f)
    with open(os.path.join(WEB_ROOT, "data", "pack-index.json"), encoding="utf-8") as f:
        idx_data = json.load(f)
    jsonschema.validate(instance=idx_data, schema=idx_schema)

    with open(os.path.join(REPO_ROOT, "schemas", "language-pack.schema.json"), encoding="utf-8") as f:
        pack_schema = json.load(f)
    for pack in idx_data["packs"]:
        rel = pack["manifestPath"].lstrip("./")
        with open(os.path.join(WEB_ROOT, rel), encoding="utf-8") as f:
            pack_data = json.load(f)
        jsonschema.validate(instance=pack_data, schema=pack_schema)


def test_ajv_cli_schema_validation():
    env = os.environ.copy()
    local_bin = os.path.join(os.path.expanduser("~"), ".local", "bin")
    if os.path.isdir(local_bin):
        env["PATH"] = local_bin + os.pathsep + env.get("PATH", "")
    p = subprocess.run(
        ["npm.cmd" if os.name == "nt" else "npm", "run", "validate:schemas"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert p.returncode == 0, f"AJV validation failed: {p.stdout}\n{p.stderr}"


def test_local_http_serving_all_assets():
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=WEB_ROOT, **kwargs)

        def log_message(self, format, *args):
            pass

    class ThreadedServer(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True

    assets = [
        "index.html",
        "css/styles.css",
        "js/manifest-loader.js",
        "js/app.js",
        "data/pack-index.json",
        "data/packs/tam-in-sample.json",
        "assets/audio/tam_arasu_normalized.wav",
        "assets/audio/tam_arasu_original.wav",
    ]
    with ThreadedServer(("127.0.0.1", 0), QuietHandler) as httpd:
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            for rel in assets:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/{rel}", timeout=10) as resp:
                    assert resp.status == 200
                    assert len(resp.read()) > 0
        finally:
            httpd.shutdown()
