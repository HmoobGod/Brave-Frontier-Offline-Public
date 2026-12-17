from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import sync_playwright, expect

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path(__file__).parent)))
thread=Thread(target=server.serve_forever,daemon=True);thread.start()
url=f'http://127.0.0.1:{server.server_port}/preview.html'
try:
    with sync_playwright() as p:
        path=os.environ.get('CHROMIUM_PATH')
        browser=p.chromium.launch(**({'executable_path':path} if path else {}))
        context=browser.new_context(viewport={'width':393,'height':852})
        page=context.new_page();errors=[];page.on('pageerror', lambda e:errors.append(str(e)))
        page.goto(url+'?mode=practice')
        expect(page.locator('#practice-status')).to_have_text('Practice credits: 100 · Target XP: 0 · Save revision: 1')
        page.get_by_role('button',name='Nova, Swift, 5 copies',exact=True).click()
        page.locator('#quantity').fill('2');page.locator('#add').click()
        page.get_by_role('button',name='Review selection').click()
        page.get_by_role('button',name='Confirm practice fusion').click()
        expect(page.locator('#message')).to_contain_text('Practice fusion committed: 2 copies, +20 XP. Saved.')
        expect(page.locator('#summary')).to_contain_text('12 owned copies')
        expect(page.locator('#practice-status')).to_have_text('Practice credits: 98 · Target XP: 20 · Save revision: 2')
        expect(page.locator('.status')).to_contain_text('∞')
        page.reload();expect(page.locator('#practice-status')).to_have_text('Practice credits: 98 · Target XP: 20 · Save revision: 2')
        page.get_by_role('button',name='Nova, Swift, 3 copies',exact=True).click()
        expect(page.get_by_role('checkbox',name='Select copy 4',exact=True)).to_be_disabled()
        assert page.get_by_role('checkbox',name='Select copy 2',exact=True).count()==0
        assert page.get_by_role('checkbox',name='Select copy 3',exact=True).count()==0
        assert not errors, errors
        # Exercise actual IndexedDB transactions, not mock storage. Distinct synthetic test database.
        evidence=page.evaluate('''async()=>{
          const unit=(id,extra={})=>({id:String(id),form:'1',name:'Test',type:'Swift',typeKey:'swift',level:1,protectionKnown:true,locked:false,favorite:false,assigned:false,equipped:false,progressed:false,eligible:true,...extra});
          const seed=PracticeStore.initial([unit(1),unit(2),unit(3),unit(4,{locked:true}),unit(5),unit(6),unit(7,{progressed:true})]);
          const db=await PracticeStore.open(seed,'original-inventory-practice-v1-transaction-test');
          const cmd=(requestId,revision,id,explicit=false,investedApproved=false)=>({requestId,revision,target:'1',picks:[{id,explicit}],investedApproved});
          const before=JSON.stringify(await db.read());let checks=0;
          const check=(v,m)=>{checks++;if(!v)throw Error(m)};
          const reject=async(f,fragment)=>{checks++;try{await f()}catch(e){if(String(e).includes(fragment))return;throw e}throw Error('Expected rejection: '+fragment)};
          await reject(()=>db.commit(cmd('rollback','1','2'),{testAbortAfterStateWrite:true}),'Injected rollback');
          check(JSON.stringify(await db.read())===before,'Partial state escaped rollback');
          const ok=await db.commit(cmd('rollback','1','2'));check(ok.replayed===false&&ok.revision==='2','Retry did not commit');
          const after=JSON.stringify(await db.read());const replay=await db.commit(cmd('rollback','1','2'));check(replay.replayed===true,'Missing idempotency');check(JSON.stringify(await db.read())===after,'Replay mutated save');
          await reject(()=>db.commit(cmd('rollback','1','3')),'Request ID conflicts');
          await reject(()=>db.commit(cmd('stale','1','3')),'Stale inventory');
          await reject(()=>db.commit(cmd('protected','2','4',true)),'Protected or no longer eligible');
          await reject(()=>db.commit(cmd('invested','2','7',true)),'Confirm invested copies');
          check(JSON.stringify(await db.read())===after,'Rejected command changed state');
          const db2=await PracticeStore.open(seed,'original-inventory-practice-v1-transaction-test');
          check(JSON.stringify(await db2.read())===after,'Reopening replaced persisted save');
          const result=await Promise.allSettled([db.commit(cmd('race1','2','3')),db2.commit(cmd('race2','2','5'))]);
          check(result.filter(r=>r.status==='fulfilled').length===1,'Race committed twice or neither');
          check(result.filter(r=>r.status==='rejected'&&String(r.reason).includes('Stale inventory')).length===1,'Race loser not stale');
          const final=await db.read();check(final.revision==='3'&&final.units.length===5&&final.credits===98&&final.energy==='99999','Race violated save invariants');
          check(final.units.find(u=>u.id==='1').xp===20&&final.units.some(u=>u.id==='4'),'Wrong reward or protected copy lost');
          db.close();db2.close();return checks;
        }''')
        print(f'{evidence} actual IndexedDB transaction checks PASS')
        context.close()
        for width in [320,393,800]:
            page=browser.new_page(viewport={'width':width,'height':852})
            errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
            page.goto(url+'?inventory=large')
            expect(page.locator('#summary')).to_contain_text('102 matching cards · 5001 owned copies')
            expect(page.locator('.card')).to_have_count(24)
            expect(page.locator('#pageNumber')).to_have_text('Page 1 of 5')
            page.locator('#nextPage').click();expect(page.locator('#pageNumber')).to_have_text('Page 2 of 5')
            page.locator('#prevPage').click()
            page.get_by_role('button',name='Mass Demo, Swift, 3000 copies',exact=True).click()
            expect(page.locator('#detail input[type=checkbox]')).to_have_count(30)
            page.get_by_role('button',name='Next copies').click()
            expect(page.get_by_role('checkbox',name='Select copy 31',exact=True)).to_be_visible()
            page.locator('#quantity').fill('2');page.locator('#add').click()
            expect(page.locator('#preview')).to_contain_text('Mass Demo · Swift · #2')
            expect(page.locator('#preview')).to_contain_text('Mass Demo · Swift · #3')
            page.locator('#target-search').fill('#5001')
            expect(page.locator('#target option')).to_have_count(2)
            page.locator('#target').select_option('5001')
            expect(page.locator('#preview')).to_contain_text('0/5')
            page.locator('#group').click()
            expect(page.locator('#summary')).to_contain_text('5001 matching cards')
            expect(page.locator('.card')).to_have_count(24)
            expect(page.locator('#pageNumber')).to_have_text('Page 1 of 209')
            page.locator('#search').fill('Unit 100');expect(page.locator('#summary')).to_contain_text('1 matching cards')
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            assert not errs, errs
            page.close()
        browser.close()
    print('1 practice save UI persistence suite + 3 large inventory viewport suites PASS')
finally:
    server.shutdown();server.server_close()
