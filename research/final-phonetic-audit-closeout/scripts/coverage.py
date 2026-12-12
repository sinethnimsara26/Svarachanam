from report import *
from urllib.parse import quote
codes={'Malayalam':'mal','Kannada':'kan','Indian Tamil':'tam','Marathi':'mar'}
key=lambda forms:tuple(sorted(normalize(w) for w in forms))
mapped=defaultdict(list)
for r in R:mapped[codes.get(r['language']),key(label_forms(r)[0])].append(ids(r))
queue=read(out/'indexes/discovery_queue.csv')
yield_counts=Counter()
pending=[]
for q in queue:
    match=mapped[q['code'],key(q['forms'].split(' / '))]
    source=('both' if q['all_recorded']=='True' else 'lexical') if q['all_lexical']=='True' else 'audio'
    state='registry' if match else 'unreviewed'
    yield_counts[q['code'],q['track'],source,state]+=1
    pending.append(dict(**q,pass_kind=source,mapped_ids=match,state=state))
dump(out/'DISCOVERY_LOG.csv',pending)
save(out/'MALAYALAM_SEARCH_COVERAGE.csv',['language','track','pass','state','groups'],[list(k)+[n] for k,n in sorted(yield_counts.items()) if k[0]=='mal'])
bins=Counter((r['contrast_family'],r['quantity'],r['target_position'],r['vowel_context'],r['tier']) for r in nasal(ml(R)))
md('MALAYALAM_EXPANSION_REPORT',"""# Malayalam expansion

All 41 inherited records were checked. Nasal V1 rose from 10 to 20. Nine of the final 20 are discoveries. The lexical pass generates single written substitutions and reverses the lookup over Commons titles. The two passes overlap. Neither equal spelling frames nor filename credits establish a spoken contrast. Datuk, English–Malayalam, Ekkurup and Wiktionary coverage and digests are in indexes/lexical_coverage.json. Wikimedia reached the end of pagination at 65,672 page IDs and 50,807 parsed forms. These are category counts. The Wikimedia 50K project reports uploads within the broader language collection and its entries cannot be added independently.

Khan reports initial dental, medial singleton alveolar and retroflex, and all three in medial geminates. The last distribution alone cannot establish a minimal triplet. The UCLA series differ in onsets or vowels. No strict nasal triplet was established here. ML-N01 എന്നുക / എണ്ണുക gives an inferred dental–retroflex geminate comparison for saying and counting, with separately dated credited recordings. Dental–alveolar lexical evidence is thinner. The now-expanded inventory still excludes automatic promotion of homographs, mixed vowel frames and disputed independent readings.

The open queue preserves unscreened leads. Prioritize shared filename credits with lexeme support, then unrepresented position and quantity bins. Prefix matches in transcript corpora are context leads. They require file and voice confirmation.

"""+table(['Place','Quantity','Position','Vowel','Tier','Records'],[list(k)+[n] for k,n in sorted(bins.items())]))
sources={
'H3':('Khan 2021, p. 3 table 3','https://www.reed.edu/linguistics/khan/assets/Khan%202021%20Palatalization%20and%20velarization%20in%20Malayalam%20nasals%20-%20a%20preliminary%20acoustic%20study%20of%20the%20dental-alveolar%20contrast.pdf'),
'U73':('UCLA 1973, rows 8–10, 13–15','https://archive.phonetics.ucla.edu/Language/MAL/mal_word-list_1973_01.html'),
'U79':('UCLA 1979, rows 30 and 35','https://archive.phonetics.ucla.edu/Language/MAL/mal_sounds_1979_01.html'),
'JA':('Jaffna lesson and vowel table','https://www.funetics.com/topic/j3'),
'SL':('TaLK corpus, reference only','https://github.com/LTG-UoJ/TaLK-Corpus-Public'),
'TS':('Schiffman, Tamil phonology','https://ccat.sas.upenn.edu/plc/tamilweb/book/chapter1/node13.html'),
'KN':('Kannada JIPA, methods and inventory','https://doi.org/10.1017/S0025100323000221'),
'AL':('Alar exact entries','https://alar.ink/'),
'D':('Datuk headwords','https://olam.in/p/open/datuk'),
'E':('Olam translation index','https://olam.in/p/open/enml'),
'MW':('Marathi workbook, printed p.120 exercise 9','https://rmvs.marathi.gov.in/wp-content/uploads/2022/02/MayMarathi-5-Work-Book_Final-02-02-21.pdf#page=121'),
'TR':('Transliteral Marathi headwords','https://www.transliteral.org/'),
'CO':('Sri Lankan Tamil child assessment','https://www.researchgate.net/publication/310488057_Developing_and_Validating_a_Speech_Phonology_Assessment_in_Sri_Lankan_Tamil_for_Young_Children'),
'MR':('Marathi contextual evidence','https://www.internationalphoneticassociation.org/icphs-proceedings/ICPhS1999/papers/p14_2065.pdf'),
'CV':('Common Voice access documentation','https://common-voice.github.io/common-voice-docs/en/datasets/')}
for p in ['H5','H6']:sources[p]=(f'Khan 2021, p. {p[1]}',sources['H3'][1])
for p in ['K','K-Malayalam','K-Marathi','K-Tamil']:sources[p]=('Kaikki Wiktionary extract, see checksums','https://kaikki.org/dictionary/')
for p in ['WT','WLive','PAN']:sources[p]=('Individual revision or headword in claim evidence','https://ta.wiktionary.org/' if p=='PAN' else 'https://en.wiktionary.org/')
for n in [63,64,65,79]:sources['SLR'+str(n)]=('Transcript index only',f'https://www.openslr.org/{n}/')
save(out/'SOURCE_REGISTRY.csv',['source_id','locator','url','access','limit'],[[k,*v,'2026-12-12','Documentary evidence. See exact row and limits in claim evidence or docket.'] for k,v in sorted(sources.items())])
print(yield_counts)

