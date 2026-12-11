"""Serve the packaged prototype on loopback without third-party dependencies."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import sys
import webbrowser

WEB = Path(__file__).resolve().parents[1] / "web"


class PrototypeHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm"}

    def list_directory(self, path):
        self.send_error(404)
        return None

    def end_headers(self):
        if self.path.split("?", 1)[0] in {"/", "/index.html", "/qa/", "/qa/index.html", "/qa/advanced.html", "/qa/replacements.html"}:
            self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; img-src 'self' data:; object-src 'none'; base-uri 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()


class PrototypeServer(ThreadingHTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Use a port from 0 to 65535. Port 0 chooses a free port.")
    required = ("index.html", "wasm/svarachanam_wasm.js", "wasm/svarachanam_wasm_bg.wasm")
    if not all((WEB / name).is_file() for name in required):
        parser.exit(1, "Prototype files are missing. Extract the complete review ZIP, or build its WASM first.\n")
    try:
        server = PrototypeServer(("127.0.0.1", args.port), partial(PrototypeHandler, directory=str(WEB)))
    except OSError as error:
        parser.exit(1, f"Could not bind local port {args.port}: {error}. Try Start-Svarachanam.cmd --port 0.\n")

    with server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"Svarachanam is ready at {url}  |  Close this window or press Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            try:
                if not webbrowser.open(url):
                    print("Could not open the browser automatically. Open the URL above.", file=sys.stderr)
            except OSError as error:
                print(f"Could not open the browser automatically: {error}. Open the URL above.", file=sys.stderr)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
