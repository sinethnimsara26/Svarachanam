"""Fetch only explicitly curated Commons page IDs; emit a manifest for the Rust batch adapter."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from index_nasal_sources import query, UA


def acquire(plan, cache, raw, approval=None):
    if approval is not None:
        plan=[p for p in plan if p['id'] in approval]
        for p in plan:
            evidence=approval[p['id']]
            if (p['pages']!=evidence['source_ids'] or p['lang']!=evidence['language'] or
                [t['native'] for t in p['tokens']]!=[t['native'] for t in evidence['tokens']]):
                raise ValueError('Candidate changed after lexical admission')
    if not plan:
        return []
    if any(not re.fullmatch('[a-z][a-z0-9-]{1,50}',p['id']) or [t['role'] for t in p['tokens']] != ['dental','retroflex'] for p in plan):
        raise ValueError('Unsafe pair ID or roles')
    page_ids = [str(n) for p in plan for n in p['pages']]
    if len(page_ids)>(48 if approval is not None else 40) or len(page_ids)!=len(set(page_ids)) or not all(n.isdecimal() for n in page_ids):
        raise ValueError('Invalid page-ID count or duplicate')
    info=query(cache,action='query',pageids='|'.join(page_ids),prop='imageinfo',
        iiprop='url|size|sha1|extmetadata|timestamp',iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl|DateTimeOriginal')['query']['pages']
    raw.mkdir(parents=True,exist_ok=True)
    admitted=[]
    for pair in plan:
        try:
            tokens=[]
            for i,(page,token) in enumerate(zip(pair['pages'],pair['tokens'],strict=True)):
                row=info[str(page)]; img=row['imageinfo'][0]; meta={k:v['value'] for k,v in img['extmetadata'].items()}
                license_path=urlsplit(meta['LicenseUrl']).path.rstrip('/')
                rights={('CC BY-SA 4.0','/licenses/by-sa/4.0'):'CC-BY-SA-4.0', ('CC0','/publicdomain/zero/1.0/deed.en'):'CC0-1.0'}
                license_id=rights.get((meta['LicenseShortName'],license_path))
                ext=Path(row['title']).suffix
                author=pair['speaker_id']; marker=f'lingualibre:{author}"' if author.startswith('Q') else f'title="User:{author}"'
                if (not license_id or urlsplit(meta['LicenseUrl']).netloc!='creativecommons.org' or marker not in meta['Artist'] or
                    ext not in ('.wav','.ogg','.oga') or not row['title'].endswith('-'+token['native']+ext) or
                    urlsplit(img['url']).netloc!='upload.wikimedia.org' or not 0<img['size']<=2_000_000 or not re.fullmatch('[a-f0-9]{40}',img['sha1'])):
                    raise ValueError(f'Unverified media metadata for {page}')
                if tokens and tokens[0]['license']!=license_id: raise ValueError('Pair license mismatch')
                expected=approval[pair['id']]['tokens'][i] if approval is not None else None
                if expected and (expected['source_sha1']!=img['sha1'] or expected['license']!=license_id or expected['author']!=pair['speaker']):
                    raise ValueError('Source metadata changed after lexical admission')
                filename=f'{pair["id"]}-{token["role"]}{ext}'; path=raw/filename
                if path.exists(): data=path.read_bytes()
                else:
                    with urlopen(Request(img['url'],headers={'User-Agent':UA}),timeout=15) as response:
                        data=response.read(img['size']+1)
                if len(data)!=img['size'] or hashlib.sha1(data).hexdigest()!=img['sha1']:
                    raise ValueError(f'Original checksum mismatch for {page}')
                if expected and expected['source_sha256'] and hashlib.sha256(data).hexdigest()!=expected['source_sha256']:
                    raise ValueError('Original SHA-256 mismatch')
                if not path.exists():
                    part=path.with_suffix('.part');part.write_bytes(data);part.replace(path)
                tokens.append(dict(token,page_id=page,file_title=row['title'],file=filename,uploaded=img['timestamp'],
                    recorded=meta.get('DateTimeOriginal'),source=f'https://commons.wikimedia.org/?curid={page}',
                    audio_url=img['url'],sha1=img['sha1'],sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),license_url=meta['LicenseUrl'],license=license_id))
            admitted.append(dict(pair,tokens=tokens,license=tokens[0]['license'],dialect='unknown',session='unverified'))
        except (OSError,ValueError,KeyError) as error:
            print(pair['id'],str(error))
    return admitted


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('cache',type=Path);p.add_argument('raw',type=Path);p.add_argument('manifest',type=Path)
    p.add_argument('--lexical-plan',type=Path);p.add_argument('--binary',type=Path)
    a=p.parse_args();a.cache.mkdir(parents=True,exist_ok=True)
    if bool(a.lexical_plan)!=bool(a.binary): p.error('Pass --lexical-plan and --binary together')
    approval=None
    if a.lexical_plan:
        from review_tail_batch import invoke
        approval={r['id']:r for r in invoke(a.binary.resolve(strict=True),'admit-words',a.lexical_plan)['pairs'] if r['admitted']}
    result=acquire(json.loads(a.plan.read_bytes()),a.cache,a.raw,approval)
    a.manifest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(f'{len(result)} source pairs')
