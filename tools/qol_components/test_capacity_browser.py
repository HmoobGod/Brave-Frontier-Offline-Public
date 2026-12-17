from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import sync_playwright, expect

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path(__file__).parent)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/preview.html'
try:
    with sync_playwright() as p:
        path=os.environ.get('CHROMIUM_PATH');browser=p.chromium.launch(**({'executable_path':path} if path else {}))
        page=browser.new_page(viewport={'width':393,'height':852});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'?mode=practice&inventory=large')
        expect(page.locator('#practice-status')).to_contain_text('Save revision: 1')
        expect(page.locator('#summary')).to_contain_text('5001 owned copies')
        for i in range(1,6):
            page.get_by_role('button',name='Add practice copies').click()
            expect(page.locator('#summary')).to_contain_text(f'{5001+1000*i} owned copies')
            expect(page.locator('#message')).to_contain_text('Added 1000 practice copies')
        expect(page.locator('#practice-status')).to_have_text('Practice credits: 100 · Target XP: 0 · Save revision: 6')
        page.reload();expect(page.locator('#summary')).to_contain_text('10001 owned copies')
        expect(page.locator('.status')).to_contain_text('∞')
        page.locator('#search').fill('Practice unit');card=page.get_by_role('button',name='Practice unit, Balanced, 5000 copies',exact=True);expect(card).to_be_visible();card.click()
        expect(page.locator('#detail input[type=checkbox]')).to_have_count(30)
        page.locator('#quantity').fill('5');page.locator('#add').click()
        page.get_by_role('button',name='Review selection').click();expect(page.locator('#review')).to_contain_text('Exact copy IDs: 5002, 5003, 5004, 5005, 5006')
        page.get_by_role('button',name='Confirm practice fusion').click();expect(page.locator('#message')).to_contain_text('Practice fusion committed: 5 copies, +50 XP. Saved.')
        expect(page.locator('#summary')).to_contain_text('9996 owned copies')
        page.reload();expect(page.locator('#summary')).to_contain_text('9996 owned copies');expect(page.locator('#practice-status')).to_have_text('Practice credits: 95 · Target XP: 50 · Save revision: 7')
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        assert not errors,errors
        evidence=page.evaluate('''async()=>{
          const unit=(id,extra={})=>({id:String(id),form:'1',name:'Test',type:'Swift',typeKey:'swift',level:1,protectionKnown:true,locked:false,favorite:false,assigned:false,equipped:false,progressed:false,eligible:true,...extra});
          const seed=PracticeStore.initial([unit(1,{locked:true}),unit(2),unit(3),unit(4)]);
          const db=await PracticeStore.open(seed,'original-inventory-practice-v1-capacity-test');let checks=0;
          const check=(v,m)=>{checks++;if(!v)throw Error(m)};
          const reject=async(f,fragment)=>{checks++;try{await f()}catch(e){if(String(e).includes(fragment))return;throw e}throw Error('Expected rejection '+fragment)};
          const grant=(requestId,revision,quantity)=>({requestId,revision,quantity});
          const before=JSON.stringify(await db.read());await reject(()=>db.acquire(grant('add','1',1000),{testAbortAfterStateWrite:true}),'Injected rollback');check(JSON.stringify(await db.read())===before,'Acquisition rollback changed save');
          const a=await db.acquire(grant('add','1',1000));check(a.acquired.length===1000&&a.acquired[0]==='5'&&a.acquired.at(-1)==='1004','Incorrect acquired IDs');const after=JSON.stringify(await db.read());
          const replay=await db.acquire(grant('add','1',1000));check(replay.replayed&&JSON.stringify(await db.read())===after,'Replay changed save');
          await reject(()=>db.acquire(grant('add','1',1)),'Request ID conflicts');await reject(()=>db.acquire(grant('stale','1',1)),'Stale inventory');
          await reject(()=>db.commit({requestId:'add',revision:'2',target:'2',picks:[{id:'3',explicit:true}],investedApproved:false}),'Request ID conflicts');
          const db2=await PracticeStore.open(seed,'original-inventory-practice-v1-capacity-test');check(JSON.stringify(await db2.read())===after,'Save reset on reopen');
          const race=await Promise.allSettled([db.acquire(grant('raceA','2',1000)),db2.acquire(grant('raceB','2',1000))]);check(race.filter(x=>x.status==='fulfilled').length===1&&race.filter(x=>x.status==='rejected'&&String(x.reason).includes('Stale inventory')).length===1,'Concurrent ownership grant collision');
          const final=await db.read();check(final.units.length===2004&&new Set(final.units.map(u=>u.id)).size===2004&&final.lastOwnedId==='2004','Lost or duplicated owned records');check(final.units[0].locked&&final.energy==='99999'&&final.credits===100,'Old state mutated');db.close();db2.close();
          // Create a real QOL3-shaped legacy practice DB whose highest copy was consumed.
          const legacyName='original-inventory-practice-v1-capacity-legacy',legacy={...PracticeStore.initial([unit(1),unit(2)])};delete legacy.lastOwnedId;legacy.revision='2';
          await new Promise((res,rej)=>{const r=indexedDB.open(legacyName,1);r.onupgradeneeded=()=>{r.result.createObjectStore('state');r.result.createObjectStore('journal')};r.onerror=()=>rej(r.error);r.onsuccess=()=>{const db=r.result,tx=db.transaction(['state','journal'],'readwrite');tx.objectStore('state').add(legacy,'current');tx.objectStore('journal').add({fingerprint:'legacy',receipt:{target:'1',consumed:['999'],revision:'2'}},'prior');tx.oncomplete=()=>{db.close();res()};tx.onabort=()=>rej(tx.error)}});
          const migrated=await PracticeStore.open(seed,legacyName),saved=await migrated.read();check(saved.lastOwnedId==='999'&&saved.units.length===2&&saved.revision==='2','Legacy migration lost record or high-water mark');
          const newGrant=await migrated.acquire(grant('new','2',1));check(newGrant.acquired[0]==='1000','Reused a consumed legacy ID');migrated.close();return checks;
        }''')
        print(f'{evidence} actual no-capacity IndexedDB checks PASS')
        print('1 acquisition, 10001-copy persistence and fusion UI suite PASS')
        browser.close()
finally:
    server.shutdown();server.server_close()
