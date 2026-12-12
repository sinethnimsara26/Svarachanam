from collections import defaultdict,Counter
from discover import work,previous,save,indexes,out,normalize,contrasts
import csv,json,re,hashlib

codes={'79':'kan','63':'mal','64':'mar','65':'tam'}
lookup=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
coverage=[]
for path in sorted((work/'slr').glob('*.tsv')):
    n=path.name[:2]
    code=codes[n]
    speakers=set()
    count=Counter()
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        fields=line.split('\t')
        if len(fields)!=2:
            count['malformed']+=1
            continue
        ident,text=fields
        tokens=[normalize(t.strip('.,?!…:;"()।“”‘’')) for t in text.split()]
        prefix=ident.rsplit('_',1)[0]
        speakers.add(prefix)
        count['lines']+=1
        if len(tokens)==1:count['alone']+=1
        for token in set(tokens):
            lookup[code][token][prefix].append((ident,len(tokens)))
    coverage.append([path.name,hashlib.sha256(path.read_bytes()).hexdigest(),count['lines'],count['malformed'],count['alone'],len(speakers)])
save(indexes/'slr_coverage.csv',['tsv','sha256','lines','malformed','single_word','distinct_id_prefixes'],coverage)
print(coverage)
inventory=json.loads((work/'reviewed.json').read_text(encoding='utf8'))
languages={'Malayalam':'mal','Indian Tamil':'tam','Marathi':'mar','Kannada':'kan'}
target=defaultdict(dict)
for r in inventory:
    if r['language'] not in languages:continue
    forms=[normalize(w) for k in ['word1','word2','word3'] for w in r[k].split(' / ') if w]
    target[languages[r['language']]][r['candidate_id']]=forms
for row in csv.DictReader((out/'evidence/malayalam.psv').open(encoding='utf8'),delimiter='|'):
    if row['id'][0] in 'NL':target['mal']['ML-'+row['id']]=row['words'].split('/')
sets=[]
for code,words in lookup.items():
    for family,forms,i,q in contrasts(words,code):
        sets.append([code,family,' / '.join(forms),q,' '.join(sorted(set.intersection(*(set(words[w]) for w in forms))))])
save(indexes/'slr_reverse.csv',['code','track','forms','quantity','shared_prefixes'],sets)
results=[]
for code,items in target.items():
    for ident,forms in items.items():
        records=[lookup[code].get(w,{}) for w in forms]
        shared=sorted(set.intersection(*(set(r) for r in records)))
        hits=[[i for entries in r.values() for i,k in entries] for r in records]
        alone=[[i for entries in r.values() for i,k in entries if k==1] for r in records]
        results.append([ident,code,' / '.join(forms),json.dumps([len(r) for r in hits]),json.dumps(shared),
                        json.dumps(hits),json.dumps(alone),'transcript_only' if lookup[code] else 'index_unavailable'])
save(indexes/'slr_hits.csv',['candidate_id','code','forms','line_counts','shared_id_prefixes','utterances','isolated_lines','status'],results)
print('shared prefixes',[(r[0],r[4][:60]) for r in results if r[4]!='[]'][:20])

