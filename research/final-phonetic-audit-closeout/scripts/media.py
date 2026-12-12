"""Verify per-item metadata and decode before admitting an original for research."""
from pathlib import Path
import csv, json, hashlib, html, re, subprocess, shutil, wave
import numpy as np
from discover import previous, out, work, save

def get_rows(name):
    with (previous/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def metadata():
    pages={}
    for path in sorted((work/'info').glob('*.json')):
        for page in json.loads(path.read_text(encoding='utf8'))['query']['pages']:
            title=page['title']
            if 'imageinfo' not in page:
                pages[title]=dict(title=title,lookup='missing' if 'missing' in page else 'no_media')
                continue
            item=page['imageinfo'][0]
            meta=item['extmetadata']
            def clean(k):
                return html.unescape(re.sub('<[^>]+>','',meta.get(k,{}).get('value',''))).strip()
            author=clean('Artist')
            speaker=re.search(r'Speaker:\s*([^\n]+?)(?:Recorder:|\n|$)',author)
            recorder=re.search(r'Recorder:\s*([^\n]+)',author)
            date=clean('DateTimeOriginal')
            pages[title]=dict(title=title,lookup='page_hit',pageid=page['pageid'],
                canonical_url='https://commons.wikimedia.org/?curid='+str(page['pageid']),
                download_url=item['url'],source_sha1=item['sha1'],mime=item['mime'],size=item['size'],
                uploader=item['user'],artist=author,speaker=speaker[1].strip() if speaker else '',
                recorder=recorder[1].strip() if recorder else '',record_date=date,upload_time=item['timestamp'],
                license=clean('LicenseShortName'),license_url=clean('LicenseUrl'),metadata_batch=path.stem)
    return pages

def db(x):
    return 20*np.log10(np.maximum(x,1e-10))

def measure(y,sr):
    dc=y.mean()
    z=y-dc
    frames=np.lib.stride_tricks.sliding_window_view(z,int(sr*.020))[::int(sr*.010)]
    rms=np.sqrt(np.mean(frames**2,axis=1))
    levels=db(rms)
    active=levels>=max(levels.max()-25,-45)
    indices=np.where(active)[0]
    level=db(np.sqrt(np.mean(rms[active]**2))) if len(indices) else -99
    floor=db(np.percentile(rms,10))
    return dict(seconds=round(len(y)/sr,6),active_ms=int(active.sum()*10),
        active_span_ms=int((indices[-1]-indices[0]+1)*10) if len(indices) else 0,
        lead_ms=int(indices[0]*10) if len(indices) else None,
        tail_ms=int((len(rms)-1-indices[-1])*10) if len(indices) else None,
        peak_dbfs=round(float(db(np.max(abs(y)))),3),dc=round(float(dc),7),
        full_dbfs=round(float(db(np.sqrt(np.mean(y**2)))),3),
        active_dbfs=round(float(level),3),p10_dbfs=round(float(floor),3),
        snr_proxy_db=round(float(level-floor),3),clip_samples=int((abs(y)>=.999).sum()),
        largest_jump=round(float(abs(np.diff(y)).max()),6),
        edge=round(float(max(abs(y[0]),abs(y[-1]))),6))

def inspect(file,asset):
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_streams','-of','json',str(file)]))['streams'][0]
    def decode(args):
        return subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),*args,'-'])
    raw=decode(['-f','f32le'])
    channels=int(stream['channels'])
    rate=int(stream['sample_rate'])
    y=np.frombuffer(raw,dtype='<f4').reshape((-1,channels)).astype(float)
    assert y.size and np.isfinite(y).all()
    original=measure(y.mean(axis=1),rate)
    original['all_channel_peak']=round(float(abs(y).max()),6)
    pcm=decode(['-ac','1','-ar','16000','-f','s16le'])
    x=np.frombuffer(pcm,dtype='<i2').astype(float)/32768
    qc=measure(x,16000)
    gain=min(-23-qc['active_dbfs'],-2-qc['peak_dbfs'],12)
    result=np.rint(x*10**(gain/20)*32768).astype('<i2')
    derivative=out/'audio'/'review'/(asset+'.wav')
    derivative.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(derivative),'wb') as f:
        f.setparams((1,2,16000,0,'NONE','not compressed'))
        f.writeframes(result.tobytes())
    post=measure(result.astype(float)/32768,16000)
    return dict(codec=stream['codec_name'],rate=rate,channels=channels,bits=stream.get('bits_per_sample',0),
        pcm_sha256=hashlib.sha256(raw).hexdigest(),gain_db=round(gain,5),
        review_path=derivative.relative_to(out).as_posix(),review_sha256=hashlib.sha256(derivative.read_bytes()).hexdigest(),
        **{'orig_'+k:v for k,v in original.items()},**{'ref_'+k:v for k,v in qc.items()},**{'review_'+k:v for k,v in post.items()})

def main():
    pages=metadata()
    (out/'indexes/commons_items.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
    inherited={a['source_file_title']:a for a in get_rows('AUDIO_FILE_REGISTRY')}
    past={a['asset_id']:a for a in get_rows('AUDIO_QC')}
    records=[]
    measurements=[]
    directory=out/'audio'
    directory.mkdir(exist_ok=True)
    cache=work/'qc'
    cache.mkdir(exist_ok=True)
    for title in list(inherited)+sorted(set(pages)-set(inherited)):
        info=pages[title]
        if info['lookup']!='page_hit':continue
        digest=info['source_sha1']
        if title in inherited:
            old=inherited[title]
            asset=old['asset_id']
            source=previous/old['local_rel_path']
            origin='predecessor'
        else:
            origin='project' if (work/'project'/digest).exists() else 'media'
            source=work/origin/digest
            if not source.exists():continue
            asset='WC-'+str(info['pageid'])
        data=source.read_bytes()
        assert hashlib.sha1(data).hexdigest()==digest and len(data)==info['size'],title
        assert info['license'] in ('CC0','CC BY-SA 4.0','CC BY-SA 3.0') and info['artist'],title
        dest=directory/(asset+Path(title).suffix)
        if not dest.exists():shutil.copyfile(source,dest)
        assert dest.read_bytes()==data
        local=dest.relative_to(out).as_posix()
        saved=cache/(digest+'.json')
        if not saved.exists() or not (directory/'review'/(asset+'.wav')).exists():
            saved.write_text(json.dumps(inspect(dest,asset)),encoding='utf8')
        qc=json.loads(saved.read_text(encoding='utf8'))
        flags=[]
        if qc['orig_seconds']<.35:flags.append('short')
        if min(qc['ref_lead_ms'],qc['ref_tail_ms'])<30:flags.append('edge')
        if qc['orig_largest_jump']>.35:flags.append('jump')
        if qc['orig_clip_samples']:flags.append('peak')
        if qc['orig_edge']>.01:flags.append('boundary')
        if qc['ref_snr_proxy_db']<20:flags.append('low_proxy')
        if info['uploader']=='Booradleyp':flags.append('legacy_ogg_check_padding')
        for key,field in [('active_dbfs','active_rms_dbfs'),('snr_proxy_db','snr_est_db')]:
            qc['delta_'+key]=round(qc['ref_'+key]-float(past[asset][field]),3) if asset in past else ''
        measurements.append(dict(asset_id=asset,flags='|'.join(flags),**qc))
        records.append(dict(asset_id=asset,origin=origin,**info,local_rel_path=local,
            sha256=hashlib.sha256(data).hexdigest(),review_path=qc['review_path'],review_sha256=qc['review_sha256'],
            rights='open_original_and_adaptation',adaptation='16 kHz mono PCM16 + constant gain',media='decoded',
            voice='explicit_credit' if info['speaker'] else 'author_only',session='unknown',region='unverified',
            linguistic_review='pending',technical_flags='|'.join(flags),production_scored_ready=False))
    for name,rows in [('AUDIO_FILE_REGISTRY',records),('AUDIO_QC',measurements)]:
        save(out/(name+'.csv'),list(rows[0]),[r.values() for r in rows])
    print(len(records),len(set(r['sha256'] for r in records)),len(set(r['pcm_sha256'] for r in measurements)))
if __name__=='__main__':main()
