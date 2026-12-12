"""Materialize review decisions. Retain each input as a distinct, inspectable claim."""
import csv,json,re,collections,hashlib,unicodedata
from pathlib import Path
from urllib.parse import quote
from discover import work,out,previous,save,normalize
from reconcile import read

def dump(path,rows,fields=None):
    fields=fields or list(rows[0])
    def cell(x):
        return json.dumps(x,ensure_ascii=False) if isinstance(x,(dict,list,bool)) else x
    save(path,fields,([cell(r[k]) for k in fields] for r in rows))

def load(p):return json.loads(p.read_text(encoding='utf8'))
def psv(name):return list(csv.DictReader((out/'evidence'/name).open(encoding='utf8'),delimiter='|'))

def label_forms(r):
    words=[r['word'+str(i)] for i in range(1,4) if r['word'+str(i)]]
    forms=[s.strip('/ ') for s in r['phonemic_forms']]
    if len(forms)==1:forms=[x.strip('/ ') for x in forms[0].split(' / ')]
    if len(forms)!=len(words) or not all(forms):forms=[]
    return words,forms

def reference_id(r):return ('N' if 'NAS' in r['candidate_id'] else 'S')+r['candidate_id'][-3:]

def frame(forms,primary,language):
    if not forms:return None
    pattern=r'n̪ː|n̪n̪|ɳː|ɳɳ|nn|nː|n̪|n|ɳ' if primary else r'l̪ː|l̪|lː|ll|ɭː|ɭɭ|ɭ|ɻ|l'
    choices=[]
    for form in forms:
        choices.append({(form[:m.start()],form[m.end():]):m[0] for m in re.finditer(pattern,form)})
    common=set.intersection(*(set(c) for c in choices))
    for key in sorted(common):
        targets=[c[key] for c in choices]
        long=[t in ['n̪n̪','ɳɳ','nn','ll','ɭɭ'] or 'ː' in t for t in targets]
        if len(set(long))>1 or len(set(targets))!=len(targets):continue
        labels=[]
        for t in targets:
            if primary and t[0]=='n' and language in ['Marathi','Kannada']:label='anterior?'
            elif t in ('nn','nː','n') and language=='Malayalam' and not key[1]:label='anterior?'
            else:label=t.replace('ː','').replace('nn','n').replace('ɳɳ','ɳ').replace('ll','l').replace('ɭɭ','ɭ')
            labels.append(label)
        return key,labels,'geminate' if long[0] else 'singleton'

def classify(r,proposal):
    if proposal=='X' or proposal=='F':return proposal
    if proposal=='V1' and r['minimality_status'] in ['documented_strict','supported_inference'] and all(x=='confirmed' for x in r['lex_status_per_member']) and all(r['lex_evidence_ids_per_member']) and r['phonology_evidence_ids']:return 'V1'
    return 'V2' if proposal in ('V1','V2') else 'U'

def build():
    old=load(previous/'CANDIDATE_REGISTRY.json')
    claims=load(work/'claims.json')
    senses=load(work/'senses.json')
    alar=load(work/'alar-matches.json')
    cached=load(previous/'evidence/wiktionary_lexical_audit.json')['entries']
    decisions={r['key']:r for r in psv('decisions.psv')}
    ml={r['id']:r for r in psv('malayalam.psv')}
    extras={r['id']:r for r in psv('extra.psv')}
    for k,row in extras.items():
        old.append(dict(candidate_id=k,track_kind='primary_nasal' if '-N' in k else 'secondary_lateral_approximant',
            language=row['language'],source_model_ids=[],source_original_grades={},tier='new',phonemic_forms=[],
            word1='',word2='',word3='',sense1='',sense2='',sense3='',existing_audio_reuse_ready=False))
    for k,row in ml.items():
        if k.isnumeric():continue
        old.append(dict(candidate_id='ML-'+k,track_kind='primary_nasal' if k[0]=='N' else 'secondary_lateral_approximant',
            language='Malayalam',source_model_ids=[],source_original_grades={},tier='new',phonemic_forms=[],
            word1='',word2='',word3='',sense1='',sense2='',sense3='',variety='Kerala',existing_audio_reuse_ready=False))
    # Child claims preserve distinct intended meanings even when the script pair agrees.
    splits={'KNN09':('061','thread/shelter'),'KNN06':('049','ripen/vision'),'KNN05':('048','dream/threshing floor'),
            'INN13':('030','palmyra/bamboo'),'KNL08':('040','strength/path')}
    for source,(num,meaning) in splits.items():
        parent=next(r for r in old if source in r['source_model_ids'])
        assert parent['candidate_id'].endswith(num)
        child=parent.copy()
        child['candidate_id']+='-B'
        child['source_model_ids']=[source]
        child['source_original_grades']={source:parent['source_original_grades'].pop(source)}
        child['split_parent']=parent['candidate_id']
        child['sense1'],child['sense2']=meaning.split('/')
        parent['source_model_ids'].remove(source)
        old.append(child)
    parent_senses={'N061':'musical passage/shelter','N049':'shine/divination','N048':'dream/particle','N030':'palmyra/branch','S040':'sacrifice/near'}
    evidence=[]
    registry=[]
    for r in old:
        ident=r['candidate_id']
        new=ident.startswith('ML-') or ident in extras
        base=r.get('split_parent',ident)
        key=('N' if 'NAS' in base else 'S')+base[-3:]
        lang=r['language']
        primary=r['track_kind']=='primary_nasal'
        short=lang.split()[-1]
        proposal=r['tier']
        historical=proposal
        words,forms=label_forms(r)
        definitions=[r['sense'+str(i)] for i in range(1,len(words)+1)]
        old_notes=r.get('minimality_reason','')
        basis={'Marathi':'MR','Kannada':'KN','Malayalam':'H3','Indian Tamil':'TS','Sri Lankan Tamil':'SL'}[lang]
        reason=''
        if (lang=='Malayalam' and (primary or new)) or ident in extras:
            item=extras[ident] if ident in extras else ml[ident[3:] if new else ident[-3:]]
            words=item['words'].split('/')
            forms=item['forms'].split('/') if item['forms'] else []
            definitions=item['senses'].split('/')
            proposal=item['tier']
            reason=item['reason']
            basis+=','+item['basis']
        elif key in decisions:
            item=decisions[key]
            proposal=item['tier']
            if item['senses']:definitions=item['senses'].split('/')
            reason=item['reason']
            basis+=','+item['basis']
            if key in parent_senses:
                if 'split_parent' in r:
                    definitions=[r['sense1'],r['sense2']]
                    reason='Separate GPT sense. Check '+definitions[0]+' versus '+definitions[1]+' independently of the other readings.'
                else:
                    definitions=parent_senses[key].split('/')
                    reason='Separate Gemini sense. Check '+definitions[0]+' versus '+definitions[1]+' independently of the other readings.'
                proposal='V2'
        elif lang=='Sri Lankan Tamil':
            proposal='F' if historical=='F' else ('V2' if historical in ('V1','V2') else 'U')
            reason='No direct district-level evidence for this reading. Elicit meanings and citation endings separately in Jaffna and Batticaloa.'
            if proposal=='F':reason='The written second syllables differ in vowel. Check local forms before any regional inference.'
        if not forms and r['source_model_ids']:
            raw=claims[r['source_model_ids'][0]]['raw']
            if isinstance(raw,dict) and raw.get('ipa1') and raw.get('ipa2'):
                forms=[raw['ipa1'],raw['ipa2']]
        if key=='S083':definitions=['force','strength']
        if key=='N172':forms=['manəm','maɳəm']
        if key=='S088':forms=['niːləm','niːɭəm']
        if key=='N149':words=['வானம்','வாணம்']
        if key=='N123':forms=['kaːnaː','kaːɳaː']
        if key=='N092':forms=['kɐnɐm','kɐɳɐm']
        if len(definitions)!=len(words):raise ValueError((ident,definitions,words))
        evs=[]
        statuses=[]
        for j,w in enumerate(words):
            refs=[]
            def add(source,locator,kind,note,url):
                rel='LE-'+ident+'-'+str(j+1)+'-'+str(len(refs)+1)
                refs.append(rel)
                evidence.append(dict(evidence_rel_id=rel,candidate_id=ident,member=j+1,word=w,source_id=source,
                    locator=locator,claim_type=kind,note=note,url=url,support_status='lead' if kind=='translation' else 'entry',evidence_kind='snapshot_lookup'))
            wk='https://en.wiktionary.org/wiki/'+quote(w)+'#'+short
            if ident in extras and 'WLive' in basis and w!='என்பது':
                add('WLive','Tamil definition and pronunciation','lexeme',definitions[j],wk)
            if ident=='KN-L01':
                add('AL','Kannada entry','headword','Village reading also occurs. Animal reading needs confirmation.','https://alar.ink/dictionary/kannada/english/'+quote(w))
            if ident.startswith('MR-L') and j==1:
                add('TR','Marathi entry','lexeme',definitions[j],'https://www.transliteral.org/dictionary/'+quote(w)+'/word')
            for source,n,exact,s in senses.get(normalize(w),[]):
                if source==short:
                    add('K-'+short,str(n),'lexeme',str(s[0])+' '+', '.join(s[1])[:95],wk)
                if source=='datuk':
                    add('D',str(n),'headword','Datuk headword and numbered sense. See selected line in basis.','https://olam.in/dictionary/malayalam/malayalam/'+quote(w))
                if source=='enml' and not any(t['source_id']=='E' and t['word']==w for t in evidence[-len(refs):] if refs):
                    add('E',str(n),'translation',s[:60],'https://olam.in/p/open/enml')
            if short=='Kannada':
                for aid,phone,gloss in alar.get(w,[]):
                    add('AL',aid,'headword',phone+' · '+(gloss[0][:65] if gloss else 'cross reference'),'https://alar.ink/dictionary/kannada/english/'+quote(w))
            sec=cached.get(w,{}).get('sections',{}).get(short,{})
            if sec.get('definitions') and not any(t['source_id']=='K-'+short for t in evidence[-len(refs):] if refs):
                add('WT',short+' entry','lexeme',' | '.join(sec['definitions'])[:95],wk)
            if key in ('N123','N129','N130','N131','N141'):
                add('MW','PDF 121, ex. 9','pair','Matched exercise and contexts','https://rmvs.marathi.gov.in/wp-content/uploads/2022/02/MayMarathi-5-Work-Book_Final-02-02-21.pdf#page=121')
            if short=='Marathi' and w in 'तान काना मण घण तन तण सन वण'.split():
                add('TR','Marathi headword','lexeme',definitions[j],'https://www.transliteral.org/dictionary/'+quote(w)+'/word')
            if key in ('N172','S088'):
                add('JA','opening comparison' if primary else 'vowel table','pair',definitions[j],'https://www.funetics.com/topic/j3')
            if key in ('N027','N166') and j==0:
                add('PAN','noun and translation','lexeme','palm fruit','https://ta.wiktionary.org/wiki/'+quote(w))
            if key in ('N087','N088','N090','N095','N096','N097','N099') and lang=='Malayalam':
                add('U73','8–10 or 13–15','comparison','Gloss limitations in row decision','https://archive.phonetics.ucla.edu/Language/MAL/mal_word-list_1973_01.html')
            evs.append(refs)
            statuses.append('confirmed' if refs and proposal=='V1' and definitions[j] else ('conditional' if refs and definitions[j] else 'unresolved'))
        if not reason:
            if proposal=='V1':
                reason='Verify '+definitions[0]+' and '+definitions[1]+' as independent citation forms with matched quantity. Check local retention and register.'
            else:
                reason='Check '+words[0]+' and '+words[1]+' independently. '+(r.get('native_questions') or old_notes or 'Obtain an exact sense and citation form.').__str__()[:230]
        if lang=='Sri Lankan Tamil':
            region='Jaffna' if key in ('N172','S088') else ('Colombo' if key=='N149' else 'Sri Lanka • district unresolved')
            if key not in ('N172','S088'):forms=[]
        elif key=='N068':region='Dharwad hypothesis'
        else:region={'Malayalam':'Kerala','Marathi':'Standard Maharashtra','Kannada':'Standard Karnataka','Indian Tamil':'Tamil Nadu'}[lang]
        match=frame(forms,primary,lang)
        labels=['?']*len(words)
        quantity='unresolved'
        position='unresolved'
        context=''
        if match:
            (left,right),labels,quantity=match
            position='medial' if left and right else ('final' if left else 'initial')
            context=left+'_'+right
        if proposal=='V1' and (not match or 'unresolved' in statuses):
            reason+=' Hold for '+('full segment alignment.' if not match else 'direct support for '+', '.join(w for w,s in zip(words,statuses) if s=='unresolved')+'.')
            proposal='V2'
        if proposal=='V1':
            minimal='documented_strict' if key in ('N095','N087','N172','S088') else 'supported_inference'
        else:minimal={'F':'near_minimal','V2':'conditional','X':'not_contrastive','U':'unresolved'}[proposal]
        if not match and primary and lang=='Malayalam':
            labels={'088':['n̪','n','ɳ'],'097':['n̪','n','ɳ'],'096':['n̪','ɳ'],'099':['n̪','n'],'090':['n','n̪'],'093':['ɳ','ɳ']}.get(ident[-3:],labels)
        symbols={'n̪':'न','n':'ऩ','ɳ':'ण','l':'ल','l̪':'ल','ɭ':'ळ','ɻ':'ऴ','anterior?':'N?','?':'?'}
        notation=[symbols.get(t,'?') for t in labels]
        if quantity=='geminate':notation=[t+'्'+t if '?' not in t else t+'ː' for t in notation]
        if position=='final':notation=[t+'्' if '?' not in t else t for t in notation]
        sources=list(dict.fromkeys(re.findall(r'WLive|U73|U79|H[356]|[A-Z]+',basis)))
        source_forms={'N172':['manəm','mɐɳəm'],'S088':['niːləm','nɨːɭəm'],'N087':['jen̪n̪ʌ','jeṇṇʌ']}.get(key,[])
        r2=dict(candidate_id=ident,predecessor_id='' if new else base,prior_tier=historical,prior_media_flag=r['existing_audio_reuse_ready'],
            origin='discovery' if new else ('sense_split' if 'split_parent' in r else 'inherited'),
            source_model_ids=r['source_model_ids'],source_original_grades=r['source_original_grades'],language=lang,variety=region,
            register='careful citation hypothesis',track_kind=r['track_kind'],contrast_family=' ~ '.join(labels),target_member_labels=labels,
            orthographic_aliases=r.get('orthographic_aliases',[]),phonemic_forms=forms if minimal=='documented_strict' else [],
            source_phonetic_forms=source_forms,inferred_forms=forms if minimal!='documented_strict' else [],
            ipa_evidence_kind='source plus broad analysis' if minimal=='documented_strict' else ('inferred broad' if forms else 'unresolved'),
            target_position=position,quantity=quantity,vowel_context=context,other_segment_comparison='shared broad frame '+context if match else 'see limits',
            lex_status_per_member=statuses,lex_evidence_ids_per_member=evs,phonology_evidence_ids=sources,basis=basis,
            minimality_status=minimal,minimality_reason=reason,dialect_evidence='direct lesson' if key in ('N172','S088') else 'unverified_region',
            practice_status='rare_or_specialist' if ident in ['ML-N02','ML-N03','ML-N04','ML-N13','ML-N14','SV-NAS-100','SV-NAS-141','SV-NAS-105','SV-NAS-081','SV-NAS-067'] else 'unknown',
            native_status='not_requested',native_questions=reason,learner_notation=notation,decision_reason=reason,
            last_checked='2026-12-12',reviewer_or_method='documentary comparison, no token judgement')
        for j in range(3):
            r2['word'+str(j+1)]=words[j] if j<len(words) else ''
            r2['sense'+str(j+1)]=definitions[j] if j<len(words) else ''
        r2['tier']=classify(r2,proposal)
        registry.append(r2)
    dump(out/'CLAIM_EVIDENCE.csv',evidence)
    (work/'reviewed.json').write_text(json.dumps(registry,indent=2,ensure_ascii=False),encoding='utf8')
    print(collections.Counter((r['language'],r['track_kind'][:3]) for r in registry if r['tier']=='V1'))
    print('holds',[(r['candidate_id'],r['word1']) for r in registry if ' Hold for ' in r['decision_reason']])
if __name__=='__main__':build()
