#!/usr/bin/env python3
"""M7 real-Chromium regression: Brave Burst 2022 Login Campaign, Extra Skills and UBB.

Runs in source-only mode (no private art): campaign icons and the UBB buff icon must
degrade gracefully when the private PNGs are absent.
"""
import functools
import http.server
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

web_dir = Path(__file__).resolve().parent.parent / "web"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(web_dir)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/index.html"
origin = url.rsplit('/', 1)[0] + '/'

DAY1 = "2026-12-17T12:00:00"
DAY2 = "2026-12-18T09:30:00"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--no-sandbox"])
    for width in [393, 800]:
        ctx = browser.new_context(viewport={"width": width, "height": 844})
        ctx.add_init_script("Math.random = () => 0.1")
        page = ctx.new_page()
        errors, remote = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda req: remote.append(req.url) if not req.url.startswith((origin, 'data:', 'blob:')) else None)
        page.clock.set_fixed_time(DAY1)
        page.goto(url)
        page.wait_for_selector("#home-squad-stage .u-card")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

        # --- Login Campaign: Day 1 claim, once per day, survives reload ---
        btn = page.locator("#btn-home-login")
        assert btn.is_visible()
        assert "DAY 1" in btn.inner_text() and "ready" in btn.get_attribute("class")
        gems0 = page.evaluate("BFRebornStore.load().then(s => s.gems)")
        btn.click()
        page.wait_for_selector("#dlg-login[open]")
        assert page.locator("#login-grid .login-cell").count() == 25
        assert page.locator("#login-grid .login-cell.today").get_attribute("data-day") == "1"
        page.locator("#btn-login-claim").click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Day 1 claimed')")
        assert page.locator("#btn-login-claim").is_disabled()
        assert page.locator("#login-grid .login-cell.done").count() == 1
        saved = page.evaluate("BFRebornStore.load()")
        assert saved["gems"] == gems0 + 1, "LOGIN_REWARD_NOT_SAVED"
        assert saved["login"] == {"claimed": 1, "cycles": 0, "lastDay": "2026-12-17"}
        page.locator("#dlg-login button[data-close='dlg-login']").first.click()
        page.reload()
        page.wait_for_selector("#home-squad-stage .u-card")
        assert "ready" not in (page.locator("#btn-home-login").get_attribute("class") or "")
        page.locator("#btn-home-login").click()
        page.wait_for_selector("#dlg-login[open]")
        assert page.locator("#btn-login-claim").is_disabled(), "LOGIN_DOUBLE_CLAIM_SAME_DAY"
        assert "Come back tomorrow" in page.locator("#login-status").inner_text()
        page.locator("#dlg-login button[data-close='dlg-login']").first.click()

        # Next calendar day: Day 2 grants a rainbow unit exactly once
        page.clock.set_fixed_time(DAY2)
        page.reload()
        page.wait_for_selector("#home-squad-stage .u-card")
        assert "DAY 2" in page.locator("#btn-home-login").inner_text()
        units_before = len(page.evaluate("BFRebornStore.load()")["units"])
        page.locator("#btn-home-login").click()
        page.wait_for_selector("#dlg-login[open]")
        page.evaluate("() => { const b = document.querySelector('#btn-login-claim'); b.click(); b.click(); }")
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Day 2 claimed')")
        page.wait_for_function("document.querySelector('#btn-login-claim').disabled")
        saved = page.evaluate("BFRebornStore.load()")
        assert len(saved["units"]) == units_before + 1, "LOGIN_UNIT_GRANT_COUNT"
        assert saved["login"]["claimed"] == 2
        page.locator("#dlg-login button[data-close='dlg-login']").first.click()

        # --- Extra Skill + UBB shown on a 7★ unit detail ---
        page.locator("#home-squad-stage .u-card").first.click()
        page.wait_for_selector("#dlg-unit[open]")
        body = page.locator("#dlg-unit-body").inner_text()
        assert "ES: Dandelga Resonance" in body, body
        assert "UBB: Flame Legend" in body, body
        assert page.evaluate("window.bfRebornHandleBack()") is True

        # --- UBB in battle: build to the 3rd gauge with normal attacks, then unleash ---
        page.evaluate("""async () => {
            const s = await BFRebornStore.load();
            for (const u of s.units) if (s.squad.includes(u.id)) { u.xp = 1; u.bb = 10; }
            s.squad = s.squad.slice(0, 1);
            s.autoBattle = false; s.battleSpeed = 3;
            await BFRebornStore.save(s);
        }""")
        page.reload()
        page.wait_for_selector("#home-squad-stage .u-card")
        page.locator(".nav-btn[data-nav=quest]").click()
        trial = page.evaluate("BFRebornCatalog.QUESTS.slice().sort((a,b)=>b.waves*100+b.enemyLv-(a.waves*100+a.enemyLv))[0].id")
        page.evaluate(f"document.querySelector('#quest-list [data-quest=\"{trial}\"], #quest-list button').click()")
        page.wait_for_selector("#battle-deck .b-unit")
        ubb_ready = False
        for _ in range(60):
            if page.locator("#battle-deck .b-unit.ubb-ready").count():
                ubb_ready = True
                break
            if page.locator("#btn-act-attack").is_enabled():
                page.locator("#btn-act-attack").click()
            page.clock.run_for(1500)
            if page.locator("#battle-deck .b-unit").count() == 0 or page.locator("#battle-deck .b-unit.dead").count() == page.locator("#battle-deck .b-unit").count():
                break
        assert ubb_ready, "UBB_GAUGE_NEVER_READY"
        assert "★UBB" in page.locator("#battle-deck .b-unit.ubb-ready").first.inner_text()
        assert page.locator("#battle-deck .b-bb.ubb").count() >= 1
        page.locator("#battle-deck .b-unit.ubb-ready").first.click()
        assert "UBB Flame Legend" in page.locator("#battle-log").inner_text(), page.locator("#battle-log").inner_text()
        assert page.locator("#battle-status-bar .b-pill.ubb").count() == 1
        page.evaluate("document.querySelector('#btn-battle-retreat').click()")

        assert not errors, errors
        assert not remote, remote
        print(f"{width}px PASS: login campaign claim/once-per-day/reload/next-day unit, ES+UBB detail, UBB gauge and burst, offline")
        ctx.close()
    browser.close()
srv.shutdown()
