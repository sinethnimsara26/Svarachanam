import importlib.util
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location(
    "audit_loudness", Path(__file__).resolve().parents[1] / "scripts/audit_loudness.py"
)
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


def test_weighted_audit_tracks_constant_gain_and_preserves_activity():
    rate = 44100
    t = np.arange(rate // 2) / rate
    signal = np.pad(0.1 * np.sin(2 * np.pi * 800 * t), (4410, 8820))[:, None]
    baseline = audit.analyze(signal, rate)
    attenuated = audit.analyze(signal / 2, rate)
    assert baseline["active_ms"] == attenuated["active_ms"] == 500
    assert attenuated["active_k_rms_db_re_fs"] - baseline["active_k_rms_db_re_fs"] == pytest.approx(-6.0206)
    assert baseline["leading_below_gate_ms"] == 100
    assert baseline["trailing_below_gate_ms"] == 200


def test_silence_short_and_nonfinite_are_distinguished():
    silent = audit.analyze(np.zeros((44100, 1)), 44100)
    assert silent["active_ms"] == 0
    assert silent["full_rms_dbfs"] is None
    assert silent["active_k_rms_db_re_fs"] is None
    short = audit.analyze(np.full((2400, 1), 0.2), 48000)
    assert short["active_ms"] == 50
    assert short["sample_peak_dbfs"] == pytest.approx(-13.9794)
    assert short["active_k_rms_db_re_fs"] is None
    with pytest.raises(ValueError, match="nonempty, finite audio"):
        audit.analyze(np.array([[np.nan]]), 48000)
