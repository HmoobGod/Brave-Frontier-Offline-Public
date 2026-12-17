'use strict';
const M=CollectionModel,$=id=>document.getElementById(id), PAGE=30, COPY_PAGE=30, MATERIAL_PAGE=10;
let store,state,page=0,copyPage=0,activeKey=null,targetId=null,pending=null,busy=false,individual=false;
let cardCache={key:'',cards:[]};
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
function btn(text,fn,cls=''){const b=el('button',cls,text);b.addEventListener('click',fn);return b}
function message(text){$('status').textContent=text}
function error(e){const text=e&&e.message?e.message:String(e);message(text);for(const d of document.querySelectorAll('dialog[open] .dialog-error'))d.textContent=text}
function form(u){return M.FORMS.find(f=>f.id===u.form)}
function flags(u){return [u.favorite?'★ Favorite':'',u.locked?'Locked':'',u.assigned?'Squad':'',u.equipped?'Equipped':'',M.invested(u)?'Invested':''].filter(Boolean).join(' · ')}
function counts(n){return n.toLocaleString()}
function displayCards(){
 const query=$('search').value,sort=$('sort').value;
 const cacheKey=state.revision+'|'+query+'|'+sort+'|'+(individual?'1':'0');
 if(cardCache.key===cacheKey)return cardCache.cards;
 const cards=M.cards(state,query,sort);
 let result=cards;
 if(individual){
  const copies=cards.flatMap(c=>c.units.map(u=>({key:'id:'+u.id,units:[u],form:c.form})));
  const cmp={name:()=>0,rarity:(a,b)=>b.form.rarity-a.form.rarity,level:(a,b)=>M.level(b.units[0])-M.level(a.units[0]),recent:(a,b)=>M.compareId(b.units[0].id,a.units[0].id),quantity:()=>0};
  result=copies.sort((a,b)=>cmp[sort](a,b)||a.form.name.localeCompare(b.form.name)||a.units[0].type.localeCompare(b.units[0].type)||M.compareId(a.units[0].id,b.units[0].id));
 }
 cardCache={key:cacheKey,cards:result};
 return result;
}
function tile(c,click,material=false,eligibleCount=null){
 const u=c.units[0],b=btn('',click,material?'collection-tile material-card':'collection-tile card');
 b.dataset.key=c.key;b.dataset.form=c.form.id;b.dataset.protected=String(M.protectedUnit(u));b.dataset.invested=String(M.invested(u));
 b.setAttribute('aria-label',c.form.name+' '+u.type+' '+c.units.length+' copies · Level '+M.level(u)+(flags(u)?' '+flags(u):''));
 b.title=c.form.name+' · '+u.type+' · Lv. '+M.level(u)+(flags(u)?' · '+flags(u):'');
 const p=el('div','portrait');p.style.setProperty('--hue',c.form.color);const sigil=el('span','sigil',c.form.glyph);sigil.setAttribute('aria-hidden','true');p.append(sigil);
 const count=eligibleCount===null?c.units.length:eligibleCount;
 if(count>1)p.append(el('span','quantity','×'+counts(count)));
 if(flags(u)){const marks=[u.assigned?'PARTY':'',u.favorite?'★':'',u.locked?'LOCK':'',u.equipped?'GEAR':'',M.invested(u)&&!M.protectedUnit(u)?'◆':''].filter(Boolean);const flag=el('span','flag',marks.join(' '));flag.title=flags(u);p.append(flag)}
 const info=el('div','card-info');info.append(el('strong','',c.form.name),el('small','', 'Lv. '+M.level(u)));
 b.append(p,el('span','typing',u.type),info);return b;
}
function render(){
 $('energy').textContent=M.energyText(state.energy,true,true);$('credits').textContent=counts(state.credits);
 const cards=displayCards(),pages=Math.max(1,Math.ceil(cards.length/PAGE));page=Math.min(page,pages-1);
 $('count').textContent=counts(state.units.length)+' owned · '+counts(cards.length)+' cards';
 $('copies').setAttribute('aria-pressed',String(individual));
 const frag=document.createDocumentFragment();
 for(const c of cards.slice(page*PAGE,(page+1)*PAGE))frag.append(tile(c,()=>openCard(c.key)));
 if(!cards.length)frag.append(el('p','empty','No matching units.'));
 $('grid').replaceChildren(frag);
 $('page').textContent=(page+1)+' / '+pages;$('prev').disabled=page===0;$('next').disabled=page>=pages-1;
}
function openCard(key){$('detail').querySelector('.dialog-error').textContent='';activeKey=key;targetId=key.startsWith('id:')?key.slice(3):null;copyPage=0;renderDetail();if($('detail-body').childElementCount)$('detail').showModal()}
function renderDetail(){
 const body=$('detail-body');body.replaceChildren();
 if(targetId!==null){const u=state.units.find(u=>u.id===targetId);if(!u){$('detail').close();return}renderUnit(body,u);return}
 const c=M.cards(state).find(c=>c.key===activeKey);
 if(!c){$('detail').close();return}
 if(c.units.length===1){targetId=c.units[0].id;renderUnit(body,c.units[0]);return}
 $('detail-title').textContent=c.form.name+' · '+c.units[0].type;
 body.append(el('p','',counts(c.units.length)+' untouched copies'));
 const max=Math.max(1,Math.ceil(c.units.length/COPY_PAGE));copyPage=Math.min(copyPage,max-1);
 const frag=document.createDocumentFragment();
 for(const u of c.units.slice(copyPage*COPY_PAGE,(copyPage+1)*COPY_PAGE)){const r=el('div','detail-row');const label=el('div');label.append(el('strong','','Copy #'+u.id),el('small','','Lv. '+M.level(u)));r.append(label,btn('Open',()=>{targetId=u.id;renderDetail()}));frag.append(r)}
 body.append(frag);
 const nav=el('div','pages'),p=btn('Previous',()=>{copyPage--;renderDetail()}),n=btn('Next',()=>{copyPage++;renderDetail()});p.disabled=copyPage===0;n.disabled=copyPage>=max-1;nav.append(p,el('span','',(copyPage+1)+' / '+max),n);body.append(nav);
}
function statGrid(data,compare=null){const g=el('div','stats');for(const [k,v] of Object.entries(data)){const changed=compare&&compare[k]!==v;const a=el('div',changed?'stat changed':'stat');a.append(el('small','',k.toUpperCase()),el('b','',changed?counts(v)+' (+'+counts(v-compare[k])+')':counts(v)));g.append(a)}return g}
function section(title){const s=el('section','section');s.append(el('h3','',title));return s}
function renderUnit(body,u){
 $('detail-title').textContent=form(u).name;body.append(el('p','',u.type+' · Copy #'+u.id+(flags(u)?' · '+flags(u):'')),statGrid(M.stats(u)));
 const actions=el('div','actions');actions.append(btn(u.favorite?'★ Unfavorite':'☆ Favorite',()=>setFlag(u,'favorite')),btn(u.locked?'Unlock':'Lock',()=>setFlag(u,'locked')));body.append(actions);
 const fusion=section('Duplicate fusion');const max=M.maximum(state,u.id);fusion.append(el('p','',counts(M.eligible(state,u).length)+' eligible untouched duplicates · '+counts(max)+' useful and affordable'));
 const row=el('div','formrow'),qty=el('input');qty.type='number';qty.min='1';qty.max=String(max);qty.value=String(max?1:0);qty.id='fusion-qty';qty.setAttribute('aria-label','Fusion material quantity');qty.disabled=max===0;
 const live=el('div','muted');const review=btn('Review',()=>{try{const p=M.previewFusion(state,u.id,Number(qty.value));showReview({kind:'fusion',target:u.id,quantity:p.quantity,ids:p.ids},p,u)}catch(e){error(e)}},'primary');review.disabled=max===0;
 const refresh=()=>{let selected=0;try{const p=M.previewFusion(state,u.id,Number(qty.value));selected=p.quantity;live.textContent='Level '+p.before.level+' → '+p.after.level+' · '+counts(p.quantity*20)+' XP · '+counts(p.cost)+' credits';review.disabled=false}catch(e){live.textContent=max?(Number(qty.value)===0?'Select a material quantity':e.message):'No eligible useful duplicates';review.disabled=true}
 for(const b of picker.querySelectorAll('.material-card')){const active=!b.disabled&&selected>0;b.setAttribute('aria-pressed',String(active));b.dataset.selected=active?String(selected):''}
 };
 qty.addEventListener('input',refresh);
 const step=delta=>{const cur=Math.max(0,Number(qty.value)||0);qty.value=String(Math.min(max,cur+delta));refresh()};
 const plus1=btn('+1',()=>step(1));plus1.disabled=!max;
 const plus10=btn('+10',()=>step(10));plus10.disabled=max<10;
 const maxBtn=btn('Max',()=>{qty.value=String(max);refresh()});maxBtn.disabled=!max;
 const clearBtn=btn('Clear',()=>{qty.value='0';refresh()});clearBtn.disabled=!max;
 row.append(qty,plus1,plus10,maxBtn,clearBtn,review);
 const picker=el('div','ingredient-grid'),materialSearch=el('input','material-search');materialSearch.type='search';materialSearch.placeholder='Search ingredients by name';materialSearch.setAttribute('aria-label','Search ingredient names');
 const materialNav=el('div','pages ingredient-pages');let materialPage=0;const eligibleSet=new Set(M.eligible(state,u).map(x=>x.id));
 function drawMaterials(){
  const cards=M.cards(state,materialSearch.value).map(c=>({c,n:c.units.filter(x=>eligibleSet.has(x.id)).length})).sort((a,b)=>Number(b.n>0)-Number(a.n>0));
  const pageCount=Math.max(1,Math.ceil(cards.length/MATERIAL_PAGE));materialPage=Math.min(materialPage,pageCount-1);
  const frag=document.createDocumentFragment();
  for(const {c,n} of cards.slice(materialPage*MATERIAL_PAGE,(materialPage+1)*MATERIAL_PAGE)){
   const b=tile(c,()=>{qty.value=String(Math.min(n,max));refresh();qty.focus()},true,n||null);
   b.dataset.eligible=String(n);b.disabled=n===0||max===0;
   const reason=flags(c.units[0])?'Protected ('+flags(c.units[0])+')':c.units[0].id===u.id?'Target copy':'Different unit or typing';
   b.setAttribute('aria-label',c.form.name+' '+c.units[0].type+' · '+n+' eligible'+(b.disabled?' · unavailable: '+reason:' · select'));
   if(b.disabled)b.title+=' · Unavailable: '+reason;
   frag.append(b);
  }
  if(!cards.length)frag.append(el('p','empty','No matching ingredients.'));
  picker.replaceChildren(frag);
  const prev=btn('Previous',()=>{materialPage--;drawMaterials()}),next=btn('Next',()=>{materialPage++;drawMaterials()});
  prev.disabled=materialPage===0;next.disabled=materialPage>=pageCount-1;materialNav.replaceChildren(prev,el('span','',(materialPage+1)+' / '+pageCount),next);refresh();
 }
 materialSearch.addEventListener('input',()=>{materialPage=0;drawMaterials()});drawMaterials();
 fusion.append(materialSearch,picker,materialNav,row,live);refresh();body.append(fusion);
 const enhancement=section('Auto enhancement');enhancement.append(el('p','',counts(state.stock.exp)+' EXP · '+counts(state.stock.imp)+' Imps · '+counts(state.stock.bb)+' BB materials'));const aa=el('div','actions');
 for(const [mode,label] of [['exp','EXP'],['imp','Imps'],['bb','BB'],['all','All materials']]){const b=btn(label,()=>{try{const p=M.previewEnhance(state,u.id,mode);showReview({kind:'enhance',target:u.id,mode},p,u)}catch(e){error(e)}});try{M.previewEnhance(state,u.id,mode)}catch{b.disabled=true}aa.append(b)}enhancement.append(aa);body.append(enhancement);
}
async function commit(c){if(busy)return;busy=true;try{const r=await store.commit(c);state=await store.read();cardCache={key:'',cards:[]};individual=false;render();message(r.replayed?'Already committed':c.kind==='restore'?'Collection restored (previous save backed up)':'Saved successfully');if($('detail').open)renderDetail();return r}catch(e){error(e);state=await store.read();cardCache={key:'',cards:[]};render();if($('detail').open)renderDetail()}finally{busy=false}}
function command(data){return {...data,requestId:crypto.randomUUID(),revision:state.revision}}
async function setFlag(u,flag){await commit(command({kind:'flag',target:u.id,flag,value:!u[flag]}))}
function showReview(data,p,u){
 pending=command(data);$('review').querySelector('.dialog-error').textContent='';const b=$('review-body');
 const head=el('div','review-summary');
 head.append(el('strong','',form(u).name+' · '+u.type+' · Copy #'+u.id));
 head.append(el('p','',data.kind==='fusion'?counts(p.quantity)+' duplicates will be consumed (Lv. '+p.before.level+' → Lv. '+p.after.level+').':'Only useful materials will be consumed.'));
 b.replaceChildren(head,el('p','receipt','Total cost: '+counts(p.cost)+' credits'));
 if(p.ids){const d=el('details');d.append(el('summary','','Review exact owned IDs ('+counts(p.ids.length)+')'));const list=el('p','muted',p.ids.join(', '));list.style.overflowWrap='anywhere';d.append(list);b.append(d)}
 if(p.used)b.append(el('p','','EXP: '+p.used.exp+' · Imps: '+p.used.imp+' · BB: '+p.used.bb));
 b.append(el('h3','','Before'),statGrid(p.before),el('h3','','After'),statGrid(p.after,p.before));$('review').showModal();
}
async function openBackupDialog(){
 if(!store||!state||busy)return;
 $('backup').querySelector('.dialog-error').textContent='';
 $('import-preview').replaceChildren();
 $('export-box').hidden=true;
 try{const prev=await store.readPreviousBackup();$('undo-restore').disabled=!prev}catch{$('undo-restore').disabled=true}
 $('backup').showModal();
}
function renderRestorePreview(preview,rawBackup){
 const box=el('div','backup-preview');
 box.append(
  el('strong','','Ready to restore backup'),
  el('p','','Incoming: '+counts(preview.incoming.units)+' owned copies ('+counts(preview.incoming.stacks)+' cards, '+counts(preview.incoming.protectedCount)+' protected, '+counts(preview.incoming.investedCount)+' invested)'),
  el('p','','Current: '+counts(preview.current.units)+' owned copies ('+counts(preview.current.stacks)+' cards) — will be backed up before restoring'),
  el('p','','Balances: '+counts(preview.incoming.credits)+' credits · EXP '+counts(preview.incoming.stock.exp)+' · Imps '+counts(preview.incoming.stock.imp)+' · BB '+counts(preview.incoming.stock.bb)),
  el('p','','Monotonic ID ceiling preserved: #'+preview.nextLastOwnedId+' · Checksum: '+preview.checksum.slice(0,12)+'…'),
  btn('Confirm restore',async()=>{
   if(busy)return;
   const r=await commit(command({kind:'restore',backup:rawBackup}));
   if(r){$('import-preview').replaceChildren();$('import-text').value='';$('import-file').value='';$('backup').close();}
  },'primary full')
 );
 $('import-preview').replaceChildren(box);
}
$('open-backup').onclick=openBackupDialog;
$('export-save').onclick=()=>{
 if(!state)return;
 const backup=M.exportBackup(state),json=JSON.stringify(backup,null,2);
 $('export-text').value=json;$('export-box').hidden=false;
 if(window.HavenAndroidBridge&&typeof window.HavenAndroidBridge.exportBackup==='function'){
  try{window.HavenAndroidBridge.exportBackup('haven-collection-backup-r'+state.revision+'.json',json);message('Backup prepared for Android save');return}catch(e){error(e)}
 }
 try{const blob=new Blob([json],{type:'application/json'}),u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download='haven-collection-backup-r'+state.revision+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000)}catch{}
 message('Backup exported ('+counts(state.units.length)+' copies)');
};
$('import-file').addEventListener('change',async e=>{
 const f=e.target.files&&e.target.files[0];if(!f)return;
 try{$('import-text').value=await f.text();$('backup').querySelector('.dialog-error').textContent=''}catch(err){error(err)}
});
$('preview-import').onclick=()=>{
 $('backup').querySelector('.dialog-error').textContent='';$('import-preview').replaceChildren();
 try{const raw=$('import-text').value;const p=M.previewRestore(state,raw);renderRestorePreview(p,raw)}catch(e){error(e)}
};
$('clear-import').onclick=()=>{$('import-text').value='';$('import-file').value='';$('import-preview').replaceChildren();$('backup').querySelector('.dialog-error').textContent=''};
$('undo-restore').onclick=async()=>{
 if(!store||busy)return;
 $('backup').querySelector('.dialog-error').textContent='';
 try{
  const prev=await store.readPreviousBackup();
  if(!prev){error(Error('No previous save backup available'));return}
  const p=M.previewRestore(state,prev);
  renderRestorePreview(p,prev);
 }catch(e){error(e)}
};
window.havenHandleBack=()=>{
 for(const id of ['review','backup','acquire','detail']){const d=$(id);if(d&&d.open){d.close();return true}}
 if(individual){individual=false;page=0;render();return true}
 if($('search').value){$('search').value='';page=0;render();return true}
 return false;
};
$('confirm').addEventListener('click',async()=>{if(!pending||busy)return;const c=pending;pending=null;$('review').close();await commit(c)});
$('review').addEventListener('close',()=>{pending=null});
$('copies').addEventListener('click',()=>{if(!state||busy)return;individual=!individual;page=0;render()});
$('restack').addEventListener('click',async()=>{if(!store||busy)return;busy=true;$('restack').disabled=true;try{state=await store.read();cardCache={key:'',cards:[]};individual=false;page=0;render();message('Collection restacked')}catch(e){error(e)}finally{busy=false;$('restack').disabled=false}});
$('search').addEventListener('input',()=>{if(state){page=0;render()}});$('sort').addEventListener('change',()=>{if(state){page=0;render()}});$('prev').onclick=()=>{page--;render()};$('next').onclick=()=>{page++;render()};
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>$(b.dataset.close).close());
$('open-acquire').onclick=()=>{$('acquire').querySelector('.dialog-error').textContent='';$('acquire').showModal()};
$('acquire-confirm').onclick=async()=>{if(busy)return;const c=command({kind:'acquire',form:$('form').value,type:$('typing').value,quantity:Number($('acq-qty').value)});if(await commit(c))$('acquire').close()};
for(const f of M.FORMS){const o=el('option','',f.name);o.value=f.id;$('form').append(o)}for(const t of M.TYPES){const o=el('option','',t);o.value=t;$('typing').append(o)}
(async()=>{try{store=await CollectionStore.open();state=await store.read();render()}catch(e){error(e);$('open-acquire').disabled=true}})();
