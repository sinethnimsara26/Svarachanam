import json
import os
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from test_browser_e2e import WEB, chrome, find, local, wait_for  # noqa: F401


def test_nasal_review(chrome, local):
    inventory = WEB / 'qa/generated/nasal-026/inventory.json'
    if not inventory.exists():
        import pytest
        pytest.skip('Run prepare_nasal_batch.py to stage source audio')
    data = json.loads(inventory.read_text(encoding='utf8'))
    chrome.get(local[0]+'qa/?batch=026')
    chrome.execute_script('localStorage.clear()')
    chrome.refresh()
    wait_for(chrome, lambda d: find(d,'batch-pair').is_enabled() or 'unavailable' in find(d,'batch-status').text)
    assert find(chrome,'batch-pair').is_enabled(), (find(chrome,'batch-status').text, chrome.get_log('browser'))
    for i,pair in enumerate(data['pairs']):
        if i:
            find(chrome,'batch-next').click()
        for token in pair['tokens']:
            card = find(chrome,'batch-'+token['role'])
            assert card.find_element(By.CSS_SELECTOR,'.word').text == token['deva']
            assert card.find_element(By.CSS_SELECTOR,'.word').get_attribute('lang') == pair['lang']+'-Deva'
            card.find_element(By.TAG_NAME,'button').click()
            wait_for(chrome, lambda d: find(d,'batch-status').text.startswith('Finished '))
        if i == 0:
            find(chrome,'batch-accept').click()
        else:
            find(chrome,'batch-flag').click()
            find(chrome,'batch-note').send_keys('Test note')
            find(chrome,'batch-flag-form').find_element(By.TAG_NAME,'button').click()
    assert '2/2 reviewed · 1 flagged' == find(chrome,'batch-count').text
    chrome.refresh()
    wait_for(chrome,lambda d:'2/2 reviewed' in find(d,'batch-count').text)
    left = find(chrome,'batch-dental').find_element(By.TAG_NAME,'button')
    left.send_keys(Keys.ARROW_RIGHT)
    right = find(chrome,'batch-retroflex').find_element(By.TAG_NAME,'button')
    assert chrome.switch_to.active_element == right
    right.send_keys(Keys.ENTER)
    wait_for(chrome, lambda d: find(d,'batch-stop').is_enabled())
    find(chrome,'batch-stop').click()
    assert 'Playback stopped.' == find(chrome,'batch-status').text
    find(chrome,'batch-replay').click()
    wait_for(chrome,lambda d:find(d,'batch-status').text.startswith('Finished '))
    folder = os.environ.get('SVARACHANAM_SCREENSHOTS')
    for w,h in [(1366,650),(1600,780),(1920,1080),(390,844)]:
        chrome.execute_cdp_cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
        assert chrome.execute_script('return document.documentElement.scrollWidth <= innerWidth'), (w,h)
        if w > 500:
            assert chrome.execute_script("return document.querySelector('#batch-feedback').getBoundingClientRect().bottom <= innerHeight")
        for zoom in [1.25,1.5]:
            assert chrome.execute_script('document.body.style.zoom=arguments[0];const ok=document.documentElement.scrollWidth<=innerWidth;document.body.style.zoom="";return ok',zoom)
        if folder:
            dest = Path(folder)
            dest.mkdir(exist_ok=True,parents=True)
            assert chrome.save_screenshot(str(dest/f'qa-026-{w}x{h}.png'))
    chrome.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride',{})
    assert not [e for e in chrome.get_log('browser') if e['level']=='SEVERE']
    chrome.execute_script('localStorage.clear()')
