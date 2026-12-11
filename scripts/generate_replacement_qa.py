#!/usr/bin/env python3
"""Acquire the pinned Goal #022 originals and build gain-only, local QA copies."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import quote

import numpy as np
import soundfile as sf
from scipy.signal import stft

from process_audio import active_rms, checksum, dbfs, measurements, process_audio, read_audio, rms

ROOT = Path(__file__).resolve().parents[1]
LICENSE = 'https://creativecommons.org/licenses/by-sa/3.0/'


def inspect(path):
    samples, rate = read_audio(path)
    result = measurements(samples, rate)
    if result['channels'] not in (1, 2) or result['clipped_samples'] or not result['peak_linear']:
        raise ValueError(f'Expected non-silent mono/stereo audio without clipping: {path}')
    y = samples.mean(axis=1)
    if result['channels'] == 2:
        result['stereo_correlation'] = float(np.corrcoef(samples.T)[0, 1])
        if result['stereo_correlation'] < .98:
            raise ValueError(f'Stereo differs too much for this shared mono comparison: {path}')
    n = round(rate * .08)
    freq, _, spec = stft(y, rate, nperseg=512)
    power = abs(spec)**2
    # Exploratory summaries; fixed edges are not verified speech-free intervals.
    return {**result, 'active_dbfs': dbfs(active_rms(samples, rate, 20, -25, -70)),
            'edge_80ms_dbfs': [dbfs(rms(y[:n])), dbfs(rms(y[-n:]))],
            'waveform_bin_peaks_dbfs': [dbfs(float(max(abs(x)))) for x in np.array_split(y, 12)],
            'stft_power_fraction_under_150hz': float(power[freq < 150].sum()/power.sum())}


def generate(out):
    source = json.loads((ROOT / 'docs/replacement-022-sources.json').read_text(encoding='utf-8'))
    if source['license'] != LICENSE or sum(t['bytes'] for p in source['pairs'] for t in p['tokens']) > 1_000_000:
        raise ValueError('Source rights or acquisition budget mismatch')
    out.mkdir(parents=True, exist_ok=True)
    for pair in source['pairs']:
        for role, token in zip(('ordinary', 'retroflex'), pair['tokens'], strict=True):
            name = 'Ta-' + token['word'] + '.ogg'
            url = 'https://upload.wikimedia.org/wikipedia/commons/' + token['upload'] + '/' + quote(name)
            page = 'https://commons.wikimedia.org/?curid=' + str(token['pageid'])
            stem = pair['id'] + '-' + role
            raw, gain = out / (stem + '.ogg'), out / (stem + '-gain.wav')
            if not raw.exists():
                partial = raw.with_suffix('.part')
                try:
                    subprocess.run(['curl', '-fsS', '--max-time', '20', '--max-filesize', str(token['bytes']),
                                    '-o', str(partial), url], check=True)
                    if partial.stat().st_size != token['bytes'] or checksum(partial, 'sha1') != token['sha1']:
                        raise ValueError(f'Source mismatch: {name}')
                    partial.replace(raw)
                finally:
                    partial.unlink(missing_ok=True)
            if raw.stat().st_size != token['bytes'] or checksum(raw, 'sha1') != token['sha1']:
                raise ValueError(f'Source mismatch: {name}')
            before = inspect(raw)
            samples, rate = read_audio(raw)
            with tempfile.TemporaryDirectory() as tmp:
                mono = Path(tmp) / 'mono.wav'
                sf.write(mono, samples.mean(axis=1), rate, subtype='DOUBLE')
                report = process_audio(mono, gain, metadata={'artist': source['speaker'], 'copyright': LICENSE,
                    'comment': f'{page} | Wikimedia Commons | L/R mean, constant gain, PCM16; no trimming'})
            after = inspect(gain)
            if before['num_samples'] != after['num_samples'] or before['sample_rate_hz'] != after['sample_rate_hz'] or after['channels'] != 1:
                raise ValueError(f'Unexpected output format or timing change: {name}')
            token.update(role=role, filename=name, source=page, audio_url=url, gain_db=report['gain_db'],
                         original={'file':raw.name, 'sha256':checksum(raw), 'metrics':before},
                         gain={'file':gain.name, 'sha256':report['processed_sha256'], 'metrics':after})
    (out / 'inventory.json').write_text(json.dumps(source, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT/'web/qa/generated/replacement')
    generate(parser.parse_args().out)
