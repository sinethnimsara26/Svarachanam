"""Combine independent title and transcript leads for the next lexical pass."""
from registry import *
from collections import Counter
queue=read(out/'DISCOVERY_LOG.csv')
reverse={(r['code'],tuple(sorted(r['forms'].split(' / ')))):r['shared_prefixes'] for r in read(out/'indexes/slr_reverse.csv')}
selected=[]
for r in queue:
    if r['state']!='unreviewed':continue
    prefixes=reverse.get((r['code'],tuple(sorted(r['forms'].split(' / ')))),'')
    credits=r['shared_filename_credit']
    if not prefixes and not credits:continue
    selected.append(dict(code=r['code'],track=r['track'],forms=r['forms'],quantity=r['written_quantity'],
        lexical=r['all_lexical'],title_credits=credits,sentence_id_prefixes=prefixes,
        page_ids=r['page_ids'],lexical_locators=r['lexical_lines'],state='unreviewed written match'))
selected.sort(key=lambda r:(r['code']!='mal',not (r['title_credits'] and r['sentence_id_prefixes']),r['lexical']!='True',not r['title_credits'],r['track'],r['forms']))
dump(out/'CORPUS_FOLLOWUP_QUEUE.csv',selected)
print(len(selected),Counter((r['code'],bool(r['title_credits']),bool(r['sentence_id_prefixes'])) for r in selected))
for r in selected[:6]:print(r['forms'],r['lexical'],r['title_credits'],r['sentence_id_prefixes'])

