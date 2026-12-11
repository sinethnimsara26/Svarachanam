"""Resolve curated word leads to Commons metadata; never download audio or admit words.

Usage: python scripts/resolve_word_seeds.py docs/word-029-seeds.json CACHE OUT.json
Reuses index_nasal_sources.query and existing cached category pages. No new sweep.
"""
import argparse
import json
from pathlib import Path
import re
from unicodedata import normalize
from urllib.parse import urlsplit

from index_nasal_sources import query

def canonical(s):
    return normalize("NFC", s.replace("_", " "))

def candidates(seed, cache):
    if seed.get("schema") != "svarachanam.word-seeds/v1":
        raise ValueError("Unknown seed schema")
    if len(seed["exact"]) + len(seed["indexed"]) > 80:
        raise ValueError("Seed cap")
    found = {}
    for row in seed["exact"]:
        found[canonical(row["file_title"])] = dict(row, discovery="exact-linked-file")
    heads = {(r["language"], canonical(r["word"])): r for r in seed["indexed"] + seed["exact"]}
    # Only read bounded local category responses; no expensive repeated traversal.
    for path in sorted(cache.glob("*.json"))[:2000]:
        if path.stat().st_size > 2_000_000:
            continue
        try:
            pages = json.loads(path.read_bytes()).get("query", {}).get("categorymembers", [])
        except (OSError, ValueError, AttributeError):
            continue
        for e in pages:
            title = canonical(e.get("title", ""))
            m = re.fullmatch(r"File:LL-Q\d+ \(mar\)-(.+)-([^-]+)\.(wav|ogg|oga)", title, re.I)
            if not m or ("mr", m[2]) not in heads or title in found:
                continue
            row = heads["mr", m[2]]
            found[title] = dict(row, file_title=title, speaker=m[1], discovery="cached-exact-headword")
    # Keep every verified title lead first; bounded second choices from cache.
    rows = sorted(found.values(), key=lambda r: (r["discovery"] != "exact-linked-file", r["word"], r["file_title"]))
    return rows[:80]

def resolve(seed, cache, request=query):
    rows = candidates(seed, cache)
    ready, held = [], []
    licenses = {"/licenses/by-sa/4.0": "CC-BY-SA-4.0", "/licenses/by-sa/3.0": "CC-BY-SA-3.0",
                "/licenses/by/4.0": "CC-BY-4.0", "/publicdomain/zero/1.0": "CC0-1.0"}
    for offset in range(0, len(rows), 20):
        batch = rows[offset:offset+20]
        try:
            result = request(cache, action="query", titles="|".join(r["file_title"] for r in batch),
                prop="imageinfo", iiprop="url|size|sha1|extmetadata|timestamp",
                iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl|DateTimeOriginal|ImageDescription")
            pages = {canonical(p["title"]): p for p in result["query"]["pages"].values() if "title" in p}
        except (OSError, ValueError, KeyError) as exc:
            held.extend(dict(r, reason="metadata-query: "+str(exc)) for r in batch)
            continue
        for row in batch:
            try:
                p = pages[canonical(row["file_title"])]
                img = p["imageinfo"][0]
                meta = {k:v["value"] for k,v in img["extmetadata"].items()}
                lic = urlsplit(meta["LicenseUrl"])
                license_path = re.sub(r"/deed(?:\.[a-z-]+)?$", "", lic.path.rstrip("/"))
                license_id = licenses.get(license_path)
                u = urlsplit(img["url"])
                if (p["pageid"] <= 0 or not license_id or lic.scheme != "https" or lic.hostname != "creativecommons.org"
                    or u.scheme != "https" or u.hostname != "upload.wikimedia.org" or not 0 < img["size"] <= 2_000_000
                    or not re.fullmatch(r"[a-f0-9]{40}", img["sha1"]) or not meta.get("Artist")):
                    raise ValueError("metadata not within bounds")
                ready.append(dict(row, page_id=p["pageid"], source=f"https://commons.wikimedia.org/?curid={p['pageid']}",
                    sha1=img["sha1"], bytes=img["size"], audio_url=img["url"], license=license_id,
                    license_url=meta["LicenseUrl"], artist_metadata=meta["Artist"], recorded=meta.get("DateTimeOriginal"),
                    uploaded=img["timestamp"], status="metadata-resolved-not-admitted"))
            except (KeyError, IndexError, TypeError, ValueError) as exc:
                held.append(dict(row, reason=str(exc)))
    return dict(schema="svarachanam.word-seed-resolution/v1", ready=ready, held=held,
                note="Verify actual author, lexical reference, target context, and audio integrity before native admission. No media downloaded.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed", type=Path); p.add_argument("cache", type=Path); p.add_argument("out", type=Path)
    a = p.parse_args(); a.cache.mkdir(parents=True, exist_ok=True)
    report = resolve(json.loads(a.seed.read_bytes()), a.cache)
    a.out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print({k:len(report[k]) for k in ("ready","held")})
