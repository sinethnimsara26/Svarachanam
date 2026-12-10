import http.server
import os
import pathlib
import shutil
import socketserver
import threading
import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_ROOT = os.path.join(REPO_ROOT, "web")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_ROOT, **kwargs)

    def log_message(self, format, *args):
        pass


class ThreadedServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def _build_driver():
    chromium = shutil.which("chromium") or shutil.which("google-chrome") or shutil.which("chrome")
    if not chromium:
        pytest.skip("Chromium/Chrome binary not available")
    options = Options()
    options.binary_location = chromium
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-proxy-server")
    options.add_argument("--allow-file-access-from-files")
    options.add_argument("--autoplay-policy=no-user-gesture-required")
    options.add_argument("--mute-audio")
    options.add_argument("--window-size=1280,900")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})

    chromedriver = shutil.which("chromedriver")
    if chromedriver:
        return webdriver.Chrome(service=Service(executable_path=chromedriver), options=options)
    return webdriver.Chrome(options=options)


def test_svarachanam_browser_e2e():
    httpd = ThreadedServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    driver = _build_driver()

    try:
        http_url = f"http://127.0.0.1:{port}/index.html"
        driver.get(http_url)
        body_text = driver.execute_script("return document.body ? document.body.innerText : '';")
        if "This page is blocked" in body_text:
            # Sandbox Chromium enterprise policy blocks http://127.0.0.1; fall back to file://
            file_url = pathlib.Path(os.path.join(WEB_ROOT, "index.html")).as_uri()
            driver.get(file_url)

        wait = WebDriverWait(driver, 15)
        wait.until(lambda d: "Svarachanam" in d.title)
        wait.until(lambda d: "ok" in d.find_element(By.ID, "manifest-status").get_attribute("class"))
        assert driver.find_element(By.ID, "item-orthography").text == "அரசு"

        wait.until(lambda d: "ok" in d.find_element(By.ID, "audio-decode-badge").get_attribute("class"))
        state = driver.execute_script("return window.__SVARACHANAM_STATE__;")
        assert state["ready"] is True
        assert state["decodedDurationSec"] > 1.0

        play_btn = wait.until(EC.element_to_be_clickable((By.ID, "play-btn")))
        play_btn.click()
        wait.until(lambda d: d.execute_script("return window.__SVARACHANAM_STATE__?.playCount || 0;") >= 1)
        time.sleep(0.25)
        state_after = driver.execute_script("return window.__SVARACHANAM_STATE__;")
        assert state_after["lastPlaySucceeded"] is True

        Select(driver.find_element(By.ID, "pack-select")).select_by_value("tam-in-pilot")
        wait.until(lambda d: d.execute_script("return window.__SVARACHANAM_STATE__?.itemId") == "tam-001")
        Select(driver.find_element(By.ID, "recording-select")).select_by_value("tam-002")
        wait.until(lambda d: d.execute_script("return window.__SVARACHANAM_STATE__?.itemId") == "tam-002")
        assert driver.find_element(By.ID, "item-orthography").text == "பணி"
        play_count = driver.execute_script("return window.__SVARACHANAM_STATE__.playCount")
        wait.until(EC.element_to_be_clickable((By.ID, "play-btn"))).click()
        wait.until(lambda d: d.execute_script("return window.__SVARACHANAM_STATE__.playCount") > play_count)

        severe = [e for e in driver.get_log("browser") if e.get("level") == "SEVERE"]
        assert severe == [], f"Unexpected browser console errors: {severe}"
    finally:
        driver.quit()
        httpd.shutdown()
