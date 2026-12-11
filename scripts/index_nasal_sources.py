"""Resumable Commons metadata-only sweep; intersections are leads, not labels."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import time
from unicodedata import normalize
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = 'https://commons.wikimedia.org/w/api.php?'
UA = 'Svarachanam/0.1 (https://github.com/sinethnimsara26/Svarachanam)'
LANG = {'kan': ('ನ','ಣ'), 'mar': ('न','ण'), 'mal': ('ന','ണ')}
CATS = {'kan':'Kannada_pronunciation','mar':'Lingua_Libre_pronunciation-mar','mal':'Lingua_Libre_pronunciation-mal'}


def query(cache, **args):
    url = API+urlencode({'format':'json','maxlag':5,**args})
    path = cache/(hashlib.sha256(url.encode()).hexdigest()+'.json')
    if path.exists(): return json.loads(path.read_bytes())
    for i in range(2):
        try:
            with urlopen(Request(url,headers={'User-Agent':UA}),timeout=12) as response:
                data = response.read(2_000_001)
            body = json.loads(data)
            if 'error' in body or len(data)>2_000_000: raise ValueError(str(body.get('error')))
            path.write_bytes(data)
            time.sleep(.3)
            return body
        except (OSError,ValueError):
            if i: raise
            time.sleep(3)


def sweep(cache, lang):
    pending=[CATS[lang]]; visited={}; entries={}; errors=[]
    while pending and len(visited)<32:
        cat=pending.pop(0)
        if cat in visited: continue
        visited[cat]=0
        cursor={}
        for _ in range(48):
            try:
                result=query(cache,action='query',list='categorymembers',cmtitle='Category:'+cat,cmtype='file|subcat',cmlimit=500,**cursor)
            except (OSError,ValueError) as error:
                errors.append([cat,str(error)]); break
            for e in result['query']['categorymembers']:
                if e['ns']==14: pending.append(e['title'].split(':',1)[1]); continue
                visited[cat]+=1; entries[e['pageid']]=e['title']
            cursor=result.get('continue',{})
            if not cursor: break
        else: errors.append([cat,'page cap'])
    parsed={}; non_ll={}; ambiguous=0
    for page,title in entries.items():
        m=re.fullmatch(r'File:LL-Q\d+ \('+lang+r'\)-(.+)-([^-]+)\.(?:wav|oga|ogg|flac)',title,re.I)
        if not m:
            ambiguous+=1
            index_title=re.fullmatch(r'File:Kn-([\u0c80-\u0cff]+)\.(?:wav|oga|ogg)',title,re.I) if lang=='kan' else None
            if index_title: non_ll.setdefault(normalize('NFC',index_title[1]),[]).append(page)
            continue
        who, word=m.groups(); word=normalize('NFC',word)
        if not word or not all(c.isalpha() or re.match(r'[\u0900-\u0d7f]',c) for c in word): continue
        parsed.setdefault((who,word),[]).append(page)
    pairs=[]; dental,retro=LANG[lang]
    for (who,word), pages in parsed.items():
        for m in re.finditer(dental+'(?:[्್്]'+dental+')?',word):
            other=word[:m.start()]+m[0].replace(dental,retro)+word[m.end():]
            if (who,other) in parsed:
                pairs.append({'speaker_title':who,'words':[word,other],'pages':[sorted(pages),sorted(parsed[who,other])],'geminate':len(m[0])>1})
    pairs.sort(key=lambda p:(not p['geminate'],sum(map(len,p['words'])),p['words'],p['speaker_title']))
    unowned=[]
    for word,pages in sorted(non_ll.items()):
        for m in re.finditer(dental+'(?:್'+dental+')?',word):
            other=word[:m.start()]+m[0].replace(dental,retro)+word[m.end():]
            if other in non_ll:
                unowned.append({'words':[word,other],'pages':[sorted(pages),sorted(non_ll[other])], 'speaker_status':'requires per-file metadata'})
    return dict(files=len(entries),categories=visited,unvisited=sorted(set(pending)-visited.keys()),errors=errors,parsed=sum(map(len,parsed.values())),unparsed_titles=ambiguous,pairs=pairs,non_ll_word_count=len(non_ll),non_ll_pairs=unowned)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('cache',type=Path)
    ns=parser.parse_args();ns.cache.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        result=dict(zip(LANG,pool.map(lambda lang:sweep(ns.cache,lang),LANG)))
    (ns.cache/'index.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print({k:(v['files'],v['parsed'],len(v['pairs']),v['errors']) for k,v in result.items()})
