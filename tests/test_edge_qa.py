import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from generate_edge_qa import cleanup, generate, pcm, sha, source  # noqa: E402
from audit_edge_noise import measure  # noqa: E402
from audit_nasal_noise import inspect  # noqa: E402


def test_generation(tmp_path):
    generate(tmp_path)
    report = json.loads((tmp_path / "review.json").read_text(encoding="utf-8"),
                        parse_constant=lambda value: pytest.fail(f"Invalid JSON constant {value}"))
    assert len(report["records"]) == 6
    for row in report["records"]:
        assert row["attribution"]["license"] == "CC BY-SA 4.0"
        assert row["attribution"]["sourceUrl"].startswith("https://commons.wikimedia.org/")
        for name in ("original", "baseline"):
            url = row[name]["path"].removeprefix("../")
            assert sha(source(url, row[name]["sha256"])) == row[name]["sha256"]
        plot = json.loads((tmp_path / Path(row["diagnostic"]).name).read_text())
        assert len(plot["spectra"]) == 2 and len(plot["waveform"]) == 600
        if row["id"] not in ("tam-001", "tam-002"):
            assert "candidate" not in row
            continue
        baseline = pcm(ROOT / "web" / row["baseline"]["path"].removeprefix("../"))
        trial = pcm(tmp_path / Path(row["candidate"]["path"]).name)
        start, end = row["protected_samples"]
        assert trial.size == baseline.size
        assert np.array_equal(trial[start:end], baseline[start:end])
        assert not np.array_equal(trial, baseline)
        protected = trial[start:end].astype("<i2").tobytes()
        assert hashlib.sha256(protected).hexdigest() == row["protected_pcm_sha256"]
        for name, expected in (("candidate", trial), ("leading", baseline[:start]-trial[:start]),
                               ("trailing", baseline[end:]-trial[end:])):
            path = tmp_path / Path(row[name]["path"]).name
            assert sha(path) == row[name]["sha256"]
            assert np.array_equal(pcm(path), expected)
            assert row[name]["measurements"]["samples_at_or_past_full_scale"] == 0

    audited = inspect(tmp_path)["records"]
    retroflex = next(row for row in audited if row["id"] == "tam-002")
    assert retroflex["protected_samples"] == [4410, 43920]
    assert all(frame["baseline"] == frame["candidate"] for frame in retroflex["early_frames"]
               if frame["start_ms"] >= 100)
    assert retroflex["early_spectra"]["baseline"][0]["bins_db"][25:] == (
        retroflex["early_spectra"]["candidate"][0]["bins_db"][25:])
    candidate = tmp_path / "tam-002-candidate.wav"
    candidate.write_bytes(candidate.read_bytes() + b"extra")
    with pytest.raises(ValueError, match="checksum mismatch"):
        inspect(tmp_path)


def test_invalid_input(tmp_path):
    data = np.zeros(20, dtype=np.int16)
    for bounds in ((1, 15, 2), (10, 9, 2), (5, 19, 2), (5.0, 15, 2)):
        with pytest.raises(ValueError):
            cleanup(data, *bounds)
    with pytest.raises(ValueError):
        cleanup(data.astype(float), 5, 15, 2)
    path = tmp_path / "wrong.wav"
    sf.write(path, data, 16000)
    with pytest.raises(ValueError):
        pcm(path)
    with pytest.raises(ValueError):
        source("../outside.wav", "")
    with pytest.raises(ValueError):
        measure(np.array([np.nan]), 44100)
    assert measure(np.zeros(1), 44100)["first_gate_ms"] is None


def test_authored_svg_references():
    import re
    web = ROOT / "web"
    icons = web / "assets/icons"
    vector = {"path", "rect", "circle", "line", "polyline", "ellipse", "polygon"}
    roots = {}
    for path in icons.glob("*.svg"):
        svg = ET.parse(path).getroot()
        roots[path.name] = svg
        tags = {element.tag.rsplit("}", 1)[-1] for element in svg.iter()}
        assert tags & vector
        assert not tags & {"image", "foreignObject", "script"}
        assert "data:" not in path.read_text(encoding="utf-8")
    for path in (web / "index.html", web / "qa/index.html", web / "js/app.js", web / "css/styles.css"):
        code = path.read_text(encoding="utf-8")
        for name, fragment in re.findall(r'assets/icons/([\w-]+\.svg)(?:#([\w-]+))?', code):
            assert name in roots
            if fragment:
                assert any(node.get("id") == fragment for node in roots[name].iter())
    html = (web / "index.html").read_text(encoding="utf-8")
    css = (web / "css/styles.css").read_text(encoding="utf-8")
    assert html.count("svarachanam.svg") == 2
    assert css.count("chevron-down.svg") >= 2
