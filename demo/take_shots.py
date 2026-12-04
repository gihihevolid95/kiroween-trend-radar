import subprocess, sys, time, os
from playwright.sync_api import sync_playwright

WEB = os.path.expanduser("~/workspace/kiroween-trend-radar/web")
OUT = os.path.expanduser("~/workspace/kiroween-trend-radar/demo")
server = subprocess.Popen(
    [sys.executable, "-m", "http.server", "8765", "--directory", WEB],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        pg.goto("http://127.0.0.1:8765/index.html", wait_until="networkidle")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{OUT}/01_ranking.png")
        pg.screenshot(path=f"{OUT}/01_ranking_full.png", full_page=True)
        links = pg.query_selector_all("a[href^='#'], nav button, .nav a")
        seen = set()
        idx = 2
        for el in links:
            href = el.get_attribute("href") or ""
            label = (el.inner_text() or "").strip()
            key = href or label
            if not key or key in seen or href in ("#", "#/"):
                continue
            seen.add(key)
            try:
                el.click()
                pg.wait_for_timeout(1200)
                pg.screenshot(path=f"{OUT}/{idx:02d}_view.png", full_page=True)
                idx += 1
            except Exception as e:
                print("skip", key, e)
        b.close()
finally:
    server.terminate()
print("done")
