"""Actual Chromium regression for the existing battle timer lifecycle (synthetic saves)."""
import functools
import http.server
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

web = Path(__file__).resolve().parents[1] / "web"
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(web)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/index.html"

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=os.getenv("CHROMIUM_PATH") or None, args=["--no-sandbox"])
        for width in (393, 800):
            ctx = browser.new_context(viewport={"width": width, "height": 844})
            page = ctx.new_page()
            page.clock.install()
            ctx.add_init_script("Math.random = () => 0.1")
            errors = []
            remote = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda req: remote.append(req.url) if not req.url.startswith((url.rsplit('/', 1)[0]+'/', 'data:', 'blob:')) else None)
            page.goto(url)
            page.wait_for_selector("#home-squad-stage .u-card")
            before = page.evaluate("""async () => {
                const s=await BFRebornStore.load();
                for(const u of s.units) if(s.squad.includes(u.id)) u.xp=11900;
                s.autoBattle=false; s.battleSpeed=1;
                await BFRebornStore.save(s); return s;
            }""")
            page.reload()
            page.wait_for_selector("#home-squad-stage .u-card")
            page.locator(".nav-btn[data-nav=quest]").click()

            # Hold virtual time still between actions. A completed wave in old combat
            # queues a transition; immediately retreat and enter a fresh manual battle.
            page.clock.pause_at(page.evaluate("Date.now()") + 1000)
            page.evaluate("""() => {
                const play=()=>document.querySelector('#quest-list button').click();
                play();
                for(let i=0;i<6;i++) {
                    const b=[...document.querySelectorAll('#battle-deck button')].find(x=>!x.disabled);
                    if(b) b.click();
                }
                document.querySelector('#btn-battle-retreat').click();
                play();
            }""")
            assert page.locator("#battle-wave").inner_text() == "Wave 1/3"
            page.clock.run_for(1000)
            assert page.locator("#battle-wave").inner_text() == "Wave 1/3", "STALE_WAVE_CALLBACK: retreated encounter advanced the new battle"
            assert page.locator("#battle-deck .acted").count() == 0
            assert page.evaluate("BFRebornStore.load()") == before

            # Repeated auto toggles must invalidate the prior auto schedule.
            page.evaluate("document.querySelector('#btn-battle-auto').click()")
            page.clock.run_for(100)
            page.evaluate("""() => {
                document.querySelector('#btn-battle-auto').click();
                document.querySelector('#btn-battle-auto').click();
            }""")
            page.clock.run_for(100)
            assert page.locator("#battle-deck .acted").count() == 0, "STALE_AUTO_CALLBACK: earlier auto schedule fired after toggle"
            page.clock.run_for(100)
            assert page.locator("#battle-deck .acted").count() == 1
            page.evaluate("document.querySelector('#btn-battle-retreat').click()")
            assert page.evaluate("BFRebornStore.load()") == before

            # Complete a genuine auto battle. Exact reward once, no save change on retreat,
            # and the final persisted result must survive a full reload.
            page.evaluate("""() => {
                document.querySelector('#quest-list button').click();
                document.querySelector('#btn-battle-auto').click();
            }""")
            page.clock.run_for(12000)
            # IndexedDB completion is asynchronous and not driven solely by virtual time.
            page.clock.resume()
            page.wait_for_selector("#screen-quest.active", timeout=15000)
            after = page.evaluate("BFRebornStore.load()")
            q = page.evaluate("BFRebornCatalog.QUESTS[0]")
            assert after["clears"] == before["clears"] + 1
            assert after["gems"] == before["gems"] + q["gems"]
            assert after["zel"] == before["zel"] + q["zel"]
            assert after["karma"] == before["karma"] + q["karma"]
            assert len(after["units"]) == len(before["units"]) + 2
            assert after["energy"] == "99999"
            assert after["squad"] == before["squad"]
            page.reload()
            page.wait_for_selector("#home-squad-stage .u-card")
            assert page.evaluate("BFRebornStore.load()") == after
            assert not errors, errors
            assert not remote, remote
            print(f"{width}px PASS: isolated stale wave and auto timers, retreat unchanged, single settlement, reload, offline requests")
            ctx.close()
        browser.close()
finally:
    srv.shutdown()
