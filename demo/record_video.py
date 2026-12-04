import glob, os, subprocess, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.expanduser("~/workspace/kiroween-trend-radar")
WEB = os.path.join(ROOT, "web")
DEMO = os.path.join(ROOT, "demo")
REC = os.path.join(DEMO, "rec")
os.makedirs(REC, exist_ok=True)

servers = []
for port, d in ((8765, WEB), (8766, DEMO)):
    servers.append(subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--directory", d],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
time.sleep(1.2)

DASH = "http://127.0.0.1:8765/index.html"

def scroll_for(pg, total_px, seconds):
    steps = max(1, int(seconds / 0.8))
    per = total_px / steps
    for _ in range(steps):
        pg.mouse.wheel(0, per)
        pg.wait_for_timeout(800)

def record(p, name, actions):
    d = os.path.join(REC, name)
    os.makedirs(d, exist_ok=True)
    ctx = p.chromium.launch().new_context(
        viewport={"width": 1600, "height": 900},
        record_video_dir=d, record_video_size={"width": 1600, "height": 900})
    pg = ctx.new_page()
    actions(pg)
    ctx.close()
    files = glob.glob(os.path.join(d, "*.webm"))
    if files:
        os.rename(files[0], os.path.join(REC, name + ".webm"))
        os.rmdir(d)
    print("recorded", name)

try:
    with sync_playwright() as p:
        def seg1(pg):
            pg.goto(DASH, wait_until="networkidle")
            pg.wait_for_timeout(6000)
            scroll_for(pg, 260, 8)
            pg.wait_for_timeout(2000)
        record(p, "seg1", seg1)

        def seg2(pg):
            pg.goto(DASH, wait_until="networkidle")
            pg.wait_for_timeout(3000)
            scroll_for(pg, 1050, 16)
            pg.wait_for_timeout(2500)
        record(p, "seg2", seg2)

        def seg3(pg):
            pg.goto(DASH, wait_until="networkidle")
            pg.wait_for_timeout(2000)
            pg.click("text=跨源传播")
            pg.wait_for_timeout(3500)
            scroll_for(pg, 520, 8)
            pg.wait_for_timeout(1500)
        record(p, "seg3", seg3)

        def seg4(pg):
            pg.goto(DASH, wait_until="networkidle")
            pg.wait_for_timeout(2000)
            pg.click("text=趋势与来源")
            pg.wait_for_timeout(3500)
            scroll_for(pg, 620, 5)
            pg.wait_for_timeout(1200)
        record(p, "seg4", seg4)

        def seg5(pg):
            pg.goto("http://127.0.0.1:8766/tg_view.html", wait_until="networkidle")
            pg.wait_for_timeout(4000)
            scroll_for(pg, 1500, 26)
            pg.wait_for_timeout(2500)
        record(p, "seg5", seg5)

        def seg6(pg):
            pg.goto("http://127.0.0.1:8766/repo_view.html", wait_until="networkidle")
            pg.wait_for_timeout(6000)
            scroll_for(pg, 420, 14)
            pg.wait_for_timeout(6000)
            scroll_for(pg, 420, 12)
            pg.wait_for_timeout(2000)
        record(p, "seg6", seg6)

        def seg7(pg):
            pg.goto(DASH, wait_until="networkidle")
            pg.wait_for_timeout(6500)
        record(p, "seg7", seg7)
finally:
    for s in servers:
        s.terminate()
print("all done")
