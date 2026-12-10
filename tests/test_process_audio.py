import importlib.util
import json
from pathlib import Path
import subprocess

import numpy as np
import pytest
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("process_audio", ROOT / "scripts/process_audio.py")
AUDIO = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIO)
RATE = 8000


@pytest.mark.parametrize("kind", ["silent", "empty", "corrupt", "non-finite"])
def test_rejects_invalid_audio(tmp_path, kind):
    source = tmp_path / "source.wav"
    output = tmp_path / "output.wav"
    output.write_bytes(b"previous output")
    if kind == "corrupt":
        source.write_bytes(b"not a WAV")
    else:
        samples = {"silent": np.zeros(400), "empty": np.array([]),
                   "non-finite": np.array([np.nan, np.inf])}[kind]
        sf.write(source, samples, RATE, subtype="FLOAT")
    with pytest.raises(ValueError):
        AUDIO.process_audio(source, output)
    assert output.read_bytes() == b"previous output"


@pytest.mark.parametrize("subtype", ["PCM_U8", "PCM_16", "PCM_24", "PCM_32", "FLOAT", "DOUBLE"])
def test_speech_rms_preserves_timing_and_reaches_target(tmp_path, subtype):
    source = tmp_path / "source.wav"
    output = tmp_path / "output.wav"
    samples = np.r_[np.zeros(1600), np.tile([-0.03125, 0.03125], 800), np.zeros(1600)]
    sf.write(source, samples, RATE, subtype=subtype)
    original = source.read_bytes()
    report = AUDIO.process_audio(source, output, target_rms_dbfs=-22)
    assert report["before"]["peak_linear"] == pytest.approx(0.03125)
    assert report["after"]["speech_active_rms_dbfs"] == pytest.approx(-22, abs=0.01)
    assert report["after"]["rms_dbfs"] < -22
    assert report["before"]["num_samples"] == report["after"]["num_samples"] == len(samples)
    assert report["after"]["sample_rate_hz"] == RATE
    assert report["after"]["clipped_samples"] == 0
    assert not report["peak_ceiling_limited"]
    assert source.read_bytes() == original
    assert report["original_sha256"] == AUDIO.checksum(source)
    assert report["processed_sha256"] == AUDIO.checksum(output)
    assert json.loads(json.dumps(report, allow_nan=False)) == report


def test_peak_ceiling_and_determinism(tmp_path):
    source = tmp_path / "source.wav"
    samples = np.zeros(RATE // 5)
    samples[32] = 1.5  # Floating-point source exceeds full scale.
    sf.write(source, samples, RATE, subtype="FLOAT")
    settings = {"target_rms_dbfs": -5, "peak_ceiling_dbfs": -3}
    report = AUDIO.process_audio(source, tmp_path / "one.wav", **settings)
    assert report == AUDIO.process_audio(source, tmp_path / "two.wav", **settings)
    assert report["peak_ceiling_limited"]
    assert report["after"]["peak_dbfs"] <= -3
    assert report["after"]["speech_active_rms_dbfs"] < -5
    assert report["after"]["clipped_samples"] == 0


def test_peak_mode_verification_recording(tmp_path):
    source = ROOT / "web/assets/audio/tam_arasu_original.wav"
    report = AUDIO.normalize_wav(source, tmp_path / "arasu.wav")
    assert report["method"] == "peak"
    assert report["after"]["peak_dbfs"] == pytest.approx(-1, abs=0.01)
    assert report["after"]["num_samples"] == 62068
    assert AUDIO.checksum(source, "sha1") == "500a805ecf58c4a3dc5170d625b5b729062fb8d2"
    with pytest.raises(ValueError, match="different"):
        AUDIO.process_audio(source, source)


def test_ffmpeg_fallback_decodes_aac(tmp_path):
    wav = tmp_path / "source.wav"
    aac = tmp_path / "source.m4a"
    sf.write(wav, 0.1 * np.sin(np.arange(8000) * 0.3), RATE)
    AUDIO.ffmpeg("-i", wav, "-c:a", "aac", aac)
    with pytest.raises(sf.LibsndfileError):
        sf.read(aac)
    report = AUDIO.process_audio(aac, tmp_path / "decoded.wav")
    assert report["after"]["sample_rate_hz"] == RATE
    assert report["after"]["speech_active_rms_dbfs"] == pytest.approx(-20, abs=0.05)


def test_pilot_assets_and_attribution():
    web = ROOT / "web"
    manifest = json.loads((web / "data/packs/tam-in-pilot.json").read_text(encoding="utf-8"))
    inventory = json.loads((ROOT / "datasets/tam-pilot-inventory.json").read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in inventory}
    items = [item for category in manifest["categories"] for item in category["items"]]
    assert sorted(item["id"] for item in items) == sorted(by_id)
    for item in items:
        attribution, report = item["attribution"], item["processing"]
        row = by_id[item["id"]]
        assert item["phoneticLabelStatus"] == "expected-from-transcription"
        assert attribution["fileTitle"] == row["fileTitle"]
        assert attribution["speakerId"] == row["speakerId"]
        assert attribution["license"] == "CC BY-SA 4.0"
        assert attribution["licenseUrl"] == "https://creativecommons.org/licenses/by-sa/4.0"
        assert attribution["sourceUrl"].startswith("https://commons.wikimedia.org/wiki/File:")
        assert attribution["commonsMediaId"].startswith("M")
        assert row["contributor"] in attribution["credit"]
        assert attribution["changes"]
        for path_key, hash_key in (("originalPath", "original_sha256"),
                                   ("normalizedPath", "processed_sha256")):
            path = web / item["audio"][path_key]
            assert AUDIO.checksum(path) == report[hash_key]
            measured = AUDIO.measure_wav(path)
            assert measured["duration_sec"] == item["audio"]["durationSec"]
        original = web / item["audio"]["originalPath"]
        assert AUDIO.checksum(original, "sha1") == attribution["sha1Original"] == row["sha1Original"]
        normalized = web / item["audio"]["normalizedPath"]
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", normalized],
            check=True, capture_output=True, encoding="utf-8", timeout=15,
        )
        tags = json.loads(result.stdout)["format"]["tags"]
        assert tags["artist"] == attribution["credit"]
        assert attribution["licenseUrl"] in tags["copyright"]
        assert attribution["sourceUrl"] in tags["comment"]
        assert attribution["changes"] in tags["comment"]
