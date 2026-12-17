"""Real Chromium quota/corruption, protected-material and journal-size regression."""
import functools
import http.server
import os
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

web = Path(__file__).resolve().parents[1] / "web"
srv = http.server.ThreadingHTTPServer(("127.0.0.1",0), functools.partial(Quiet,directory=str(web)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/index.html"
INIT = """() => {
  const put=IDBObjectStore.prototype.put, set=Storage.prototype.setItem;
  IDBObjectStore.prototype.put=function(v,k) {
    if(window.quotaKey===k){window.quotaKey=null;throw new DOMException('Injected database quota','QuotaExceededError');}
    return put.call(this,v,k);
  };
  Storage.prototype.setItem=function(k,v) {
    if(window.mirrorQuota && k==='bf_reborn_save_v1_fallback')throw new DOMException('Injected mirror quota','QuotaExceededError');
    return set.call(this,k,v);
  };
  window.raw = (action) => new Promise((resolve,reject)=>{
    const r=indexedDB.open('bf-reborn-save-v1',1);
    r.onerror=()=>reject(r.error);
    r.onsuccess=()=>{
      const db=r.result,tx=db.transaction('saves','readwrite'),os=tx.objectStore('saves');
      let result;
      tx.oncomplete=()=>{db.close();resolve(result)};
      tx.onabort=()=>{db.close();reject(tx.error)};
      try {action(os,v=>result=v)}catch(e){tx.abort();reject(e)}
    };
  });
  window.readCurrent=()=>raw((os,done)=>{const r=os.get('current');r.onsuccess=()=>done(r.result)});
  window.writeRaw=(key,value)=>raw(os=>os.put(value,key));
  window.pendingRecord=()=>raw((os,done)=>{const r=os.get('pendingVictory');r.onsuccess=()=>done(r.result)});
}"""
def ready(page): page.wait_for_selector("#home-squad-stage .u-card")
def current(page): return page.evaluate("readCurrent()")

try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv("CHROMIUM_PATH") or None,args=["--no-sandbox"])
        for width in (393,800):
            ctx=browser.new_context(viewport={"width":width,"height":844})
            ctx.add_init_script("Math.random=()=>0.1;("+INIT+")();")
            page=ctx.new_page()
            errors,remote=[],[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.on("request",lambda r:remote.append(r.url) if not r.url.startswith((url.rsplit('/',1)[0]+'/', 'data:', 'blob:')) else None)
            page.goto(url);ready(page)
            seed=current(page)
            # Baseline accepts semantically corrupt economy values.
            page.evaluate("s=>writeRaw('current',{...s,gems:-1})",seed)
            rejected=page.evaluate("""async()=>{try{await BFRebornStore.load();return false}catch(_){return true}}""")
            assert rejected,"CORRUPT_ECONOMY_ACCEPTED: negative gems loaded as valid"
            assert current(page)["gems"]==-1
            page.reload()
            page.wait_for_selector("#dlg-confirm[open]")
            assert "Recover damaged save" in page.locator("#dlg-confirm-title").inner_text()
            page.locator("#dlg-confirm button:has-text('Cancel')").click()
            assert current(page)["gems"]==-1
            page.reload();page.wait_for_selector("#dlg-confirm[open]")
            # Failed quarantine/restore transaction leaves the damaged state intact.
            page.evaluate("window.quotaKey='current'")
            page.locator("#dlg-confirm-ok").click()
            page.wait_for_function("document.querySelector('#toast').textContent.includes('Recovery failed')")
            assert current(page)["gems"]==-1
            page.reload();page.wait_for_selector("#dlg-confirm[open]")
            page.locator("#dlg-confirm-ok").click();ready(page)
            assert current(page)==seed
            quarantine=page.evaluate("""raw((os,done)=>{const r=os.getAllKeys();r.onsuccess=()=>{
              const k=r.result.filter(k=>String(k).startsWith('quarantine:'));
              const q=os.get(k[0]);q.onsuccess=()=>done({keys:k,value:q.result});
            }})""")
            assert len(quarantine["keys"])==1 and quarantine["value"]["gems"]==-1
            # Blocked database is not treated as a missing save.
            blocked=page.evaluate("""async()=>{
              const open=indexedDB.open;
              indexedDB.open=()=>{throw new DOMException('Blocked database','SecurityError')};
              try {await BFRebornStore.load();return false}catch(_){return true}finally{indexedDB.open=open}
            }""")
            assert blocked and current(page)==seed
            # A failed mirror write is not a failed IDB commit and must not roll back current.
            oldmirror=page.evaluate("localStorage.getItem('bf_reborn_save_v1_fallback')")
            mirror_state=page.evaluate("""async()=>{
              const s=await BFRebornStore.load();s.gems+=1;window.mirrorQuota=true;
              const result=await BFRebornStore.save(s);window.mirrorQuota=false;return result;
            }""")
            assert current(page)==mirror_state
            assert page.evaluate("localStorage.getItem('bf_reborn_save_v1_fallback')")==oldmirror
            page.reload();ready(page);assert current(page)==mirror_state

            # Synthetic copies deliberately cover all five safeguards.
            fixture=page.evaluate("""async()=>{
              const s=await BFRebornStore.load(),d=s.units.filter(u=>u.unitId===10011);
              d[0].favorite=true;d[1].locked=true;d[2].sphereId='dandelga';d[3].xp=100;
              s.squad[5]=d[4].id;
              const exp=s.units.filter(u=>BFRebornCatalog.getUnit(u.unitId).role==='exp');
              const imp=s.units.filter(u=>BFRebornCatalog.getUnit(u.unitId).role==='imp');
              const bb=s.units.filter(u=>BFRebornCatalog.getUnit(u.unitId).role==='bb');
              exp[0].favorite=true;imp[0].locked=true;bb[0].xp=100;
              await BFRebornStore.save(s);
              return {state:s,target:d[5].id,protected:[...d.slice(0,5),exp[0],imp[0],bb[0]]};
            }""")
            page.reload();ready(page)
            page.locator(".nav-btn[data-nav=unit]").click()
            page.fill("#box-search","10011")
            page.select_option("#box-sort","quantity")
            page.locator("#box-grid .u-card").first.click()
            page.locator("#dlg-unit button:has-text('Open')").first.click()
            assert "Copy #"+fixture["target"] in page.locator("#dlg-unit-body").inner_text()

            def fusion_review():
                page.fill("#fuse-qty","2")
                page.locator("#dlg-unit button:has-text('Review')").click()
            def enhance_review():
                page.locator("#dlg-unit button:has-text('Auto All')").click()
            for mode,review in (("fusion",fusion_review),("enhance",enhance_review)):
                before=current(page)
                predicted=page.evaluate("""([s,id,mode])=>{
                  const E=BFRebornEngine,p=mode==='fusion'?E.previewDuplicateFusion(s,id,2):E.previewAutoEnhance(s,id,'all');
                  return {plan:p.ids,next:mode==='fusion'?E.applyDuplicateFusion(s,id,2,p.ids).state:E.applyAutoEnhance(s,id,'all',p.ids).state};
                }""",[before,fixture["target"],mode])
                assert not set(predicted["plan"]) & {u["id"] for u in fixture["protected"]}
                review()
                page.evaluate("window.quotaKey='current'")
                page.locator("#dlg-confirm-ok").click()
                page.wait_for_function("document.querySelector('#toast').textContent.includes('Injected database quota')")
                assert current(page)==before
                review();page.locator("#dlg-confirm-ok").click()
                page.wait_for_function("prefix=>!document.querySelector('#dlg-confirm').open && document.querySelector('#toast').textContent.startsWith(prefix)",arg="Fused" if mode=="fusion" else "Enhanced")
                assert current(page)==predicted["next"]
                actual={u["id"]:u for u in current(page)["units"]}
                for protected in fixture["protected"]: assert actual[protected["id"]]==protected
            page.reload();ready(page)
            assert current(page)==predicted["next"]
            assert not errors,errors
            assert not remote,remote
            print(f"{width}px PASS: corruption cancel/confirmed quarantine, recovery quota rollback, blocked DB, mirror quota, fusion/enhance rollback and retry, all protection flags")
            ctx.close()

        # A large synthetic box: compare serialized durable journal footprint
        # with the prior two-full-snapshot format; elapsed time is evidence, not a threshold.
        ctx=browser.new_context()
        ctx.add_init_script("("+INIT+")();")
        page=ctx.new_page();page.goto(url);ready(page)
        evidence=page.evaluate("""async()=>{
          let base=await BFRebornStore.load(), n=BigInt(base.lastOwnedId);
          const template=base.units[10];
          while(base.units.length<25000)base.units.push({...template,id:String(++n)});
          base.lastOwnedId=String(n);
          const t=performance.now();await BFRebornStore.save(base);const saveMs=performance.now()-t;
          base=await BFRebornStore.load();
          const next=BFRebornEngine.applyQuestVictory(base,BFRebornCatalog.QUESTS[0].id,()=>0.1).state;
          window.quotaKey='current';let failed=false;
          const begin=performance.now();
          try{await BFRebornStore.settleVictory(base,next)}catch(_){failed=true}
          const stageMs=performance.now()-begin,pending=await pendingRecord();
          const before=await readCurrent();
          const start=performance.now(),recovered=await BFRebornStore.load(),recoveryMs=performance.now()-start;
          return {failed,unchanged:JSON.stringify(base)===JSON.stringify(before),
            exact:JSON.stringify(next)===JSON.stringify(recovered),units:recovered.units.length,
            oldBytes:new TextEncoder().encode(JSON.stringify({base,next})).length,
            newBytes:new TextEncoder().encode(JSON.stringify(pending)).length,
            saveMs,stageMs,recoveryMs};
        }""")
        assert evidence["failed"] and evidence["unchanged"] and evidence["exact"]
        assert evidence["units"]==25002
        assert evidence["newBytes"]<evidence["oldBytes"]*.6,evidence
        print("PASS: large box compact journal",evidence)
        # A staged record written by the prior milestone is still recoverable.
        old_compatible=page.evaluate("""async()=>{
          const base=await BFRebornStore.load();
          const next=BFRebornEngine.applyQuestVictory(base,BFRebornCatalog.QUESTS[0].id,()=>0.1).state;
          await writeRaw('pendingVictory',{base,next});
          return JSON.stringify(await BFRebornStore.load())===JSON.stringify(next);
        }""")
        assert old_compatible
        print("PASS: prior full-snapshot pending journal migration")
        ctx.close();browser.close()
finally:
    srv.shutdown()
