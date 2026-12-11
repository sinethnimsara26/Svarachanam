"""Opt-in local integration check for the pinned replacement pilot."""
import hashlib
import json
from urllib.request import urlopen

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from test_browser_e2e import ROOT, WEB, chrome, find, local, restrict_test_requests, wait_for


def test_replacement_source_review(chrome, local):
    folder = WEB / 'qa/generated/replacement'
    if not (folder / 'inventory.json').is_file():
        pytest.skip('Generate the pinned local replacement assets first')
    base = local[0]
    url = base + 'qa/'
    pinned = json.loads((ROOT / 'docs/replacement-022-sources.json').read_text(encoding='utf-8'))
    with urlopen(url + 'generated/replacement/inventory.json', timeout=5) as reply:
        inventory = json.load(reply)
    assert inventory['license'] == pinned['license']
    assert inventory['speaker'] == pinned['speaker']
    for pair, expected in zip(inventory['pairs'], pinned['pairs'], strict=True):
        for token, source in zip(pair['tokens'], expected['tokens'], strict=True):
            assert token['pageid'] == source['pageid'] and token['word'] == source['word']
            for key, ext in [('original', '.ogg'), ('gain', '-gain.wav')]:
                entry = token[key]
                filename = f"{pair['id']}-{token['role']}{ext}"
                assert entry['file'] == filename
                with urlopen(url + 'generated/replacement/' + filename, timeout=5) as reply:
                    data = reply.read()
                assert hashlib.sha256(data).hexdigest() == entry['sha256']
                if key == 'original':
                    assert hashlib.sha1(data).hexdigest() == source['sha1']
    observer = chrome.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {'source': '''
        window.replacementStarts = [];
        window.replacementBuffers = [];
        const make = AudioContext.prototype.createGain;
        AudioContext.prototype.createGain = function() { return window.lastGain = make.call(this); };
        const nativeStart = AudioBufferSourceNode.prototype.start;
        AudioBufferSourceNode.prototype.start = function(...args) {
          if (this.context instanceof AudioContext) {
            const b = this.buffer;
            window.replacementStarts.push([b.numberOfChannels, b.duration, window.lastGain.gain.value]);
            window.replacementBuffers.push(b);
          }
          return nativeStart.apply(this, args);
        };
    '''})
    try:
        with restrict_test_requests(chrome, base) as denied:
            chrome.get(url)
            wait_for(chrome, lambda d: find(d, 'replacement-controls').is_displayed())
            for pair in inventory['pairs']:
                Select(find(chrome, 'replacement-pair')).select_by_value(pair['id'])
                for version in ('gain', 'original'):
                    Select(find(chrome, 'replacement-version')).select_by_value(version)
                    for token in pair['tokens']:
                        card = find(chrome, 'replacement-' + token['role'])
                        assert card.find_element(By.CSS_SELECTOR, '.word').text == token['word']
                        play = card.find_element(By.TAG_NAME, 'button')
                        assert play.accessible_name.startswith('Play ' + token['role'])
                        assert play.find_element(By.CSS_SELECTOR, 'svg use')
                        count = chrome.execute_script('return replacementStarts.length')
                        play.click()
                        wait_for(chrome, lambda d: d.execute_script('return replacementStarts.length') == count + 1)
                        channels, duration, level = chrome.execute_script('return replacementStarts.at(-1)')
                        assert channels == 1 and level == pytest.approx(.8)
                        assert duration == pytest.approx(token[version]['metrics']['duration_sec'], abs=.02)
                        find(chrome, 'replacement-stop').click()
                        assert 'stopped' in find(chrome, 'replacement-status').text
            assert chrome.execute_async_script('''
                const done = arguments[0];
                Promise.all(replacementBuffers.map(async (b, i) => {
                    const ctx = new OfflineAudioContext(2, b.length, b.sampleRate);
                    const source = ctx.createBufferSource(), gain = ctx.createGain();
                    source.buffer = b;
                    gain.gain.value = replacementStarts[i][2];
                    source.connect(gain).connect(ctx.destination);
                    source.start();
                    const rendered = await ctx.startRendering();
                    const left = rendered.getChannelData(0), right = rendered.getChannelData(1);
                    return left.some(x => x !== 0) && left.every((x, j) => x === right[j]);
                })).then(checks => done(checks.length === 8 && checks.every(Boolean)), () => done(false));
            ''')
            find(chrome, 'replacement-replay').click()
            wait_for(chrome, lambda d: d.execute_script('return replacementStarts.length') == 9)
            find(chrome, 'replacement-notes').send_keys('Evaluation placeholder')
            find(chrome, 'replacement-feedback').find_element(By.TAG_NAME, 'button').click()
            assert 'Saved' in find(chrome, 'replacement-saved').text
            expected_pair = inventory['pairs'][-1]
            key = ':'.join(['svarachanam-source-022', expected_pair['id'], 'original',
                            *(t['original']['sha256'] for t in expected_pair['tokens'])])
            assert chrome.execute_script('return !!localStorage.getItem(arguments[0])', key)
            Select(find(chrome, 'replacement-version')).select_by_value('gain')
            assert not find(chrome, 'replacement-notes').get_attribute('value')
            assert not denied
    finally:
        chrome.execute_cdp_cmd('Page.removeScriptToEvaluateOnNewDocument', observer)
