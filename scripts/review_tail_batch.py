"""#025 local adapter: invoke Rust policy/repair; cross-check with existing meters."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import soundfile as sf

from audit_loudness import ROOT, WEB
from generate_denoise_trials import sha
from generate_replacement_cleanup import measure, peak
from process_audio import read_audio

SCHEMA = 'svarachanam.audio-qa/v1'
METHOD = 'svarachanam.fixed-mask-k+ffmpeg-true-peak/v1'


def save(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n').encode('utf8'))


def invoke(binary, *args, codes=(0,), timeout=45):
    result = subprocess.run([str(binary), *map(str, args)], capture_output=True, encoding='utf8', timeout=timeout)
    if result.returncode not in codes:
        raise ValueError(result.stderr.strip() or f'Unexpected exit {result.returncode}')
    return json.loads(result.stdout)


def run(binary, out, audit):
    pinned = json.loads((ROOT/'docs/replacement-024-checkpoints.json').read_text(encoding='utf8'))
    binary = binary.resolve(strict=True)
    audit.mkdir(parents=True, exist_ok=True)
    assets, pairs, variants, expected = [], [], {}, {}
    def add(source, f, origin, variant, baseline, *, pair=None, label=None, cue=False):
        y, rate = sf.read(f, dtype='float64')
        ms = measure(y, baseline, rate)
        token_hash = sha(f)
        dest = audit/f.name
        if f.resolve() != dest.resolve():
            shutil.copyfile(f, dest)
        assets.append({'path': f.name, 'sha256':token_hash, 'known_cue':cue, 'pair':pair, 'label':label,
                      'provenance':{'source':source, 'source_sha256':origin, 'attribution':
                      'Booradleyp' if variant != 'old' else 'Sriveenkat / Lingua Libre',
                      'license':'CC-BY-SA-3.0' if variant != 'old' else 'CC-BY-SA-4.0', 'language':'ta',
                      'contrast':'intervocalic /n/ vs /ɳ/', 'context':(pair or '').split(':')[0],
                      'speaker':'Booradleyp' if variant != 'old' else 'Sriveenkat', 'session':''},
                      'measurement':{'sha256':token_hash, 'method':METHOD,
                                     'active_k_db':ms['active_k_rms_db_re_fs'],
                                     'true_peak_dbtp':peak(f,len(y),rate)}})
        expected[f.name] = ms
        variants[f.name] = variant

    artifacts = {}
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        for pair in pinned['pairs']:
            kinds = ['source-adapter','matched','dfn45']
            if pair['id'] == 'millet-class':
                kinds.append('tail')
            for variant in kinds:
                pairs.append({'id':pair['id']+':'+variant, 'labels':['ordinary','retroflex']})
            for token in pair['tokens']:
                name = pair['id']+'-'+token['role']
                original = out/token['original']['file']
                gain = out/(name+'-gain.wav')
                raw, rate = read_audio(original)
                baseline, source_rate = sf.read(gain, dtype='float64')
                if rate != source_rate or len(raw) != len(baseline):
                    raise ValueError('Unaligned source')
                for key, file, expected_hash in [('source',original,token['original']['sha256']), ('gain',gain,token['gain_sha256']),
                    *((v,out/z['file'],z['sha256']) for v,z in token['variants'].items()),
                    *((v+'-residue',out/z['residue']['file'],z['residue']['sha256']) for v,z in token['variants'].items())]:
                    if sha(file) != expected_hash:
                        raise ValueError('Pinned input changed: '+key)
                # Non-authoritative mono float adapter for an Ogg source; the original's SHA remains explicit.
                adapter = stage/(name+'-source-adapter.wav')
                sf.write(adapter, raw.mean(axis=1), rate, subtype='FLOAT')
                strong = out/token['variants']['dfn45']['file']
                for kind,path in [('source-adapter',adapter),('matched',gain),('dfn45',strong)]:
                    add(token['source'], path, token['original']['sha256'], kind, baseline,
                        pair=pair['id']+':'+kind,label=token['role'])
                if pair['id'] != 'millet-class':
                    continue
                x, xrate = sf.read(strong, dtype='int16')
                if xrate != rate:
                    raise ValueError('Unexpected repair reference rate')
                entry = {'role': token['role'], 'source_sha256':sha(strong), 'license':pinned['license']}
                if token['role'] == 'ordinary':
                    # Explicit evidence-reviewed interval; never selected by a gate or reused on other files.
                    start, end = round(1.322*rate), round(1.330*rate)
                    candidate, residue = stage/(name+'-tail.wav'), stage/(name+'-tail-residue.wav')
                    evidence = invoke(binary,'tail',strong,sha(strong),start,end,candidate,residue)
                    y, yr = sf.read(candidate,dtype='int16')
                    diff, dr = sf.read(residue,dtype='float64')
                    if (yr != rate or dr != rate or len(y) != len(x) or np.any(y[:start] != x[:start]) or
                            np.any(y[end:] != 0) or not np.array_equal(diff,(x.astype('int32')-y)/32768)):
                        raise ValueError('Tail test failed: prefix, timing or residue changed')
                    metrics = measure(y/32768,baseline,rate)
                    metrics['true_peak_dbtp'] = peak(candidate,len(y),rate)
                    metrics['residue_true_peak_dbtp'] = peak(residue,len(y),rate)
                    if metrics['true_peak_dbtp'] > -1.5 or metrics['residue_true_peak_dbtp'] > -6:
                        raise ValueError('Tail true-peak bound exceeded')
                    artifacts[candidate.name], artifacts[residue.name] = candidate, residue
                    entry.update(status='repaired', file=candidate.name, sha256=sha(candidate), residue_file=residue.name,
                                 residue_sha256=sha(residue), evidence=evidence, metrics=metrics)
                    add(token['source'],candidate,token['original']['sha256'],'tail-repaired',baseline,
                        pair=pair['id']+':tail',label=token['role'])
                else:
                    entry.update(status='unchanged_review',file=strong.name,sha256=sha(strong),
                                 metrics=token['variants']['dfn45']['metrics'])
                    alias = stage/(name+'-tail-unchanged.wav')
                    shutil.copyfile(strong,alias)
                    add(token['source'],alias,token['original']['sha256'],'tail-unchanged',baseline,
                        pair=pair['id']+':tail',label=token['role'])
                variants[name+'-tail-entry'] = entry
        old = out.parent/'tam-002-deepfilter_45.wav'
        old_pinned = json.loads((ROOT/'docs/deepfilter-019-checkpoints.json').read_text(encoding='utf8'))
        old_row = next(r for r in old_pinned['records'] if r['id']=='tam-002')
        # Audit the audibly problematic old raw source; not a ground-truth objective fault label.
        original = WEB/'assets/audio/tam-in-pilot/tam-002-original.wav'
        if sha(original) != old_row['original_sha256'] or not old.is_file():
            raise ValueError('Old review reference is not installed or pinned original differs')
        y, old_rate = sf.read(original,dtype='float64')
        add(old_row['attribution']['sourceUrl'],original,sha(original),'old',y,cue=True)
        old_adapter = stage/'tam-002-analysis.wav'
        sf.write(old_adapter,y,old_rate,subtype='PCM_16')
        add(old_row['attribution']['sourceUrl'],old_adapter,sha(original),'old',y,cue=True)
        manifest = {'schema':SCHEMA, 'assets':assets, 'pairs':pairs}
        save(audit/'batch.json',manifest)
        result = invoke(binary,'qualify',audit/'batch.json',audit,codes=(0,2))
        cross_errors=[]
        for row in result['assets']:
            m, e = row['metrics'], expected[row['path']]
            if m is None and row['path']=='tam-002-original.wav' and 'INVALID_WAV' in row['reasons']:
                if len(original.read_bytes()) - 8 - int.from_bytes(original.read_bytes()[4:8],'little') != 4:
                    raise ValueError('Unexpected strict-RIFF rejection')
                continue
            assert m['frames']==e['samples'] and m['sample_rate_hz']==e['sample_rate_hz']
            cross_errors.extend((abs(m['rms_dbfs']-e['full_rms_dbfs']), abs(m['peak_dbfs']-e['sample_peak_dbfs'])))
        if max(cross_errors)>1e-8:
            raise ValueError('Independent peak/RMS cross-check failed')
        result['independent_max_peak_rms_delta_db']=max(cross_errors)
        for row in result['assets']:
            row['variant']=variants[row['path']]
        save(audit/'qualification.json',result)
        entries = [variants[f'millet-class-{role}-tail-entry'] for role in ('ordinary','retroflex')]
        gap = abs(entries[0]['metrics']['active_k_rms_db_re_fs']-entries[1]['metrics']['active_k_rms_db_re_fs'])
        if gap>.5:
            raise ValueError('Paired level gap outside bound')
        for name,path in artifacts.items():
            if (out/name).exists() and sha(out/name)!=sha(path):
                raise ValueError('Refusing to overwrite '+name)
        for name,path in artifacts.items():
            if not (out/name).exists():
                path.replace(out/name)
        save(stage/'tail.json',{'schema':SCHEMA,'pairs':[{'id':'millet-class','tokens':entries,'active_k_gap_db':gap}]})
        (stage/'tail.json').replace(out/'tail.json')
    print(json.dumps(result['counts']))


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary', type=Path, required=True)
    p.add_argument('--out', type=Path, default=WEB/'qa/generated/replacement')
    p.add_argument('--audit', type=Path, required=True)
    a=p.parse_args()
    run(a.binary,a.out,a.audit)
