"""Extract short locators for the Alar dictionary headings used here."""
import json,re
from discover import work,previous,normalize
words=set()
for r in json.loads((previous/'CANDIDATE_REGISTRY.json').read_text(encoding='utf8')):
    if r['language']=='Kannada':words.update([r['word1'],r['word2']])
words.discard('')
records={w:[] for w in words}
for block in (work/'alar.yml').read_text(encoding='utf8').split('\n- id: '):
    m=re.search(r'\n  entry: (.+)\n  phone: (.+)',block)
    if not m:continue
    word=normalize(m[1].strip('"'))
    if word not in records:continue
    definitions=re.findall(r'\n    entry: (.+)',block)
    records[word].append([block.splitlines()[0],m[2],definitions])
(work/'alar-matches.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')
for w,rs in sorted(records.items()):
    if 'ನ' in w or 'ಣ' in w:
        print(w,','.join(x[1] for x in rs[:2]),' | '.join(x[2][0][:32] for x in rs[:3] if x[2]))

