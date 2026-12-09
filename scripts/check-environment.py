#!/usr/bin/env python3
"""
Cross-platform environment checker for Svarachanam (Linux & Windows).
Checks required and optional tools, verifies minimum versions, and reports clearly.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys

MIN_VERSIONS = {
    "python": (3, 11),
    "node": (20, 0),
    "npm": (10, 0),
    "git": (2, 30),
}


def parse_semver(text):
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    if not m:
        return None
    return tuple(int(x) for x in m.groups() if x is not None)


def check_cmd(cmd, args):
    exe = shutil.which(cmd)
    if not exe:
        return {"found": False, "path": None, "version_raw": None, "semver": None}
    try:
        p = subprocess.run([exe] + args, capture_output=True, text=True, timeout=10)
        out = (p.stdout.strip() or p.stderr.strip()).splitlines()
        first = out[0] if out else ""
        return {
            "found": p.returncode == 0,
            "path": exe,
            "version_raw": first,
            "semver": parse_semver(first),
        }
    except Exception as e:
        return {"found": False, "path": exe, "version_raw": str(e), "semver": None}


def version_ok(semver, min_ver):
    if not semver or not min_ver:
        return True
    return semver[: len(min_ver)] >= min_ver


def main():
    parser = argparse.ArgumentParser(description="Verify Svarachanam development environment.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args()

    # Ensure user-local bin is checked on POSIX
    local_bin = os.path.join(os.path.expanduser("~"), ".local", "bin")
    if os.path.isdir(local_bin) and local_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = local_bin + os.pathsep + os.environ.get("PATH", "")

    required = {
        "git": check_cmd("git", ["--version"]),
        "python": check_cmd(sys.executable, ["--version"]),
        "uv": check_cmd("uv", ["--version"]),
        "node": check_cmd("node", ["--version"]),
        "npm": check_cmd("npm", ["--version"]),
        "ffmpeg": check_cmd("ffmpeg", ["-version"]),
        "ffprobe": check_cmd("ffprobe", ["-version"]),
    }

    optional = {
        "gh": check_cmd("gh", ["--version"]),
        "git-lfs": check_cmd("git", ["lfs", "version"]),
        "chromium": check_cmd("chromium", ["--version"]) if shutil.which("chromium") else check_cmd("google-chrome", ["--version"]),
        "chromedriver": check_cmd("chromedriver", ["--version"]),
        "sox": check_cmd("sox", ["--version"]),
        "playwright": check_cmd("playwright", ["--version"]),
    }

    failures = []
    for name, info in required.items():
        if not info["found"]:
            failures.append(f"Missing required tool: {name}")
        elif name in MIN_VERSIONS and not version_ok(info["semver"], MIN_VERSIONS[name]):
            failures.append(
                f"Tool '{name}' version {info['semver']} is below minimum {MIN_VERSIONS[name]}"
            )

    report = {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "required": required,
        "optional": optional,
        "passed": len(failures) == 0,
        "failures": failures,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Svarachanam Environment Check ({report['platform']})")
        print("\nRequired tools:")
        for name, info in required.items():
            status = "OK" if info["found"] and version_ok(info["semver"], MIN_VERSIONS.get(name)) else "FAIL"
            print(f"  [{status:4s}] {name:12s} -> {info['version_raw'] or 'not found'}")
        print("\nOptional tools:")
        for name, info in optional.items():
            status = "OK" if info["found"] else "MISS"
            print(f"  [{status:4s}] {name:12s} -> {info['version_raw'] or 'not installed'}")
        if failures:
            print("\nFailures:")
            for f in failures:
                print(f"  - {f}")
        else:
            print("\nAll required tools meet Svarachanam minimum requirements.")

    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
