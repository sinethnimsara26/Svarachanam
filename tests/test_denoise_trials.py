import json
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_denoise_trials import generate, fft_trial, RATE, sha  # noqa: E402
from generate_edge_qa import pcm, source  # noqa: E402


def test_real_pair_trials_and_signed_residues(tmp_path):
    generate(out=tmp_path)
    report = json.loads((tmp_path / "denoise_review.json").read_text(encoding="utf-8"))
    assert [row["id"] for row in report["records"]] == ["tam-001", "tam-002"]
    for row in report["records"]:
        normalized = source(f"./assets/audio/tam-in-pilot/{row['id']}-normalized.wav", row["baseline_sha256"])
        source(f"./assets/audio/tam-in-pilot/{row['id']}-original.wav", row["original_sha256"])
        baseline = pcm(normalized)
        outputs = []
        for trial in row["variants"].values():
            path = tmp_path / Path(trial["path"]).name
            residue_path = tmp_path / Path(trial["residue_path"]).name
            y = pcm(path)
            residual, rate = sf.read(residue_path, dtype="float64")
            assert rate == RATE and len(y) == len(baseline) == len(residual)
            assert sha(path) == trial["sha256"] and sha(residue_path) == trial["residue_sha256"]
            assert np.any(y) and not np.array_equal(y, baseline)
            assert trial["measurements"]["true_peak_dbtp"] < -1.5
            assert trial["measurements"]["samples_at_or_past_full_scale"] == 0
            assert np.allclose(residual, (baseline.astype(float)-y)/32768*trial["residue_gain"], atol=1e-8)
            assert trial["comparison"]["shared_voiced_frames"] > 0
            assert trial["comparison"]["windows"]["voiced_transition"]["envelope_20ms"]
            outputs.append(y)
        assert len(outputs) == 2 and not np.array_equal(*outputs)


@pytest.mark.parametrize("invalid", [np.zeros(RATE), np.full(RATE, np.nan), np.ones((RATE, 2)), np.full(RATE, 2)])
def test_invalid_fft_input(invalid):
    with pytest.raises(ValueError, match="Expected finite"):
        fft_trial(invalid, 12, -55)


def test_strengths_keep_pinned_default_and_validate_parameters():
    from inspect import signature
    from generate_denoise_trials import deepfilter_trial
    from generate_deepfilter_strengths import LIMITS
    assert signature(deepfilter_trial).parameters["attenuation_db"].default == 18
    assert tuple(LIMITS.values()) == (30, 45)
    with pytest.raises(ValueError, match="Unsupported review attenuation limit"):
        deepfilter_trial(np.zeros(RATE), Path("unused"), 60)


def test_live_strength_files_preserve_prior_waveforms():
    from audit_loudness import WEB
    out = WEB / "qa/generated"
    manifest = out / "deepfilter_strengths.json"
    if not manifest.is_file():
        pytest.skip("Optional offline DFN3 installation is required to generate strengths")
    old = json.loads((WEB.parent / "docs/denoise-018-checkpoints.json").read_text(encoding="utf8"))
    current = json.loads(manifest.read_text(encoding="utf8"))
    assert current["deepfilter"] == old["deepfilter"]
    for prior, row in zip(old["records"], current["records"]):
        assert prior["id"] == row["id"]
        assert prior["variants"]["deepfilter"]["sha256"] == row["dfn18_sha256"]
        for entry in prior["variants"].values():
            assert sha(out / Path(entry["path"]).name) == entry["sha256"]
            assert sha(out / Path(entry["residue_path"]).name) == entry["residue_sha256"]
        original = source(f"assets/audio/tam-in-pilot/{row['id']}-original.wav", row["original_sha256"])
        baseline = pcm(source(f"assets/audio/tam-in-pilot/{row['id']}-normalized.wav", row["baseline_sha256"]))
        assert original.is_file()
        hashes = {row["dfn18_sha256"]}
        for method, limit in (("deepfilter_30", 30), ("deepfilter_45", 45)):
            trial = row["variants"][method]
            path = out / Path(trial["path"]).name
            residual_path = out / Path(trial["residue_path"]).name
            actual = pcm(path)
            residue, rate = sf.read(residual_path)
            assert trial["evidence"]["attenuation_limit_db"] == limit
            assert trial["sha256"] == sha(path) and trial["residue_sha256"] == sha(residual_path)
            assert trial["sha256"] not in hashes and trial["changed_samples_vs_dfn18"] > 0
            hashes.add(trial["sha256"])
            assert len(actual) == len(baseline) == len(residue) and rate == RATE
            assert np.allclose(residue, (baseline.astype(float)-actual)/32768*trial["residue_gain"], atol=1e-8)
            assert trial["measurements"]["true_peak_dbtp"] < -1.5
