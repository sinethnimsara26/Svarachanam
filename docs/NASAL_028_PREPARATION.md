# Goal #028 preparation — word-only recovery

Prior sweep found one Kannada exact Lingua Libre match (already retained), one Marathi new lexical candidate and 18 elicited pairs. Malayalam sweep incomplete (24,000 files), seven geminate leads below. Do not rerun completed Marathi/Kannada category scans; use cached metadata. Malayalam n grapheme may represent dental or alveolar; Khan 2021 https://www.reed.edu/linguistics/khan/assets/Khan%202021%20Palatalization%20and%20velarization%20in%20Malayalam%20nasals%20-%20a%20preliminary%20acoustic%20study%20of%20the%20dental-alveolar%20contrast.pdf documents panni pig as dental and kanni month as alveolar, so do not classify kanni/kaṇṇi as dental–retroflex. Other leads require positive context evidence. Do not use alphabet series again. Explore Gujarati (validate exact dental realization, not merely phoneme inventory; https://eurphon.info/languages/html?lang_id=39), other documented languages and word-level corpora; selective utterance extraction only with rights and reliable boundaries. Word-level lexical evidence first, source search second. If insufficient actual minimal pairs, report shortfall and propose controlled native recording or clearly separate real-word nonminimal exemplars, not padding.

## Existing cached geminate leads (not confirmed dental pairs)
- BhagyaMohan: എന്ന / എണ്ണ — https://commons.wikimedia.org/?curid=175956667, https://commons.wikimedia.org/?curid=181897731
- Vis M: എന്ന / എണ്ണ — https://commons.wikimedia.org/?curid=130248563, https://commons.wikimedia.org/?curid=129009787
- BhagyaMohan: എന്ന് / എണ്ണ് — https://commons.wikimedia.org/?curid=175936324, https://commons.wikimedia.org/?curid=181897890
- Vis M: എന്ന് / എണ്ണ് — https://commons.wikimedia.org/?curid=132826838, https://commons.wikimedia.org/?curid=132830461
- Vis M: കന്നി / കണ്ണി — https://commons.wikimedia.org/?curid=129746931, https://commons.wikimedia.org/?curid=130147003
- BhagyaMohan: എന്നുക / എണ്ണുക — https://commons.wikimedia.org/?curid=182186977, https://commons.wikimedia.org/?curid=181898270
- BhagyaMohan: കന്നിമല / കണ്ണിമല — https://commons.wikimedia.org/?curid=183971597, https://commons.wikimedia.org/?curid=183971586

## Restoration evidence
DFN3-45 subjectively improved earlier Tamil breathing/air; #027 adeclick trial did not touch main Marathi outliers, no proven fix. Default generate DFN3 candidate, check impulse and edges, bounded declick trial, compare speech integrity, native gain and FFmpeg guard. Do not claim noise-free or blindly remove stop bursts. Existing policy is a specification, not implemented DSP. Current #027 JS patch only changes default queue; retained entries remain provisional.
