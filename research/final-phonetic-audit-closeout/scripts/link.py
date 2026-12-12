"""Join metadata, speaker credit, rights, linguistic decisions and exact decoded edges."""
from registry import *
from itertools import combinations,product
from collections import defaultdict,Counter
import gzip
langs={'Marathi':'mar','Malayalam':'mal','Kannada':'kan','Indian Tamil':'tam','Sri Lankan Tamil':'sl'}
def catalog_entry(title):
    m=re.match(r'File:LL-Q\d+ \((\w+)\)-(.+)-([^-]+)\.[^.]+$',title)
    if m:return m[1],normalize(m[3])
    m=re.match(r'File:(Ta|Kn|Mr|Ml)-(.+)\.[^.]+$',title,re.I)
    if m:return dict(ta='tam',kn='kan',mr='mar',ml='mal')[m[1].lower()],normalize(m[2])
    return None,None

def media_allowed(assets,words):
    if len(assets)!=len(words) or len(set(words))!=len(words):return False
    if len({a['sha256'] for a in assets})!=len(words):return False
    return all(a['speaker'] and a['artist'] and a['license'] in ['CC BY-SA 4.0','CC BY-SA 3.0','CC0']
               and a['license_url'] and a['media']=='decoded' and a['sha256'] and a['local_rel_path']
               and catalog_entry(a['title'])[1]==normalize(w) for a,w in zip(assets,words))

def release(r,review):
    record=all(review.get(k) is True for k in ['project_speaker','variety','meaning','standalone','consent']) and r['tier']=='V1'
    score=record and r['minimality_status'] in ['documented_strict','supported_inference'] and r['existing_audio_reuse_ready'] and all(
        review.get(k) is True for k in ['token_minimality','actual_voice','session_or_controls','technical_pass','blind_listener','app_rights','label_check'])
    return record,score

def main():
    registry=load(work/'reviewed.json')
    files=read(out/'AUDIO_FILE_REGISTRY.csv')
    byid={a['asset_id']:a for a in files}
    qc={a['asset_id']:a for a in read(out/'AUDIO_QC.csv')}
    originals=read(previous/'AUDIO_PAIR_MATRIX.csv')
    prior_edges={frozenset((e['asset_id_1'],e['asset_id_2'])):e['audio_match_id'] for e in originals}
    titles=defaultdict(set)
    with gzip.open(out/'indexes/commons_titles.tsv.gz','rt',encoding='utf8') as f:
        for line in f:
            code,page,title,word,credit=line.rstrip('\n').split('\t')
            if word:titles[code,word].add(title)
    live=load(out/'indexes/commons_items.json')
    previous_hits=load(previous/'evidence/commons_audio_discovery.json')['file_metadata']
    for title in set(previous_hits)|{t for t,p in live.items() if p['lookup']=='page_hit'}:
        titles[catalog_entry(title)].add(title)
    local=defaultdict(list)
    for a in files:local[catalog_entry(a['title'])].append(a)
    edges={}
    groups=[]
    gaps=[]
    outcomes=[]
    slr={r['candidate_id']:r for r in read(out/'indexes/slr_hits.csv')}
    for r in registry:
        code=langs[r['language']]
        ident=r['candidate_id']
        words,_=label_forms(r)
        names=[normalize(w) for w in words]
        item_lists=[local[code,w] for w in names]
        hits=[sorted(titles[code,w]) for w in names]
        same_spelling=len(set(names))!=len(names)
        usable=False
        group_ids=[]
        edge_ids=[]
        if not same_spelling:
            for i,j in combinations(range(len(names)),2):
                for a,b in product(item_lists[i],item_lists[j]):
                    voice=bool(a['speaker'] and a['speaker']==b['speaker'])
                    if not voice and a['uploader']!=b['uploader']:continue
                    key=frozenset([a['asset_id'],b['asset_id']])
                    mid=prior_edges.get(key,'EDGE-'+'-'.join(sorted(key)))
                    if mid not in edges:
                        ids=[a['asset_id'],b['asset_id']]
                        metrics=[qc[x] for x in ids]
                        edges[mid]=dict(audio_match_id=mid,track=r['track_kind'],candidate_ids=[],language=r['language'],
                            words=[words[i],words[j]],asset_ids=ids,credit_status='same_credited_speaker' if voice else 'uploader_only',
                            credit=a['speaker'] if voice else a['uploader'],dates=[a['record_date'],b['record_date']],
                            same_date=bool(a['record_date'] and a['record_date']==b['record_date']),session='unverified',
                            active_rms_delta_db=round(abs(float(metrics[0]['ref_active_dbfs'])-float(metrics[1]['ref_active_dbfs'])),3),
                            duration_delta_s=round(abs(float(metrics[0]['orig_seconds'])-float(metrics[1]['orig_seconds'])),4),
                            license=[a['license'],b['license']],verdicts=[],production_scored_ready=False)
                    e=edges[mid]
                    e['candidate_ids'].append(ident)
                    e['verdicts'].append(r['tier']+' '+r['minimality_status']+(' subset' if len(names)==3 else ''))
                    edge_ids.append(mid)
            for combination in product(*item_lists):
                if not media_allowed(combination,words):continue
                usable=True
                voices=[a['speaker'] for a in combination]
                matched=len(set(voices))==1
                ids=[a['asset_id'] for a in combination]
                gid=ident+'+'+'+'.join(ids)
                group_ids.append(gid)
                groups.append(dict(group_id=gid,candidate_id=ident,words=words,asset_ids=ids,credited_speakers=voices,
                    same_credited_speaker=matched,session_confirmed=False,linguistic_tier=r['tier'],
                    scope='within_credit' if matched else 'cross_credit',production_scored_ready=False))
        r['audio_match_ids']=sorted(set(edge_ids))
        r['media_group_ids']=group_ids
        r['local_assets_per_member']=[[a['asset_id'] for a in items] for items in item_lists]
        r['existing_audio_reuse_ready']=usable
        r['recording_ready'],r['production_scored_ready']=release(r,{})
        r['gate_reasons']=['project variety, sense, consent and standalone review pending','token, voice, session, technical and blind checks pending']
        if r['tier']!='V1':r['gate_reasons'].append('lexical or pronunciation gate')
        if not usable:r['gate_reasons'].append('incomplete credited human media or unresolved homograph')
        if code=='sl':status='region_unverified'
        elif same_spelling:status='sense_disambiguation_required'
        elif usable:status='credited_set_decoded'
        elif all(item_lists):status='author_only_or_unresolved'
        elif all(hits):status='all_titles_incomplete_decode'
        elif any(hits):status='partial_title_hit'
        else:status='no_title_in_snapshot'
        r['audio_status']=status
        r['gap_action']={'region_unverified':'Check local forms and district provenance before any local recording.',
          'sense_disambiguation_required':'Use separate meaning prompts. No repeated spelling list.',
          'credited_set_decoded':'Blind review first. Seek matched repetitions only after verifying defects or session needs.',
          'author_only_or_unresolved':'Resolve speaker credit or replace with matched tokens.',
          'all_titles_incomplete_decode':'Verify remaining rights, voice, and downloads before requesting a new session.',
          'partial_title_hit':'Seek missing member under same credit, then request a matched session if needed.',
          'no_title_in_snapshot':'No indexed hit. Validate the forms before requesting both.'}[status]
        if r['tier'] in ['F','X','U']:r['gap_action']='Hold outside the strict recording queue. '+r['decision_reason']
        gaps.append(dict(candidate_id=ident,language=r['language'],variety=r['variety'],tier=r['tier'],words=words,
                         status=status,missing_local=[w for w,items in zip(words,item_lists) if not items],next_action=r['gap_action']))
        lines=slr.get(ident)
        outcomes.append(dict(candidate_id=ident,commons=status,titles_per_member=hits,decoded=r['local_assets_per_member'],
            metadata_verified=[[t for t in lst if live.get(t,{}).get('lookup')=='page_hit'] for lst in hits],
            open_slr=lines['line_counts'] if lines and lines['status']=='transcript_only' else 'no regional index',
            academic='reference only' if set(r['phonology_evidence_ids'])&{'U73','JA','H6'} else 'no item-level clearance',
            independent_speaker_confirmation=False))
    assert set(prior_edges.values())<=set(edges)
    for orig in originals:
        e=edges[orig['audio_match_id']]
        assert set(e['words'])=={orig['word1'],orig['word2']},orig
    dump(out/'AUDIO_PAIR_MATRIX.csv',[edges[k] for k in sorted(edges)])
    dump(out/'AUDIO_GROUPS.csv',groups)
    dump(out/'AUDIO_SEARCH_OUTCOMES.csv',outcomes)
    dump(out/'RECORDING_GAP_MATRIX.csv',gaps)
    dump(out/'CANDIDATE_REGISTRY.csv',registry)
    (out/'CANDIDATE_REGISTRY.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False),encoding='utf8')
    dump(out/'NEW_CANDIDATES.csv',[r for r in registry if r['origin']=='discovery'])
    cross=[]
    source={r['original_id']:r for r in read(out/'indexes/source_rows.csv')}
    for r in registry:
        for key in r['source_model_ids']:
            cross.append(dict(**source[key],candidate_id=r['candidate_id'],tier=r['tier'],reason=r['decision_reason']))
    dump(out/'ORIGINAL_ID_CROSSWALK.csv',cross)
    print('edges',len(edges),'groups',len(groups),'credited sets',Counter((r['track_kind'],r['tier']) for r in registry if r['existing_audio_reuse_ready']))
if __name__=='__main__':main()
