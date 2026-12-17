from pathlib import Path
import http.server, threading, os, functools
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/original_app/'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
    for width in [320,393,800]:
        ctx=browser.new_context(viewport={'width':width,'height':800})
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url);page.wait_for_selector('.card')
        assert page.locator('#energy').inner_text()=='∞'
        assert '126 owned' in page.locator('#count').inner_text()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.fill('#search','Force');assert page.locator('.card').count()==0
        page.fill('#search','Ember');assert page.locator('.card').count()==3
        page.select_option('#sort','quantity')
        card=page.locator('.card').first;assert card.locator('.quantity').inner_text()=='×32'
        assert card.locator('.typing').bounding_box()['y']>=card.locator('.portrait').bounding_box()['y']+card.locator('.portrait').bounding_box()['height']-1
        card.click();assert page.locator('#detail[open]').count()==1
        assert page.locator('#detail .detail-row').count()==30
        page.locator('#detail button:has-text("Next")').click();assert page.locator('#detail .detail-row').count()==2
        page.locator('#detail button:has-text("Previous")').click()
        page.locator('#detail button:has-text("Open")').first.click()
        page.fill('#fusion-qty','20');page.locator('#detail button:has-text("Review")').click()
        assert '20 duplicates' in page.locator('#review-body').inner_text()
        assert '40 credits' in page.locator('#review-body').inner_text()
        page.locator('#review summary').click()
        assert 'Review exact owned IDs (20)' in page.locator('#review summary').inner_text()
        page.locator('#confirm').click()
        page.wait_for_function("document.querySelector('#count').textContent.includes('106 owned')")
        assert 'Lv. 5' in page.locator('#grid').inner_text()
        page.locator('#detail button:has-text("All materials")').click()
        assert 'EXP: 95' in page.locator('#review-body').inner_text()
        page.locator('#confirm').click()
        page.wait_for_function("document.querySelector('#detail-body').textContent.includes('25 EXP')")
        page.locator('[data-close=detail]').click()
        page.reload();page.wait_for_selector('.card')
        assert '106 owned' in page.locator('#count').inner_text()
        assert 'Lv. 100' in page.locator('#grid').inner_text()
        assert page.locator('#energy').inner_text()=='∞'
        page.fill('#search','Ember');page.select_option('#sort','quantity');page.locator('.card').first.click()
        page.locator('#detail button:has-text("Open")').first.click()
        page.locator('#detail button:has-text("Favorite")').click()
        page.wait_for_function("document.querySelector('#detail-body').textContent.includes('Unfavorite')")
        page.locator('[data-close=detail]').click()
        assert page.locator('.card').count()==5
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if width==393: page.screenshot(path='/tmp/haven-393.png',full_page=True)
        assert not errors,errors
        ctx.close();print(f'{width}px name search, split stack, fusion, enhancement, persistence PASS')
    ctx=browser.new_context();page=ctx.new_page();page.goto(url)
    result=page.evaluate('''async()=>{
      const M=CollectionModel,a=await CollectionStore.open('original-collection-v1-test-atomic'),b=await CollectionStore.open('original-collection-v1-test-atomic');
      const initial=await a.read(),same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
      const c={kind:'acquire',requestId:'first',revision:initial.revision,form:'1',type:'Force',quantity:1000};
      let rolled=false;try{await a.commit(c,{testAbortAfterWrite:true})}catch{rolled=true}
      const unchanged=same(await a.read(),initial),first=await a.commit(c),replay=await b.commit(c);
      let conflict=false;try{await b.commit({...c,quantity:999})}catch{conflict=true}
      let s=await a.read();const concurrent=await Promise.allSettled([a.commit({...c,requestId:'r1',revision:s.revision}),b.commit({...c,requestId:'r2',revision:s.revision})]);
      for(let i=0;i<8;i++){s=await a.read();await a.commit({...c,requestId:'b'+i,revision:s.revision})}
      s=await a.read();const target=M.cards(s,'Ember','quantity')[0].units[0].id,p=M.previewFusion(s,target,400),f={kind:'fusion',requestId:'fusion',revision:s.revision,target,quantity:400,ids:p.ids};
      let fusionRollback=false;try{await a.commit(f,{testAbortAfterWrite:true})}catch{fusionRollback=same(await a.read(),s)}
      await a.commit(f);const after=await b.read();a.close();b.close();const reopened=await CollectionStore.open('original-collection-v1-test-atomic'),persisted=same(await reopened.read(),after);reopened.close();
      return {rolled,unchanged,replay:replay.replayed,conflict,oneWriter:concurrent.filter(x=>x.status==='fulfilled').length===1,large:s.units.length===10126,fusionRollback,consumed:after.units.length===9726,energy:after.energy===initial.energy,persisted}
    }''')
    assert all(result.values()),result
    print(f'{len(result)} actual IndexedDB checks PASS: {result}')
    ctx.close();browser.close()
srv.shutdown()
