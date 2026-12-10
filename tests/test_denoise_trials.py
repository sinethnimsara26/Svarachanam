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
