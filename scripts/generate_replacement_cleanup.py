"""Goal #024 offline DFN3 candidates; originals and gain-only files are read-only."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

from audit_loudness import ROOT, WEB, analyze, db, meter, power
from generate_denoise_trials import DFN_SHA256, deepfilter_trial, sha
from generate_edge_qa import tracks
from process_audio import read_audio

LIMITS = (30, 45)
REPORT = 'cleanup.json'
CEILING = -1.7  # 0.2 dB margin for meter rounding and re-encoding
LICENSE = 'https://creativecommons.org/licenses/by-sa/3.0/'


def peak(path, frames, rate):
    value = meter(path, frames / rate)['true_peak_dbtp']
    if value is None or not np.isfinite(value):
        raise ValueError(f'No finite true peak measured for {path.name}')
    return value


def measure(samples, baseline, rate):
    values = analyze(samples[:, None], rate, activity_reference=baseline[:, None])
    values['normalization_mask'] = 'Unchanged baseline 20 ms frames: -25 dB relative to peak frame, -70 dBFS floor'
    values['edge_80ms_rms_dbfs'] = [db(power(samples[s])) for s in
                                    (slice(0, round(.08 * rate)), slice(-round(.08 * rate), None))]
    # Keep the full 20 ms envelope, but avoid duplicating unused audit statistics.
    return {k: values[k] for k in ('samples', 'channels', 'sample_rate_hz', 'duration_s', 'sample_peak_dbfs',
            'samples_at_or_past_full_scale', 'full_rms_dbfs', 'active_rms_dbfs', 'active_k_rms_db_re_fs',
            'active_ms', 'active_band_energy_fraction', 'leading_below_gate_ms', 'trailing_below_gate_ms',
            'envelope_20_ms_dbfs', 'edge_80ms_rms_dbfs', 'normalization_mask')}


def pitch_differences(before, after):
    b, a = ({f['ms']: f for f in seq} for seq in (before, after))
    # Equal input duration and rate give the same analysis lattice.
    common = b.keys() & a.keys()
    median = {}
    for i, name in enumerate(('f0', 'f1', 'f2', 'f3')):
        def get(record):
            return record['f0_hz'] if i == 0 else record['formants_hz'][i-1]
        changes = [abs(x-y) for k in common if (x := get(b[k])) is not None and (y := get(a[k])) is not None]
        median[name] = float(np.median(changes)) if changes else None
    return {'common_frames': len(common), 'median_absolute_delta_hz': median}


def guard(samples, expected, actual_rate, expected_rate):
    if (samples.shape != expected or actual_rate != expected_rate or not np.isfinite(samples).all()
            or not np.any(samples) or np.max(np.abs(samples)) >= 1):
        raise ValueError('Unexpected mono format, timing, sample peak or non-finite/silent audio')


def generate(binary, out):
    binary = binary.resolve(strict=True)
    if sha(binary) != DFN_SHA256:
        raise ValueError('Expected pinned DeepFilterNet v0.5.6 Windows binary')
    pinned = json.loads((ROOT/'docs/replacement-022-measurements.json').read_text(encoding='utf8'))
    inventory = json.loads((out/'inventory.json').read_text(encoding='utf8'))
    if inventory.get('pairs') != pinned['pairs'] or inventory.get('license') != LICENSE:
        raise ValueError('Installed inventory does not match #022')
    origins = {out/t[v]['file']: t[v]['sha256'] for pair in pinned['pairs'] for t in pair['tokens']
               for v in ('original', 'gain')}
    def verify_origins():
        if any(sha(path) != digest for path, digest in origins.items()):
            raise ValueError('A preserved original or gain-only recording failed its #022 hash')
    verify_origins()
    report = {'license': LICENSE, 'speaker': pinned['speaker'], 'binary_sha256': DFN_SHA256,
              'model': 'DeepFilterNet 3 embedded, v0.5.6, no post-filter', 'default': 'dfn45', 'pairs': []}
    with TemporaryDirectory(dir=out) as temp:
        stage = Path(temp)
        written = []
        for pair in pinned['pairs']:
            row = {'id': pair['id'], 'tokens': [], 'gaps_db': {}}
            inputs = []
            for t in pair['tokens']:
                raw, src = (out/t[key]['file'] for key in ('original','gain'))
                r, raw_rate = read_audio(raw)
                x, rate = sf.read(src, dtype='float64')
                guard(x, (len(r),), rate, raw_rate)
                baseline = measure(x, x, rate)
                baseline['true_peak_dbtp'] = peak(src, len(x), rate)
                base_track = tracks(x, rate)
                target = {'word': t['word'], 'role': t['role'], 'source': t['source'],
                          'original': {**t['original'], 'true_peak_dbtp': peak(raw, len(r), raw_rate)},
                          'gain_sha256': t['gain']['sha256'], 'baseline': baseline, 'variants': {}}
                row['tokens'].append(target)
                inputs.append((target, x, rate, base_track))
            def gap(key, m):
                return abs(m[0][key] - m[1][key])
            k, rms = 'active_k_rms_db_re_fs', 'active_rms_dbfs'
            old = [t['baseline'] for t, *_ in inputs]
            row['gaps_db']['gain'] = {'k': gap(k, old), 'rms': gap(rms, old)}
            for limit in LIMITS:
                version = f'dfn{limit}'
                candidates = []
                for t, x, rate, base_track in inputs:
                    y, evidence = deepfilter_trial(x, binary, limit, rate=rate)
                    guard(y, x.shape, rate, rate)
                    if abs(evidence['delay_samples']) > round(rate * .005):
                        raise ValueError('Unexpected uncompensated delay')
                    scratch = stage/'meter.wav'
                    sf.write(scratch, y, rate, subtype='FLOAT')
                    before = measure(y, x, rate)
                    before['true_peak_dbtp'] = peak(scratch, len(y), rate)
                    candidates.append((t, x, y, rate, evidence, before, base_track))
                # No boost: use the quieter of the two or -22 dB K, lower both if either peak needs it.
                common = min(-22., *(min(m[k], m[k] + CEILING - m['true_peak_dbtp'])
                                       for _, _, _, _, _, m, _ in candidates))
                final = []
                for t, x, y, rate, evidence, before, base_track in candidates:
                    stem = f"{pair['id']}-{t['role']}-{version}"
                    path, residue_path = stage/(stem+'.wav'), stage/(stem+'-residue.wav')
                    gain = common - before[k]
                    sf.write(path, y * 10**(gain/20), rate, subtype='PCM_16')
                    actual, actual_rate = sf.read(path, dtype='float64')
                    guard(actual, x.shape, actual_rate, rate)
                    after = measure(actual, x, rate)
                    after['true_peak_dbtp'] = peak(path, len(x), rate)
                    if after['true_peak_dbtp'] > -1.5 or abs(after[k]-common) > .1:
                        raise ValueError('Decoded loudness or true-peak target missed')
                    residue = x-y  # Deliberately excludes the final loudness gain.
                    sf.write(residue_path, residue, rate, subtype='FLOAT')
                    residue_gain = min(0., -6.2 - peak(residue_path, len(x), rate))
                    sf.write(residue_path, residue * 10**(residue_gain/20), rate, subtype='FLOAT')
                    signed, signed_rate = sf.read(residue_path, dtype='float64')
                    guard(signed, x.shape, signed_rate, rate)
                    residue_peak = peak(residue_path, len(x), rate)
                    if residue_peak > -6.0:
                        raise ValueError('Residue true peak outside limit')
                    f = pitch_differences(base_track, tracks(actual, rate))
                    warning = (evidence['similarity'] < .95 or (f['median_absolute_delta_hz']['f2'] or 0) > 100)
                    t['variants'][version] = {'file': path.name, 'sha256': sha(path), 'metrics': after,
                        'before_final_gain': {p: before[p] for p in (k, rms, 'true_peak_dbtp', 'edge_80ms_rms_dbfs')},
                        'target_k_db': common, 'gain_db': gain, 'alignment': evidence, 'pitch_formants': f,
                        'speech_change_warning': warning, 'residue': {'file': residue_path.name, 'sha256': sha(residue_path),
                        'gain_db': residue_gain, 'true_peak_dbtp': residue_peak, 'rms_dbfs': db(power(signed))}}
                    written.extend((path, residue_path))
                    final.append(after)
                row['gaps_db'][version] = {'k': gap(k, final), 'rms': gap(rms, final)}
                if row['gaps_db'][version]['k'] > .5:
                    raise ValueError('Pair missed K-weighted matching target')
            report['pairs'].append(row)
        verify_origins()
        # Never overwrite a conflicting asset behind an already-published manifest.
        for path in written:
            dest = out/path.name
            if dest.exists() and sha(dest) != sha(path):
                raise ValueError(f'Existing conflicting review asset: {dest.name}')
        for path in written:
            if not (out/path.name).exists():
                path.replace(out/path.name)
        (stage/REPORT).write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, separators=(',', ':'))+'\n', encoding='utf8')
        (stage/REPORT).replace(out/REPORT)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deepfilter', required=True, type=Path)
    parser.add_argument('--out', type=Path, default=WEB/'qa/generated/replacement')
    args = parser.parse_args()
    generate(args.deepfilter, args.out)
