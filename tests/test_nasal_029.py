import json
import hashlib

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from test_browser_e2e import WEB, chrome, find, local, wait_for  # noqa: F401


def test_new_marathi_familiarization(chrome, local):
    root=WEB/'qa/generated/nasal-029'
    if not (root/'inventory.json').exists():
        pytest.skip('Stage the #029 word examples before browser tests')
    manifest=json.loads((root/'inventory.json').read_bytes()); pairs=manifest['pairs']
    assert len({t['native'] for p in pairs for t in p['tokens']})==2*len(pairs)
    assert all(p['purpose']=='familiarization' for p in pairs)
    url=local[0]+'qa/';chrome.get(url+'?batch=029')
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled() or 'unavailable' in find(d,'batch-status').text)
    assert find(chrome,'batch-pair').is_enabled(),find(chrome,'batch-status').text
    chrome.execute_script('localStorage.clear()');chrome.refresh()
    wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    assert len(Select(find(chrome,'batch-pair')).options)==len(pairs)
    assert f'{2*len(pairs)} new recordings' in find(chrome,'batch-scope').text
    for row,p in enumerate(pairs):
        if row:find(chrome,'batch-next').click()
        assert 'not minimal' in find(chrome,'batch-status').text
        for t in p['tokens']:
            a=t['assets']['preferred']
            assert hashlib.sha256((root/'media'/a['file']).read_bytes()).hexdigest()==a['sha256']
            card=find(chrome,'batch-'+t['role']); word=card.find_element(By.CLASS_NAME,'word')
            assert word.text==t['native']
            assert card.text.count(t['native'])==1
            card.find_element(By.TAG_NAME,'button').click()
            wait_for(chrome,lambda d:find(d,'batch-status').text.startswith('Finished '))
    find(chrome,'batch-accept').click()
    assert find(chrome,'batch-count').text.startswith('1/')
    chrome.get(url);wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    assert len(Select(find(chrome,'batch-pair')).options)==3 and find(chrome,'batch-count').text.startswith('0/')
    chrome.get(url+'?batch=029');wait_for(chrome,lambda d:find(d,'batch-pair').is_enabled())
    assert find(chrome,'batch-count').text.startswith('1/')
    for w,h in ((1366,650),(390,844)):
        chrome.execute_cdp_cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
        assert chrome.execute_script('return document.documentElement.scrollWidth <= innerWidth')
        if w>500: assert chrome.execute_script("return document.querySelector('#batch-feedback').getBoundingClientRect().bottom <= innerHeight")
    chrome.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride',{})
    assert not [e for e in chrome.get_log('browser') if e['level']=='SEVERE']
    chrome.execute_script('localStorage.clear()')
