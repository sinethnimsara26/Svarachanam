"""Reproducible #027 experiment: FFmpeg is a trial adapter, not an automatic editor."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
import parselmouth
import soundfile as sf
from scipy.signal import periodogram

from audit_loudness import WEB, meter
from prepare_nasal_batch import digest
from review_tail_batch import invoke, save

FILTER = 'adeclick=w=25:o=75:a=2:t=8:b=0:m=save'


def analyze(binary, old, out):
    out.mkdir(parents=True,exist_ok=True)
    inventory=json.loads((old/'inventory.json').read_bytes())
    pair=next(p for p in inventory['pairs'] if p['id']=='mr-index-atomic')
    rows=[]
    for t in pair['tokens']:
        assets=t['assets']; src,preferred=(old/'media'/assets[k]['file'] for k in ('source','preferred')); original=old/'raw'/t['file']
        if [digest(p) for p in (original,src,preferred)]!=[t['sha256'],assets['source']['sha256'],assets['preferred']['sha256']]:
            raise ValueError('Unexpected prior audio identity')
        trial=out/(src.stem+'-trial.wav')
        if not trial.exists():
            p=subprocess.run(['ffmpeg','-nostdin','-n','-i',str(src),'-af',FILTER,'-c:a','pcm_s16le',str(trial)],capture_output=True,text=True,check=True)
            print(next(line for line in p.stderr.splitlines() if 'Detected clicks' in line))
        report=invoke(binary,'impulse-report',src,trial,digest(src),digest(trial))
        x,rate=sf.read(src); y,yr=sf.read(trial); o,orr=sf.read(original); q,qr=sf.read(preferred)
        if rate!=yr or rate!=orr or rate!=qr or not np.array_equal(x,o) or len(y)!=len(x): raise ValueError('Alignment failure')
        gain=10**(t['gain_db']/20)
        if np.max(np.abs(q-x*gain))>0.5/32768+1e-12: raise ValueError('Preferred is not gain-only')
        residue=x-y
        residue_file=out/(src.stem+'-signed-residue.wav')
        if not residue_file.exists(): sf.write(residue_file,residue,rate,subtype='FLOAT')
        sound=parselmouth.Sound(x,rate); pitch=sound.to_pitch(pitch_floor=85,pitch_ceiling=500); form=sound.to_formant_burg()
        end=[]
        for i in range(110,149,2):
            sec=i/100; n=round(sec*rate); block=x[n-480:n+480]
            freq,power=periodogram(block,fs=rate,window='hann'); energy=np.sum(power)
            v=(pitch.get_value_at_time(sec),form.get_value_at_time(1,sec),form.get_value_at_time(2,sec))
            end.append({'t':sec,'rms_dbfs':float(20*np.log10(max(1e-10,np.sqrt(np.mean(block**2))))),
                        'above_4khz_db_rel':float(10*np.log10(max(1e-10,np.sum(power[freq>=4000])/max(1e-20,energy)))),
                        **{k:round(m,1) if np.isfinite(m) else None for k,m in zip(('f0_hz','f1_hz','f2_hz'),v)}})
        for k in ('baseline','trial'): report[k].pop('mask_ranges')
        rows.append(dict(role=t['role'],raw_sha256=digest(original),preferred_sha256=digest(preferred),
            source_true_peak=meter(src,len(x)/rate)['true_peak_dbtp'],trial_true_peak=meter(trial,len(y)/rate)['true_peak_dbtp'],
            end_windows=end,**report))
    save(out/'report.json',{'filter':FILTER,'ffmpeg':subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0], 'publication':'held; trial misses uncertain content and no click confidently separable', 'tokens':rows})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('binary',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--prior',type=Path,default=WEB/'qa/generated/nasal-026');a=p.parse_args(); analyze(a.binary,a.prior,a.out)
