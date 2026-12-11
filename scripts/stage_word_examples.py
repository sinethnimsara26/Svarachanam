"""Acquire the curated WAV shortlist after Rust admission, then bind sample-exact PCM."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

from index_nasal_sources import UA

PHONOLOGY='https://en.wikipedia.org/w/index.php?title=Marathi_phonology&oldid=1386190264#Consonants'


def write(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def acquire(t, dest):
    url=urlsplit(t['audio_url'])
    name='File:'+unquote(url.path.rsplit('/',1)[-1]).replace('_',' ')
    if (url.scheme!='https' or url.netloc!='upload.wikimedia.org' or name!=t['file_title'] or
        t['file_title']!=f'File:LL-Q1571 (mar)-{t["speaker"]}-{t["word"]}.wav' or
        not re.fullmatch(r'Q[0-9]+', t['speaker_id']) or t['license']!='CC-BY-SA-4.0' or
        t['license_url'].rstrip('/')!='https://creativecommons.org/licenses/by-sa/4.0' or not 0<t['bytes']<=2_000_000):
        raise ValueError('Exact source URL, author or license mismatch')
    if dest.exists():
        data=dest.read_bytes()
    else:
        for retry in range(2):
            try:
                with urlopen(Request(t['audio_url'],headers={'User-Agent':UA}),timeout=15) as response:
                    final=urlsplit(response.url)
                    if final.scheme!='https' or final.netloc!='upload.wikimedia.org': raise ValueError('Redirect left media origin')
                    data=response.read(t['bytes']+1)
                break
            except OSError as exc:
                if retry or (isinstance(exc,HTTPError) and exc.code==429): raise
                time.sleep(3)
    if len(data)!=t['bytes'] or hashlib.sha1(data).hexdigest()!=t['sha1']:
        raise ValueError('Exact source checksum mismatch')
    if not dest.exists():
        with dest.open('xb') as f: f.write(data)
    return hashlib.sha256(data).hexdigest()


def admission_pair(p):
    authors=list(dict.fromkeys(t['speaker'] for t in p['tokens']))
    return dict(id=p['id'],language='mr',kind='familiarization',speaker=' / '.join(authors),session='unknown',dialect='unknown',
        phonology_ref=PHONOLOGY,pair_context='Independent Marathi words; diverse contexts; grouped only for technical matching, not a minimal pair.',
        tokens=[dict(native=t['word'],meaning=t['meaning'],lexical_status='documented-real-word',lexical_ref=t['lexical_ref'],
            place=t['place'],target_context=t['target_context'],confidence='expected-context',source_id=t['page_id'],
            license=t['license'],author=t['speaker'],source_sha1=t['sha1'],source_sha256=None) for t in p['tokens']])


def stage(binary, source, out, admission_out):
    pairs=json.loads(source.read_bytes()); out.mkdir(parents=True,exist_ok=True)
    if any(p['language']!='mr' or p['purpose']!='familiarization' or not re.fullmatch(r'mr-example-[0-9]{2}',p['id']) for p in pairs):
        raise ValueError('Unexpected shortlist identity')
    if len(pairs)>24 or sum(t['bytes'] for p in pairs for t in p['tokens'])>200*1024*1024:
        raise ValueError('Acquisition bounds')
    plan=dict(schema='svarachanam.lexical-admission/v1',pairs=[admission_pair(p) for p in pairs]);
    gate=out/'admission-preflight.json';write(gate,plan)
    result=json.loads(subprocess.check_output([str(binary), 'admit-words',str(gate)],timeout=15))
    accepted={r['id']:r for r in result['pairs'] if r['admitted']}
    raw=out/'raw';media=out/'media';raw.mkdir(exist_ok=True);media.mkdir(exist_ok=True)
    def download(job):
        id,t=job
        f=raw/f'{id}-{t["place"]}.wav'
        try: return t['page_id'], (f,acquire(t,f))
        except (ValueError,OSError) as e: return t['page_id'],str(e)
    jobs=[(p['id'],t) for p in pairs if p['id'] in accepted for t in p['tokens']]
    with ThreadPoolExecutor(2) as workers: downloads=dict(workers.map(download,jobs))
    # Only decode after acquisition; use the existing independent WAV/FFmpeg adapter.
    import soundfile as sf
    import numpy as np
    from process_audio import read_audio
    from prepare_nasal_batch import digest
    rows=[];holds={}
    for p,a in zip(pairs,plan['pairs'],strict=True):
        if p['id'] not in accepted:
            holds[p['id']]='Lexical gate held';continue
        ts=[]
        try:
            for t,w in zip(p['tokens'],a['tokens'],strict=True):
                record=downloads[t['page_id']]
                if isinstance(record,str): raise ValueError(record)
                f,h=record; pcm,rate=sf.read(f,dtype='int16',always_2d=True); decoded,sr=read_audio(f)
                if pcm.shape[1]!=1 or sr!=rate or not np.array_equal(pcm.astype('float64')/32768,decoded):
                    raise ValueError(f'{t["page_id"]}: not exact mono PCM16')
                canonical=media/(f.stem+'-source.wav')
                if not canonical.exists(): sf.write(canonical,pcm,rate,subtype='PCM_16')
                prior,prior_rate=sf.read(canonical,dtype='int16',always_2d=True)
                if prior_rate!=rate or not np.array_equal(prior,pcm): raise ValueError('Canonical binding mismatch')
                w['source_sha256']=h
                # Ingestion inventory, never served. The publisher replaces the preferred SHA using Rust output.
                ts.append(dict(t,role=t['place'],native=t['word'],deva=t['word'],ipa=t['expected_ipa'] or ('n̪' if t['place']=='dental' else 'ɳ'),
                    sha256=h,file=f.name,assets={'source':{'file':canonical.name,'sha256':digest(canonical)},
                                               'preferred':{'file':f.stem+'-preferred.wav','sha256':digest(canonical)}}))
            rows.append(dict(id=p['id'],lang='mr',purpose='familiarization',group='word-candidate',speaker=a['speaker'],session='unknown',
                             contrast='nasal-dental-retroflex',license='CC-BY-SA-4.0',tokens=ts))
        except (ValueError,OSError,RuntimeError,subprocess.CalledProcessError) as e:
            holds[p['id']]=str(e)
    write(out/'inventory.json',{'schema':'svarachanam.nasal-batch/v1','policy':'pilot-2','pairs':rows})
    write(admission_out,plan)
    report=dict(downloaded=sum(not isinstance(x,str) for x in downloads.values()), staged_words=2*len(rows), holds=holds,
                downloads={str(k):(v if isinstance(v,str) else v[1]) for k,v in downloads.items()})
    write(out/'acquisition.json',report);print(report)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('binary','source','out','admission_out'):p.add_argument(arg,type=Path)
    a=p.parse_args();stage(a.binary,a.source,a.out,a.admission_out)
