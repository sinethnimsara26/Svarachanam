"""Bridge existing licensed source inventories to the native restoration plan and browser JSON."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import numpy as np
import soundfile as sf
from audit_loudness import WEB, analyze, meter
from prepare_nasal_batch import digest
from review_tail_batch import invoke, save


def binding(path):
    path=path.resolve(strict=True)
    with path.open('rb') as data:
        return {'path':str(path),'sha256':hashlib.file_digest(data,'sha256').hexdigest()}


def publish(binary, admission_path, priors, keep, dfn, ffmpeg, out, scratch, protected, familiarization=False):
    admission = json.loads(admission_path.read_bytes())
    allowed = invoke(binary, 'admit-words', admission_path)['pairs']
    catalogs = {}
    for prior in priors:
        for p in json.loads((prior/'inventory.json').read_bytes())['pairs']:
            if p['id'] in catalogs:
                raise ValueError('Conflicting source catalogs')
            catalogs[p['id']] = (prior,p)
    inputs = {}
    for row in allowed:
        if not row['admitted'] or row['id'] not in catalogs:
            continue
        prior,p = catalogs[row['id']]
        if [t['page_id'] for t in p['tokens']] != row['source_ids']:
            raise ValueError('Source page IDs do not bind to admission')
        inputs[row['id']] = [dict(raw=binding(prior/'raw'/t['file']), canonical=binding(prior/'media'/t['assets']['source']['file']))
                             for t in p['tokens']]
    out.mkdir(parents=True,exist_ok=True)
    scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as temp:
        stage=Path(temp); plan=stage/'plan.json'
        guards=json.loads(protected.read_bytes()) if protected else {}
        save(plan,dict(admission=admission,inputs=inputs,protected_voicing=guards,deepfilter=str(dfn.resolve(strict=True)),ffmpeg=binding(ffmpeg)))
        run=invoke(binary,'restore-words',plan,scratch,timeout=60+len(inputs)*300)
        prepared={r['id'] for r in run['pairs'] if r['status']=='REVIEW'}
        if prepared.intersection(keep):
            raise ValueError('Restoration must not replace an explicitly preserved candidate')
        media=out/'media'; media.mkdir(exist_ok=True)
        pairs=[]
        registry=json.loads((WEB/'data/learner-notation.json').read_bytes())
        bound_revisions={(r['lang'],r['native'],r['source_sha256']):r['revision'] for r in registry['words'] if r.get('revision')}
        for id in [row['id'] for row in allowed if row['id'] in prepared]+keep:
            prior,p=catalogs[id]
            if p.get('group')=='elicited-syllable' or (familiarization and p.get('purpose')!='familiarization'):
                raise ValueError('Unexpected stimulus for this review track')
            report=json.loads((scratch/id/'report.json').read_bytes()) if id in prepared else None
            p=dict(p,group='word-candidate',processing=report.get('selection','dfn3-45') if report else 'retained-gain-only',tokens=[])
            for i,t in enumerate(catalogs[id][1]['tokens']):
                t=dict(t,assets={v:dict(a) for v,a in t['assets'].items()});p['tokens'].append(t)
                for v in ('source','preferred'):
                    a=t['assets'][v]
                    candidate=scratch/id/(t['role']+'-preferred.wav') if report and v=='preferred' else prior/'media'/a['file']
                    expected=report['stage_evidence'][i]['preferred_sha256'] if report and v=='preferred' else a['sha256']
                    if digest(candidate)!=expected:
                        raise ValueError('Asset hash contradicts recorded evidence')
                    dest=media/a['file']
                    if dest.exists() and digest(dest)!=expected:
                        raise ValueError('Refusing to overwrite an existing publication')
                    if not dest.exists():
                        tmp=media/(a['file']+'.tmp')
                        shutil.copyfile(candidate,tmp);tmp.replace(dest)
                    a['sha256']=expected
                if report:
                    source,preferred=[media/t['assets'][v]['file'] for v in ('source','preferred')]
                    x,rate=sf.read(source,always_2d=True);y,after_rate=sf.read(preferred,always_2d=True)
                    info=report['normalization']['assets'][i]['after']; ref=analyze(y,rate,activity_reference=x)['active_k_rms_db_re_fs']
                    tp=meter(preferred,len(y)/rate)['true_peak_dbtp']
                    if x.shape!=y.shape or x.shape[1]!=1 or rate!=after_rate or not np.isfinite(y).all() or tp is None or tp>-1.5 or abs(ref-info['active_k_db'])>.1:
                        raise ValueError('Independent final integrity/level check failed')
                    q=report['qualification'][i]
                    t.update(qualification={k:q[k] for k in ('axes','status','reasons')}, native_meter=info,
                             reference={'active_k_db':ref,'true_peak_dbtp':tp}, gain_db=report['normalization']['assets'][i]['gain_db'])
            revision=next((bound_revisions[(p['lang'],t['native'],t['sha256'])] for t in p['tokens']
                           if (p['lang'],t['native'],t['sha256']) in bound_revisions),None)
            if revision: p['notation_revision']=revision
            pairs.append(p)
        pending=out/'inventory.pending'
        save(pending,{'schema':'svarachanam.nasal-batch/v1','policy':'pilot-2','collection':'documented-word-familiarization' if familiarization else 'documented-word-review',
                      'restoration_policy':run['policy'],'pairs':pairs,'restoration_status':run['pairs']})
        pending.replace(out/'inventory.json')
    print(run)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('binary','admission','dfn','ffmpeg','out','scratch'):
        p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--prior',action='append',type=Path,required=True);p.add_argument('--keep',action='append',default=[])
    p.add_argument('--protected',type=Path);p.add_argument('--familiarization',action='store_true')
    a=p.parse_args();publish(a.binary,a.admission,a.prior,a.keep,a.dfn,a.ffmpeg,a.out,a.scratch,a.protected,a.familiarization)
