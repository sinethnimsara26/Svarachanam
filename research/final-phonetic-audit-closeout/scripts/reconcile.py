"""Recover source claims independently of the predecessor's interpretation."""
import collections,csv,io,re,json
from discover import work,previous,out,save,normalize

def read(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))

def extract():
    folder=work/'nested'
    gpt=read(folder/'MASTER_MINIMAL_PAIRS.csv')
    secondary=read(folder/'FUTURE_LATERALS.csv')
    rejected=read(folder/'REJECTED_AND_UNCERTAIN.csv')
    duplicate={r['pair_id']:r for r in gpt+secondary if r['grade']!='A'}
    conflicts={r['pair_id']:[k for k in r if r[k]!=duplicate[r['pair_id']][k]] for r in rejected if r!=duplicate[r['pair_id']]}
    assert set(duplicate)=={r['pair_id'] for r in rejected}
    gem=(work/'input/Gemini/Svarachanam_Gemini.md').read_text(encoding='utf8')
    blocks=re.findall(r'^\x60{3}(csv|json)\s*\n(.*?)^\x60{3}',gem,re.M|re.S)
    master,other,audio=[list(csv.DictReader(io.StringIO(s))) for k,s in blocks if k=='csv']
    compact=json.loads(blocks[1][1])['entries']
    table=collections.defaultdict(list)
    for i,line in enumerate(gem.splitlines(),1):
        if not line.startswith('|'):continue
        parts=[x.strip() for x in line.strip('|').split('|')]
        if re.fullmatch(r'(?:MR|ML|KN|TA(?:-IN|-LK)?)-(?:[ABCD]\d+|LAT-T?\d+)',parts[0]):
            table[parts[0]].append((i,parts))
    gem_sec={i:rs[0][1] for i,rs in table.items() if '-LAT-' in i}
    source={}
    for r in master+other:
        key=r.get('pair_id') or r['candidate_id']
        source[key]=dict(model='Gemini',words=r['word1_script'].split(' / ')+[r['word2_script']],grade=r['confidence_class'],raw=r,tables=table[key])
    for key,r in gem_sec.items():
        source[key]=dict(model='Gemini_Secondary',words=r[3].split(' / '),grade='A',raw=r)
    for r in gpt+secondary:
        source[r['pair_id']]=dict(model='GPT_Work_Mode' if r in gpt else 'GPT_Future_Laterals',words=[r['word1'],r['word2']],grade=r['grade'],raw=r)
    compact_diff={}
    for r in compact:
        item=source[r['id']]
        item['compact']=r
        if [r['w1'],r['w2']]!=item['words'] or r['conf']!=item['grade']:compact_diff[r['id']]=r
    stats=dict(gemini_csv_columns=len(master[0]),gemini_master=len(master),gemini_compact=len(compact),
        compact_word_grade_deltas=compact_diff,gemini_other=len(other),gemini_secondary=len(gem_sec),gemini_audio=len(audio),
        gpt_master=len(gpt),gpt_secondary=len(secondary),gpt_rejected=len(rejected),duplicate_field_conflicts=conflicts,
        gpt_csv_json_exact=gpt==json.loads((folder/'MASTER_MINIMAL_PAIRS.json').read_text(encoding='utf8')))
    return source,stats

def main():
    source,stats=extract()
    cross=read(previous/'ORIGINAL_ID_CROSSWALK.csv')
    assert len(source)==len(cross)==328
    assert set(source)=={r['original_id'] for r in cross}
    groups=collections.defaultdict(list)
    for row in cross:
        k=row['original_id']
        item=source[k]
        assert item['model']==row['original_model'] and item['grade']==row['original_grade'],k
        groups[row['canonical_id']].append(k)
    links=[]
    delta=[]
    for r in cross:
        key=r['original_id']
        original=source[key]
        old=r['canonical_id']
        forms=[normalize(w) for w in original['words']]
        if forms!=r['original_words'].split(' / '):delta.append(key)
        links.append([key,original['model'],original['grade'],old,json.dumps(original['words'],ensure_ascii=False),json.dumps(original['raw'],ensure_ascii=False)])
    save(out/'indexes/source_rows.csv',['original_id','model','grade','old_id','words','claim'],links)
    stats['word_rendering_differences']=delta
    stats['old_group_size']=dict(collections.Counter(map(len,groups.values())))
    stats['old_join']=dict(collections.Counter(' / '.join(next((source[i]['grade'] for i in group if source[i]['model']==model),'-') for model in ('Gemini','GPT_Work_Mode')) for key,group in groups.items() if key.startswith('SV-NAS')))
    stats['source_grade_counts']={m:dict(collections.Counter(i['grade'] for i in source.values() if i['model']==m)) for m in sorted(set(i['model'] for i in source.values()))}
    (out/'indexes/source_audit.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False),encoding='utf8')
    (work/'claims.json').write_text(json.dumps(source,ensure_ascii=False),encoding='utf8')
    print(stats)
if __name__=='__main__':main()
