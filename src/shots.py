"""App screenshots for the PDF (headless, no desktop browser needed).

  python src/shots.py

Captures the three Streamlit tabs full-page -> report/shot_replay.png, shot_live.png, shot_zip.png.
"""
import time

from playwright.sync_api import sync_playwright

from config import REPORT

URL = "http://localhost:8501"
WANT = ["Storm-day catch", "7-day storm watch", "County electricity-dependent devices"]
SETTLE = [60, 0, 0]     # replay: fold trains after the metrics render; cold server can take ~1 min
NAMES = ["shot_replay.png", "shot_live.png", "shot_zip.png"]


def grab(page, needle, name, budget=75, settle=0):
    ok = needle in page.inner_text("body")
    for _ in range(budget * 2):               # live-tab forecast fetches can take ~2 min cold
        body = page.inner_text("body")
        if needle in body:
            ok = True
            break
        time.sleep(0.5)
    page.screenshot(path=str(REPORT / name), full_page=True)
    if settle:
        time.sleep(settle)
        page.screenshot(path=str(REPORT / name), full_page=True)
    print("saved", name, "found" if ok else "MISSING " + needle)


CHROME = r"C:\Users\adity\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=CHROME)
    page = b.new_page(viewport={"width": 1500, "height": 1000})
    page.goto(URL, wait_until="networkidle")
    page.wait_for_selector('[role="tab"]', timeout=60000)
    for i, (needle, name) in enumerate(zip(WANT, NAMES)):
        page.locator('[role="tab"]').nth(i).click()
        grab(page, needle, name, budget=150 if i == 1 else 30, settle=SETTLE[i])
    b.close()
