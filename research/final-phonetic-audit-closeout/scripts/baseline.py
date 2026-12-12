from pathlib import Path
import csv, json, hashlib, subprocess
from collections import Counter

root = Path('work/previous/final-phonetic-audit')
out = Path(__file__).resolve().parents[1]
def rows(name):
    with (root / (name + '.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

assets = rows('AUDIO_FILE_REGISTRY')
matrix = rows('AUDIO_PAIR_MATRIX')
registry = json.loads((root / 'CANDIDATE_REGISTRY.json').read_text(encoding='utf8'))
crosswalk = rows('ORIGINAL_ID_CROSSWALK')
decoded = {}
for item in assets:
    path = root / item['local_rel_path']
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == item['downloaded_sha256']
    assert hashlib.sha1(data).hexdigest() == item['source_sha1']
    pcm = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','f32le','-'])
    assert pcm
    decoded[item['asset_id']] = hashlib.sha256(pcm).hexdigest()
summary = dict(originals=len(set(a['downloaded_sha256'] for a in assets)),
               decoded_pcm_hashes=decoded, unique_pcm=len(set(decoded.values())),
               comparisons=Counter(r['track_kind'] for r in matrix),
               credit=Counter(r['speaker_match_status'] for r in matrix),
               original_ids=len(set((r['original_model'],r['original_id']) for r in crosswalk)),
               mapped_ids=len(set(r['canonical_id'] for r in crosswalk)),
               registry=Counter(r['track_kind'] for r in registry),
               reuse_claims=Counter(r['track_kind']+' '+r['tier'] for r in registry if r['existing_audio_reuse_ready']))
(out/'BASELINE.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
print({k:v for k,v in summary.items() if k!='decoded_pcm_hashes'})
