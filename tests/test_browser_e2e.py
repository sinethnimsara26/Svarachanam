from contextlib import contextmanager
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import threading

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select, WebDriverWait

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
spec = importlib.util.spec_from_file_location("review_server", ROOT / "scripts/serve-prototype.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


class FixtureHandler(server.PrototypeHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.server.invalid_pack and self.path == "/data/packs/tam-in-pilot.json":
            pack = json.loads((WEB / "data/packs/tam-in-pilot.json").read_text(encoding="utf8"))
            pack["categories"][0]["items"][0]["audio"]["normalizedPath"] = "../outside.wav"
            body = json.dumps(pack).encode("utf8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


@pytest.fixture(scope="module")
def local():
    if not (WEB / "wasm/svarachanam_wasm_bg.wasm").is_file():
        pytest.fail("Build the browser WASM with scripts/build-prototype.ps1 before running browser tests.")
    with server.ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler) as httpd:
        httpd.invalid_pack = False
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{httpd.server_port}/"
        try:
            yield url, httpd
        finally:
            httpd.shutdown()
            thread.join()


@pytest.fixture(scope="module")
def chrome():
    chromium = shutil.which("chromium") or shutil.which("google-chrome") or shutil.which("chrome")
    if not chromium:
        pytest.skip("Chromium/Chrome binary not available")
    options = Options()
    options.binary_location = chromium
    for argument in (
        "--headless=new", "--disable-dev-shm-usage", "--disable-gpu",
        "--no-proxy-server", "--mute-audio", "--window-size=1280,900",
        "--disable-background-networking", "--disable-extensions",
        "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
    ):
        options.add_argument(argument)
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        options.add_argument("--no-sandbox")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL", "performance": "ALL"})
    driver_path = shutil.which("chromedriver")
    driver = webdriver.Chrome(options=options, service=Service(driver_path) if driver_path else Service())
    try:
        yield driver
    finally:
        driver.quit()


def find(driver, name):
    return driver.find_element(By.ID, name)


def wait_for(driver, condition):
    return WebDriverWait(driver, 12, poll_frequency=0.1).until(condition)


def go(driver, local):
    driver.get(os.environ.get("SVARACHANAM_REVIEW_URL", local[0]))
    wait_for(driver, lambda d: "Sound library" in find(d, "activity").text)


def choose(driver, mode):
    driver.find_element(By.CSS_SELECTOR, f"[data-mode='{mode}']").click()


def wait_finished(driver):
    wait_for(driver, lambda d: find(d, "audio-status").text == "Recording finished.")


def test_library_plays_sample_and_every_pilot_recording(chrome, local):
    go(chrome, local)
    for category, words in enumerate((("பனி", "பணி", "மணம்"), ("பல்லி", "பள்ளி", "நீலம்"))):
        Select(find(chrome, "category")).select_by_index(category)
        for recording, word in enumerate(words):
            Select(find(chrome, "recording")).select_by_index(recording)
            assert find(chrome, "item-orthography").text == word
            find(chrome, "play-normalized").click()
            wait_finished(chrome)
    chrome.find_element(By.TAG_NAME, "summary").click()
    assert "Native Tamil auditory review pending" in find(chrome, "activity").text
    assert "CC BY-SA 4.0" in find(chrome, "activity").text
    Select(find(chrome, "pack")).select_by_index(1)
    wait_for(chrome, lambda d: find(d, "item-orthography").text == "அரசு")
    assert not chrome.find_element(By.CSS_SELECTOR, "[data-mode='blind']").is_enabled()
    for name in ("Play original", "Play normalized", "Replay"):
        chrome.find_element(By.XPATH, f"//button[contains(., '{name}')]").click()
        wait_finished(chrome)
    resources = chrome.execute_script("return performance.getEntriesByType('resource').map(entry => entry.name)")
    assert any(name.endswith("_bg.wasm") for name in resources)
    assert all(name.startswith("http://127.0.0.1:") for name in resources)
    assert not [entry for entry in chrome.get_log("browser") if entry["level"] == "SEVERE"]


def test_comparison_pairs_keyboard_and_playback_interruption(chrome, local):
    go(chrome, local)
    chrome.execute_script("""
      const NativeAudio = window.Audio;
      window.reviewPlayers = [];
      window.Audio = function (...args) {
        const player = new NativeAudio(...args);
        window.reviewPlayers.push(player);
        return player;
      };
    """)
    library = chrome.find_element(By.CSS_SELECTOR, "[data-mode='library']")
    library.send_keys(Keys.ARROW_RIGHT)
    focused = chrome.switch_to.active_element
    assert focused.get_attribute("data-mode") == "compare"
    focused.send_keys(Keys.ENTER)
    assert "பனி" in find(chrome, "activity").text and "பணி" in find(chrome, "activity").text
    assert "மணம்" not in find(chrome, "activity").text
    find(chrome, "compare-0").click()
    wait_for(chrome, lambda d: "Playing" in find(d, "audio-status").text)
    find(chrome, "compare-1").click()
    assert chrome.execute_script("return window.reviewPlayers[0].paused")
    wait_finished(chrome)
    Select(find(chrome, "contrast")).select_by_index(1)
    assert "பல்லி" in find(chrome, "activity").text and "பள்ளி" in find(chrome, "activity").text
    assert "நீலம்" not in find(chrome, "activity").text
    find(chrome, "compare-0").click()
    wait_for(chrome, lambda d: "Playing" in find(d, "audio-status").text)
    find(chrome, "compare-0").send_keys(Keys.ESCAPE)
    assert find(chrome, "audio-status").text == "Playback stopped."
    find(chrome, "compare-1").click()
    choose(chrome, "blind")
    assert find(chrome, "audio-status").text == ""
    assert not find(chrome, "choice-0").is_enabled()
    assert chrome.execute_script("return window.reviewPlayers.every(player => player.paused)")


def test_loudness_paths_cache_and_gain(chrome, local):
    """Observe media routing and gain for the reported N pair on the live preview."""
    chrome.execute_cdp_cmd("Network.enable", {})
    network = {}
    try:
        for cache_disabled in (True, False):
            chrome.execute_cdp_cmd("Network.setCacheDisabled", {"cacheDisabled": cache_disabled})
            go(chrome, local)
            chrome.get_log("performance")
            chrome.execute_script("""
                window.audioAudit = [];
                window.auditGraphs = 0;
                for (const key of ['AudioContext', 'webkitAudioContext']) {
                  if (window[key]) window[key] = new Proxy(window[key], {
                    construct(target, args) { ++window.auditGraphs; return new target(...args); }
                  });
                }
                const NativeAudio = window.Audio;
                window.Audio = function (...args) {
                  const player = new NativeAudio(...args);
                  player.addEventListener('playing', () => window.audioAudit.push({
                    url: player.currentSrc, volume: player.volume, rate: player.playbackRate,
                    muted: player.muted, duration: player.duration,
                  }));
                  return player;
                };
            """)
            if cache_disabled:
                find(chrome, "play-normalized").click()
                wait_finished(chrome)
                chrome.find_element(By.XPATH, "//button[contains(., 'Play original')]").click()
                wait_finished(chrome)
            choose(chrome, "compare")
            for side in (0, 1):
                find(chrome, f"compare-{side}").click()
                wait_finished(chrome)
            if cache_disabled:
                choose(chrome, "blind")
                find(chrome, "blind-play").click()
                wait_finished(chrome)
            assert chrome.execute_script("return window.auditGraphs") == 0
            observed = chrome.execute_script("return window.audioAudit")
            names = [entry["url"].rsplit("/", 1)[1] for entry in observed]
            warm_expected = ["tam-001-normalized.wav", "tam-002-normalized.wav"]
            if cache_disabled:
                assert names[:-1] == ["tam-001-normalized.wav", "tam-001-original.wav", *warm_expected]
                assert names[-1] in warm_expected
            else:
                assert names == warm_expected
            assert all(entry["volume"] == 0.8 and entry["rate"] == 1 and not entry["muted"]
                       for entry in observed)
            responses = []
            for entry in chrome.get_log("performance"):
                message = json.loads(entry["message"])["message"]
                if message["method"] != "Network.responseReceived":
                    continue
                response = message["params"]["response"]
                if response["url"].endswith(".wav"):
                    responses.append({
                        "url": response["url"], "status": response["status"],
                        "disk_cache": response.get("fromDiskCache", False),
                        "service_worker": response.get("fromServiceWorker", False),
                    })
            assert not any(response["service_worker"] for response in responses)
            if cache_disabled:
                assert set(names) <= {response["url"].rsplit("/", 1)[1] for response in responses
                                      if response["status"] in (200, 206)}
                assert not any(response["disk_cache"] for response in responses)
            network["cold" if cache_disabled else "cache_enabled"] = {
                "playing": observed, "responses": responses,
            }
        print(json.dumps(network))
    finally:
        chrome.execute_cdp_cmd("Network.setCacheDisabled", {"cacheDisabled": False})


def test_blind_requires_hearing_and_excludes_answer_text_until_submission(chrome, local):
    go(chrome, local)
    choose(chrome, "blind")
    find(chrome, "blind-play").click()
    assert not find(chrome, "choice-0").is_enabled()
    find(chrome, "blind-stop").click()
    assert not find(chrome, "choice-0").is_enabled()
    find(chrome, "blind-play").click()
    wait_finished(chrome)
    tree = chrome.execute_cdp_cmd("Accessibility.getFullAXTree", {})
    visible = chrome.find_element(By.TAG_NAME, "body").get_attribute("outerHTML")
    for term in ("பனி", "பணி", "tam-001", "tam-002", "Expected label:"):
        assert term not in visible
        assert term not in json.dumps(tree, ensure_ascii=False)
    assert not chrome.find_elements(By.TAG_NAME, "audio")
    first_audio = [entry for entry in chrome.execute_script(
        "return performance.getEntriesByType('resource').map(entry => entry.name)") if entry.endswith(".wav")][-1]
    find(chrome, "choice-0").click()
    assert "Expected label:" in find(chrome, "reveal").text
    assert "பனி" in find(chrome, "reveal").text or "பணி" in find(chrome, "reveal").text
    find(chrome, "blind-next").click()
    assert not find(chrome, "choice-0").is_enabled()
    assert not find(chrome, "reveal").is_displayed()
    find(chrome, "blind-play").click()
    wait_finished(chrome)
    new_audio = [entry for entry in chrome.execute_script(
        "return performance.getEntriesByType('resource').map(entry => entry.name)") if entry.endswith(".wav")][-1]
    assert new_audio != first_audio


def test_invalid_manifest_is_rejected_by_rust(chrome, local):
    url, httpd = local
    httpd.invalid_pack = True
    try:
        chrome.get(url)
        status = wait_for(chrome, lambda d: d.find_element(By.CSS_SELECTOR, "[role='alert']"))
        assert "did not pass Rust validation" in status.text
        assert "/audio/normalizedPath" in status.text
        assert not chrome.find_elements(By.ID, "play-normalized")
    finally:
        httpd.invalid_pack = False


def test_wasm_and_audio_failures_are_reported(chrome, local):
    chrome.execute_cdp_cmd("Network.enable", {})
    chrome.execute_cdp_cmd("Network.setBlockedURLs", {"urls": ["*_bg.wasm"]})
    try:
        chrome.get(local[0])
        status = wait_for(chrome, lambda d: d.find_element(By.CSS_SELECTOR, "[role='alert']"))
        assert "Rust practice engine could not start" in status.text
        assert not find(chrome, "workspace").is_displayed()
    finally:
        chrome.execute_cdp_cmd("Network.setBlockedURLs", {"urls": []})
    go(chrome, local)
    chrome.execute_cdp_cmd("Network.setBlockedURLs", {"urls": ["*.wav"]})
    try:
        find(chrome, "play-normalized").click()
        wait_for(chrome, lambda d: "Audio could not play" in find(d, "audio-status").text)
    finally:
        chrome.execute_cdp_cmd("Network.setBlockedURLs", {"urls": []})


def test_default_launch_dispatches_actual_loopback_url(monkeypatch):
    opened = []
    ports = []
    monkeypatch.setattr(sys, "argv", ["serve-prototype.py", "--port", "0"])
    monkeypatch.setattr(server.webbrowser, "open", lambda url: opened.append(url) or True)
    monkeypatch.setattr(server.PrototypeServer, "serve_forever", lambda host: ports.append(host.server_port))
    server.main()
    assert ports[0] > 0
    assert opened == [f"http://127.0.0.1:{ports[0]}/"]


def test_mobile_desktop_tv_layout_branding_and_single_dark_theme(chrome, local):
    go(chrome, local)
    chrome.execute_script("""
      localStorage.setItem('svarachanam-theme', 'light');
      localStorage.setItem('svarachanam-large', 'true');
    """)
    go(chrome, local)
    screenshots = os.environ.get("SVARACHANAM_SCREENSHOTS")

    def metrics(width, height):
        chrome.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                               {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False})

    def check(minimum=56):
        result = chrome.execute_script("""
          const style = getComputedStyle;
          const root = document.documentElement;
          const visible = [...document.querySelectorAll('button, select')].filter(e => e.getClientRects().length);
          const luminance = value => value.match(/[0-9.]+/g).slice(0, 3).map(c => Number(c) / 255)
            .map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
            .reduce((out, c, i) => out + c * [0.2126, 0.7152, 0.0722][i], 0);
          const ratio = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
          const nodes = [...visible, ...document.querySelectorAll('aside label, .guide, .ipa, .sinhala, .subtitle, option')];
          const background = node => {
            while (style(node).backgroundColor === 'rgba(0, 0, 0, 0)') node = node.parentElement;
            return luminance(style(node).backgroundColor);
          };
          const canvas = document.createElement('canvas').getContext('2d');
          const clippedSelects = [...document.querySelectorAll('select')]
            .filter(select => select.getClientRects().length && select.selectedOptions.length)
            .filter(select => {
              const { fontWeight, fontSize, fontFamily, paddingLeft, paddingRight } = style(select);
              canvas.font = [fontWeight, fontSize, fontFamily].join(' ');
              const available = select.clientWidth - parseFloat(paddingLeft) - parseFloat(paddingRight) - 18;
              return canvas.measureText(select.selectedOptions[0].text).width > available;
            }).map(select => select.id);
          return {
            width: innerWidth, scrollWidth: root.scrollWidth,
            minHeight: Math.min(...visible.map(e => e.getBoundingClientRect().height)),
            minContrast: Math.min(...nodes.map(e => ratio(luminance(style(e).color), background(e)))),
            maxSurface: Math.max(...[root, ...document.querySelectorAll('header, aside, .practice, .pair-card, .recording, select, option')].map(background)),
            scheme: style(root).colorScheme,
            clippedSelects,
          };
        """)
        assert result["scrollWidth"] <= result["width"], result
        assert result["minHeight"] >= minimum, result
        assert result["minContrast"] >= 4.5, result
        assert not result["clippedSelects"], result
        assert result["scheme"] == "dark" and result["maxSurface"] <= 0.08, result

    def capture(name, show_practice=False):
        if screenshots:
            if show_practice:
                chrome.execute_script("document.querySelector('#practice').scrollIntoView()")
            assert chrome.save_screenshot(str(Path(screenshots) / name))
            chrome.execute_script("window.scrollTo(0, 0)")

    try:
        assert not chrome.find_elements(By.CSS_SELECTOR, "#theme, #tv-mode, .preferences")
        assert chrome.find_element(By.CSS_SELECTOR, "h1[lang='sa-Deva']").text == "स्वरचनम्"
        assert chrome.title == "Svarachanam"
        assert "Tamil sound practice" not in chrome.find_element(By.TAG_NAME, "header").text
        assert chrome.execute_script("""
            const mark = document.querySelector('.mark');
            return mark.complete && mark.naturalWidth > 0 &&
                   document.querySelector('link[rel=icon]').href === mark.src;
        """)
        assert chrome.execute_script("""
            return [...document.querySelectorAll('.modes button, .controls button, summary')]
                .every(node => node.firstElementChild?.tagName === 'svg' &&
                    node.firstElementChild.querySelector('use')?.getBBox().width > 0);
        """)
        metrics(1280, 900)
        check()
        assert chrome.execute_script("""
            return [...document.querySelectorAll('.modes .icon, .controls .icon')]
              .every(icon => icon.getBoundingClientRect().width >= 28);
        """)
        assert chrome.execute_script("""
            return parseFloat(getComputedStyle(document.documentElement).fontSize) === 20 &&
              document.querySelector('.recording .controls').getBoundingClientRect().bottom < innerHeight;
        """)
        capture("Svarachanam-014-desktop.png")
        choose(chrome, "compare")
        capture("Svarachanam-014-desktop-comparison.png")
        metrics(390, 844)
        check()
        assert chrome.execute_script("""
          const label = document.querySelector('[data-mode=compare] span');
          return label.getBoundingClientRect().height <= parseFloat(getComputedStyle(label).lineHeight) + 1;
        """)
        capture("Svarachanam-014-mobile.png")
        metrics(640, 450)
        check()
        metrics(1920, 1080)
        check()
        chrome.execute_script("document.querySelector('#compare-0').focus()")
        find(chrome, "compare-0").send_keys(Keys.ARROW_RIGHT)
        assert chrome.switch_to.active_element.get_attribute("id") == "compare-1"
        assert chrome.execute_script("""
            const focus = getComputedStyle(document.activeElement);
            return document.activeElement.matches(':focus-visible') && focus.outlineWidth === '3px';
        """)
        capture("Svarachanam-014-TV.png")
        choose(chrome, "blind")
        assert "Exploratory and unscored" in find(chrome, "activity").text
        chrome.execute_script("localStorage.setItem('svarachanam-theme', 'night')")
        chrome.refresh()
        wait_for(chrome, lambda d: find(d, "item-orthography").is_displayed())
        assert not chrome.find_elements(By.CSS_SELECTOR, "#theme, #tv-mode, html[data-theme], html.large")
        check()
    finally:
        chrome.execute_script("localStorage.clear()")
        chrome.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})



@contextmanager
def restrict_test_requests(chrome, base):
    """Intercept every browser request, including each redirect hop."""
    from urllib.parse import urlsplit
    from urllib.request import urlopen
    from websocket import WebSocketTimeoutException, create_connection

    address = chrome.capabilities["goog:chromeOptions"]["debuggerAddress"]
    assert address.startswith(("127.0.0.1:", "localhost:"))
    with urlopen(f"http://{address}/json/list", timeout=5) as reply:
        pages = json.load(reply)
    target_id = chrome.current_window_handle
    target = next(page for page in pages if page["id"] == target_id)
    socket = create_connection(target["webSocketDebuggerUrl"], timeout=5, suppress_origin=True)
    socket.send(json.dumps({"id": 1, "method": "Fetch.enable", "params": {"patterns": [{"urlPattern": "*"}]}}))
    assert json.loads(socket.recv()) == {"id": 1, "result": {}}
    socket.settimeout(.25)
    origin = urlsplit(base)
    denied = []
    done = threading.Event()

    def intercept():
        serial = 1
        while not done.is_set():
            try:
                event = json.loads(socket.recv())
            except WebSocketTimeoutException:
                continue
            if event.get("method") != "Fetch.requestPaused":
                continue
            params = event["params"]
            target = urlsplit(params["request"]["url"])
            arguments = {"requestId": params["requestId"]}
            if (target.scheme, target.netloc) == (origin.scheme, origin.netloc):
                command = "Fetch.continueRequest"
            else:
                denied.append(target.geturl())
                command = "Fetch.failRequest"
                arguments["errorReason"] = "BlockedByClient"
            serial += 1
            socket.send(json.dumps({"id": serial, "method": command, "params": arguments}))

    thread = threading.Thread(target=intercept, daemon=True)
    thread.start()
    try:
        yield denied
    finally:
        done.set()
        thread.join(timeout=2)
        socket.close()


def test_live_edge_qa(chrome, local):
    from urllib.parse import urljoin
    from urllib.request import urlopen
    import hashlib

    base = os.environ.get("SVARACHANAM_REVIEW_URL", local[0])
    url = base + "qa/"
    if not (WEB / "qa/generated/review.json").is_file():
        if os.environ.get("SVARACHANAM_REVIEW_URL"):
            pytest.fail("Generate live QA assets before testing")
        sys.path.insert(0, str(ROOT / "scripts"))
        from generate_edge_qa import generate
        generate(WEB / "qa/generated")
    for relative in ("", "qa/advanced.html", "qa/advanced.js", "qa/generated/review.json", "wasm/svarachanam_wasm_bg.wasm"):
        path = WEB / (relative + "index.html" if relative.endswith("/") or not relative else relative)
        with urlopen(base + relative, timeout=5) as reply:
            assert reply.status == 200 and reply.read() == path.read_bytes()
    review = json.loads((WEB / "qa/generated/review.json").read_text(encoding="utf-8"))
    for row in review["records"]:
        for key in ("baseline", "original", "candidate", "leading", "trailing"):
            if key not in row:
                continue
            with urlopen(url + row[key]["path"] if not row[key]["path"].startswith("../")
                         else base + row[key]["path"][3:], timeout=5) as reply:
                assert reply.headers.get_content_type() in {"audio/wav", "audio/x-wav"}
                assert hashlib.sha256(reply.read()).hexdigest() == row[key]["sha256"]
    denoise_file = WEB / "qa/generated/denoise_review.json"
    if not denoise_file.is_file():
        if os.environ.get("SVARACHANAM_REVIEW_URL"):
            pytest.fail("Generate live denoise WAVs before testing")
        sys.path.insert(0, str(ROOT / "scripts"))
        from generate_denoise_trials import generate
        generate()
    denoise = json.loads(denoise_file.read_text(encoding="utf-8"))
    strengths_file = WEB / "qa/generated/deepfilter_strengths.json"
    strengths = json.loads(strengths_file.read_text(encoding="utf-8")) if strengths_file.is_file() else {"records": []}
    added = {row["id"]: row["variants"] for row in strengths["records"]}
    for row in denoise["records"]:
        row["variants"].update(added.get(row["id"], {}))
        for variant in row["variants"].values():
            for path, sha in ((variant["path"], variant["sha256"]), (variant["residue_path"], variant["residue_sha256"])):
                with urlopen(urljoin(url, path), timeout=5) as reply:
                    assert hashlib.sha256(reply.read()).hexdigest() == sha
    with restrict_test_requests(chrome, base) as denied:
        chrome.get_log("browser")
        observer = chrome.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": """
            {
              const bytesPaths = new WeakMap();
              const bufferPaths = new WeakMap();
              const read = Response.prototype.arrayBuffer;
              const decode = AudioContext.prototype.decodeAudioData;
              const start = AudioBufferSourceNode.prototype.start;
              const connect = AudioBufferSourceNode.prototype.connect;
              const levels = new WeakMap();
              AudioBufferSourceNode.prototype.connect = function (target) {
                levels.set(this, target.gain.value);
                return connect.call(this, target);
              };
              window.qaPlayback = [];
              Response.prototype.arrayBuffer = async function () {
                const bytes = await read.call(this);
                bytesPaths.set(bytes, this.url);
                return bytes;
              };
              AudioContext.prototype.decodeAudioData = async function (bytes) {
                const url = bytesPaths.get(bytes);
                const audio = await decode.call(this, bytes);
                bufferPaths.set(audio, url);
                return audio;
              };
              AudioBufferSourceNode.prototype.start = function (when, offset, duration) {
                const entry = {url: bufferPaths.get(this.buffer), offset, duration, gain: levels.get(this), ended: false};
                qaPlayback.push(entry);
                this.addEventListener('ended', () => { entry.ended = true; }, {once: true});
                start.call(this, when, offset, duration);
              };
            }
        """})

        def ready():
            chrome.get(url + "advanced.html")
            wait_for(chrome, lambda d: find(d, "lab").is_displayed())

        def audition(button, path, version, start=0, length=None):
            n = chrome.execute_script("return qaPlayback.length")
            button.click()
            wait_for(chrome, lambda d: chrome.execute_script("return qaPlayback.length") == n + 1)
            latest = chrome.execute_script("return qaPlayback.at(-1)")
            assert latest["url"] == urljoin(url, path)
            assert latest["offset"] == pytest.approx(start, abs=.00003)
            if start == 0 and length is None:
                assert latest["gain"] == pytest.approx(.8)
            if length is not None:
                assert latest["duration"] == pytest.approx(length, abs=.00003)
            assert version in find(chrome, "audio").text
            wait_for(chrome, lambda d: find(d, "audio").text.startswith("Finished "))

        try:
            ready()
            assert chrome.execute_script("return getComputedStyle(document.documentElement).colorScheme") == "dark"
            assert find(chrome, "compare-words").text == "Compare TWO different words"
            assert find(chrome, "cleanup-versions").text == "Compare cleanup versions of ONE word"
            ordinary = find(chrome, "play-ordinary")
            retroflex = find(chrome, "play-retroflex")
            assert ordinary.accessible_name == "Play ordinary N — பனி"
            assert retroflex.accessible_name == "Play retroflex N — பணி"
            assert Select(find(chrome, "pair-version")).first_selected_option.get_attribute("value") == ("deepfilter" if all(
                "deepfilter" in row["variants"] for row in denoise["records"]) else "fft_moderate")
            chrome.execute_script("arguments[0].focus()", ordinary)
            ordinary.send_keys(Keys.ARROW_RIGHT)
            assert chrome.switch_to.active_element == retroflex
            assert chrome.execute_script("return document.activeElement.matches(':focus-visible')")
            assert "chevron-down.svg" in find(chrome, "token").value_of_css_property("background-image")
            chrome.execute_cdp_cmd("Emulation.setEmulatedMedia", {"features": [{"name": "forced-colors", "value": "active"}]})
            try:
                assert find(chrome, "token").value_of_css_property("background-image") == "none"
            finally:
                chrome.execute_cdp_cmd("Emulation.setEmulatedMedia", {"features": []})
            for width, height in ((360, 800), (1280, 900), (1920, 1080)):
                chrome.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
                    "width": width, "height": height, "deviceScaleFactor": 1, "mobile": False})
                assert chrome.execute_script("return innerWidth") == width
                assert chrome.execute_script("return document.documentElement.scrollWidth <= innerWidth")
                stacked = chrome.execute_script(
                    "return arguments[0].closest('article').offsetTop !== arguments[1].closest('article').offsetTop",
                    ordinary, retroflex)
                assert stacked == (width == 360)
                captures = os.environ.get("SVARACHANAM_QA_SCREENSHOTS")
                if captures:
                    assert chrome.save_screenshot(str(Path(captures) / f"Svarachanam-017-QA-{width}.png"))
            chrome.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
            labels = {"fft_moderate": "FFT moderate", "fft_strong": "FFT strong",
                      "deepfilter": "18 dB limit", "deepfilter_30": "30 dB limit", "deepfilter_45": "45 dB limit"}
            for version, label in labels.items():
                if not all(version in row["variants"] for row in denoise["records"]):
                    assert version.startswith("deepfilter")
                    continue
                Select(find(chrome, "pair-version")).select_by_value(version)
                for row in denoise["records"]:
                    button = ordinary if row["id"] == "tam-001" else retroflex
                    audition(button, row["variants"][version]["path"], label)
                    Select(find(chrome, "token")).select_by_value(row["id"])
                    for suffix, path_key in (("", "path"), ("_residue", "residue_path")):
                        choice = chrome.find_element(By.CSS_SELECTOR, f'[data-version="{version}{suffix}"]')
                        audition(choice, row["variants"][version][path_key], label)
            Select(find(chrome, "pair-version")).select_by_value("candidate")
            audition(ordinary, "generated/tam-001-candidate.wav", "பனி · Edge-only cleanup")
            audition(retroflex, "generated/tam-002-candidate.wav", "பணி · Edge-only cleanup")
            Select(find(chrome, "pair-version")).select_by_value("baseline")
            for token, button in (("tam-001", ordinary), ("tam-002", retroflex)):
                audition(button, f"../assets/audio/tam-in-pilot/{token}-normalized.wav", "Current normalized")
            assert ordinary.is_enabled() and retroflex.is_enabled()
            for token in ("tam-001", "tam-002"):
                Select(find(chrome, "token")).select_by_value(token)
                assert token in find(chrome, "word-detail").text
                for variant, path in (
                    ("baseline", f"../assets/audio/tam-in-pilot/{token}-normalized.wav"),
                    ("candidate", f"generated/{token}-candidate.wav"),
                    ("original", f"../assets/audio/tam-in-pilot/{token}-original.wav"),
                    ("leading", f"generated/{token}-leading.wav"),
                    ("trailing", f"generated/{token}-trailing.wav"),
                ):
                    button = chrome.find_element(By.CSS_SELECTOR, f'[data-version="{variant}"]')
                    audition(button, path, button.text)
            chrome.execute_script("localStorage.setItem('svarachanam-edge-feedback', 'old record')")
            chrome.execute_script("""
              localStorage.setItem('svarachanam-qa-017-feedback', JSON.stringify({
                versions: {'tam-002': {baseline: {sha256: 'old hash', checks: {background: true}}}}, segments: []
              }));
            """)
            Select(find(chrome, "feedback-version")).select_by_value("baseline")
            assert not chrome.find_element(By.NAME, "background").is_selected()
            chrome.find_element(By.NAME, "background").click()
            chrome.find_element(By.CSS_SELECTOR, "#feedback [type=submit]").click()
            assert "பணி · Current normalized" in find(chrome, "saved").text
            assert chrome.execute_script("return localStorage.getItem('svarachanam-edge-feedback')") == "old record"
            Select(find(chrome, "segment-version")).select_by_value("candidate")
            Select(find(chrome, "region")).select_by_value("175,275")
            segment = chrome.find_element(By.CSS_SELECTOR, "#segment [type=submit]")
            audition(segment, "generated/tam-002-candidate.wav", "175–275 ms", .175, .1)
            audition(find(chrome, "replay-segment"), "generated/tam-002-candidate.wav", "175–275 ms", .175, .1)
            Select(find(chrome, "segment-version")).select_by_value("fft_strong")
            audition(segment, "generated/tam-002-fft_strong.wav", "FFT strong · 175–275 ms", .175, .1)
            Select(find(chrome, "segment-version")).select_by_value("candidate")
            for field, value in (("start", "120"), ("end", "182")):
                element = find(chrome, field)
                element.send_keys(Keys.CONTROL, "a")
                element.send_keys(value)
            assert Select(find(chrome, "region")).first_selected_option.text == "Custom times"
            audition(segment, "generated/tam-002-candidate.wav", "120–182 ms", .120, .062)
            find(chrome, "mark").click()
            assert "120–182 ms" in find(chrome, "segment-summary").text
            saved = chrome.execute_script("return JSON.parse(localStorage.getItem('svarachanam-qa-017-feedback'))")
            rows = {row["id"]: row for row in review["records"]}
            rating = saved["versions"]["tam-002"]["baseline"]
            assert rating.pop("revisions")["old hash"] == {"background": True}
            assert rating == {
                "sha256": rows["tam-002"]["baseline"]["sha256"],
                "checks": {"background": True, "natural": False, "clipping": False, "unsure": False},
            }
            assert saved["segments"] == [{"token": "tam-002", "version": "candidate", "startMs": 120,
                                          "endMs": 182, "sha256": rows["tam-002"]["candidate"]["sha256"]}]
            start_field = find(chrome, "start")
            start_field.send_keys(Keys.CONTROL, "a")
            start_field.send_keys("200")
            segment.click()
            assert "Choose a start before the end" in find(chrome, "segment-status").text
            ordinary.click()
            wait_for(chrome, lambda d: find(d, "audio").text.startswith("Playing Ordinary N"))
            retroflex.click()
            wait_for(chrome, lambda d: find(d, "audio").text.startswith("Playing Retroflex N"))
            wait_for(chrome, lambda d: chrome.execute_script("return qaPlayback.slice(0, -1).every(e => e.ended)"))
            chrome.execute_script("document.getElementById('stop').click()")
            assert find(chrome, "audio").text == "Playback stopped."
            audition(find(chrome, "replay"), "../assets/audio/tam-in-pilot/tam-002-normalized.wav",
                     "பணி · Current normalized")
            chrome.find_element(By.CSS_SELECTOR, "#acoustic-diagnostics summary").click()
            wait_for(chrome, lambda d: "Protected" in find(d, "timing").text)

            missing = chrome.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": """
                {
                  const fetchReview = window.fetch;
                  window.fetch = async (...args) => {
                    const response = await fetchReview(...args);
                    if (args[0] !== 'generated/denoise_review.json') return response;
                    const report = await response.json();
                    delete report.records.find(row => row.id === 'tam-001').variants.fft_strong;
                    return {ok: true, json: async () => report};
                  };
                }
            """})
            try:
                ready()
                Select(find(chrome, "pair-version")).select_by_value("fft_strong")
                assert "unavailable for Ordinary N" in find(chrome, "pair-availability").text
                assert not find(chrome, "play-ordinary").is_enabled()
                assert not find(chrome, "play-retroflex").is_enabled()
                Select(find(chrome, "pair-version")).select_by_value("baseline")
                assert find(chrome, "play-ordinary").is_enabled()
                assert find(chrome, "play-retroflex").is_enabled()
            finally:
                chrome.execute_cdp_cmd("Page.removeScriptToEvaluateOnNewDocument", missing)
            assert not denied
            assert not [entry for entry in chrome.get_log("browser") if entry["level"] == "SEVERE"]
        finally:
            chrome.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
            chrome.execute_cdp_cmd("Page.removeScriptToEvaluateOnNewDocument", observer)
