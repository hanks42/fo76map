#!/usr/bin/env python3
"""Headless-browser smoke test for the map (Playwright + Chromium).

    pip install playwright && python3 -m playwright install chromium
    python3 tools/tests/test_site.py                       # serves the repo root locally and tests it
    python3 tools/tests/test_site.py https://hanks42.github.io/fo76map/   # test the live site
    python3 tools/tests/test_site.py --shots docs/shots    # also save screenshots there
Env: CHROME_PATH=/path/to/chrome to use an installed Chrome instead of Playwright's Chromium.
Exits non-zero on any failed check. Update EXPECT when you add or change a layer."""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

EXPECT = {"fasttravel": 428, "spices": 27, "ducttape": 10, "unusualpipe": 69, "piperoute": 15, "prickeye": 40, "squirrels": 267, "possums": 261}  # piperoute = 14 badges + 1 line
DEFAULT_ON = ["fasttravel"]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = [a for a in sys.argv[1:]]
shots = None
if "--shots" in args:
    i = args.index("--shots"); shots = args[i + 1]; del args[i:i + 2]; os.makedirs(shots, exist_ok=True)
url = args[0] if args else None
if not url:  # serve the repo root on a free port
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=ROOT)
    srv = socketserver.TCPServer(("127.0.0.1", 0), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"

fails, errs = [], []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    b = p.chromium.launch(**({"executable_path": os.environ["CHROME_PATH"]} if os.environ.get("CHROME_PATH") else {}))
    ctx = b.new_context(viewport={"width": 1400, "height": 1000}); pg = ctx.new_page()
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.on("response", lambda r: errs.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
    print("testing", url)
    pg.goto(url); pg.wait_for_function('document.body.dataset.mapLoaded==="1"', timeout=45000); pg.wait_for_timeout(800)
    ev = pg.evaluate
    on = lambda: ev("FO76MAP.LAYERS.filter(l=>FO76MAP.map.hasLayer(FO76MAP.groups[l.id])).map(l=>l.id)")
    check(ev('document.querySelector(".leaflet-image-layer").naturalWidth') == 4096, "base map image loaded (4096 px)")
    sizes = {i: ev(f'FO76MAP.groups["{i}"].getLayers().length') for i in ev("FO76MAP.LAYERS.map(l=>l.id)")}
    check(sizes == EXPECT, f"layer marker counts {sizes}")
    check(on() == DEFAULT_ON, f"default layers {on()}")
    if shots: pg.screenshot(path=os.path.join(shots, "default.png"))
    for lid in EXPECT:
        cb = f'input[data-layer="{lid}"]'; was = lid in on()
        pg.click(cb); pg.wait_for_timeout(250); a = lid in on()
        pg.click(cb); pg.wait_for_timeout(250); c = lid in on()
        check(a != was and c == was, f"toggle {lid}")
    for lid in ["spices", "ducttape", "unusualpipe", "piperoute", "prickeye", "squirrels", "possums"]:
        pg.click(f'input[data-layer="{lid}"]'); pg.wait_for_timeout(400)
        if shots: pg.screenshot(path=os.path.join(shots, f"{lid}.png"))
        pg.click(f'input[data-layer="{lid}"]'); pg.wait_for_timeout(200)
    # fast travel style switch
    pg.click('[data-switch="fasttravel"] button[data-mode="icons"]'); pg.wait_for_timeout(1500)
    check(pg.locator(".game-icon").count() == EXPECT["fasttravel"], "game-icons mode shows one icon per fast travel point")
    check(pg.locator(".legend.show").count() == 1, "legend visible in icon mode")
    check(ev('[...document.querySelectorAll("img.game-icon,.legend img")].filter(i=>i.complete&&i.naturalWidth===0).length') == 0, "no broken icon images")
    check("icons=fasttravel" in ev("location.hash"), "icon mode stored in URL hash")
    if shots: pg.screenshot(path=os.path.join(shots, "icons.png"))
    pg.click('[data-switch="fasttravel"] button[data-mode="dots"]'); pg.wait_for_timeout(500)
    check(pg.locator(".game-icon").count() == 0 and pg.locator(".legend.show").count() == 0, "dots mode hides icons and legend")
    # search + popup
    pg.fill("#search", "Vault 76"); pg.press("#search", "Enter"); pg.wait_for_timeout(1800)
    check("Vault 76" in pg.inner_text(".leaflet-popup-content"), "search opens popup")
    # permalink
    pg2 = ctx.new_page(); pg2.goto(url.split("#")[0] + "#layers=fasttravel,piperoute&icons=fasttravel")
    pg2.wait_for_function('document.body.dataset.mapLoaded==="1"', timeout=45000); pg2.wait_for_timeout(800)
    check(pg2.locator(".game-icon").count() == EXPECT["fasttravel"] and pg2.locator(".badge-icon").count() == 14, "permalink restores layers + icon mode")
    pg2.close()
    # footer requirements (project rules)
    a = ".leaflet-control-attribution "
    check(pg.locator(a + ".wip").count() == 1, "work-in-progress notice present")
    check(pg.locator(a + 'a[href="https://github.com/hanks42/fo76map"]').count() == 1, "repo link present")
    check(pg.locator(a + 'a[href="https://github.com/hanks42/fo76map/issues"]').count() == 1, "issues link present")
    check("Bethesda Softworks" in pg.locator(a + ".disclaimer").inner_text(), "Bethesda disclaimer present")
    check(pg.locator('a[href="mods.html"]').count()>=1, "map links to the mod tracker")
    b.close()
check(not errs, f"no console/page/HTTP errors {errs}")
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
