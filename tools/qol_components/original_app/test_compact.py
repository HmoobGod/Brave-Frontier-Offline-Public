from pathlib import Path
import functools, http.server, os, threading
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent.parent
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/original_app/'
shots=Path(os.environ.get('HAVEN_SCREENSHOTS','/tmp/haven-compact'));shots.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
    for width,columns in [(320,5),(393,5),(800,7)]:
        ctx=browser.new_context(viewport={'width':width,'height':850})
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url);page.wait_for_selector('.card')
        assert page.locator('#grid').evaluate("(el)=>getComputedStyle(el).gridTemplateColumns.split(' ').length")==columns
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.locator('.card').count()==11
        assert page.locator('.card[data-protected=true]').count()==4
        assert page.locator('.card[data-protected=true] .quantity').count()==0
        assert page.locator('.card .portrait-art').count()==11
        assert page.evaluate("""async()=>{const i=new Image();i.src='art/haven-portraits-v1.webp';await i.decode();return i.naturalWidth===750&&i.naturalHeight===750}""")
        assert page.locator('.card[data-form="6"] .portrait-art').first.evaluate("e=>getComputedStyle(e).backgroundPosition")=='100% 100%'
        assert page.locator('.card').first.bounding_box()['width']>=44
        assert page.locator('.card .typing').evaluate_all("els=>els.every(e=>e.scrollWidth<=e.clientWidth)")
        assert page.locator('.card .card-info small').evaluate_all("els=>els.every(e=>e.scrollWidth<=e.clientWidth)")
        assert page.locator('.card:has-text("PARTY")').count()==1
        page.screenshot(path=str(shots/f'collection-{width}.png'),full_page=True)
        initial=page.evaluate("""async()=>{const s=await CollectionStore.open(),x=await s.read();s.close();return JSON.stringify(x)}""")
        page.click('#copies');assert page.locator('.card').count()==30
        assert page.locator('#copies').get_attribute('aria-pressed')=='true'
        assert page.locator('.card .quantity').count()==0
        page.select_option('#sort','recent')
        assert page.locator('.card').first.get_attribute('data-key')=='id:126'
        page.click('#restack');page.wait_for_function("document.querySelector('#copies').getAttribute('aria-pressed')==='false'")
        assert page.locator('.card').count()==11
        assert page.evaluate("""async()=>{const s=await CollectionStore.open(),x=await s.read();s.close();return JSON.stringify(x)}""")==initial
        page.fill('#search','Force');assert page.locator('.card').count()==0
        page.fill('#search','Ember');assert page.locator('.card').count()==3
        page.select_option('#sort','quantity')
        page.locator('.card').first.click()
        page.locator('#detail button:has-text("Open")').first.click()
        assert page.locator('.material-card:not(:disabled)').count()==1
        assert page.locator('.material-card:disabled').count()>0
        assert page.locator('.material-card:not(:disabled)').get_attribute('data-eligible')=='31'
        page.fill('.material-search','Force');assert page.locator('.material-card').count()==0
        page.fill('.material-search','Ember');assert page.locator('.material-card').count()==3
        assert page.locator('.material-card:disabled').count()==2
        page.locator('.material-card:not(:disabled)').click()
        assert page.locator('#fusion-qty').input_value()=='31'
        assert '62 credits' in page.locator('#detail-body').inner_text()
        page.locator('#detail button:has-text("Review")').click()
        assert '31 duplicates' in page.locator('#review-body').inner_text()
        page.locator('[data-close=review]').click()
        assert page.evaluate("""async()=>{const s=await CollectionStore.open(),x=await s.read();s.close();return JSON.stringify(x)}""")==initial
        page.locator('[data-close=detail]').click()
        # External same-origin authority updates are picked up by manual read-only restack.
        page.evaluate("""async()=>{const s=await CollectionStore.open(),x=await s.read();await s.commit({kind:'acquire',form:'1',type:'Force',quantity:2,revision:x.revision,requestId:'external-acquisition'});s.close()}""")
        page.click('#restack');page.wait_for_function("document.querySelector('#count').textContent.includes('128 owned')")
        assert page.locator('.card .quantity').first.inner_text()=='×34'
        assert page.locator('#search').input_value()=='Ember'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        ctx.close();print(f'{width}px compact grid, portraits, labels, read-only restack, protected material selection PASS')
    browser.close()
srv.shutdown()
