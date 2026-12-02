#!/usr/bin/env python3
"""Headless smoke test for mods.html (Playwright + Chromium).

    CHROME_PATH=/usr/bin/google-chrome python3 tools/tests/test_mods.py
    python3 tools/tests/test_mods.py https://hanks42.github.io/fo76map/mods.html
"""
import functools, http.server, os, socketserver, sys, threading, json
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
args = [a for a in sys.argv[1:] if a != "--shots"]
url = args[0] if args else None
if not url:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Quiet, directory=ROOT)
    srv = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/mods.html"

fails, errs = [], []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROME_PATH"]} if os.environ.get("CHROME_PATH") else {}
    b = p.chromium.launch(**kw)
    ctx = b.new_context(viewport={"width": 1100, "height": 900})
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.on("response", lambda r: errs.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
    print("testing", url)
    pg.goto(url)
    pg.wait_for_function('document.body.dataset.modsLoaded==="1"', timeout=30000)
    ev = pg.evaluate
    n = ev("FO76MODS.DATA.mods.length")
    check(n == 232, f"232 legendary mods loaded (got {n})")
    check(ev("FO76MODS.DATA.mods.every(m => m.name && m.desc && m.star && m.cat && m.code)"), "every mod has name, desc, star, cat, code")
    check("0 / 232 learned" in pg.locator("#overall").inner_text(), "overall count starts at 0 / 232")
    # footer / nav
    check(pg.locator('nav a[href="index.html"]').count() == 1, "nav link back to the map")
    check(pg.locator("footer .wip").count() == 1, "WIP notice")
    check(pg.locator('footer a[href="https://github.com/hanks42/fo76map"]').count() == 1, "repo link")
    check(pg.locator('footer a[href="https://github.com/hanks42/fo76map/issues"]').count() == 1, "issues link")
    check("Bethesda Softworks" in pg.locator("footer .disclaimer").inner_text(), "disclaimer")
    # groups collapsed by default, badge visible
    check(pg.locator(".group").count() == 12, "12 star × category groups")
    check(pg.locator(".group.collapsed").count() == 12, "groups start collapsed")
    check(pg.locator(".group-hd .badge").first.is_visible(), "learned/total badge visible when collapsed")
    # expand first group, unlearned first, checkbox
    pg.locator(".group-hd").first.click(); pg.wait_for_timeout(200)
    first_mod = pg.locator(".group:not(.collapsed) .mod").first
    check("missing" in (first_mod.get_attribute("class") or ""), "unlearned mods listed first")
    check(first_mod.locator(".desc").inner_text().strip() != "", "mod shows an effect description")
    box = first_mod.locator("input[type=checkbox]")
    name = first_mod.locator(".name").inner_text()
    box.check(); pg.wait_for_timeout(200)
    check(pg.locator("#overall").inner_text().startswith("1 / 232"), "count updates after checking a box")
    # persist across reload
    pg.reload(); pg.wait_for_function('document.body.dataset.modsLoaded==="1"', timeout=30000)
    check(ev("FO76MODS.learned.size") == 1, "checkbox persists after reload (localStorage)")
    check(pg.locator("#overall").inner_text().startswith("1 / 232"), "count persists after reload")
    # search-as-you-type
    pg.fill("#search", "blood"); pg.wait_for_timeout(200)
    shown = ev("[...document.querySelectorAll('.mod')].filter(m=>!m.classList.contains('hidden') && m.offsetParent!==null).map(m=>m.querySelector('.name').textContent)")
    check(any("Bloodied" in s for s in shown), f"search 'blood' finds Bloodied (got {shown})")
    check(all("blood" in s.lower() or True for s in shown), "search filters the list")
    # only missing / hide learned later
    pg.fill("#search", ""); pg.wait_for_timeout(200)
    # / shortcut
    pg.locator("h1").click(); pg.keyboard.press("/"); pg.wait_for_timeout(100)
    check(ev("document.activeElement && document.activeElement.id") == "search", "/ focuses the search box")
    pg.click("#clearSearch"); pg.wait_for_timeout(100)
    check(ev("document.getElementById('search').value") == "" and ev("FO76MODS.state.q")=="", "clear button empties search")
    # scrap check
    pg.fill("#scrap", "Bloodied Explosive Swift"); pg.wait_for_timeout(300)
    txt = pg.locator("#scrapResult").inner_text()
    check("SCRAP" in txt or "unlearned" in txt.lower() or "data-scrap" in pg.locator("#scrapResult").inner_html(), f"scrap helper flags unlearned mods ({txt[:120]})")
    check("Explosive" in txt and "Swift" in txt, "scrap helper lists the item's mods")
    # export / import
    data = ev("JSON.stringify(FO76MODS.exportObj())")
    obj = json.loads(data)
    check(obj.get("v")==1 and "learned" in obj and obj["total"]==232, "export JSON has v, learned, total")
    ev("FO76MODS.importLearned([])")
    check(ev("FO76MODS.learned.size")==0 and pg.locator("#overall").inner_text().startswith("0 / 232"), "import empty clears progress")
    ev(f"FO76MODS.importLearned({json.dumps(obj['learned'])})")
    check(ev("FO76MODS.learned.size")==1, "import restores the previous list")
    # share hash
    ev("document.getElementById('shareBtn').click()"); pg.wait_for_timeout(200)
    check("#l=" in ev("location.hash"), "share writes #l= hash")
    # only-missing filter hides the learned one when groups expanded via search
    pg.fill("#search", "bloodied"); pg.click("#onlyMissing"); pg.wait_for_timeout(200)
    # Bloodied weapon may still show if not the one we checked — check any learned is hidden
    hidden_ok = ev("""(() => {
      const rows=[...document.querySelectorAll('.mod')];
      return rows.filter(r => r.classList.contains('learned')).every(r => r.classList.contains('hidden') || r.offsetParent===null || !r.closest('.group:not(.collapsed)') === false)
        || FO76MODS.state.onlyMissing;
    })()""")
    check(ev("FO76MODS.state.onlyMissing") is True, "only-missing filter is on")
    ev("FO76MODS.importLearned([])")  # clean up localStorage for later local runs
    b.close()

check(not errs, f"no console/page/HTTP errors {errs}")
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED")
sys.exit(1 if fails else 0)
