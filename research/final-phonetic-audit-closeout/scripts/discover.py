"""Invert lexical entries and public pronunciation titles. A hit is only a lead."""
from collections import defaultdict, Counter
from pathlib import Path
import csv, hashlib, json, re, tarfile, unicodedata

out = Path(__file__).resolve().parents[1]
work = Path('work')
previous = work/'previous/final-phonetic-audit'
indexes = out/'indexes'
indexes.mkdir(exist_ok=True)
patterns = {'mal': ('നണ','ലളഴ','്','ൻൺ','ൽൾ'), 'kan': ('ನಣ','ಲಳ','್'),
            'tam': ('னண','லளழ','்'), 'mar': ('नण','लळ','्')}
languages = {'Malayalam':'mal','Kannada':'kan','Indian Tamil':'tam','Marathi':'mar'}
chillus = dict(zip('ണനരലളക','ൺൻർൽൾൿ'))

def normalize(s):
    s=unicodedata.normalize('NFC',s)
    for c,unit in chillus.items():
        s=s.replace(c+'്\u200d',unit)
    return s

def contrasts(words,code):
    nasal,lateral,vir,*final=patterns[code]
    for family,letters in zip(['nasal','secondary','nasal','secondary'],[nasal,lateral]+final):
        for w in sorted(words):
            for i,c in enumerate(w):
                if c not in letters or w[:i].endswith(vir): continue
                double=w.startswith(c+vir+c,i)
                end=i+(3 if double else 1)
                if w.startswith(vir,end) and end+1<len(w) and w[end+1] in letters: continue
                members=[]
                for letter in letters:
                    replacement=letter+vir+letter if double else letter
                    form=w[:i]+replacement+w[end:]
                    if form in words: members.append(form)
                if len(members)>=2 and members[0]==w:
                    yield (family,tuple(members),i,'geminate' if double else 'singleton')

def save(path,columns,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

def lexical():
    for lang in ['Marathi','Tamil','Malayalam']:
        filename=work/(lang+'.jsonl')
        if not filename.exists():continue
        for n,line in enumerate(filename.open(encoding='utf8'),1):
            entry=json.loads(line)
            if entry['lang']!=lang:continue
            glosses=[g for s in entry['senses'] for g in s.get('glosses',[])]
            ipa=[s['ipa'] for s in entry.get('sounds',[]) if 'ipa' in s]
            yield lang,n,entry['word'],[ipa,glosses]
    for name,member in [('datuk','files/datuk'),('enml','files/enml'),('ekkurup','ekkurup.yml')]:
        with tarfile.open(work/(name+'.tar.gz')) as z:
            for n,b in enumerate(z.extractfile(member),1):
                line=b.decode('utf8').strip()
                if name=='ekkurup':
                    if line.startswith('- head: '): head=line[8:]
                    if line.startswith('ml: '):
                        for w in line[4:].strip('[]').split(','):
                            yield name,n,w.strip(" []'\""),head
                elif n>1:
                    fields=line.split('\t')
                    if len(fields)!=3: continue
                    a,_,b=fields
                    if name=='datuk': yield name,n,re.sub(r'[0-9]+$','',a),b
                    else: yield name,n,b,a
    for n,line in enumerate((work/'alar.yml').open(encoding='utf8'),1):
        if line.startswith('  entry: '): yield 'alar',n,line[9:].strip().strip('"'),''

def main():
    registry=json.loads((previous/'CANDIDATE_REGISTRY.json').read_text(encoding='utf8'))
    prior=defaultdict(list)
    for r in registry:
        if r['language'] not in languages: continue
        words=tuple(sorted(normalize(x) for x in [r['word1'],r['word2'],r['word3']] if x))
        prior[languages[r['language']],words].append(r['candidate_id'])
    dictionaries=defaultdict(lambda:defaultdict(list))
    counts=Counter()
    for name,n,w,sense in lexical():
        counts[name]+=1
        code={'alar':'kan','Marathi':'mar','Tamil':'tam'}.get(name,'mal')
        start={'kan':0xc80,'mal':0xd00,'mar':0x900,'tam':0xb80}[code]
        if w and all(start<=ord(c)<start+128 or c in '\u200c\u200d' for c in w):
            dictionaries[code][normalize(w)].append((name,n,w,sense))
    audio=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    coverage=[]
    for code in patterns:
        pages=sorted((work/'commons').glob(code+'-*.json'),key=lambda p:int(p.stem.split('-')[1]))
        identifiers=set()
        complete=False
        for index,p in enumerate(pages):
            assert p.stem==f'{code}-{index}'
            doc=json.loads(p.read_text(encoding='utf8'))
            complete='continue' not in doc
            for rec in doc['query']['categorymembers']:
                identifiers.add(rec['pageid'])
                m=re.fullmatch(r'File:LL-Q\d+ \('+code+r'\)-(.+)-([^-]+)\.(?:wav|ogg|flac|mp3)',rec['title'],re.I)
                if m:
                    name,w=m.groups()
                    audio[code][normalize(w)][name].append(rec['pageid'])
        coverage.append([code,len(pages),len(identifiers),len(audio[code]),complete])
    save(indexes/'audio_coverage.csv',['language','pages','page_ids','parsed_unique_forms','continuation_exhausted'],coverage)
    rows=[]
    detail={}
    per_source={}
    for source,total in counts.items():
        code={'alar':'kan','Marathi':'mar','Tamil':'tam'}.get(source,'mal')
        words={w for w,refs in dictionaries[code].items() if any(ref[0]==source for ref in refs)}
        per_source[source]=dict(entries=total,unique_native_forms=len(words),groups=dict(Counter(t[0] for t in contrasts(words,code))),
            sha256=hashlib.sha256((work/('alar.yml' if source=='alar' else source+('.jsonl' if source[0].isupper() else '.tar.gz'))).read_bytes()).hexdigest())
    (indexes/'lexical_coverage.json').write_text(json.dumps(per_source,indent=2),encoding='utf8')
    for code in patterns:
        lex=dictionaries[code]
        recordings=audio[code]
        groups=set(contrasts(lex,code)) | set(contrasts(recordings,code))
        for family,words,pos,quantity in sorted(groups):
            both=all(w in lex for w in words)
            recorded=all(w in recordings for w in words)
            common=set.intersection(*(set(recordings.get(w,{})) for w in words))
            old=prior.get((code,tuple(sorted(words))),[])
            ids=[{k:v for k,v in recordings.get(w,{}).items()} for w in words]
            refs=[' '.join(f'{a}:{b}' for a,b,_,_ in lex.get(w,[])) for w in words]
            rows.append([code,family,' / '.join(words),pos,quantity,' '.join(old),both,recorded,'|'.join(sorted(common)),json.dumps(ids,ensure_ascii=False),json.dumps(refs)])
            for w in words: detail[w]=lex.get(w,[])
        for (lang,words),old in prior.items():
            if lang==code:
                for w in words:detail[w]=lex.get(w,[])
    save(indexes/'discovery_queue.csv',['code','track','forms','index','written_quantity','old_ids','all_lexical','all_recorded','shared_filename_credit','page_ids','lexical_lines'],rows)
    (work/'senses.json').write_text(json.dumps(detail,ensure_ascii=False),encoding='utf8')
    print(per_source,coverage,Counter((r[0],r[1],bool(r[8])) for r in rows))
if __name__=='__main__':main()
