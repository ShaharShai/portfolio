"""Playwright check for the homepage. Run from anywhere: python tests/check_home.py"""
import http.server, threading, functools, pathlib, sys, urllib.request
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "tests" / "shots"
PORT = 8765
fails = []

def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{PORT}/index.html"
SHOTS.mkdir(parents=True, exist_ok=True)

def status(path):
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/{path}", method="HEAD")
        return urllib.request.urlopen(req).status
    except Exception as e:
        return getattr(e, "code", 0)

with sync_playwright() as p:
    b = p.chromium.launch()
    for vw, vh, tag in [(1440, 900, "desktop"), (375, 812, "mobile")]:
        ctx = b.new_context(viewport={"width": vw, "height": vh})
        pg = ctx.new_page()
        errors = []
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(URL); pg.wait_for_load_state("networkidle")

        for a in ["bts", "work", "case", "about", "contact"]:
            check(pg.locator(f"#{a}").count() == 1, f"[{tag}] anchor #{a}")
        check(pg.locator(".hero-works button").count() == 5, f"[{tag}] 5 hero cards")
        if tag == "desktop":
            paths = pg.evaluate("""[...document.querySelectorAll('img[src],[data-file],[data-poster]')].map(e=>e.getAttribute('src')||e.dataset.file||e.dataset.poster)
              .concat([...document.querySelectorAll('[data-file]')].map(e=>e.dataset.file),[...document.querySelectorAll('[data-poster]')].map(e=>e.dataset.poster),[...document.querySelectorAll('[data-img]')].map(e=>e.dataset.img))""")
            for path in sorted(set(x for x in paths if x and not x.startswith("http"))):
                check(status(path) == 200, f"media {path}")
            wa = pg.locator('a[href^="https://wa.me/972542558378"]').count()
            check(wa >= 3, f"WhatsApp links ({wa})")
            for href in ["nadlan/", "events/"]:
                check(pg.locator(f'a[href="{href}"]').count() >= 1, f"link to {href}")

            # filters
            pg.click('.cats button[data-f="re"]')
            vis = pg.evaluate("[...document.querySelectorAll('.cat')].filter(c=>!c.hidden).map(c=>c.dataset.cat)")
            check(vis == ["re"], f"filter real estate shows only re ({vis})")
            pg.click('.cats button[data-f="all"]')
            check(pg.evaluate("[...document.querySelectorAll('.cat')].every(c=>!c.hidden)"), "filter all shows all")

            # stepper
            pg.click('.st[data-i="2"]')
            check("step-render" in pg.evaluate("document.querySelector('.scr img').getAttribute('src')"), "stepper step 2 shows render")

            # lightbox
            pg.click(".hero-works button >> nth=0")
            pg.wait_for_timeout(400)
            check(pg.locator("#lb.open video").count() == 1, "hero card opens lightbox with video")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
            check(pg.locator("#lb.open").count() == 0 and pg.locator("#lb video").count() == 0, "Esc closes lightbox and removes video")

        pg.screenshot(path=str(SHOTS / f"{tag}-light.png"), full_page=True)
        # toggle
        pg.evaluate("window.scrollTo(0,0)")
        pg.click("#cord"); pg.wait_for_timeout(1100)
        check(pg.evaluate("document.documentElement.classList.contains('dark')"), f"[{tag}] cord turns dark")
        check(pg.evaluate("localStorage.getItem('theme')") == "dark", f"[{tag}] theme saved")
        pg.reload(); pg.wait_for_load_state("networkidle")
        check(pg.evaluate("document.documentElement.classList.contains('dark')"), f"[{tag}] dark persists after reload")
        pg.screenshot(path=str(SHOTS / f"{tag}-dark.png"), full_page=True)
        pg.screenshot(path=str(SHOTS / f"{tag}-dark-hero.png"))
        pg.click("#cord"); pg.wait_for_timeout(1100)
        pg.screenshot(path=str(SHOTS / f"{tag}-light-hero.png"))
        width = pg.evaluate("document.documentElement.scrollWidth")
        check(width <= vw, f"[{tag}] no horizontal scroll ({width})")
        check(not errors, f"[{tag}] no console errors {errors[:3]}")
        ctx.close()
    b.close()
srv.shutdown()
print("\nFAILED: %d" % len(fails) if fails else "\nALL PASSED")
sys.exit(1 if fails else 0)
