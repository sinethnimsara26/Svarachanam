from registry import *
from collections import Counter,defaultdict
from itertools import groupby
from statistics import median
R=load(out/'CANDIDATE_REGISTRY.json')
O=load(previous/'CANDIDATE_REGISTRY.json')
B=[r for r in R if r['origin']!='discovery']
N=[r for r in R if r not in B]
A={a['asset_id']:a for a in read(out/'AUDIO_FILE_REGISTRY.csv')}
M=read(out/'AUDIO_PAIR_MATRIX.csv')
G=read(out/'AUDIO_GROUPS.csv')
Q=read(out/'AUDIO_QC.csv')
D={r['candidate_id']:r for r in R}
def words(r):return ' / '.join(label_forms(r)[0])
def md(f,t):(out/(f+'.md')).write_text(t+'\n',encoding='utf8')
def table(headers,rows):
    return '\n'.join([' | '.join(headers),' | '.join(['---']*len(headers))]+[' | '.join(str(v).replace('|','/').replace('\n',' ') or '—' for v in row) for row in rows])+'\n'
def v(rs):return [r for r in rs if r['tier']=='V1']
def ready(rs):return [r for r in rs if r['existing_audio_reuse_ready']]
def ids(r):return r['candidate_id']
def track(r):return r['track_kind'].split('_')[0]
def ml(rs):return [r for r in rs if r['language']=='Malayalam']
def nasal(rs):return [r for r in rs if track(r)=='primary']
def count(rs,k):return dict(sorted(Counter(r[k] for r in rs).items()))
def cred(rs):return {A[i]['speaker'] for r in rs for i in sum(r['local_assets_per_member'],[]) if A[i]['speaker']}
def shared(r):return any(g['candidate_id']==ids(r) and g['scope']=='within_credit' for g in G)
def oldgroup(r):return any(g['candidate_id']==ids(r) and all(i.startswith('AUD-') and i[4:].isdigit() and int(i[4:])<=66 for i in json.loads(g['asset_ids'])) for g in G)
C=dict(old=len(O),oldV=len(v(O)),V=len(v(R)),records=len(R),new=len(N),newV=len(v(N)),assets=len(A),edges=len(M),groups=len(G),credited_people_labels=sorted(cred(R)),confirmed_sessions=0,confirmed_voices=0,production=0,definitions='Records are sense/variety sets. Edges are unordered shared-credit or uploader file pairs. Groups are complete explicit-credit file combinations. V counts V1 only.')
diff=[]
for tag,rs in [('previous',O),('corrected',B),('expanded',R)]:
    C[tag]={}
    for t in ['primary','secondary']:
        subset=[r for r in rs if track(r)==t]
        C[tag][t]=dict(tiers=count(subset,'tier'),review_flag=count([r for r in subset if (r['existing_audio_reuse_ready'] if rs!=B else oldgroup(r))],'tier'),minimality=count(subset,'minimality_status'))
    for r in rs:
        diff.append((tag,track(r),r['language'],r['variety'],r['contrast_family'],r['quantity'],r['tier'],r['existing_audio_reuse_ready'] if rs!=B else oldgroup(r),r['recording_ready'],r['production_scored_ready']))
save(out/'OLD_VS_NEW_COUNTS.csv','stage track language variety contrast quantity tier review recording production records'.split(),[list(k)+[n] for k,n in sorted(Counter(diff).items(),key=str)])
(out/'COUNTS.json').write_text(json.dumps(C,indent=2,ensure_ascii=False),encoding='utf8')
def vector(rs):return '/'.join(str(count(rs,'tier').get(k,0)) for k in ['V1','V2','F','X','U'])
langs=[]
for t,l in sorted(set((track(r),r['language']) for r in R)):
    a,b,c,d=[[r for r in rs if track(r)==t and r['language']==l] for rs in [O,B,R,N]]
    langs.append([t,l,vector(a),vector(b),vector(c),sum(r['minimality_status']=='documented_strict' for r in v(d)),len(v(d)),len(ready(v(c))),sum(map(shared,v(c))),len(cred(v(c)))])
stages=[]
for rs in [O,B,R]:
    matched=ready(rs) if rs!=B else list(filter(oldgroup,rs))
    stages.append([len(rs),len(nasal(rs)),len(v(nasal(rs))),len(v(rs))-len(v(nasal(rs))),len(v(nasal(ml(rs)))),vector(nasal(matched)),vector([r for r in matched if track(r)=='secondary']),len(matched),len(v(matched))])
cor=[['Gemini A / both A','83 / 17','83 / 17','83 / 17','83 / 17','Historical join only'],['Source IDs',328,328,328,328,'No new model votes']]
for i,k in enumerate(['Records','Nasal','Nasal V1','Secondary V1','Malayalam nasal V1','Nasal media flags','Secondary media flags','All media flags','V1 media flags']):
    x,y,z=[s[i] for s in stages]
    cor.append([k,x,x,y,z,'Five splits, evidence holds and full-member rule, then discoveries and assets'])
def edges(items):return '/'.join(str(sum(e['track'].startswith(k) for e in items)) for k in ['primary','secondary'])
cor.extend([['Originals',66,66,66,len(A),'Unique decoded originals'],['Edges nasal/secondary','28/9','27/10','27/10',edges(M),'AM-028 secondary'],['All edges',37,37,37,len(M),'Unordered file pairs'],['Recording / scoring','0/0','0/0','0/0','0/0','No human clearance']])
picks=sorted(ready(R),key=lambda r:(r['tier']!='V1',not shared(r),r['language']!='Malayalam',ids(r)))
priority=table(['Set','Forms','Senses','Tier','Within credit','Files by member'],[[ids(r),words(r),' / '.join(filter(None,[r['sense1'],r['sense2'],r['sense3']])),r['tier'],shared(r),r['local_assets_per_member']] for r in picks])
md('EXISTING_AUDIO_PRIORITY',"""# Listen before commissioning

Start with V1 within-credit contrasts. Compare each anonymous token alone, then paired. Repeat with the gain copy. Check whether guesses follow duration, room, clipping, level or voice. Cross-credit trials test plausibility only. Keep F as demonstrations of differences and V2 as questions. File titles cannot resolve homographs. The file registry supplies original links and terms. Join AUDIO_QC by asset_id for both versions. AUDIO_SEARCH_OUTCOMES covers every partial hit.
 
"""+priority)
gaps=Counter((track(r),r['audio_status']) for r in v(R))
pilot=read(out/'volunteer/ITEM_MAP.csv')
md('FINAL_CLOSEOUT_REPORT',f"""# Partial research closeout · 12 December 2026

The arithmetic is resolved. Malayalam was undersampled. Its restricted place distribution also matters. Nasal V1 rose from {stages[0][4]} to {stages[1][4]} after correction and {stages[2][4]} after discovery. The {len(N)} additions include {len(v(N))} V1 sets across both tracks. There are {len(A)-66} additional distinct decoded originals and {len(M)-37} additional shared-credit or shared-uploader comparisons. Neither native identity nor a matching session has been independently established for any set. **Production and recording approval remain zero.**

## 1 · Corrections

Vectors always read V1 / V2 / F / X / U. Corrected freezes the 66 originals and includes sense splits. The first column reflects registry totals where narrative was incomplete.

"""+table(['Unit','Reported','Rebuilt','Corrected','Expanded','Reason'],cor)+"""
## 2 · Lexical inventory

All V1 require native review. Added columns count documented and total new V1 respectively. Their difference is inferred. Full requires all members credited, within requires at least one common credit. Labels counts distinct credited names on any V1 member, including partial sets. Regional rows and quantities are in OLD_VS_NEW_COUNTS.csv. Treat Tamil Nadu, Karavali and other regional labels as sampling hypotheses unless supported directly. Jaffna evidence cannot fill Batticaloa.

"""+table(['Track','Language','Old','Corrected','Final','Added direct','Added V1','Full','Within','Labels'],langs)+f"""
## 3 · Recordings

{len(G)} complete file combinations include mixed voices. {len(picks)} records have one or more combinations. See [all complete sets](EXISTING_AUDIO_PRIORITY.md), [partial sets](AUDIO_SEARCH_OUTCOMES.csv), [rights and speaker credits](AUDIO_FILE_REGISTRY.csv), [technical checks](AUDIO_QC.csv) and [edge audit](CLOSEOUT_DOCKET.md). Use the offline board for unscored review only.

## 4 · Acquisition

"""+table(['Track','Commons outcome','V1 records'],[list(k)+[n] for k,n in sorted(gaps.items())])+f"""
Review credited sets before replacing anything. Check remaining titles and sentence leads before commissioning gaps. The narrow draft covers {len(pilot)} words for {len(set(x['candidate_id'] for x in pilot))} pilot sets, pending sign-off. [Exact missing words and next steps](RECORDING_GAP_MATRIX.csv).

## 5 · Open decisions

"""+table(['Reviewer','Question','Consequence'],[['Regional speakers','Can each sense be produced naturally alone and in context, with matched length and endings?','Reject reading or separate by register'],['Phonetician','Do unidentified tokens contrast only at target? Check place, vowel, release and optional loss.','Separate near pairs and mergers'],['Listener panel','Are answers recoverable from voice, duration, gain, noise or clicks?','Replace confounded files'],['Curator','Verify actual speaker, origin, rights chain and session.','Hold scoring and public use'],['Researcher','Finish indexed leads and rate-limited acquisitions in CHECKPOINT.md.','Counts are lower bounds on leads, not language totals']])+"""
Next decision: run a blinded feasibility review of Malayalam and recovered Tamil sets before selecting a scored mode. No current evidence supports generalization to unseen words or voices.
""")
audit=load(out/'indexes/source_audit.json')
def detail(e):
    rr=[D[x] for x in json.loads(e['candidate_ids'])]
    return [e['audio_match_id'],' / '.join(json.loads(e['words'])),e['credit'],e['credit_status'],e['same_date'],' · '.join(ids(r)+' '+r['tier']+' '+r['decision_reason'] for r in rr)]
def stats(k):
    a=[float(q[k]) for q in Q if q[k]!='']
    return [k,round(min(a),3),round(median(a),3),round(max(a),3)]
md('CLOSEOUT_DOCKET',"""# Audit docket

## C01 · Agreement

83 Gemini A rows = 17 paired with GPT A + 18 with B + 2 with C + 46 without a mapped GPT row. This historical join measures co-grading under the earlier grouping. Agreement about intended meaning or phonetics requires separate evidence. 200 singletons + 64 doubles give 264 predecessor records for 328 IDs. Five splits retain individual claims. The two display exceptions concern UCLA annotation and a Colombo qualifier. The 91 repeated rejection records have no conflicting fields. Compact Gemini matches words and grades but drops detail. See indexes/source_audit.json and ORIGINAL_ID_CROSSWALK.csv.

## C02–C04 · Match reconstruction

AM-028 is ಹುಲಿ / ಹುಳಿ, Kannada secondary. 27 nasal + 10 secondary equals 37. 28 common explicit credits + 9 uploader matches partition those same edges differently. 66 files can occur on multiple edges. Triplet subsets count once per unordered file pair. A shared uploader cannot establish voice. Use the individual decisions below even where both titles exist. AM-021/022 differ in onset, 023/024 in ending, 025 in vowel and length, 026/027 in ending with no guaranteed place difference. AM-019/020 require a natural independent reading and final release. AM-017/018 require explicit citation-final consonants.

"""+table(['Edge','Words','Credit','Basis','Same date','Decision per linked record'],map(detail,M))+"""
## C05 · Malayalam nasal claims

Only full, distinct, explicitly credited members clear the local review flag. Partial triple edges do not. Flags allow unscored inspection including F. This table traces every predecessor Malayalam nasal flag.

"""+table(['ID','Words','Old tier','Tier','Old files suffice','Now','Use'],[[ids(r),words(r),r['prior_tier'],r['tier'],oldgroup(r),r['existing_audio_reuse_ready'],r['decision_reason']] for r in nasal(ml(B)) if r['prior_media_flag']])+"""
## C06–C08 · Identity and geography

Booradleyp is author/uploader evidence only. Retain as unmatched. See artist, speaker, recorder and uploader separately, including Info-farmer. Equal dates still allow changes of microphone and room. Six Sriveenkat originals were recovered through project inventory and verified against Commons hashes. The old lookup missed பனி and omitted பல்லி and பள்ளி. The recovered பனி / பணி and பல்லி / பள்ளி span dates under the same credit. Missing exact titles do not invalidate alternate spellings or prove absence. Indian files cannot stand in for Sri Lankan speech. JA presents Jaffna examples with vowel detail. CO reports a Colombo concern in a child assessment. Neither supports uniform adult district rules. Batticaloa remains exploratory.

## C09 · Three-member sets

The old secondary total counted records including triples, not independent binary contrasts. Check for overlap, including SV-SEC-054 inside 055. Only a group spanning all members counts. Newly proposed triples remain hypotheses.

"""+table(['ID','Words','Prior','Current','Full','Reason'],[[ids(r),words(r),r['prior_tier'],r['tier'],r['existing_audio_reuse_ready'],r['decision_reason']] for r in R if r['word3'] and track(r)=='secondary'])+"""
## C10 · Signal audit

The old eight tests pass after relocating their input root. Their cardinality check cannot catch a track swap. SHA-1 checks remote source identity. SHA-256 covers originals, decoded streams and derivatives. RMS in dBFS is a level proxy, not calibrated loudness. Differences compare the 16 kHz reference to predecessor outputs where present.

"""+table(['Metric','Min','Median','Max'],[stats(k) for k in ['orig_seconds','orig_active_dbfs','review_active_dbfs','gain_db','delta_active_dbfs','delta_snr_proxy_db','orig_largest_jump','orig_clip_samples']])+"""
## C11–C12 · Naturalness and eligibility

A dictionary sense may be literary, bound, archaic, polysemous or dialect-specific. Elicit an example first without prompting place, then the same word alone. Compare citation and running speech. Hold final neutralization, schwa deletion, unstable length, mixed registers and opaque senses until independently resolved. Refer to native_questions and the volunteer delta. No reported outreach counts as consent. No user feedback or signal statistic substitutes for blind native judgments. Research remains partial and the production gate stays closed.
""")
md('CHANGELOG',table(['ID','Prior ID','Old','New','Basis','Decision'],[[ids(r),r['predecessor_id'],r['prior_tier'],r['tier'],r['basis'],r['decision_reason']] for r in R]))

