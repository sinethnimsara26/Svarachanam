import math
import os
import subprocess
import numpy as np
import soundfile as sf
import parselmouth
from pydub import AudioSegment

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NORM_WAV = os.path.join(REPO_ROOT, "web", "assets", "audio", "tam_arasu_normalized.wav")
ORIG_WAV = os.path.join(REPO_ROOT, "web", "assets", "audio", "tam_arasu_original.wav")


def test_soundfile_and_clipping_free_normalization():
    data, sr = sf.read(NORM_WAV, dtype="float64")
    assert sr == 44100
    assert data.ndim == 1
    assert len(data) == 62068
    peak = float(np.max(np.abs(data)))
    peak_dbfs = 20.0 * math.log10(peak)
    assert -1.1 <= peak_dbfs <= -0.95, f"Expected peak near -1.0 dBFS, got {peak_dbfs:.2f}"
    assert peak < 0.999, "Audio clipped"


def test_praat_parselmouth_acoustic_analysis():
    snd = parselmouth.Sound(NORM_WAV)
    assert 1.35 <= snd.get_total_duration() <= 1.45
    pitch = snd.to_pitch()
    freqs = pitch.selected_array["frequency"]
    voiced = freqs[freqs > 0]
    assert len(voiced) > 20, "Expected voiced speech frames in Tamil recording"
    mean_f0 = float(np.mean(voiced))
    assert 80.0 <= mean_f0 <= 350.0, f"Unexpected speech fundamental frequency: {mean_f0:.1f} Hz"


def test_pydub_and_ffmpeg_decode():
    seg = AudioSegment.from_wav(NORM_WAV)
    assert seg.channels == 1
    assert seg.frame_rate == 44100
    assert 1350 <= len(seg) <= 1450

    for path in (ORIG_WAV, NORM_WAV):
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-f", "null", "-"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert p.returncode == 0 and p.stderr.strip() == ""
