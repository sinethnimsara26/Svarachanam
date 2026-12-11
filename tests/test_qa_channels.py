"""Audit actual file/HTTP identity and the measured QA digital signal graph."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import urljoin
from urllib.request import urlopen

import pytest
import soundfile as sf
import numpy as np
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from test_browser_e2e import WEB, chrome, find, go, local, restrict_test_requests, wait_for  # noqa: F401


def centered(stereo):
    return (stereo["leftRms"] > 0 and stereo["rightRms"] > 0
            and stereo["maxDifference"] == 0 and stereo["correlation"] == 1
            and stereo["leftPeak"] == stereo["rightPeak"] < 1)


def test_qa_digital_channels(chrome, local):
    base = os.environ.get("SVARACHANAM_REVIEW_URL", local[0])
    url = base + "qa/"
    directory = WEB / "qa/generated"
    if not (directory / "denoise_review.json").is_file():
        sys.path.insert(0, str(WEB.parent / "scripts"))
        from generate_denoise_trials import generate
        generate()
    reports = [json.loads((directory / name).read_text(encoding="utf-8"))
               for name in ("review.json", "denoise_review.json")]
    trials = {row["id"]: row["variants"] for row in reports[1]["records"]}
    more = directory / "deepfilter_strengths.json"
    if more.is_file():
        final = json.loads(more.read_text(encoding="utf8"))
        for row in final["records"]:
            trials[row["id"]].update(row["variants"])
    assets = []
    for row in reports[0]["records"][:2]:
        variants = {key: (row[key]["path"], row[key]["sha256"])
                    for key in ("original", "baseline", "candidate", "leading", "trailing")}
        for name, entry in trials[row["id"]].items():
            variants[name] = entry["path"], entry["sha256"]
            variants[name+"_residue"] = entry["residue_path"], entry["residue_sha256"]
        for version, (relative, digest) in variants.items():
            path = (directory.parent / relative).resolve()
            served = urljoin(url, relative)
            with urlopen(served, timeout=5) as reply:
                assert hashlib.sha256(reply.read()).hexdigest() == digest
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
            probe = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
                text=True, timeout=10))["streams"][0]
            assert probe["channels"] == 1 and probe["sample_rate"] == "44100"
            assert probe["codec_name"] in ("pcm_s16le", "pcm_f32le")
            data, rate = sf.read(path, dtype="float64")
            assert data.ndim == 1 and rate == 44100 and np.isfinite(data).all()
            peak = float(np.max(np.abs(data)))
            assert 0 < peak < 1
            probe["sample_peak"] = peak
            assets.append((row["id"], version, served, probe))
    with restrict_test_requests(chrome, base) as denied:
        code = Path(__file__).with_name("channel_probe.js").read_text(encoding="utf-8")
        observer = chrome.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": code})
        try:
            chrome.get(url + "advanced.html")
            wait_for(chrome, lambda d: find(d, "lab").is_displayed())
            for index, (token, version, served, probe) in enumerate(assets):
                Select(find(chrome, "token")).select_by_value(token)
                chrome.find_element(By.CSS_SELECTOR, f'[data-version="{version}"]').click()
                expression = f"return channelAudit[{index}]?.stereo && channelAudit[{index}]"
                item = wait_for(chrome, lambda d: d.execute_script(expression))
                assert item["path"] == served
                assert item["channels"] == 1 and item["straight"]
                assert item["gain"] == pytest.approx(.8)
                assert item["rate"] >= 44100
                assert item["frames"]/item["rate"] == pytest.approx(float(probe["duration"]), abs=.0001)
                assert item["destination"] == 2
                assert item["destinationInterpretation"] == "speakers"
                assert centered(item["stereo"]), item
            Select(find(chrome, "region")).select_by_value("320,380")
            chrome.find_element(By.CSS_SELECTOR, "#segment [type=submit]").click()
            segment = wait_for(chrome, lambda d: d.execute_script("return channelAudit.at(-1)?.fades && channelAudit.at(-1)?.stereo && channelAudit.at(-1)"))
            assert segment["fades"] == 2 and centered(segment["stereo"])
            assert segment["offset"] == pytest.approx(.320, abs=.00003)
            controls = chrome.execute_async_script("const done = arguments[0]; channelControls().then(done);")
            assert [centered(result) for result in controls] == [True, False, False]
            assert controls[1]["rightRms"] == 0
            assert controls[2]["leftRms"] == pytest.approx(2*controls[2]["rightRms"])
            find(chrome, "balance-check").find_element(By.TAG_NAME, "summary").click()
            route_renders = {}
            for material, expected_channels in (("tone", [1, 2]), ("speech", [1, 2])):
                for route, channels in zip(("mono", "dual"), expected_channels):
                    n = chrome.execute_script("return channelAudit.length")
                    chrome.find_element(By.CSS_SELECTOR, f'[data-balance="{material}"][data-route="{route}"]').click()
                    entry = wait_for(chrome, lambda d: d.execute_script(
                        "return channelAudit.length > arguments[0] && channelAudit.at(-1).stereo && channelAudit.at(-1)", n))
                    assert entry["channels"] == channels and centered(entry["stereo"])
                    assert entry["gain"] == pytest.approx(.8)
                    if material in route_renders:
                        assert entry["stereo"] == route_renders[material]
                    else:
                        route_renders[material] = entry["stereo"]
                    assert find(chrome, "stop-balance").is_enabled()
                    find(chrome, "stop-balance").click()
            Select(find(chrome, "balance-result")).select_by_value("left")
            find(chrome, "save-balance").click()
            result = chrome.execute_script("return JSON.parse(localStorage.getItem('svarachanam-qa-017-feedback')).balance.at(-1)")
            assert result["token"] == "tam-002" and result["route"] == "dual" and result["result"] == "left"
            assert result["sha256"] == trials["tam-002"][result["version"]]["sha256"]
            assert find(chrome, "balance-saved").text.startswith("Saved")
            find(chrome, "replay-balance").click()
            wait_for(chrome, lambda d: "dual mono" in find(d, "balance-status").text)
            payload = {"files": [{"id": a[0], "version": a[1], "codec": a[3]["codec_name"],
                                  "sample_rate": a[3]["sample_rate"], "duration": a[3]["duration"],
                                  "layout": a[3].get("channel_layout"), "sample_peak":a[3]["sample_peak"]} for a in assets],
                       "render": chrome.execute_script("return channelAudit"), "controls": controls}
            if path := os.environ.get("SVARACHANAM_CHANNEL_REPORT"):
                Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")
            stereo_stub = chrome.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": """
                AudioContext.prototype.decodeAudioData = async function () {
                  return this.createBuffer(2, 1024, this.sampleRate);
                };
            """})
            try:
                chrome.get(url + "advanced.html")
                wait_for(chrome, lambda d: find(d, "lab").is_displayed())
                find(chrome, "play-ordinary").click()
                wait_for(chrome, lambda d: "Expected a mono recording" in find(d, "audio").text)
                assert chrome.execute_script("return channelAudit.length") == 0
            finally:
                chrome.execute_cdp_cmd("Page.removeScriptToEvaluateOnNewDocument", stereo_stub)
            assert not denied
        finally:
            chrome.execute_cdp_cmd("Page.removeScriptToEvaluateOnNewDocument", observer)


def test_ordinary_html_audio_route(chrome, local):
    observer = chrome.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": """
      {
        const NativeAudio = window.Audio;
        window.htmlPlayers = [];
        window.Audio = function (...args) {
          const audio = new NativeAudio(...args);
          htmlPlayers.push(audio);
          return audio;
        };
      }
    """})
    try:
        go(chrome, local)
        find(chrome, "play-normalized").click()
        item = wait_for(chrome, lambda d: d.execute_script("""
          const audio = htmlPlayers.at(-1);
          return audio && audio.currentTime > 0 &&
            {path: audio.currentSrc, gain: audio.volume, muted: audio.muted, rate: audio.playbackRate};
        """))
        assert item["path"].endswith("/tam-001-normalized.wav")
        assert item["gain"] == .8 and item["rate"] == 1 and item["muted"] is False
    finally:
        chrome.execute_cdp_cmd("Page.removeScriptToEvaluateOnNewDocument", observer)
