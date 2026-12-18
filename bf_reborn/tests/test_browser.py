#!/usr/bin/env python3
"""Playwright headless Chromium end-to-end test for Brave Frontier Reborn."""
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


srv = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(Quiet, directory=str(web_dir))
)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/index.html"

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=os.environ.get("CHROMIUM_PATH") or None,
        args=["--no-sandbox"],
    )
    for width in [393, 800]:
        ctx = browser.new_context(viewport={"width": width, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#home-squad-stage .u-card")

        # 1. Verify ∞ Energy HUD and no horizontal overflow
        assert page.locator("#hud-energy").inner_text() == "∞"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

        # 2. Navigate to Unit Box, verify search, stacking, and Restack
        page.locator(".nav-btn[data-nav='unit']").click()
        page.wait_for_selector("#box-grid .u-card")
        page.fill("#box-search", "Vargas")
        page.select_option("#box-sort", "quantity")
        assert "×18" in page.locator("#box-grid .u-card").first.inner_text()

        # 3. Expand stack, open copy, fuse 11 duplicates (+10 then Review -> Confirm)
        page.locator("#box-grid .u-card").first.click()
        page.wait_for_selector("#dlg-unit[open]")
        page.locator("#dlg-unit button:has-text('Open')").first.click()
        page.locator("#dlg-unit").get_by_role("button", name="+10", exact=True).click()
        page.locator("#dlg-unit button:has-text('Review')").click()
        page.wait_for_selector("#dlg-confirm[open]")
        page.locator("#dlg-confirm-ok").click()
        page.wait_for_selector("#dlg-confirm", state="hidden")
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Fused')")
        assert page.evaluate("window.bfRebornHandleBack()") is True  # closes unit dialog

        # Restack read-only
        page.locator("#btn-restack").click()
        page.wait_for_function("document.querySelector('#toast').textContent.toLowerCase().includes('restacked')")

        # 4. Summon Gate ×10
        page.locator(".nav-btn[data-nav='summon']").click()
        page.locator("#btn-summon-10").click()
        page.wait_for_selector("#summon-results .u-card")
        assert page.locator("#summon-results .u-card").count() == 10

        # 5. Launch Quest -> Test region filters, Auto Battle toggle sync, Guard & Attack toolbar
        page.locator(".nav-btn[data-nav='quest']").click()
        assert page.locator("#quest-list .quest-card").count() == 52
        page.locator("#quest-regions button[data-region='Morgan']").click()
        assert page.locator("#quest-area-plate").get_attribute("hidden") is None
        assert "area_plate_0002.png" in (page.locator("#quest-area-plate img").get_attribute("src") or "")
        assert page.locator("#quest-list .quest-card").count() == 2
        page.locator("#quest-regions button[data-region='All']").click()
        assert page.locator("#quest-list .quest-card").count() == 52

        page.locator("#quest-repeat-bar button[data-rep='3']").click()
        page.locator("#quest-list button:has-text('PLAY')").first.click()
        page.wait_for_selector("#screen-battle.active #battle-canvas")
        assert "LS:" in page.locator("#battle-status-bar").inner_text()
        assert page.locator("#battle-items .b-item-btn").count() == 5
        assert "AUTO: ON" in page.locator("#btn-battle-auto").inner_text()
        assert not page.locator("#btn-battle-repeat").is_disabled()
        assert "REP: 2×" in page.locator("#btn-battle-repeat").inner_text()
        page.locator("#btn-battle-repeat").click()
        assert "REP: OFF" in page.locator("#btn-battle-repeat").inner_text()
        page.locator("#btn-act-auto").click()
        assert "AUTO: OFF" in page.locator("#btn-battle-auto").inner_text()
        page.locator("#battle-items .b-item-btn[data-item-id='ares_flute']").click()
        page.wait_for_function("document.querySelector('#battle-status-bar').textContent.includes('ARES')")
        page.locator("#btn-act-guard").click()
        page.wait_for_function("document.querySelector('#battle-deck .guarding') !== null")
        page.locator("#btn-act-attack").click()
        page.wait_for_function("document.querySelectorAll('#battle-deck .acted').length >= 2")
        page.locator("#btn-battle-retreat").click()
        page.wait_for_selector("#screen-quest.active")

        # 5b. M5: Town Harvest, Synthesis & Sphere House
        page.locator(".nav-btn[data-nav='home']").click()
        page.locator(".home-pill-bar button[data-nav='town']").click()
        page.wait_for_selector("#screen-town.active #town-content .town-card")
        page.locator("#town-content button:has-text('Harvest')").first.click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Harvested')")
        page.locator("#town-tabs button[data-town-tab='synth']").click()
        page.locator("#town-content button:has-text('Craft')").first.click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Synthesized')")
        page.locator("#town-tabs button[data-town-tab='spheres']").click()
        page.locator("#town-content button:has-text('Forge')").first.click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Forged')")

        # 5c. M6: Offline Arena & Frontier Hunter + Squad Presets + Unit Box Filters
        page.locator("#hud-arena-orbs").click()
        page.wait_for_selector("#screen-arena.active #arena-content .town-card")
        page.locator("#arena-tabs button[data-arena-tab='fh']").click()
        page.wait_for_selector("#arena-content .quest-card")
        page.locator(".nav-btn[data-nav='squad']").click()
        page.wait_for_selector("#squad-presets .f-chip")
        page.locator("#squad-presets button[data-preset='1']").click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Squad 2')")
        page.locator(".nav-btn[data-nav='unit']").click()
        page.locator("#box-filters button[data-el='fire']").click()
        assert page.locator("#box-grid .u-card").count() >= 1
        page.locator("#box-filters button[data-el='all']").click()

        # 6. M3/M5/M6: Sphere Equip & Menu Summoner Name + Audio Toggles + Save Export/Import/Rollback
        page.locator(".nav-btn[data-nav='home']").click()
        page.locator("#home-squad-stage .home-slot").first.click()
        page.wait_for_selector("#dlg-unit[open] #sphere-select")
        page.select_option("#sphere-select", "dandelga")
        page.locator("#dlg-unit button:has-text('Equip')").click()
        page.wait_for_function("document.querySelector('#toast').textContent.includes('Dandelga')")
        assert page.evaluate("window.bfRebornHandleBack()") is True

        page.locator(".nav-btn[data-nav='menu']").click()
        assert "UNBOUND" in page.locator("#screen-menu h3").first.inner_text()
        page.locator("#opt-bgm").click()
        page.wait_for_function("document.querySelector('#opt-bgm').textContent === 'OFF'")
        page.locator("#opt-sfx").click()
        page.wait_for_function("document.querySelector('#opt-sfx').textContent === 'OFF'")
        page.fill("#opt-name", "HmoobGod")
        page.locator("#btn-save-name").click()
        page.wait_for_function("document.querySelector('#hud-name').textContent === 'HmoobGod'")
        page.locator("#btn-export-save").click()
        page.wait_for_function("document.querySelector('#save-json-box').value.includes('bf-reborn-backup-v1')")
        page.locator("#btn-import-save").click()
        page.wait_for_selector("#dlg-confirm[open]")
        page.locator("#dlg-confirm-ok").click()
        page.wait_for_selector("#dlg-confirm", state="hidden")
        page.wait_for_function("!document.querySelector('#btn-rollback-save').disabled")

        # 7. Reload persistence check
        page.reload()
        page.wait_for_selector("#home-squad-stage .u-card")
        assert page.locator("#hud-energy").inner_text() == "∞"
        assert page.locator("#hud-name").inner_text() == "HmoobGod"
        assert not errors, errors
        ctx.close()
        print(f"{width}px Brave Frontier Unbound M6 E2E (HUD ∞, Box+Filters, Fusion, Town, Arena+FH, Presets, Spheres, Summon ×10, Battle+Items+Repeat, Audio, Backup/Restore, Reload) PASS")

    browser.close()
srv.shutdown()
