#!/usr/bin/env python3
"""
Portable SHA-256 manifest verifier (Windows, macOS, Linux).
Uses Python standard library only (no dependency on GNU coreutils sha256sum).
"""
import hashlib, os, sys

def verify_manifest(manifest_path):
    root = os.path.dirname(os.path.abspath(manifest_path))
    if not os.path.exists(manifest_path):
        print(f"ERROR: Manifest not found: {manifest_path}", file=sys.stderr)
        return 1
    checked = 0
    mismatches = []
    missing = []
    with open(manifest_path, encoding="utf-8") as f:
        for line_no, raw in enumerate(f, 1):
            line = raw.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                mismatches.append((f"line {line_no}", "malformed_entry"))
                continue
            expected, rel = parts[0].lower(), parts[1].strip()
            target = os.path.join(root, *rel.split("/"))
            if not os.path.exists(target):
                missing.append(rel)
                continue
            h = hashlib.sha256()
            with open(target, "rb") as tf:
                for chunk in iter(lambda: tf.read(65536), b""):
                    h.update(chunk)
            actual = h.hexdigest().lower()
            checked += 1
            if actual != expected:
                mismatches.append((rel, f"expected {expected[:12]}.. got {actual[:12]}.."))

    total = checked + len(missing)
    if missing or mismatches:
        print(f"FAIL: {checked - len(mismatches)}/{total} matched, {len(missing)} missing, {len(mismatches)} mismatched", file=sys.stderr)
        for m in missing[:10]:
            print(f"  MISSING: {m}", file=sys.stderr)
        for rel, msg in mismatches[:10]:
            print(f"  MISMATCH: {rel} ({msg})", file=sys.stderr)
        return 1
    print(f"PASS: {checked}/{total} manifest entries verified cleanly (0 missing, 0 mismatched).")
    return 0

if __name__ == "__main__":
    default_manifest = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SHA256SUMS.txt"))
    mp = sys.argv[1] if len(sys.argv) > 1 else default_manifest
    sys.exit(verify_manifest(mp))
