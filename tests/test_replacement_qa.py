"""Opt-in local integration check for the pinned replacement pilot."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import threading
from urllib.parse import urlsplit
from urllib.request import urlopen

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select

from test_browser_e2e import ROOT, WEB, FixtureHandler, chrome, find, local, restrict_test_requests, server, wait_for


def test_replacement_source_review(chrome, local):
    folder = WEB / 'qa/generated/replacement'
    if not (folder / 'inventory.json').is_file():
        pytest.skip('Generate the pinned local replacement assets first')
    base = os.environ.get('SVARACHANAM_REVIEW_URL', local[0])
    url = base + 'qa/'
    with urlopen(url, timeout=5) as reply:
        assert reply.headers['Cache-Control'] == 'no-cache'
    pinned = json.loads((ROOT / 'docs/replacement-022-sources.json').read_text(encoding='utf-8'))
    with urlopen(url + 'generated/replacement/inventory.json', timeout=5) as reply:
        inventory = json.load(reply)
    assert inventory['license'] == pinned['license']
    assert inventory['speaker'] == pinned['speaker']
    with urlopen(url + 'generated/replacement/cleanup.json', timeout=5) as reply:
        cleanup = json.load(reply)
    checkpoints = json.loads((ROOT / 'docs/replacement-024-checkpoints.json').read_text(encoding='utf-8'))
    assert cleanup['binary_sha256'] == checkpoints['binary_sha256']
    with urlopen(url + 'generated/replacement/tail.json', timeout=5) as reply:
        tail = json.load(reply)['pairs'][0]
    tail_checkpoint = json.loads((ROOT/'docs/replacement-025-tail.json').read_text(encoding='utf-8'))['pairs'][0]
    for token, expected in zip(tail['tokens'], tail_checkpoint['tokens'], strict=True):
        assert token['sha256'] == expected['sha256'] and token['status'] == expected['status']
        for f, h in (('file','sha256'), ('residue_file','residue_sha256')):
            if f in token:
                with urlopen(url + 'generated/replacement/' + token[f], timeout=5) as reply:
                    assert hashlib.sha256(reply.read()).hexdigest() == token[h]
    for pair, checkpoint, old in zip(cleanup['pairs'], checkpoints['pairs'], inventory['pairs'], strict=True):
        assert pair['id'] == checkpoint['id'] == old['id']
        for token, recorded, source in zip(pair['tokens'], checkpoint['tokens'], old['tokens'], strict=True):
            assert token['gain_sha256'] == source['gain']['sha256']
            for version in ('dfn30', 'dfn45'):
                variant = token['variants'][version]
                assert variant['file'] == f"{pair['id']}-{source['role']}-{version}.wav"
                assert variant['sha256'] == recorded['variants'][version]['sha256']
                for item in (variant, variant['residue']):
                    with urlopen(url + 'generated/replacement/' + item['file'], timeout=5) as reply:
                        assert hashlib.sha256(reply.read()).hexdigest() == item['sha256']
                source[version] = variant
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
        const urls = new WeakMap();
        const origRead = Response.prototype.arrayBuffer;
        Response.prototype.arrayBuffer = async function() {
          const bytes = await origRead.call(this); urls.set(bytes, this.url); return bytes;
        };
        const origDecode = AudioContext.prototype.decodeAudioData;
        AudioContext.prototype.decodeAudioData = async function(bytes) {
          const url = urls.get(bytes), b = await origDecode.call(this, bytes);
          window.nextDecode = [url, b.numberOfChannels]; return b;
        };
        const make = AudioContext.prototype.createGain;
        AudioContext.prototype.createGain = function() { return window.lastGain = make.call(this); };
        const nativeStart = AudioBufferSourceNode.prototype.start;
        AudioBufferSourceNode.prototype.start = function(...args) {
          if (this.context instanceof AudioContext) {
            const b = this.buffer;
            window.replacementStarts.push([b.numberOfChannels, b.duration, window.lastGain.gain.value, window.nextDecode]);
            window.replacementBuffers.push(b);
          }
          return nativeStart.apply(this, args);
        };
    '''})
    try:
        with restrict_test_requests(chrome, base) as denied:
            chrome.get(url+'replacements.html')
            wait_for(chrome, lambda d: find(d, 'replacement-pair').is_enabled())
            assert Select(find(chrome, 'replacement-pair')).first_selected_option.get_attribute('value') == 'millet-class'
            assert find(chrome, 'replacement-version').get_property('value') == 'dfn45'
            assert not chrome.find_elements(By.ID, 'balance-check')
            assert not chrome.execute_script("return performance.getEntriesByType('resource').some(x=>/\\.(ogg|wav)$/.test(x.name))")
            play_buttons = chrome.find_elements(By.CSS_SELECTOR, '.sound-play')
            play_buttons[0].send_keys(Keys.ARROW_RIGHT)
            assert chrome.switch_to.active_element == play_buttons[1]
            check_layout(chrome)
            for pair in inventory['pairs']:
                Select(find(chrome, 'replacement-pair')).select_by_value(pair['id'])
                for version in ('gain', 'dfn30', 'dfn45', 'original'):
                    Select(find(chrome, 'replacement-version')).select_by_value(version)
                    for token in pair['tokens']:
                        card = find(chrome, 'replacement-' + token['role'])
                        assert card.find_element(By.CSS_SELECTOR, '.native-word').text == token['word']
                        play = card.find_element(By.TAG_NAME, 'button')
                        assert play.accessible_name.startswith('Play ' + token['role'])
                        assert play.find_element(By.CSS_SELECTOR, 'svg use')
                        count = chrome.execute_script('return replacementStarts.length')
                        play.click()
                        wait_for(chrome, lambda d: d.execute_script('return replacementStarts.length') == count + 1)
                        channels, duration, level, decoded = chrome.execute_script('return replacementStarts.at(-1)')
                        assert decoded == [url + 'generated/replacement/' + token[version]['file'], 2 if version == 'original' else 1]
                        assert channels == 1 and level == pytest.approx(.8)
                        assert duration == pytest.approx(token[version]['metrics'].get('duration_s', token['gain']['metrics']['duration_sec']), abs=.02)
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
                    const dfn45 = replacementStarts[i][3][0].endsWith('-dfn45.wav');
                    return left.some(x => x !== 0) && left.every((x, j) => x === right[j]) &&
                       (!dfn45 || Math.abs(left.at(-1)) < .0001);
                })).then(checks => done(checks.length === 16 && checks.every(Boolean)), () => done(false));
            ''')
            find(chrome, 'replacement-replay').click()
            wait_for(chrome, lambda d: d.execute_script('return replacementStarts.length') == 17)
            find(chrome, 'replacement-details').find_element(By.TAG_NAME, 'summary').click()
            find(chrome, 'replacement-notes').send_keys('Evaluation placeholder')
            find(chrome, 'replacement-feedback').find_element(By.TAG_NAME, 'button').click()
            assert 'Saved' in find(chrome, 'replacement-saved').text
            expected_pair = inventory['pairs'][-1]
            key = ':'.join(['svarachanam-source-022', expected_pair['id'], 'original',
                            *(t['original']['sha256'] for t in expected_pair['tokens'])])
            assert chrome.execute_script('return !!localStorage.getItem(arguments[0])', key)
            Select(find(chrome, 'replacement-version')).select_by_value('gain')
            assert not find(chrome, 'replacement-notes').get_attribute('value')
            chrome.get(url + 'replacements.html#replacement')
            chrome.refresh()
            wait_for(chrome, lambda d: find(d, 'replacement-pair').is_enabled())
            assert find(chrome, 'replacement-ordinary').find_element(By.CLASS_NAME, 'native-word').text == 'தினை'
            find(chrome, 'replacement-ordinary').find_element(By.TAG_NAME, 'button').click()
            wait_for(chrome, lambda d: 'Finished தினை · Cleaned 45 dB (matched)' in find(d, 'replacement-status').text)
            Select(find(chrome, 'replacement-pair')).select_by_value('fruit-calculate')
            Select(find(chrome, 'replacement-version')).select_by_value('original')
            assert find(chrome, 'replacement-notes').get_attribute('value') == 'Evaluation placeholder'
            select = lambda: Select(find(chrome, 'replacement-version'))
            assert not next(o for o in select().options if o.get_attribute('value') == 'tail').is_enabled()
            Select(find(chrome, 'replacement-pair')).select_by_value('millet-class')
            select().select_by_value('tail')
            assert 'Retroflex unchanged' in find(chrome,'replacement-status').text
            for token, label in zip(tail['tokens'], ['Tail repair','45 dB unchanged (review)'], strict=True):
                play = find(chrome, 'replacement-' + token['role']).find_element(By.TAG_NAME,'button')
                play.click()
                wait_for(chrome, lambda d: label in find(d,'replacement-status').text and 'Finished' in find(d,'replacement-status').text)
                assert chrome.execute_script('return replacementStarts.at(-1)[3][0]').endswith('/'+token['file'])
            assert chrome.execute_async_script('''
                const done = arguments[0];
                Promise.all(replacementBuffers.slice(-2).map(async b => {
                    const ctx = new OfflineAudioContext(2, b.length, b.sampleRate);
                    const src = ctx.createBufferSource(), gain = ctx.createGain();
                    src.buffer = b; gain.gain.value = .8;
                    src.connect(gain).connect(ctx.destination); src.start();
                    const a = await ctx.startRendering(), x = a.getChannelData(0), y = a.getChannelData(1);
                    return b.numberOfChannels === 1 && x.some(v => v !== 0) && x.every((v,i) => v === y[i]) && Math.abs(x.at(-1)) < .0001;
                })).then(a => done(a.length === 2 && a.every(Boolean)), () => done(false));
            ''')
            find(chrome, 'replacement-replay').click()
            wait_for(chrome, lambda d: 'Playing' in find(d,'replacement-status').text)
            find(chrome, 'replacement-stop').click()
            assert 'stopped' in find(chrome,'replacement-status').text
            assert not denied
            assert not [entry for entry in chrome.get_log('browser') if entry['level'] == 'SEVERE']
    finally:
        chrome.execute_cdp_cmd('Page.removeScriptToEvaluateOnNewDocument', observer)


def check_layout(chrome):
    screenshots = os.environ.get('SVARACHANAM_SCREENSHOTS')
    if screenshots:
        Path(screenshots).mkdir(parents=True, exist_ok=True)
    try:
        for width, height in [(1366, 650), (1600, 780), (1920, 1080), (390, 844)]:
            chrome.execute_cdp_cmd('Emulation.setDeviceMetricsOverride',
                                   dict(width=width, height=height, mobile=False, deviceScaleFactor=1))
            metrics = chrome.execute_script('''
                const play = [...document.querySelectorAll('.sound-play')];
                const items = [...play, ...document.querySelectorAll('.review-options select')];
                return [document.documentElement.scrollWidth, innerWidth,
                    items.every(e => e.getBoundingClientRect().bottom <= innerHeight && e.getBoundingClientRect().top >= 0),
                    Math.min(...items.map(e => e.getBoundingClientRect().height)),
                    Math.min(...play.map(e => e.querySelector('svg').getBoundingClientRect().width))];
            ''')
            assert metrics[0] <= metrics[1] and metrics[3] >= 56 and metrics[4] >= 32
            if width >= 1366:
                assert metrics[2]
            if screenshots and width in (390, 1366, 1600, 1920):
                chrome.save_screenshot(str(Path(screenshots) / f'qa-023-{width}x{height}.png'))
        chrome.execute_cdp_cmd('Emulation.setDeviceMetricsOverride',
                               dict(width=1366, height=650, mobile=False, deviceScaleFactor=1))
        for zoom in (1.25, 1.5):
            assert chrome.execute_script('''
                document.documentElement.style.zoom = arguments[0];
                const b = document.querySelectorAll('.sound-play');
                return document.documentElement.scrollWidth <= innerWidth && b.length === 2 &&
                  [...b].every(e => e.getBoundingClientRect().right <= innerWidth && e.offsetHeight >= 56);
            ''', zoom)
    finally:
        chrome.execute_script("document.documentElement.style.zoom = ''; window.scrollTo(0,0)")
        chrome.execute_cdp_cmd('Emulation.clearDeviceMetricsOverride', {})


def test_cached_upgrade_and_recovery(chrome):
    from time import sleep

    history = {name: {p: subprocess.check_output(['git', 'show', sha + ':web/qa/' + p], cwd=ROOT)
                      for p in ('index.html','qa.js')}
               for name, sha in [('019','d860f4c'), ('022','ed0dcd6')]}

    class UpgradeHandler(FixtureHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            stage, fault = self.server.stage, self.server.fault
            if stage in history and path in ('/qa/replacements.html', '/qa/qa.js'):
                js = path.endswith('.js')
                data = history[stage]['qa.js' if js else 'index.html']
                self.send_response(200)
                self.send_header('Content-Type','text/javascript' if js else 'text/html; charset=utf-8')
                self.send_header('Cache-Control','max-age=3600' if js else 'no-cache')
                self.end_headers()
                self.wfile.write(data)
                return
            inventory = path.endswith('/replacement/inventory.json')
            audio = path.endswith('/millet-class-ordinary-dfn45.wav')
            if path.endswith('/replacement/cleanup.json') and fault == 'missing cleanup':
                self.send_error(404)
                return
            if (inventory and fault == 'missing inventory') or (audio and fault == 'missing audio'):
                self.send_error(404)
                return
            if (inventory and fault == 'invalid') or (audio and fault == 'corrupt'):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{}')
                return
            if inventory and fault == 'timeout':
                sleep(7)
                return
            if audio and fault == 'slow audio':
                sleep(.8)
            try:
                super().do_GET()
            except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
                pass  # Browser cancelled a deliberately delayed loopback response.

    if not (WEB / 'qa/generated/replacement/inventory.json').is_file():
        pytest.skip('Generate pinned replacement assets first')
    with server.ThreadingHTTPServer(('127.0.0.1', 0), UpgradeHandler) as httpd:
        httpd.invalid_pack, httpd.stage, httpd.fault = False, '019', None
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{httpd.server_port}/'
        url = base + 'qa/'
        try:
            with restrict_test_requests(chrome, base) as denied:
                chrome.get(url+'replacements.html')
                wait_for(chrome, lambda d: find(d,'lab').is_displayed())
                httpd.stage = '022'
                chrome.get(url+'replacements.html')
                wait_for(chrome, lambda d: find(d,'lab').is_displayed())
                assert 'Loading local replacement recordings' in find(chrome,'replacement-load').text
                assert not find(chrome,'replacement-controls').is_displayed()
                assert chrome.execute_script("return performance.getEntriesByType('resource').find(x=>x.name.endsWith('/qa.js')).transferSize") == 0
                httpd.stage = '023'
                chrome.get(url+'replacements.html#replacement')
                chrome.refresh()
                ready = lambda d: find(d,'replacement-pair').is_enabled()
                wait_for(chrome, ready)
                assert not chrome.find_elements(By.ID, 'lab')
                wait = lambda text: wait_for(chrome, lambda d: text in find(d,'replacement-status').text)
                ordinary = lambda: find(chrome, 'replacement-ordinary').find_element(By.TAG_NAME,'button')
                click_retry = lambda: find(chrome, 'replacement-retry').find_element(By.TAG_NAME,'button').click()
                ordinary().click()
                wait('Finished தினை · Cleaned 45 dB (matched)')
                chrome.refresh()
                wait_for(chrome, ready)
                ordinary().click()
                wait('Finished தினை · Cleaned 45 dB (matched)')
                for fault in ('missing inventory', 'invalid', 'timeout'):
                    httpd.fault = fault
                    chrome.refresh()
                    wait('Recordings unavailable')
                    assert not ordinary().is_enabled() and not chrome.find_elements(By.ID,'lab')
                    if fault == 'invalid':
                        chrome.get(url+'advanced.html')
                        wait_for(chrome, lambda d: 'invalid' in find(d,'replacement-diagnostic').text)
                        chrome.get(url+'replacements.html#replacement')
                        wait('Recordings unavailable')
                    httpd.fault = None
                    click_retry()
                    wait_for(chrome, ready)
                httpd.fault = 'missing cleanup'
                chrome.refresh()
                wait('Cleaned versions unavailable')
                assert find(chrome,'replacement-version').get_property('value') == 'gain'
                assert not Select(find(chrome,'replacement-version')).options[-1].is_enabled()
                httpd.fault = None
                click_retry()
                wait_for(chrome, ready)
                assert find(chrome,'replacement-version').get_property('value') == 'dfn45'
                for fault in ('missing audio','corrupt'):
                    httpd.fault = fault
                    ordinary().click()
                    wait('Could not play தினை · Cleaned 45 dB (matched)')
                httpd.fault = 'slow audio'
                ordinary().click()
                wait('Preparing')
                Select(find(chrome,'replacement-pair')).select_by_value('fruit-calculate')
                wait('Choose a word')
                sleep(1)
                assert find(chrome,'replacement-status').text == 'Choose a word to play.'
                httpd.fault = 'corrupt'
                Select(find(chrome,'replacement-pair')).select_by_value('millet-class')
                ordinary().click()
                wait('Could not play தினை · Cleaned 45 dB (matched)')
                httpd.fault = None
                click_retry()
                wait('Finished தினை · Cleaned 45 dB (matched)')
                chrome.get(base)
                chrome.get(url + '#balance-check')
                wait_for(chrome, lambda d: d.current_url.endswith('advanced.html#balance-check'))
                assert not denied
        finally:
            httpd.shutdown()
            thread.join()
