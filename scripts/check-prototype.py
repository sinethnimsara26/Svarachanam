"""Run the regression suite against a clean copy of the review ZIP."""
import argparse
import os
from pathlib import Path
from queue import Queue
import re
import subprocess
import sys
import tempfile
import threading
from urllib.parse import urlsplit
from urllib.request import urlopen
import zipfile


def ready_url(process):
    lines = Queue()

    def collect():
        for line in process.stdout:
            lines.put(line)
        lines.put("")

    threading.Thread(target=collect, daemon=True).start()
    for _ in range(5):
        line = lines.get(timeout=15)
        if not line:
            break
        print(line, end="", flush=True)
        match = re.search(r"http://127\.0\.0\.1:\d+/", line)
        if match:
            return match[0]
    raise RuntimeError("The extracted launcher did not report a loopback URL.")


def check(archive, suite):
    with tempfile.TemporaryDirectory(prefix="svarachanam-review-") as directory:
        root = Path(directory)
        with zipfile.ZipFile(archive) as bundle:
            names = bundle.namelist()
            if (bundle.testzip() or sum(name.endswith(".wav") for name in names) != 14
                    or any(".." in Path(name).parts or Path(name).is_absolute() for name in names)):
                raise RuntimeError("Review archive is corrupt or missing expected assets.")
            bundle.extractall(root)

        script = root / "scripts/serve-prototype.py"
        windows = os.name == "nt"
        command = ["cmd.exe", "/d", "/c", "Start-Svarachanam.cmd"] if windows else [sys.executable, script]
        process = subprocess.Popen(
            [*command, "--port", "0", "--no-browser"], cwd=root, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if windows else 0,
        )
        try:
            url = ready_url(process)
            with urlopen(url + "wasm/svarachanam_wasm_bg.wasm", timeout=10) as response:
                if response.headers.get_content_type() != "application/wasm" or response.read(4) != b"\0asm":
                    raise RuntimeError("The packaged server did not return a valid WASM response.")
            duplicate = subprocess.run(
                [sys.executable, script, "--port", str(urlsplit(url).port), "--no-browser"],
                capture_output=True, text=True, timeout=10,
            )
            if duplicate.returncode != 1 or "Try Start-Svarachanam.cmd --port 0" not in duplicate.stderr:
                raise RuntimeError("Occupied-port handling did not produce the expected error.")
            print("Clean launcher, WASM MIME type and occupied-port handling passed.", flush=True)
            return subprocess.call(suite, env={**os.environ, "SVARACHANAM_REVIEW_URL": url})
        finally:
            if windows:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
            else:
                process.terminate()
            process.wait(timeout=15)
            process.stdout.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("suite", nargs=argparse.REMAINDER, help="Test command, defaults to this Python's pytest.")
    args = parser.parse_args()
    sys.exit(check(args.archive, args.suite or [sys.executable, "-m", "pytest", "--tb=short"]))
