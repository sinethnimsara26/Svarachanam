"""Focused Goal #024 rate, residue and measured-level checks."""
import json
from pathlib import Path
import sys

import numpy as np
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from generate_denoise_trials import deepfilter_trial, sha
from generate_replacement_cleanup import guard, measure, peak


@pytest.mark.parametrize('rate', [32000, 44100, 48000])
def test_resample_alignment_keeps_input_rate_and_sample_count(rate, monkeypatch):
    def emulate(args, **_):
        assert '--compensate-delay' in args and '--pf' not in args
        assert args[args.index('--atten-lim-db')+1] == '45'
        data, work_rate = sf.read(args[-1])
        assert work_rate == 48000 and data.ndim == 1
        folder = Path(args[args.index('--output-dir')+1]); folder.mkdir()
        sf.write(folder/'model.wav', data, work_rate, subtype='PCM_16')
    monkeypatch.setattr('generate_denoise_trials.subprocess.run', emulate)
    n = rate//3 + 1
    x = np.sin(2*np.pi * 913 * np.arange(n)/rate) * np.hanning(n) * .2
    y, evidence = deepfilter_trial(x, Path('mock-dfn'), 45, rate=rate)
    guard(y, x.shape, rate, rate)
    assert evidence['delay_samples'] == 0 and evidence['similarity'] > .999


def test_real_cleanup_waveforms_match_pinned_report():
    folder = ROOT/'web/qa/generated/replacement'
    if not (folder/'cleanup.json').exists():
        pytest.skip('Generate Goal #024 assets to verify real waveforms')
    report = json.loads((ROOT/'docs/replacement-024-checkpoints.json').read_text(encoding='utf8'))
    for pair in report['pairs']:
        levels = {'dfn30':[], 'dfn45':[]}
        for t in pair['tokens']:
            stem = f"{pair['id']}-{t['role']}"
            assert sha(folder/t['original']['file']) == t['original']['sha256']
            baseline = folder/(stem+'-gain.wav')
            assert sha(baseline) == t['gain_sha256']
            x, rate = sf.read(baseline, dtype='float64')
            for version, v in t['variants'].items():
                path, residue = (folder/e['file'] for e in (v, v['residue']))
                assert sha(path) == v['sha256'] and sha(residue) == v['residue']['sha256']
                y, r = sf.read(path, dtype='float64'); guard(y, x.shape, r, rate)
                signed, sr = sf.read(residue, dtype='float64'); guard(signed, x.shape, sr, rate)
                assert peak(path, len(y), rate) <= -1.5 and peak(residue, len(y), rate) <= -6
                before_gain = y / 10**(v['gain_db']/20)
                residual_unscaled = signed / 10**(v['residue']['gain_db']/20)
                assert np.max(np.abs(x-before_gain-residual_unscaled)) < .0001
                k = measure(y, x, rate)['active_k_rms_db_re_fs']
                assert k == pytest.approx(v['target_k_db'], abs=.1)
                levels[version].append(k)
        assert all(abs(a-b) <= .5 for a,b in levels.values())
