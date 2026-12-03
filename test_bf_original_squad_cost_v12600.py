"""v126: Source-exact 2022 playable original unit cost display with v7 save isolation."""
import hashlib,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
A=R/'app/src/main/assets'
source=json.loads((R/'source_data/bf_global_2022_playable_unit_cost_v126.json').read_text('utf8'))
assert source['schema']=='bf-global-2022-playable-unit-cost-v126'
assert source['sourceZipSha256']=='69c3d919903039d8e8bdfb3327909b7177ae358d177b59db254980c6233776a9'
assert [(r['path'],r['sha256']) for r in source['translatedFiles']]==[
 ('3-mst-translated/F_UNIT_MST_1_Ver1084.json','1146f09489a07b9187cd3f04bf7dc3ef3bb74e35385869534671af95bf8ea645'),
 ('3-mst-translated/F_UNIT_MST_2_Ver1084.json','0696ccda59fccf48598c5267eaeb8a306e994618384151cead38cec6a9195b2b')]
rows=source['records']
assert len(rows)==72 and len({v[0] for v in rows})==72
assert all(isinstance(v,list) and len(v)==3 and all(type(x) is int for x in v) for v in rows)
assert all(v[1]>0 and 2<=v[2]<=6 for v in rows)
assert rows[0]==[10011,2,2] and rows[9]==[10025,25,6] and rows[-1]==[60042,6,3]
assert [v[1:] for v in rows[:12]]==[[2,2],[4,3],[8,4],[10,5],[20,6],[3,2],[5,3],[9,4],[14,5],[25,6],[4,2],[6,3]]
assert all(rows[12*i+j]==[10000*(i+1)+rows[j][0]%10000,rows[j][1],rows[j][2]] for i in range(6) for j in range(12))
digest=hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
assert digest==source['canonicalSHA256']=='ad903ea6923fd71bfd14f50d6bfa566f2391e37a317a053c5236995118a12247'
code=(A/'bf12600_original_squad_cost.js').read_text('utf8')
assert len(code.encode())<65536
assert digest in code and source['sourceZipSha256'] in code
for forbidden in ('localStorage.setItem','saveProgress(', 'P.squad=', 'P.roster=', 'P.evolutions=', 'Math.random','fetch(','XMLHttpRequest'):
 assert forbidden not in code,forbidden
java=(R/'app/src/main/java/org/bravefrontier/offline/MainActivity.java').read_text('utf8')
assert java.index('readPackagedText("bf11200_all_playable_leader_source.js")')<java.index('readPackagedText("bf12600_original_squad_cost.js")')
assert java.index('readPackagedText("bf11500_original_unit_level_caps.js")')<java.index('readPackagedText("bf12600_original_squad_cost.js")')
html=(A/'index.html').read_text('utf8')
with sync_playwright() as playwright:
 browser=playwright.chromium.launch(headless=True,executable_path=shutil.which('chromium') or shutil.which('google-chrome') or shutil.which('google-chrome-stable'),args=['--no-sandbox','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':390,'height':844})
 errors=[]
 page.on('pageerror',lambda err:errors.append(str(err)))
 page.evaluate("""()=>{const db={};let writes=0;window.__v126Writes=()=>writes;
 Object.defineProperty(window,'localStorage',{configurable:true,value:{
 getItem:k=>db[k]??null,setItem:(k,v)=>{writes++;db[k]=String(v)},
 removeItem:k=>{writes++;delete db[k]},
 key:i=>Object.keys(db)[i]??null,get length(){return Object.keys(db).length}}});
 window.alert=()=>{};window.confirm=()=>true;
 HTMLMediaElement.prototype.load=()=>{};HTMLMediaElement.prototype.pause=()=>{};
 HTMLMediaElement.prototype.play=()=>Promise.resolve()}""")
 page.set_content(html,wait_until='load',timeout=90000)
 # v392: load the existing Home before the source-cost module, mirroring
 # Android's established optional injection order without touching the loader.
 page.add_style_tag(path=str(A/'bf_home_nav.css'))
 page.add_script_tag(path=str(A/'bf_home_nav.js'))
 assert page.evaluate('BF_homeNav.current')=='home'
 assert page.evaluate('P.version')==7
 assert page.evaluate("typeof effectiveUnit")=='function'
 page.evaluate("""rows=>{
 const refs=new Map(rows.map(r=>[r[0],{unitId:r[0],rarity:r[2]}]));
 window.BFGlobalPlayableLeadersV11200={source:{forms:72},lookup:id=>refs.get(id)||null};
 }""", rows)
 page.add_script_tag(content=code)
 assert page.evaluate('typeof BFGlobalOriginalSquadCostV12600')=='object'
 observed=page.evaluate('(ids)=>ids.map(id=>BFGlobalOriginalSquadCostV12600.lookup(id))',[10011,10025,60042,123456789])
 assert observed[:3]==[{'unitId':10011,'cost':2,'rarity':2,'original2022':True,'displayOnly':True},{'unitId':10025,'cost':25,'rarity':6,'original2022':True,'displayOnly':True},{'unitId':60042,'cost':6,'rarity':3,'original2022':True,'displayOnly':True}]
 assert observed[3] is None
 assert page.locator('#bf12600-original-squad-cost').count()==1
 assert page.locator('#bf12600-original-squad-cost summary').count()==1
 assert page.locator('#bf12600-home-squad-cost').count()==1
 assert page.locator('#bf12600-home-squad-cost').get_attribute('role')=='status'
 assert page.locator('#bf12600-home-squad-cost').get_attribute('aria-live')=='polite'
 disclosure=page.locator('#bf-home-squad-reference')
 cost_note=page.locator('#bf12600-home-squad-cost')
 page.wait_for_function("""() => {const d=document.getElementById('bf-home-squad-reference');
   const e=document.getElementById('bf12600-home-squad-cost');
   return !!d && !!e && !d.hidden && d.querySelector('.bf-home-squad-reference-body')?.contains(e);}""")
 # v640: the squad source-notes disclosure (same live node) is on Menu.
 assert page.evaluate("!!document.getElementById('bf-home-squad-reference').closest('#bf-menu-home-extras')")
 page.locator('.bf-navbar button[data-bf-goto="menu"]').click()
 assert disclosure.count()==1 and not disclosure.evaluate('(e)=>e.open')
 assert disclosure.locator('summary').is_visible()
 assert not cost_note.is_visible()
 before=page.evaluate("""()=>({p:JSON.stringify(P),session:JSON.stringify(S),
   save:localStorage.getItem('bf_global_offline_demo_v7'),writes:window.__v126Writes()})""")
 disclosure.locator('summary').click()
 assert disclosure.evaluate('(e)=>e.open') and cost_note.is_visible()
 scenarios=page.evaluate("""()=>{
 const saved={roster:P.roster,squad:P.squad,evolutions:P.evolutions};
 try{
   P.roster=[10011,20011];P.squad=[10011,20011,null,null,null,null];P.evolutions={};
   const base=BFGlobalOriginalSquadCostV12600.snapshot();
   P.evolutions={10011:10015,20011:20015};
   const evolved=BFGlobalOriginalSquadCostV12600.refresh();
   P.evolutions={10011:123456789};
   const unknown=BFGlobalOriginalSquadCostV12600.refresh();
   return {base,evolved,unknown};
 }finally{P.roster=saved.roster;P.squad=saved.squad;P.evolutions=saved.evolutions;
   BFGlobalOriginalSquadCostV12600.refresh();}
 }""")
 assert scenarios['base']['originalSquadCost']==4 and scenarios['base']['count']==2 and scenarios['base']['complete']
 assert scenarios['evolved']['originalSquadCost']==40 and scenarios['evolved']['rows'][0]['unitId']==10015
 assert scenarios['evolved']['rows'][1]['unitId']==20015
 assert scenarios['unknown']['complete'] is False and scenarios['unknown']['count']==1
 assert scenarios['unknown']['originalSquadCost']==2 and len(scenarios['unknown']['unsupported'])==1
 assert scenarios['unknown']['capacityKnown'] is False and scenarios['unknown']['originalCapacityLimit'] is None
 # v392: real Home player-facing source reference must update on the existing
 # refresh hook; do not infer or enforce the unrecovered summoner cap.
 # Test memory mutations occur only in this synthetic browser profile.
 home=page.evaluate("""()=>{
   const el=document.getElementById('bf12600-home-squad-cost'),
     old={squad:P.squad,roster:P.roster,evolutions:P.evolutions};
   try{
     P.roster=[10011,20011];P.squad=[10011,20011];P.evolutions={};
     BFGlobalOriginalSquadCostV12600.refresh();
     const known=el.textContent;
     P.evolutions={10011:123456789};
     BFGlobalOriginalSquadCostV12600.refresh();
     const unknown=el.textContent;
     P.squad=[];P.evolutions={};
     BFGlobalOriginalSquadCostV12600.refresh();
     const empty=el.textContent;
     return {known,unknown,empty,home:BF_homeNav.current,
       bounds:(()=>{const r=el.getBoundingClientRect();return {left:r.left,right:r.right}})()};
   }finally{
     P.squad=old.squad;P.roster=old.roster;P.evolutions=old.evolutions;
     BFGlobalOriginalSquadCostV12600.refresh();
   }
 }""")
 assert 'SQUAD COST · 4 (2 verified units) · capacity unknown' in home['known'],home
 assert 'SOURCE INCOMPLETE' in home['unknown'] and '1 unverified' in home['unknown'],home
 assert 'NO OWNED UNITS SELECTED' in home['empty'],home
 # v640: the same live cost note is read on the Menu route.
 assert home['home']=='menu' and 0<=home['bounds']['left']<home['bounds']['right']<=390,home
 page.set_viewport_size({'width':320,'height':844})
 bounds=page.locator('#bf12600-home-squad-cost').bounding_box()
 assert bounds and bounds['x']>=-0.5 and bounds['x']+bounds['width']<=320.5,bounds
 page.add_script_tag(content=code)
 assert cost_note.count()==1 and cost_note.is_visible()
 # Collapsing must hide the live content; reopening must preserve its identity.
 disclosure.locator('summary').click()
 assert not disclosure.evaluate('(e)=>e.open') and not cost_note.is_visible()
 disclosure.locator('summary').click()
 assert disclosure.evaluate('(e)=>e.open') and cost_note.is_visible()
 assert cost_note.get_attribute('role')=='status'
 after=page.evaluate("""()=>({p:JSON.stringify(P),session:JSON.stringify(S),
   save:localStorage.getItem('bf_global_offline_demo_v7'),writes:window.__v126Writes()})""")
 assert after==before,(before,after)
 detail=page.locator('#bf12600-home-cost-details')
 assert detail.is_visible()
 stable=page.evaluate('JSON.stringify(P)')
 detail.locator('summary').focus();page.keyboard.press('Enter')
 assert detail.evaluate('(e)=>e.open')
 expected_rows=page.evaluate('BFGlobalOriginalSquadCostV12600.snapshot().rows')
 lines=page.locator('#bf12600-home-cost-rows li').all_text_contents()
 assert len(lines)==len(expected_rows)
 for row,line in zip(expected_rows,lines):
  assert f"Slot {row['slot']} · #{row['unitId']} · {row['rarity']}★ · cost {row['cost']}"==line
 for width in (320,390,540):
  page.set_viewport_size({'width':width,'height':844})
  assert detail.locator('summary').bounding_box()['height']>=44
  assert detail.evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth')
 invalid=page.evaluate("""()=>{const old=P.squad;try{P.squad=[old[0],old[0]];BFGlobalOriginalSquadCostV12600.refresh();return document.querySelector('#bf12600-home-cost-rows').textContent}finally{P.squad=old;BFGlobalOriginalSquadCostV12600.refresh()}}""")
 assert 'unavailable' in invalid
 assert page.evaluate('JSON.stringify(P)')==stable
 assert not errors,errors
 browser.close()
print('PASS v126: 72 original 2022 playable unit cost/rarity values, live squad sums, incomplete-source rejection and v7 saves unchanged')
