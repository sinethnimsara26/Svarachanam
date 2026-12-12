"""Generate human validation packets and hold proposed words behind explicit gates."""
from registry import *
from random import Random
from collections import defaultdict
base=out/'volunteer'
validation=base/'VALIDATION'
pending=base/'PENDING_VALIDATION'
for p in [validation,pending,base/'APPROVED']:p.mkdir(exist_ok=True,parents=True)
rows=load(out/'CANDIDATE_REGISTRY.json')
byid={r['candidate_id']:r for r in rows}
prior={r['candidate_id']:r for r in load(previous/'CANDIDATE_REGISTRY.json')}
prev=load(previous/'CANDIDATE_REGISTRY.json')
priority={
'Marathi':'124 127 141 129 123 131 132',
'Kannada':'044 045 070 054 055 047 062 065',
'Malayalam':'109 095 094 ML-N01 114 092 118 101 ML-N11 ML-N12',
'Indian Tamil':'028 036 013 037 005 017 021 034',
'Jaffna':'172','Batticaloa':''}
draft={
'Marathi':'शब्द पाहण्याआधी अर्थावरून तुम्ही कोणता शब्द वापराल ते सांगा. दोन्ही शब्द परिचित आहेत का? ते स्वतंत्रपणे बोलणे स्वाभाविक आहे का? बोलताना कुठे फरक ऐकू येतो? स्वर किंवा व्यंजनाची लांबी बदलते का? नेहमीच्या बोलण्यात आणि सावकाश वाचताना काय बदलते? खात्री नसल्यास तसे सांगा. स्थानिक पर्याय सुचवा.',
'Malayalam':'വാക്കുകൾ കാണുന്നതിനു മുമ്പ് ഈ അർത്ഥങ്ങൾക്ക് നിങ്ങൾ സാധാരണ ഉപയോഗിക്കുന്ന വാക്കുകൾ പറയുക. രണ്ടു വാക്കുകളും പരിചിതമാണോ? ഒറ്റയ്ക്ക് പറയുന്നത് സ്വാഭാവികമാണോ? ഉച്ചാരണത്തിൽ എവിടെയാണ് വ്യത്യാസം? സ്വരത്തിനോ വ്യഞ്ജനത്തിനോ നീളത്തിൽ മാറ്റമുണ്ടോ? സംസാരിക്കുമ്പോഴും ശ്രദ്ധിച്ച് വായിക്കുമ്പോഴും എന്താണ് മാറുന്നത്? ഉറപ്പില്ലെങ്കിൽ അങ്ങനെ പറയുക. നാട്ടിലെ മറ്റു രൂപങ്ങൾ നിർദേശിക്കുക.',
'Kannada':'ಪದಗಳನ್ನು ನೋಡುವ ಮೊದಲು ಈ ಅರ್ಥಗಳಿಗೆ ನೀವು ಬಳಸುವ ಪದಗಳನ್ನು ಹೇಳಿ. ಎರಡೂ ಪದಗಳು ಪರಿಚಿತವೇ? ಪ್ರತ್ಯೇಕವಾಗಿ ಹೇಳುವುದು ಸಹಜವೇ? ಉಚ್ಚಾರಣೆಯಲ್ಲಿ ಎಲ್ಲಿ ವ್ಯತ್ಯಾಸವಿದೆ? ಸ್ವರ ಅಥವಾ ವ್ಯಂಜನದ ಉದ್ದ ಬದಲಾಗುತ್ತದೆಯೇ? ಮಾತಿನಲ್ಲಿ ಮತ್ತು ಗಮನವಿಟ್ಟು ಓದುವಾಗ ಏನು ಬದಲಾಗುತ್ತದೆ? ಖಚಿತವಿಲ್ಲದಿದ್ದರೆ ತಿಳಿಸಿ. ಸ್ಥಳೀಯ ಪರ್ಯಾಯಗಳನ್ನು ಸೂಚಿಸಿ.',
'Indian Tamil':'சொற்களைப் பார்க்கும் முன் இந்தப் பொருள்களுக்கு நீங்கள் வழக்கமாகப் பயன்படுத்தும் சொற்களைச் சொல்லுங்கள். இரண்டும் பழக்கமானவையா? தனியாகச் சொல்வது இயல்பாக உள்ளதா? உச்சரிப்பில் எங்கே வேறுபாடு கேட்கிறது? உயிர் அல்லது மெய்யின் நீளம் மாறுகிறதா? வழக்கமான பேச்சிலும் கவனமாகப் படிக்கும்போதும் என்ன மாறுகிறது? உறுதியில்லை என்றால் தெரிவிக்கவும். உள்ளூர் மாற்றுச் சொற்களைப் பரிந்துரைக்கவும்.'}
instructions="""Please give a reviewer code, broad region, home variety and date. Participation is optional. Skip unfamiliar or uncomfortable items. No audio is requested here.

1. Have a partner read the meanings first, in your language. Suggest your own words before looking at the spelling. Record any different expression.
2. Read the words below in a natural voice. For each, note the meaning you know, familiarity, whether you would say it alone, and any local alternative. Mark uncertainty explicitly.
3. Compare everyday speech with careful reading. What sounds different? Does only one consonant change? Check vowel and consonant length, onset, ending, extra syllables and intonation. A same or uncertain answer is welcome. Suggest a more natural comparison if possible.

For identical spellings, elicit each meaning in a different sentence before asking for a separate word. Never repeat a spelling to force a contrast.
"""
(validation/'ENGLISH_MASTER.md').write_text(instructions,encoding='utf8')
mapping=[]
changes=[]
delta=[]
for track,order in priority.items():
    label=track.replace(' ','_').upper()
    sl=track in ('Jaffna','Batticaloa')
    lang='Sri Lankan Tamil' if sl else track
    existing=previous/'volunteer/VALIDATION'/((('SRI_LANKAN_TAMIL_'+label) if sl else label)+'_V1_VALIDATION.md')
    old_ids=set(re.findall(r'SV-NAS-\d+',existing.read_text(encoding='utf8')))
    pilot=[byid[k if k.startswith('ML') else 'SV-NAS-'+k] for k in order.split()]
    assert all(r['tier']=='V1' and r['language']==lang for r in pilot)
    prefix='# '+track+' · validation only\n\n'+instructions+'\n### Local instructions · draft awaiting native review\n\n'+draft['Indian Tamil' if sl else track]+'\n\n'
    allrows=[r for r in rows if r['language']==lang and r['variety']!='Colombo' and (not sl or r['variety']!='Jaffna' or track=='Jaffna')]
    actual={r['candidate_id'] for r in pilot}
    delta.append('## '+track+'\n\nEarlier worksheet IDs '+', '.join(sorted(old_ids))+'.\n\nAdd to short sheet '+(', '.join(sorted(actual-old_ids)) or 'none')+'. Move out of short sheet '+(', '.join(sorted(old_ids-actual)) or 'none')+'.\n')
    for name,items in [('FIRST_PASS',pilot),('EXPLORATORY',[r for r in allrows if r['tier']=='V2' and r['track_kind'].startswith('primary')]),
                       ('SECONDARY',[r for r in allrows if r['tier']=='V1' and r['track_kind'].startswith('secondary')][:6])]:
        if track=='Batticaloa' and name=='EXPLORATORY':
            items=[byid['SV-NAS-'+i] for i in ['172','167','163','155','154']]
        if not items:
            (validation/(label+'_'+name+'.md')).write_text('# '+track+'\n\nNo district-qualified items for this sheet. Use exploratory questions only.\n',encoding='utf8')
            continue
        text=prefix+'## Meaning prompts\n\n'
        reveal='\n## Word check · cover until after the first pass\n\n'
        for j,r in enumerate(items,1):
            words,_=label_forms(r)
            senses=[r['sense'+str(i+1)] or 'Please give your own meaning' for i in range(len(words))]
            text+=str(j)+'. '+' • '.join(senses)+'\n'
            reveal+=str(j)+'. **'+' / '.join(words)+'** · '+('BAT inquiry only, compare ' if track=='Batticaloa' else '')+r['candidate_id']+'\n\n'
            if name=='EXPLORATORY':
                question='Which expression do you actually use for each meaning here? Can either occur alone?'
                if words[0]==words[1]:question='In your own two sentences do the readings sound alike? Can each be said alone?'
                elif r['candidate_id']=='SV-NAS-130':question='How do the two words begin? Would you need to give a number?'
                elif r['target_position']=='final' or sl:question='How does each word end in local conversation and in careful reading?'
                elif r['quantity']=='geminate':question='Does either middle sound last longer? Does the ending change?'
                reveal+='   '+question+'\n\n'
            reveal+='   My meanings and familiarity ___ · Alone ___ · Differences and length ___ · Everyday / careful ___ · Local alternative or uncertainty ___\n\n'
        (validation/(label+'_'+name+'.md')).write_text(text+reveal,encoding='utf8')
    for r in allrows:
        changes.append([track,r['candidate_id'],r['prior_tier'],r['tier'],r['candidate_id'] in old_ids,r['candidate_id'] in actual,
            r['sense1'],r['sense2'],r['sense3'],r['decision_reason'],r['gap_action'],[prior.get(r['predecessor_id'],{}).get('sense'+str(i),'') for i in (1,2,3)],prior.get(r['predecessor_id'],{}).get('phonemic_forms',[]),r['phonemic_forms'] or r['inferred_forms']])
    # A ready-for-review recording or full title lead takes priority over recording another copy.
    proposed=[r for r in pilot if r['audio_status'] in ('partial_title_hit','no_title_in_snapshot','region_unverified','author_only_or_unresolved')]
    words=[]
    for r in proposed:
        if any(w in words for w in [r['word1'],r['word2']]):continue
        words.extend([r['word1'],r['word2']])
    if not words:continue
    seed=20261212
    rng=Random(seed)
    random_words=words.copy()
    def adjacent(seq):
        return any(abs(seq.index(a)-seq.index(b))==1 for a,b in zip(words[::2],words[1::2]))
    for _ in range(10000):
        rng.shuffle(random_words)
        if len(words)==2 or not adjacent(random_words):break
    assert len(words)==2 or not adjacent(random_words)
    for suffix,seq in [('ORDERED',words),('RANDOM',random_words)]:
        (pending/(label+'_'+suffix+'.txt')).write_text('\n'.join(seq)+'\n',encoding='utf8')
    for j,w in enumerate(words):
        r=next(r for r in proposed if w in [r['word1'],r['word2']])
        mapping.append([label,r['candidate_id'],w,r['sense1' if w==r['word1'] else 'sense2'],j+1,random_words.index(w)+1,seed,'impossible: one pair' if len(words)==2 else 'verified','PENDING_VALIDATION'])
save(base/'ITEM_MAP.csv',['variety','candidate_id','word','sense','ordered','random','seed','separation','status'],mapping)
save(base/'WORKSHEET_DELTA.csv',['variety','candidate_id','old_tier','new_tier','on_old_sheet','new_pilot','sense1','sense2','sense3','review','audio_action','prior_senses','prior_forms','current_forms'],changes)
(out/'VOLUNTEER_DELTA.md').write_text("""# Volunteer priorities

Outreach was reported already sent. Use FIRST_PASS for meaning and pronunciation checks. Batticaloa has an exploratory sheet only. Compare WORKSHEET_DELTA.csv for the full queue and use the recording gap matrix for acquisition. The separate secondary worksheets cover liquids. All local-language text is a draft.

The earlier pilot often stopped at ten items. Removing a row from the short sheet may reflect a narrower priority or a changed sense. The CSV gives every row's reason. Existing credited sets go to blind listening. Resolve full title leads before requesting new files. Proposed text files cover only the remaining pilot gaps. A one-pair permutation cannot avoid adjacency. Nothing is approved for recording.

"""+'\n'.join(delta),encoding='utf8')
(pending/'README.md').write_text('Proposals only. Confirm every form, sense, region, license and session need before use. Where no file appears, review existing audio or evidence first. One-pair adjacency is unavoidable.\n',encoding='utf8')
(base/'APPROVED/README.md').write_text('No documented project speaker sign-off or consent for these lists.\n',encoding='utf8')
(base/'RECORDING_GUIDE.md').write_text("""# After validation and consent

Use a quiet room with a fixed microphone distance and unchanged gain. Record all members in one session. Start with an uncoached baseline. Read one prompt at a time in natural speech and skip unfamiliar items. Use three independently shuffled passes as a pilot, take brief breaks, and retain mistakes as separately flagged takes. Record optional matched sentences as another condition. Preserve originals, session code, broad region, language background, style and take ID. Avoid manual clipping of consonants or transitions.

Have a second native listener transcribe shuffled anonymous tokens before revealing the key. Note place, quantity, any other differences and noise. Resolve disagreement with another listener or a fresh same-session recording. Keep disputed items out of scoring.
""",encoding='utf8')
(base/'CONSENT_AND_ATTRIBUTION.md').write_text("""# Voluntary participation

Explain the purpose, the intended audience and that a voice may be recognizable. Ask separately about storage, private analysis, playback, editing, redistribution and app inclusion. Record each yes or no, date, chosen public credit or pseudonym, contact route for withdrawal and any retention limit. Collect a broad region and language history only. No address or unnecessary personal data.

Offer private research only by default. If the participant wants open distribution, explain public reuse, attribution and the limits on retracting licensed copies. Let the participant choose terms after reading [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) or [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Obtain documented informed permission before acquisition and again for any additional use.
""",encoding='utf8')
print(len(mapping),'proposed words')

