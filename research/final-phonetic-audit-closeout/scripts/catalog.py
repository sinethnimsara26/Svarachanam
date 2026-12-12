"""Compact, reproducible page-ID inventory. No page text or personal details."""
from discover import work,out,indexes,previous,normalize,patterns,save
from collections import Counter,defaultdict
import gzip,json,csv,re
catalog=defaultdict(list)
summary={}
for code in patterns:
    pages=sorted((work/'commons').glob(code+'-*.json'),key=lambda p:int(p.stem.split('-')[1]))
    ids=set()
    for i,p in enumerate(pages):
        assert p.stem==f'{code}-{i}'
        data=json.loads(p.read_text(encoding='utf8'))
        for r in data['query']['categorymembers']:
            if r['pageid'] in ids:continue
            ids.add(r['pageid'])
            title=r['title']
            match=re.fullmatch(r'File:LL-Q\d+ \('+code+r'\)-(.+)-([^-]+)\.(?:wav|ogg|flac|mp3)',title,re.I)
            name,word=match.groups() if match else ('','')
            catalog[code,normalize(word)].append((r['pageid'],title,name))
    summary[code]=[len(pages),len(ids),bool(pages and 'continue' not in data),len(catalog.get((code,''),[]))]
print(summary)
with gzip.GzipFile(filename=str(indexes/'commons_titles.tsv.gz'),mode='wb',mtime=0) as f:
    for (code,word),items in sorted(catalog.items()):
        for pageid,title,credit in items:
            f.write(f'{code}\t{pageid}\t{title}\t{word}\t{credit}\n'.encode('utf8'))
(indexes/'category_status.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
old=json.loads((previous/'CANDIDATE_REGISTRY.json').read_text(encoding='utf8'))
new=list(csv.DictReader((out/'evidence/malayalam.psv').open(encoding='utf8'),delimiter='|'))
targets=defaultdict(set)
for r in old:
    if r['language']=='Sri Lankan Tamil':continue
    code={'Marathi':'mar','Malayalam':'mal','Indian Tamil':'tam','Kannada':'kan'}[r['language']]
    for i in range(1,4):
        for word in r['word'+str(i)].split(' / '):
            if word:targets[code].add(normalize(word))
for r in new:targets['mal'].update(r['words'].split('/'))
titles=set()
for code,words in targets.items():
    for word in words:
        for pageid,title,name in catalog.get((code,word),[]):titles.add(title)
known={p['title'] for path in (work/'info').glob('*.json') for p in json.loads(path.read_text(encoding='utf8'))['query']['pages']}
print('titles',len(titles),'new metadata requests',len(titles-known))
(work/'all-targets.txt').write_text('\n'.join(sorted(titles-known)),encoding='utf8')

