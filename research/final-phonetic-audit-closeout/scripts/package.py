from registry import *
import zipfile,tempfile,subprocess,sys
from collections import Counter
def sha(b):return hashlib.sha256(b).hexdigest()
rows=load(out/'CANDIDATE_REGISTRY.json')
assets=read(out/'AUDIO_FILE_REGISTRY.csv')
edges=read(out/'AUDIO_PAIR_MATRIX.csv')
ids={r['candidate_id'] for r in rows}
assert len(ids)==len(rows)==302
cross=read(out/'ORIGINAL_ID_CROSSWALK.csv')
assert len({r['original_id'] for r in cross})==len(cross)==328
assert {r['candidate_id'] for r in cross}<=ids
assert len({frozenset(json.loads(e['asset_ids'])) for e in edges})==len(edges)==54
assert next(e for e in edges if e['audio_match_id']=='AM-028')['track'].startswith('secondary')
assert all(not r['production_scored_ready'] and not r['recording_ready'] for r in rows)
assert len({a['sha256'] for a in assets})==len(assets)==100
for a in assets:
    b=(out/a['local_rel_path']).read_bytes()
    assert sha(b)==a['sha256'] and hashlib.sha1(b).hexdigest()==a['source_sha1']
    assert sha((out/a['review_path']).read_bytes())==a['review_sha256']
    assert a['license'] in ['CC0','CC BY-SA 3.0','CC BY-SA 4.0']
print('Registry, edges, release gates, and 200 media hashes passed')
if '--check' not in sys.argv:
    files={p.relative_to(out).as_posix():p for p in out.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt' and '__pycache__' not in p.parts}
    hashes={k:sha(p.read_bytes()) for k,p in sorted(files.items())}
    manifest=out/'SHA256SUMS.txt'
    manifest.write_text(''.join(f'{v}  {k}\n' for k,v in hashes.items()),encoding='utf8')
    archive=out.parent/'Svarachanam_Final_Phonetic_Audit_Closeout.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for k,p in sorted(files.items()):z.write(p,f'{out.name}/{k}')
        z.write(manifest,f'{out.name}/{manifest.name}')
    with tempfile.TemporaryDirectory() as dst,zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        z.extractall(dst)
        assert all(sha((Path(dst)/out.name/k).read_bytes())==v for k,v in hashes.items())
    print(len(files),'clean extracted checksums verified',archive)

