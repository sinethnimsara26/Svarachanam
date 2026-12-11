"""Goal #026 acquisition/RIFF adapter and independent meter cross-check; Rust owns gain and policy."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import soundfile as sf

from audit_loudness import ROOT, WEB, analyze, meter
from review_tail_batch import invoke, save, METHOD
from process_audio import read_audio


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(token, destination):
    if not destination.exists():
        part = destination.with_suffix('.part')
        try:
            subprocess.run(['curl','-fsSL','--max-time','20','--max-filesize',str(token['bytes']),
                            '-o',str(part),token['audio_url']],check=True)
            if digest(part) != token['sha256']:
                raise ValueError('Acquisition SHA-256 differs')
            part.replace(destination)
        finally:
            part.unlink(missing_ok=True)
    data = destination.read_bytes()
    if len(data) != token['bytes'] or hashlib.sha1(data).hexdigest() != token['sha1'] or digest(destination) != token['sha256']:
        raise ValueError('Original checksum differs')


def prepare(binary, out, manifest=ROOT/'docs/nasal-026-sources.json'):
    binary = binary.resolve(strict=True)
    sources = json.loads(manifest.read_text(encoding='utf8'))
    raw, media = out/'raw', out/'media'
    for folder in (raw,media): folder.mkdir(parents=True,exist_ok=True)
    files, pair_rows, report_pairs = [], [], []
    with tempfile.TemporaryDirectory(dir=out) as temp:
        stage = Path(temp)
        for pair in sources:
            pair_rows.append({'id':pair['id'],'labels':['dental','retroflex']})
            plan, checks, rows = [], [], []
            for token in pair['tokens']:
                origin = raw/token['file']
                download(token,origin)
                samples, rate = read_audio(origin)  # validates the full input with FFmpeg
                if samples.shape[1] != 1 or not np.isfinite(samples).all():
                    raise ValueError('Pilot requires mono finite recordings')
                if origin.suffix == '.wav':
                    pcm, _ = sf.read(origin,dtype='int16')
                else:
                    if np.max(np.abs(samples)) >= 32767/32768:
                        raise ValueError('Decoded source lacks PCM16 headroom')
                    pcm = np.rint(samples[:,0]*32768).astype(np.int16)
                stem = origin.stem
                baseline = stage/(stem+'-source.wav')
                sf.write(baseline,pcm,rate,subtype='PCM_16')
                direct, actual_rate = sf.read(baseline,dtype='float64')
                tolerance = 0. if origin.suffix == '.wav' else .5/32768
                if actual_rate != rate or direct.shape != samples[:,0].shape or np.max(np.abs(direct-samples[:,0])) > tolerance:
                    raise ValueError('Canonical mono PCM exceeds source tolerance')
                bound = {'path':str(baseline.resolve()),'sha256':digest(baseline)}
                preferred = stage/(stem+'-preferred.wav')
                plan.append({'input':bound,'baseline':bound,'output':str(preferred.resolve())})
                checks.append((token,baseline,preferred,samples,rate))
            save(stage/'plan.json',plan)
            norm = invoke(binary,'normalize-pair',stage/'plan.json')
            for (t,baseline,preferred,x,rate), normalized in zip(checks,norm['assets'],strict=True):
                y,sr = sf.read(preferred,dtype='float64',always_2d=True)
                if sr != rate or x.shape != y.shape or digest(raw/t['file']) != t['sha256'] or digest(preferred) != normalized['output_sha256']:
                    raise ValueError('Preparation changed source or timing')
                before, after = (analyze(s,rate,activity_reference=x) for s in (x,y))
                tp = meter(preferred,len(y)/rate)['true_peak_dbtp']
                if tp is None or tp > -1.5 or after['samples_at_or_past_full_scale'] or abs(after['active_k_rms_db_re_fs']-norm['target_active_k_db']) > .1:
                    raise ValueError('Independent post-gain check failed')
                for m in (before,after):
                    m.pop('envelope_20_ms_dbfs')
                files.extend((baseline,preferred))
                assets = {k:{'file':p.name,'sha256':digest(p)} for k,p in [('source',baseline),('preferred',preferred)]}
                rows.append({**t,'assets':assets,'sample_rate_hz':rate,'samples':len(y),'duration_s':len(y)/rate,
                             'gain_db':normalized['gain_db'],'native_meter':normalized['after'],
                             'reference':{'before':before,'after':after,'true_peak_dbtp':tp},
                             'riff_extra_bytes':(raw/t['file']).stat().st_size-8-int.from_bytes((raw/t['file']).read_bytes()[4:8],'little') if t['file'].endswith('.wav') else None})
            report_pairs.append({**pair,'tokens':rows,'contrast':'nasal-dental-retroflex',
                                 'selection':'Gain-only; no evidence justifying spectral treatment; no session/native validation.'})
        for path in files:
            dest = media/path.name
            if dest.exists() and digest(dest)!=digest(path):
                raise ValueError('Conflicting existing derivative (no overwrite)')
        for path in files:
            if not (media/path.name).exists(): path.replace(media/path.name)
        labels = []
        for pair in report_pairs:
            for t in pair['tokens']:
                ref, preferred = (t['assets'][v] for v in ('source','preferred'))
                labels.append({'path':preferred['file'],'sha256':preferred['sha256'],'pair':pair['id'],'label':t['role'],
                    'native_baseline':{'path':ref['file'],'sha256':ref['sha256']},
                    'provenance':{'source':t['source'],'source_sha256':t['sha256'],'license':pair['license'],
                                  'attribution':pair['speaker'],'language':pair['lang'],'contrast':pair['contrast'],
                                  'context':pair['id'],'speaker':pair['speaker_id'],'session':''},
                    'measurement':{'sha256':preferred['sha256'],'method':METHOD,
                                   'active_k_db':t['reference']['after']['active_k_rms_db_re_fs'],
                                   'true_peak_dbtp':t['reference']['true_peak_dbtp']}})
        save(stage/'qualify.json',{'schema':'svarachanam.audio-qa/v2','assets':labels,'pairs':pair_rows})
        quality = invoke(binary,'qualify',stage/'qualify.json',media,codes=(0,2))
        for p in report_pairs:
            for t in p['tokens']:
                q = next(r for r in quality['assets'] if r['path']==t['assets']['preferred']['file'])
                t['qualification'] = {'axes':q['axes'],'status':q['status'],'reasons':sorted(q['reasons'])}
        save(stage/'inventory.json',{'schema':'svarachanam.nasal-batch/v1','policy':'pilot-2','pairs':report_pairs})
        (stage/'qualify.json').replace(out/'qualify.json')
        (stage/'inventory.json').replace(out/'inventory.json')
    print(quality['counts'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--out',type=Path,default=WEB/'qa/generated/nasal-026')
    p.add_argument('--manifest',type=Path,default=ROOT/'docs/nasal-026-sources.json')
    a=p.parse_args()
    prepare(a.binary,a.out,a.manifest)
