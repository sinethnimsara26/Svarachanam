#!/usr/bin/env python3
"""Acquire a curated Lingua Libre Tamil inventory and generate its pilot pack."""
import argparse
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from process_audio import checksum, process_audio

PROJECT = "Lingua Libre / Wikimedia Commons"
COMMONS = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "Svarachanam/0.1 (https://github.com/sinethnimsara26/Svarachanam)"
LICENSES = {
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0",
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0",
}
MAX_BYTES = 15 * 1024 * 1024
PACK_ID = "tam-in-pilot"


def request(url):
    return urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=20)


def plain_text(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value)).split())


def commons_api(**parameters):
    query = urlencode({"format": "json", "formatversion": 2, **parameters})
    with request(f"{COMMONS}?{query}") as response:
        result = json.load(response)
    if "error" in result:
        raise ValueError(f"Commons metadata error: {result['error']}")
    return result


def resolve(rows):
    result = commons_api(
        action="query", titles="|".join(row["fileTitle"] for row in rows), prop="imageinfo",
        iiprop="url|size|sha1|mime|extmetadata",
        iiextmetadatafilter="Artist|Attribution|LicenseShortName|LicenseUrl|Restrictions",
    )
    pages = {page["title"]: page for page in result["query"]["pages"]}
    for row in rows:
        if not pages.get(row["fileTitle"], {}).get("imageinfo"):
            raise ValueError(f"Source unavailable: {row['fileTitle']}")
    entity_ids = "|".join(f"M{pages[row['fileTitle']]['pageid']}" for row in rows)
    entities = commons_api(action="wbgetentities", ids=entity_ids)["entities"]
    sources = []
    for row in rows:
        title = row["fileTitle"]
        page = pages[title]
        entity_id = f"M{page['pageid']}"
        claims = entities[entity_id]["statements"]
        transcriptions = [
            statement["mainsnak"].get("datavalue", {}).get("value")
            for statement in claims.get("P9533", []) if statement["rank"] != "deprecated"
        ]
        if transcriptions != [{"text": row["orthography"], "language": "ta"}]:
            raise ValueError(f"Tamil transcription missing or ambiguous: {title}")
        image = page["imageinfo"][0]
        metadata = image["extmetadata"]
        artist = plain_text(metadata["Artist"]["value"])
        credit = plain_text(metadata.get("Attribution", {}).get("value", "")) or artist
        license_name = metadata["LicenseShortName"]["value"]
        license_url = metadata["LicenseUrl"]["value"].rstrip("/")
        if LICENSES.get(license_name) != license_url or metadata.get("Restrictions", {}).get("value"):
            raise ValueError(f"License or restrictions require review: {title}")
        expected_speaker = f"Speaker: {row['contributor']}"
        if (artist.split(" Recorder:", 1)[0] != expected_speaker
                or not row["speakerId"].startswith("Lingua Libre:")
                or row["speakerId"].split(":", 1)[1] not in metadata["Artist"]["value"]):
            raise ValueError(f"Speaker attribution mismatch: {title}")
        if image["sha1"] != row["sha1Original"]:
            raise ValueError(f"Source revision changed: {title}")
        url = urlsplit(image["url"])
        if (url.scheme != "https" or url.netloc != "upload.wikimedia.org"
                or not image["mime"].startswith("audio/") or image["size"] <= 0):
            raise ValueError(f"Unexpected media source: {title}")
        sources.append((image, {
            "sourceProject": PROJECT, "fileTitle": title,
            "sourceUrl": image["descriptionurl"], "commonsMediaId": entity_id,
            "contributor": row["contributor"],
            "speakerId": row["speakerId"], "credit": credit, "license": license_name,
            "licenseUrl": license_url, "sha1Original": image["sha1"],
        }))
    return sources


def get_original(image, path):
    expected = image["sha1"]
    if path.exists() and path.stat().st_size == image["size"] and checksum(path, "sha1") == expected:
        return
    with request(image["url"]) as response:
        if urlsplit(response.geturl()).netloc != "upload.wikimedia.org":
            raise ValueError(f"Unexpected download host: {response.geturl()}")
        if int(response.headers.get("Content-Length", image["size"])) != image["size"]:
            raise ValueError(f"Unexpected download size: {image['url']}")
        data = response.read(image["size"])
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        temporary = Path(directory) / path.name
        temporary.write_bytes(data)
        if len(data) != image["size"] or checksum(temporary, "sha1") != expected:
            raise ValueError(f"Commons size or SHA-1 mismatch: {image['url']}")
        temporary.replace(path)


def build_pack(rows, web, cache, contrasts=None):
    ids = [row["id"] for row in rows]
    titles = [row["fileTitle"] for row in rows]
    if (not 1 <= len(rows) <= 16 or len(set(ids)) != len(rows) or len(set(titles)) != len(rows)
            or any(not re.fullmatch(r"[a-z0-9-]+", item_id) for item_id in ids)):
        raise ValueError("Inventory must contain 1–16 recordings with unique IDs and source titles")
    for row in rows:
        for field in ("orthography", "transliteration", "categoryId", "categoryLabel",
                      "phoneticFocus", "phoneticContext"):
            if not row.get(field):
                raise ValueError(f"Missing {field} for {row['id']}")
        if row["fileTitle"] != f"File:LL-Q5885 (tam)-{row['contributor']}-{row['orthography']}.wav":
            raise ValueError(f"Source title does not match curated Tamil inventory: {row['fileTitle']}")
    sources = resolve(rows)
    if sum(image["size"] for image, _ in sources) > MAX_BYTES:
        raise ValueError("Inventory exceeds the 15 MiB source budget")
    cache.mkdir(parents=True, exist_ok=True)
    asset_dir = Path("assets/audio") / PACK_ID
    (web / asset_dir).mkdir(parents=True, exist_ok=True)
    categories = {}
    with tempfile.TemporaryDirectory(dir=web / asset_dir) as directory:
        stage = Path(directory)
        for row, (image, attribution) in zip(rows, sources):
            original = cache / f"{image['sha1']}.wav"
            get_original(image, original)
            original_name = f"{row['id']}-original.wav"
            normalized_name = f"{row['id']}-normalized.wav"
            shutil.copyfile(original, stage / original_name)
            changes = "Constant-gain speech-active RMS normalization and PCM16 encoding."
            report = process_audio(original, stage / normalized_name, metadata={
                "title": attribution["fileTitle"], "artist": attribution["credit"],
                "copyright": f"{attribution['license']} ({attribution['licenseUrl']})",
                "comment": f"{attribution['sourceUrl']} | {changes}",
            })
            after, before = report["after"], report["before"]
            category = categories.setdefault(row["categoryId"], {
                "id": row["categoryId"], "label": row["categoryLabel"], "items": [],
            })
            category["items"].append({
                **{field: row[field] for field in ("id", "orthography", "transliteration",
                                                  "phoneticFocus", "phoneticContext")},
                "phoneticLabelStatus": "expected-from-transcription",
                "audio": {
                    "originalPath": "./" + (asset_dir / original_name).as_posix(),
                    "normalizedPath": "./" + (asset_dir / normalized_name).as_posix(),
                    "format": "audio/wav", "codec": "pcm_s16le",
                    "sampleRateHz": after["sample_rate_hz"], "channels": after["channels"],
                    "durationSec": after["duration_sec"],
                    "normalizedPeakDbfs": round(after["peak_dbfs"], 2),
                    "normalizedRmsDbfs": round(after["rms_dbfs"], 2),
                    "originalPeakDbfs": round(before["peak_dbfs"], 2),
                    "originalRmsDbfs": round(before["rms_dbfs"], 2),
                },
                "attribution": {**attribution, "changes": changes},
                "processing": report,
            })
        pack = {
            "schemaVersion": "1.0.0", "id": PACK_ID, "version": "0.1.0",
            "description": "Listening pilot with expected labels pending auditory review.",
            "language": {"name": "Tamil", "nativeName": "தமிழ்", "iso639_3": "tam",
                         "bcp47": "ta-IN", "script": "Tamil"},
            "categories": list(categories.values()),
        }
        if contrasts is not None:
            pack["contrasts"] = contrasts
        path = web / "data/packs" / f"{PACK_ID}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        manifest = stage / path.name
        manifest.write_text(json.dumps(pack, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                            encoding="utf-8", newline="\n")
        for asset in stage.glob("*.wav"):
            asset.replace(web / asset_dir / asset.name)
        manifest.replace(path)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--web-root", type=Path, default=Path("web"))
    parser.add_argument("--cache", type=Path, default=Path("datasets/raw/commons"))
    args = parser.parse_args()
    try:
        rows = json.loads(args.inventory.read_text(encoding="utf-8"))
        contrast_path = args.inventory.with_name(args.inventory.stem.removesuffix("-inventory") + "-contrasts.json")
        contrasts = json.loads(contrast_path.read_text(encoding="utf-8")) if contrast_path.is_file() else None
        print(build_pack(rows, args.web_root, args.cache, contrasts))
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Acquisition failed: {error}\n")


if __name__ == "__main__":
    main()
