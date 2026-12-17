'use strict';
const M=CollectionModel,$=id=>document.getElementById(id), PAGE=24, COPY_PAGE=30;
let store,state,page=0,copyPage=0,activeKey=null,targetId=null,pending=null,busy=false;
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
function btn(text,fn,cls=''){const b=el('button',cls,text);b.addEventListener('click',fn);return b}
function message(text){$('status').textContent=text}
function error(e){const text=e.message||String(e);message(text);for(const d of document.querySelectorAll('dialog[open] .dialog-error'))d.textContent=text}
function form(u){return M.FORMS.find(f=>f.id===u.form)}
function flags(u){return [u.favorite?'★ Favorite':'',u.locked?'Locked':'',u.assigned?'Squad':'',u.equipped?'Equipped':'',M.invested(u)?'Invested':''].filter(Boolean).join(' · ')}
function counts(n){return n.toLocaleString()}
function render(){
 $('energy').textContent=M.energyText(state.energy,true,true);$('credits').textContent=counts(state.credits);
 const cards=M.cards(state,$('search').value,$('sort').value),pages=Math.max(1,Math.ceil(cards.length/PAGE));page=Math.min(page,pages-1);
 $('count').textContent=counts(state.units.length)+' owned · '+counts(cards.length)+' cards';
 $('grid').replaceChildren();
 for(const c of cards.slice(page*PAGE,(page+1)*PAGE)){
  const u=c.units[0],b=btn('',()=>openCard(c.key),'card');b.dataset.key=c.key;b.setAttribute('aria-label',c.form.name+' '+u.type+' '+c.units.length+' copies');
  const p=el('div','portrait');p.style.setProperty('--hue',c.form.color);p.append(el('span','sigil',c.form.glyph));
  if(c.units.length>1)p.append(el('span','quantity','×'+counts(c.units.length)));
  if(flags(u))p.append(el('span','flag',u.favorite?'★':u.locked?'🔒':'◆'));
  const info=el('div','card-info');info.append(el('strong','',c.form.name),el('small','', 'Lv. '+M.level(u)+' · '+c.form.rarity+'★'+(flags(u)?' · '+flags(u):'')));
  b.append(p,el('span','typing',u.type),info);$('grid').append(b);
 }
 if(!cards.length)$('grid').append(el('p','empty','No matching units.'));
 $('page').textContent=(page+1)+' / '+pages;$('prev').disabled=page===0;$('next').disabled=page>=pages-1;
}
function openCard(key){$('detail').querySelector('.dialog-error').textContent='';activeKey=key;targetId=null;copyPage=0;renderDetail();$('detail').showModal()}
function renderDetail(){
 const body=$('detail-body');body.replaceChildren();
 if(targetId!==null){const u=state.units.find(u=>u.id===targetId);if(!u){$('detail').close();return}renderUnit(body,u);return}
 const c=M.cards(state).find(c=>c.key===activeKey);
 if(!c){$('detail').close();return}
 if(c.units.length===1){targetId=c.units[0].id;renderUnit(body,c.units[0]);return}
 $('detail-title').textContent=c.form.name+' · '+c.units[0].type;
 body.append(el('p','',counts(c.units.length)+' untouched copies'));
 const max=Math.max(1,Math.ceil(c.units.length/COPY_PAGE));copyPage=Math.min(copyPage,max-1);
 for(const u of c.units.slice(copyPage*COPY_PAGE,(copyPage+1)*COPY_PAGE)){const r=el('div','detail-row');const label=el('div');label.append(el('strong','','Copy #'+u.id),el('small','','Lv. '+M.level(u)));r.append(label,btn('Open',()=>{targetId=u.id;renderDetail()}));body.append(r)}
 const nav=el('div','pages'),p=btn('Previous',()=>{copyPage--;renderDetail()}),n=btn('Next',()=>{copyPage++;renderDetail()});p.disabled=copyPage===0;n.disabled=copyPage>=max-1;nav.append(p,el('span','',(copyPage+1)+' / '+max),n);body.append(nav);
}
function statGrid(data){const g=el('div','stats');for(const [k,v] of Object.entries(data)){const a=el('div','stat');a.append(el('small','',k.toUpperCase()),el('b','',counts(v)));g.append(a)}return g}
function section(title){const s=el('section','section');s.append(el('h3','',title));return s}
function renderUnit(body,u){
 $('detail-title').textContent=form(u).name;body.append(el('p','',u.type+' · Copy #'+u.id+(flags(u)?' · '+flags(u):'')),statGrid(M.stats(u)));
 const actions=el('div','actions');actions.append(btn(u.favorite?'★ Unfavorite':'☆ Favorite',()=>setFlag(u,'favorite')),btn(u.locked?'Unlock':'Lock',()=>setFlag(u,'locked')));body.append(actions);
 const fusion=section('Duplicate fusion');const max=M.maximum(state,u.id);fusion.append(el('p','',counts(M.eligible(state,u).length)+' eligible untouched duplicates · '+counts(max)+' useful and affordable'));
 const row=el('div','formrow'),qty=el('input');qty.type='number';qty.min='1';qty.max=String(max);qty.value=String(max?1:0);qty.id='fusion-qty';qty.setAttribute('aria-label','Fusion material quantity');qty.disabled=max===0;
 const live=el('div','muted');const review=btn('Review',()=>{try{const p=M.previewFusion(state,u.id,Number(qty.value));showReview({kind:'fusion',target:u.id,quantity:p.quantity,ids:p.ids},p)}catch(e){error(e)}},'primary');review.disabled=max===0;
 const refresh=()=>{try{const p=M.previewFusion(state,u.id,Number(qty.value));live.textContent='Level '+p.before.level+' → '+p.after.level+' · '+counts(p.cost)+' credits';review.disabled=false}catch(e){live.textContent=max?e.message:'No eligible useful duplicates';review.disabled=true}};
 qty.addEventListener('input',refresh);const maxBtn=btn('Max',()=>{qty.value=String(max);refresh()});maxBtn.disabled=!max;row.append(qty,maxBtn,review);fusion.append(row,live);refresh();body.append(fusion);
 const enhancement=section('Auto enhancement');enhancement.append(el('p','',counts(state.stock.exp)+' EXP · '+counts(state.stock.imp)+' Imps · '+counts(state.stock.bb)+' BB materials'));const aa=el('div','actions');
 for(const [mode,label] of [['exp','EXP'],['imp','Imps'],['bb','BB'],['all','All materials']]){const b=btn(label,()=>{try{const p=M.previewEnhance(state,u.id,mode);showReview({kind:'enhance',target:u.id,mode},p)}catch(e){error(e)}});try{M.previewEnhance(state,u.id,mode)}catch{b.disabled=true}aa.append(b)}enhancement.append(aa);body.append(enhancement);
}
async function commit(c){if(busy)return;busy=true;try{const r=await store.commit(c);state=await store.read();render();message(r.replayed?'Already committed':'Saved successfully');if($('detail').open)renderDetail();return r}catch(e){error(e);state=await store.read();render();if($('detail').open)renderDetail()}finally{busy=false}}
function command(data){return {...data,requestId:crypto.randomUUID(),revision:state.revision}}
async function setFlag(u,flag){await commit(command({kind:'flag',target:u.id,flag,value:!u[flag]}))}
function showReview(data,p){
 pending=command(data);$('review').querySelector('.dialog-error').textContent='';const b=$('review-body');b.replaceChildren(el('p','',data.kind==='fusion'?counts(p.quantity)+' duplicates will be consumed.':'Only useful materials will be consumed.'),el('p','receipt','Total cost: '+counts(p.cost)+' credits'));
 if(p.ids){const d=el('details');d.append(el('summary','','Review exact owned IDs ('+counts(p.ids.length)+')'));const list=el('p','muted',p.ids.join(', '));list.style.overflowWrap='anywhere';d.append(list);b.append(d)}
 if(p.used)b.append(el('p','','EXP: '+p.used.exp+' · Imps: '+p.used.imp+' · BB: '+p.used.bb));
 b.append(el('h3','','Before'),statGrid(p.before),el('h3','','After'),statGrid(p.after));$('review').showModal();
}
$('confirm').addEventListener('click',async()=>{if(!pending||busy)return;const c=pending;pending=null;$('review').close();await commit(c)});
$('review').addEventListener('close',()=>{pending=null});
$('search').addEventListener('input',()=>{page=0;render()});$('sort').addEventListener('change',()=>{page=0;render()});$('prev').onclick=()=>{page--;render()};$('next').onclick=()=>{page++;render()};
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>$(b.dataset.close).close());
$('open-acquire').onclick=()=>{$('acquire').querySelector('.dialog-error').textContent='';$('acquire').showModal()};
$('acquire-confirm').onclick=async()=>{if(busy)return;const c=command({kind:'acquire',form:$('form').value,type:$('typing').value,quantity:Number($('acq-qty').value)});if(await commit(c))$('acquire').close()};
for(const f of M.FORMS){const o=el('option','',f.name);o.value=f.id;$('form').append(o)}for(const t of M.TYPES){const o=el('option','',t);o.value=t;$('typing').append(o)}
(async()=>{try{store=await CollectionStore.open();state=await store.read();render()}catch(e){error(e);$('open-acquire').disabled=true}})();
