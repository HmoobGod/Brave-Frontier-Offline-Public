"""Actual Chromium: invalid pending reward, diagnostics, export and legacy fixture."""
import functools
import http.server
import json
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass

web=Path(__file__).resolve().parents[1]/"web"
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(web)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{srv.server_port}/index.html"
INIT="""()=>{
  const del=IDBObjectStore.prototype.delete;
  IDBObjectStore.prototype.delete=function(key){
    if(window.failDelete && key==='pendingVictory'){window.failDelete=false;throw new DOMException('Injected quarantine quota','QuotaExceededError')}
    return del.call(this,key)
  };
  window.raw=(fn)=>new Promise((resolve,reject)=>{
    const r=indexedDB.open('bf-reborn-save-v1',1);
    r.onerror=()=>reject(r.error);
    r.onsuccess=()=>{
      const db=r.result,tx=db.transaction('saves','readwrite'),os=tx.objectStore('saves');let result;
      tx.oncomplete=()=>{db.close();resolve(result)};
      tx.onabort=()=>{db.close();reject(tx.error)};
      try{fn(os,v=>result=v)}catch(e){tx.abort();reject(e)}
    }
  });
  window.putRaw=(key,value)=>raw(os=>os.put(value,key));
  window.readRaw=()=>raw((os,done)=>{const a=os.get('current'),b=os.get('pendingVictory'),c=os.count('pendingVictory');c.onsuccess=()=>done({current:a.result,pending:b.result,present:!!c.result})});
}"""
def ready(page):page.wait_for_selector("#home-squad-stage .u-card")
def raw(page):return page.evaluate("readRaw()")
def dialog(page):page.wait_for_selector("#dlg-confirm[open]")

try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv("CHROMIUM_PATH") or None,args=["--no-sandbox"])
        for width in (393,800):
            ctx=browser.new_context(viewport={"width":width,"height":844},accept_downloads=True)
            ctx.add_init_script("Math.random=()=>0.1;("+INIT+")();")
            if width==800:
                ctx.add_init_script("window.RebornRecovery={saveJson:s=>window.nativePayload=s}")
            page=ctx.new_page();errors=[];remote=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.on("request",lambda r:remote.append(r.url) if not r.url.startswith((url.rsplit('/',1)[0]+'/', 'data:', 'blob:')) else None)
            page.goto(url);ready(page)
            before=raw(page)["current"]
            forged=page.evaluate("""async()=>{
                const base=await BFRebornStore.load();
                const next=BFRebornEngine.applyQuestVictory(base,BFRebornCatalog.QUESTS[0].id,()=>0.1).state;
                next.units[0].favorite=!next.units[0].favorite;
                await putRaw('pendingVictory',{base,next});
                return {base,next}
            }""")
            rejected=page.evaluate("async()=>{try{await BFRebornStore.load();return false}catch(_){return true}}")
            assert rejected,"FORGED_REWARD_ACCEPTED: journal modified protected unit"
            assert raw(page)=={"current":before,"pending":forged,"present":True}
            report=page.evaluate("BFRebornStore.inspectRecovery()")
            assert report["diagnosis"]=="PENDING_INVALID" and report["canKeepCurrent"]
            assert report["current"]["value"]==before and report["pending"]["value"]==forged
            assert raw(page)["pending"]==forged
            page.reload();dialog(page)
            assert "Interrupted quest recovery" in page.locator("#dlg-confirm-title").inner_text()
            page.locator("#btn-view-recovery").click()
            exported=json.loads(page.locator("#recovery-json").input_value())
            assert exported["format"]=="bf-reborn-recovery-v1" and exported["pending"]["value"]==forged
            if width==393:
                with page.expect_download() as dl:page.locator("#btn-save-recovery-file").click()
                assert json.loads(Path(dl.value.path()).read_text())==exported
            else:
                page.locator("#btn-save-recovery-file").click()
                assert json.loads(page.evaluate("window.nativePayload"))==exported
            page.locator("#dlg-confirm button:has-text('Cancel')").click()
            assert raw(page)["pending"]==forged
            # Failed journal quarantine rolls back both add and delete.
            page.reload();dialog(page)
            page.evaluate("window.failDelete=true")
            page.locator("#dlg-confirm-ok").click()
            page.wait_for_function("document.querySelector('#toast').textContent.includes('Recovery failed')")
            assert raw(page)=={"current":before,"pending":forged,"present":True}
            assert not page.evaluate("BFRebornStore.inspectRecovery()")["quarantine"]
            page.reload();dialog(page)
            page.locator("#dlg-confirm-ok").click();ready(page)
            assert raw(page)["current"]==before and not raw(page)["present"] and raw(page).get("pending") is None
            recovered=page.evaluate("BFRebornStore.inspectRecovery()")
            assert recovered["quarantine"][0]["record"]["value"]==forged

            # Falsy records are not synonymous with a missing key.
            for value in (False,None,0):
                page.evaluate("v=>putRaw('pendingVictory',v)",value)
                assert page.evaluate("async()=>{try{await BFRebornStore.load();return false}catch(_){return true}}")
                rep=page.evaluate("BFRebornStore.inspectRecovery()")
                assert rep["diagnosis"]=="PENDING_INVALID" and rep["pending"]["value"]==value and rep["canKeepCurrent"]
                assert page.evaluate("rep=>BFRebornStore.quarantinePending(rep)",rep)==before

            page.evaluate("putRaw('pendingVictory',undefined)")
            rep=page.evaluate("BFRebornStore.inspectRecovery()")
            assert rep["pending"]["encoding"]=="undefined" and rep["canKeepCurrent"]
            assert page.evaluate("rep=>BFRebornStore.quarantinePending(rep)",rep)==before
            # A stale report cannot clear a different pending record.
            page.evaluate("putRaw('pendingVictory',false)")
            stale=page.evaluate("BFRebornStore.inspectRecovery()")
            page.evaluate("putRaw('pendingVictory',0)")
            assert page.evaluate("async r=>{try{await BFRebornStore.quarantinePending(r);return false}catch(_){return true}}",stale)
            assert raw(page)["pending"]==0
            report=page.evaluate("BFRebornStore.inspectRecovery()")
            page.evaluate("r=>BFRebornStore.quarantinePending(r)",report)
            # Valid pending journal cannot be abandoned through diagnostics.
            expected=page.evaluate("""async()=>{
                const base=await BFRebornStore.load(),next=BFRebornEngine.applyQuestVictory(base,BFRebornCatalog.QUESTS[0].id,()=>0.1).state;
                await putRaw('pendingVictory',{base,next});return next
            }""")
            rep=page.evaluate("BFRebornStore.inspectRecovery()")
            assert rep["diagnosis"]=="PENDING_VALID" and not rep["canKeepCurrent"]
            assert page.evaluate("BFRebornStore.load()")==expected
            page.reload();ready(page);assert raw(page)["current"]==expected
            # Cyclic structured-clone values must not be silently altered/exported as complete.
            page.evaluate("()=>{const x={};x.self=x;return putRaw('pendingVictory',x)}")
            rep=page.evaluate("BFRebornStore.inspectRecovery()")
            assert rep["pending"]["encoding"]=="unsupported" and not rep["canKeepCurrent"]
            assert not errors,errors
            assert not remote,remote
            print(f"{width}px PASS: forged reward rejected, read-only diagnostics, export, cancel, quarantine rollback/confirm, falsy/undefined/stale/cyclic journal, valid reward recovery")
            ctx.close()

        # The fixture is generated by the exact M3 engine in CI, not by M4.
        fixture_path=os.getenv("M3_FIXTURE")
        assert fixture_path,"Exact M3 fixture path required"
        fixture=json.loads(Path(fixture_path).read_text())
        ctx=browser.new_context()
        ctx.add_init_script("("+INIT+")();")
        page=ctx.new_page();page.goto(url);ready(page)
        assert page.evaluate("txt=>BFRebornEngine.importSave(txt)",json.dumps(fixture))==fixture["state"]
        page.evaluate("s=>putRaw('current',s)",fixture["state"])
        page.reload();ready(page)
        assert raw(page)["current"]==fixture["state"]
        # Confirm optional pre-sphere/name settings shape remains accepted.
        legacy=page.evaluate("""async()=>{
          const s=await BFRebornStore.load();
          delete s.summonerName;delete s.autoBattle;delete s.battleSpeed;
          for(const u of s.units)delete u.sphereId;
          await putRaw('current',s);return s
        }""")
        page.reload();ready(page);assert raw(page)["current"]==legacy
        print("PASS: exact M3 generated backup import, IndexedDB reload, optional legacy fields")
        ctx.close();browser.close()
finally:
    srv.shutdown()
