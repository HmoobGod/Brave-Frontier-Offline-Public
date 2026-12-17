#!/usr/bin/env python3
"""Playwright headless Chromium test for bf10600_qol_inventory_fusion.js inside Brave Frontier Offline."""
import functools
import http.server
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

assets = Path(__file__).resolve().parent / "app/src/main/assets"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(Quiet, directory=str(assets))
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
        ctx = browser.new_context(viewport={"width": width, "height": 850})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_function("typeof P !== 'undefined' && typeof renderProgress === 'function'")

        # Inject the same scripts MainActivity.java injects on Android
        for js_name in ["bf_home_nav.js", "bf10200_qol_unit_flags.js", "bf10600_qol_inventory_fusion.js"]:
            page.add_script_tag(content=(assets / js_name).read_text(encoding="utf-8"))

        # 1. Verify Infinity Energy HUD
        assert page.locator("#bf10600-energy-val").inner_text() == "∞"

        # Open Units -> Unit Box
        page.evaluate("BF_homeNav.go('units'); BFInnerScreens.setTab('box');")
        page.wait_for_selector("#bf-owned-box")
        page.wait_for_selector("#bf10600-box-bar")

        # 2. Verify Restack, 5-col compact grid, and unit-name search
        assert page.locator("#bf10600-compact-toggle").get_attribute("aria-pressed") == "true"
        assert "bf10600-compact" in (page.locator("#bf-box-results").get_attribute("class") or "")
        page.locator("#bf10600-restack").click()
        assert "restacked" in page.locator("#bf10600-bar-status").inner_text().lower()

        page.fill("#bf-box-search", "Vargas")
        assert page.locator("#bf-box-results .bf-box-card").count() >= 1
        page.fill("#bf-box-search", "")

        # 3. Verify Auto Enhance (give shards & zel, then Auto All -> Confirm Enhance)
        page.evaluate("P.trainingShards = 50; P.zel = 50000; renderProgress(); BFGlobalQoLInventoryV10600.refresh();")
        page.locator("#bf10600-panel button:has-text('Auto All')").click()
        assert "Auto Enhance" in page.locator("#bf10600-preview").inner_text()
        page.locator("#bf10600-preview button:has-text('Confirm Enhance')").click()
        assert "Enhanced #" in page.locator("#bf10600-bar-status").inner_text()

        # Verify unit enhancement persisted in localStorage
        enh_saved = page.evaluate("JSON.parse(localStorage.getItem('bf_global_offline_qol_enhance_v106') || 'null')")
        assert enh_saved and enh_saved["version"] == 1 and len(enh_saved["units"]) >= 1

        assert not errors, errors
        ctx.close()
        print(f"{width}px Brave Frontier in-game QoL (∞ Energy, 5-col Box, Restack, Search, Auto Enhance) PASS")

    browser.close()
srv.shutdown()
