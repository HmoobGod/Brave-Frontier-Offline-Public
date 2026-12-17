"""Chromium fault injection for save atomicity, recovery and reward idempotence."""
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
base_url = f"http://127.0.0.1:{srv.server_port}/"
url = base_url + "index.html"
# Abort real IndexedDB transactions AFTER the put request succeeds, before
# transaction completion. Fault is one-shot, scoped to the current page.
FAULT = """() => {
  const put = IDBObjectStore.prototype.put;
  IDBObjectStore.prototype.put = function(value, key) {
    const req = put.call(this, value, key);
    if(window.failPut === key) {
      window.failPut = null;
      const tx = this.transaction;
      req.addEventListener('success', () => tx.abort());
    }
    return req;
  };
  window.rawSave = () => new Promise((resolve,reject) => {
    const req = indexedDB.open('bf-reborn-save-v1',1);
    req.onerror = () => reject(req.error);
    req.onsuccess = () => {
      const db = req.result, tx = db.transaction('saves'), os = tx.objectStore('saves');
      const a = os.get('current'), b = os.get('pendingVictory');
      tx.oncomplete = () => { db.close(); resolve({current:a.result,pending:b.result}); };
      tx.onabort = () => { db.close(); reject(tx.error); };
    };
  });
}"""
def ready(page):
    page.wait_for_selector("#home-squad-stage .u-card")

def raw(page):
    return page.evaluate("rawSave()")

def go(page):
    page.locator(".nav-btn[data-nav=quest]").click()
    page.locator("#quest-list button").first.click()

def fail_victory(page, key):
    page.evaluate("(key) => window.failPut = key", key)
    go(page)
    page.wait_for_function("document.querySelector('#btn-battle-retreat').textContent === 'Retry Save'", timeout=20000)
    assert "Reward save failed" in page.locator("#battle-log").inner_text()
    assert "VICTORY!" not in page.locator("#battle-log").inner_text()

def reward_check(before, after, q):
    assert after["clears"] == before["clears"] + 1
    for k in ("gems","zel","karma"):
        assert after[k] == before[k] + q[k]
    assert len(after["units"]) == len(before["units"]) + 2
    assert after["energy"] == "99999"
    assert after["squad"] == before["squad"]

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=os.getenv("CHROMIUM_PATH") or None, args=["--no-sandbox"])
        for width in (393, 800):
            ctx = browser.new_context(viewport={"width":width,"height":844})
            ctx.add_init_script("Math.random = () => 0.1; (" + FAULT + ")();")
            page = ctx.new_page()
            errors, remote = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda req: remote.append(req.url) if not req.url.startswith((base_url,'data:','blob:')) else None)
            page.goto(url)
            ready(page)
            before = page.evaluate("BFRebornStore.load()")
            mirror = page.evaluate("localStorage.getItem('bf_reborn_save_v1_fallback')")
            rejected = page.evaluate("""async () => {
              const s=await BFRebornStore.load(); s.gems+=99;
              window.failPut='current';
              try { await BFRebornStore.save(s); return false; } catch (_) { return true; }
            }""")
            assert rejected, "FALSE_SAVE_SUCCESS: aborted IndexedDB transaction reported success"
            assert raw(page)["current"] == before
            assert page.evaluate("localStorage.getItem('bf_reborn_save_v1_fallback')") == mirror

            # Failed summon must not show success or spend gems.
            page.locator(".nav-btn[data-nav=summon]").click()
            page.evaluate("window.failPut='current'")
            page.locator("#btn-summon-10").click()
            page.wait_for_function("document.querySelector('#toast').textContent.includes('aborted')")
            assert page.locator("#summon-results .u-card").count() == 0
            assert raw(page)["current"] == before
            # Rapid competing clicks must not overwrite a stale snapshot.
            page.evaluate("""() => {
                document.querySelector('#btn-summon-1').click();
                document.querySelector('#btn-summon-1').click();
            }""")
            page.wait_for_selector("#summon-results .u-card")
            after = raw(page)["current"]
            assert len(after["units"]) == len(before["units"]) + 1
            assert after["gems"] == before["gems"] - 5

            # Direct stale expected state cannot overwrite committed progress.
            assert page.evaluate("""async before => {
                try { await BFRebornStore.save(before,undefined,before); return false; }
                catch (_) { return true; }
            }""",before)
            assert raw(page)["current"] == after

            # Strong synthetic squad, not a change to shipped content.
            before = page.evaluate("""async () => {
                const s=await BFRebornStore.load();
                for(const u of s.units) if(s.squad.includes(u.id)) u.xp=11900;
                s.autoBattle=true; s.battleSpeed=3;
                return BFRebornStore.save(s);
            }""")
            q = page.evaluate("BFRebornCatalog.QUESTS[0]")
            page.reload()
            ready(page)

            # Stage abort: no change and no journal. Retry the same reward.
            fail_victory(page, "pendingVictory")
            assert raw(page)["current"] == before and raw(page).get("pending") is None
            page.locator("#btn-battle-retreat").click()
            page.wait_for_selector("#screen-quest.active",timeout=15000)
            first = raw(page)["current"]
            reward_check(before, first, q)
            assert raw(page).get("pending") is None

            # Final commit abort: journal survives, no reward reported yet.
            fail_victory(page, "current")
            record = raw(page)
            assert record["current"] == first
            pending = record["pending"]
            if "next" in pending:
                candidate = pending["next"]
            else:
                delta = pending["delta"]
                units = list(pending["base"]["units"])
                for index, unit in delta["changed"]:
                    units[index] = unit
                candidate = {**pending["base"], **delta["fields"], "units": units + delta["added"]}
            reward_check(first, candidate, q)
            # A normal save cannot overwrite a staged victory.
            assert page.evaluate("""async () => {
                const r=await rawSave();
                try { await BFRebornStore.save(r.current); return false; } catch (_) { return true; }
            }""")
            # Reload mimics process death after durable staging.
            page.reload()
            ready(page)
            assert raw(page)["current"] == candidate
            assert raw(page).get("pending") is None
            # Replay identical settlement after recovery must be idempotent.
            assert page.evaluate("([base,next])=>BFRebornStore.settleVictory(base,next)",[first,candidate]) == candidate
            page.reload()
            ready(page)
            assert raw(page)["current"] == candidate
            # M6.2: tagged battle result journal is durable, replay-safe, and
            # rejects an otherwise valid candidate that changes protected data.
            for outcome in (
                {"kind":"arena","id":"arena-champion","won":True},
                {"kind":"arena","id":"arena-champion","won":False},
                {"kind":"fh","id":"fh-middle","score":200000},
            ):
                result = page.evaluate("""async tag => {
                    const base = await BFRebornStore.load();
                    const next = tag.kind === 'arena'
                      ? BFRebornEngine.applyArenaResult(base, tag.id, tag.won).state
                      : BFRebornEngine.applyFhRun(base, tag.id, tag.score).state;
                    const bad = JSON.parse(JSON.stringify(next));
                    bad.units[0].favorite = !bad.units[0].favorite;
                    let rejected = false;
                    try { await BFRebornStore.settleVictory(base,bad,undefined,tag); } catch (_) { rejected = true; }
                    if (!rejected) throw new Error('Forged tagged outcome accepted');
                    window.failPut = 'current';
                    let aborted = false;
                    try { await BFRebornStore.settleVictory(base,next,undefined,tag); } catch (_) { aborted = true; }
                    return {base,next,aborted};
                }""", outcome)
                assert result["aborted"]
                rec = raw(page)
                assert rec["current"] == result["base"] and rec["pending"]["outcome"] == outcome
                page.reload(); ready(page)
                assert raw(page)["current"] == result["next"] and raw(page).get("pending") is None
                assert page.evaluate("([b,n,t]) => BFRebornStore.settleVictory(b,n,undefined,t)",
                                     [result["base"],result["next"],outcome]) == result["next"]
            # Actual menu claim: injected commit abort leaves both reward and
            # claimed flag unchanged; retry and reload pay exactly once.
            claim_base = page.evaluate("""async () => {
                const s = await BFRebornStore.load(); s.clears = 5;
                return BFRebornStore.save(s);
            }""")
            page.reload(); ready(page)
            page.locator(".nav-btn[data-nav=menu]").click()
            claim = page.locator("#milestone-list .menu-row").first.locator("button")
            page.evaluate("window.failPut='current'")
            claim.click()
            page.wait_for_function("document.querySelector('#toast').textContent.includes('aborted') || document.querySelector('#toast').textContent.includes('failed')", timeout=10000)
            assert raw(page)["current"] == claim_base
            claim.click()
            page.wait_for_function("document.querySelector('#milestone-list button').textContent === 'Claimed'")
            after_claim = raw(page)["current"]
            assert after_claim["gems"] == claim_base["gems"] + 3
            assert after_claim["milestoneClaims"] == ["pathfinder"]
            page.reload(); ready(page)
            page.locator(".nav-btn[data-nav=menu]").click()
            assert claim.is_disabled() and claim.inner_text() == "Claimed"
            assert raw(page)["current"] == after_claim
            print(f"{width}px PASS: tagged win/loss/score commit abort, restart, replay, forged state and milestone UI rollback/retry")
            # M6.3 Battlecraft: actual menu purchase commit-abort/retry,
            # saved loadout, and three manual in-battle activation paths.
            # Disable Auto through the menu so player actions are deterministic.
            if page.locator("#opt-auto").inner_text() == "ON":
                page.locator("#opt-auto").click()
                page.wait_for_function("document.querySelector('#opt-auto').textContent === 'OFF'")
            for craft, activation in (("surge", "Surge"), ("ward", "Ward"), ("renewal", "Renewal")):
                page.locator(".nav-btn[data-nav=menu]").click()
                row = page.locator(f"#battlecraft-list [data-craft='{craft}']")
                train = row.locator("[data-craft-action=train]")
                equip = row.locator("[data-craft-action=equip]")
                base_craft = raw(page)["current"]
                if craft == "surge":
                    page.evaluate("window.failPut='current'")
                    train.click()
                    page.wait_for_function("document.querySelector('#toast').textContent.includes('aborted') || document.querySelector('#toast').textContent.includes('failed')")
                    assert raw(page)["current"] == base_craft
                train.click()
                page.wait_for_function("id=>document.querySelector('[data-craft='+id+'] strong').textContent.includes('Rank 1/3')", arg=craft)
                trained = raw(page)["current"]
                assert trained["karma"] == base_craft["karma"] - 2000
                assert trained["battlecraft"]["ranks"][craft] == 1
                assert trained["units"] == base_craft["units"]
                equip.click()
                page.wait_for_function("id=>document.querySelector('[data-craft='+id+'] [data-craft-action=equip]').textContent==='Unequip'", arg=craft)
                equipped = raw(page)["current"]
                assert equipped["battlecraft"]["active"] == craft and equipped["karma"] == trained["karma"]
                page.reload(); ready(page)
                assert raw(page)["current"] == equipped
                go(page)
                pulse = page.locator("#btn-battlecraft")
                assert pulse.is_disabled() and "0/6" in pulse.inner_text()
                for _ in range(3):
                    page.locator("#btn-act-guard").click()
                assert "6/6" in pulse.inner_text()
                if craft == "renewal":
                    # No activation without an injured living ally.
                    assert pulse.is_disabled()
                    for _ in range(3):
                        page.locator("#btn-act-guard").click()
                    page.wait_for_function("!document.querySelector('#btn-battlecraft').disabled")
                    pulse.click()
                    assert "0/6" in pulse.inner_text() and "Renewal: restored 12%" in page.locator("#battle-log").inner_text()
                else:
                    assert not pulse.is_disabled()
                    pulse.click()
                    assert "Armed" in pulse.inner_text() and pulse.is_disabled()
                    if craft == "surge":
                        page.locator("#btn-act-attack").click()
                        assert "1/6" in pulse.inner_text() and "Surge +20% damage" in page.locator("#battle-log").inner_text()
                    else:
                        for _ in range(3):
                            page.locator("#btn-act-guard").click()
                        page.wait_for_function("document.querySelector('#battle-log').textContent.includes('Ward reduced direct enemy damage by 15%')")
                        assert "0/6" in pulse.inner_text()
                page.locator("#btn-battle-retreat").click()
                page.wait_for_selector("#screen-quest.active")
                assert raw(page)["current"] == equipped, "temporary combat charge or retreat altered persistent save"
                go(page)
                assert "0/6" in pulse.inner_text() and pulse.is_disabled()
                page.locator("#btn-battle-retreat").click()
                page.wait_for_selector("#screen-quest.active")
            print(f"{width}px PASS: Battlecraft menu abort/retry, rank and loadout persistence, manual Surge/Ward/Renewal, retreat reset")
            assert not errors, errors
            assert not remote, remote
            print(f"{width}px PASS: abort after put, false-success prevented, stale save rejected, double click, stage abort/retry, commit abort/restart, exact reward once, reload, offline")
            ctx.close()

        # Existing localStorage-only saves retain their plain v1 shape; when
        # IndexedDB is restored, the authoritative fallback snapshot migrates.
        ctx=browser.new_context()
        ctx.add_init_script("""if(!sessionStorage.getItem('enableIDB')) Object.defineProperty(window,'indexedDB',{value:undefined,configurable:true});""")
        page=ctx.new_page()
        page.goto(url)
        ready(page)
        saved = page.evaluate("""async () => {
            const s=await BFRebornStore.load(); s.gems+=7;
            const next=await BFRebornStore.save(s);
            sessionStorage.setItem('enableIDB','1');
            return next;
        }""")
        page.reload()
        ready(page)
        assert page.evaluate("BFRebornStore.load()") == saved
        assert page.evaluate("localStorage.getItem('bf_reborn_save_v1_fallback_authoritative')") is None
        print("PASS: localStorage fallback authoritative migration")
        ctx.close()
        browser.close()
finally:
    srv.shutdown()
