import json

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from test_browser_e2e import WEB, chrome, find, local, wait_for  # noqa: F401


def test_expanded_nasal_review(chrome, local):
    folder=WEB/'qa/generated/nasal-027'
    words=WEB/'qa/generated/nasal-028/inventory.json'
    if not (folder/'inventory.json').is_file() or not words.is_file():
        pytest.skip('Stage Goal #027 archive and Goal #028 word inventory before testing')
    new=json.loads((folder/'inventory.json').read_bytes())['pairs']
    old=json.loads((WEB/'qa/generated/nasal-026/inventory.json').read_bytes())['pairs']
    url=local[0]+'qa/'
    chrome.get(url)
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled() or 'unavailable' in find(d,'batch-status').text)
    assert find(chrome,'batch-pair').is_enabled(),find(chrome,'batch-status').text
    chrome.execute_script('localStorage.clear()')
    chrome.refresh()
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    pairs=json.loads(words.read_bytes())['pairs']
    assert all(p['group']=='word-candidate' for p in pairs)
    assert {p['processing'] for p in pairs}=={'dfn3-45','gain-only-speech-guard','retained-gain-only'}
    previous=next(p for p in old if p['id']=='mr-index-atomic')
    word_pair=next(p for p in pairs if p['id']==previous['id'])
    assert all(a['assets']['preferred']['sha256']!=b['assets']['preferred']['sha256'] for a,b in zip(previous['tokens'],word_pair['tokens'],strict=True))
    assert len(Select(find(chrome,'batch-pair')).options)==len(pairs)
    for i,pair in enumerate(pairs):
        if i: find(chrome,'batch-next').click()
        for t in pair['tokens']:
            card=find(chrome,'batch-'+t['role']); word=card.find_element(By.CLASS_NAME,'word')
            assert word.text==t['deva']
            if pair['id']=='mr-index-atomic':
                assert 'Final vowel present; quality uncertain' in card.text
                assert card.text.count(t['native'])==1
            card.find_element(By.TAG_NAME,'button').click()
            wait_for(chrome,lambda d:find(d,'batch-status').text.startswith('Finished '))
    changed_index=pairs.index(word_pair)
    Select(find(chrome,'batch-pair')).select_by_index(changed_index)
    find(chrome,'batch-accept').click()
    assert f'1/{len(pairs)} reviewed' in find(chrome,'batch-count').text
    chrome.get(url+'?batch=026')
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    assert '0/2 reviewed' in find(chrome,'batch-count').text
    chrome.get(url)
    wait_for(chrome,lambda d:f'1/{len(pairs)} reviewed' in find(d,'batch-count').text)
    assert all('Elicited syllables' not in option.text for option in Select(find(chrome,'batch-pair')).options)
    chrome.get(url+'?batch=027-all')
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    assert len(Select(find(chrome,'batch-pair')).options)==len(new)+len(old)
    assert '0/21 reviewed' in find(chrome,'batch-count').text
    chrome.get(url)
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    for w,h in [(1366,650),(390,844)]:
        chrome.execute_cdp_cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
        assert chrome.execute_script('return document.documentElement.scrollWidth <= innerWidth')
        if w>500:
            assert chrome.execute_script("return document.querySelector('#batch-feedback').getBoundingClientRect().bottom <= innerHeight")
    chrome.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride',{})
    assert not [e for e in chrome.get_log('browser') if e['level']=='SEVERE']
    chrome.execute_script('localStorage.clear()')
