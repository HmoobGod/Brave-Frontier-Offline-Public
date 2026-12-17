/* Original synthetic UI adapter. The reusable model, not the DOM, validates picks. */
'use strict';
const Q=InventoryQoL;
const smallUnits=[
 [1,1,'Nova','Swift',1],[2,1,'Nova','Swift',1],[3,1,'Nova','Swift',1],[4,1,'Nova','Swift',1,'locked'],[5,1,'Nova','Swift',70,'progressed'],[6,1,'Nova','Sturdy',1],[7,2,'Nova Prime','Swift',1],[8,3,'Vale','Balanced',1],[9,3,'Vale','Balanced',1],[10,3,'Vale','Balanced',1,'assigned'],[11,4,'Ember','Fierce',1],[12,4,'Ember','Fierce',1,'equipped'],[13,4,'Ember','Fierce',1],[14,4,'Ember','Fierce',1],
].map(([id,form,name,type,level,flag=''])=>({id:String(id),form:String(form),name,type,typeKey:type,level,protectionKnown:true,locked:false,favorite:false,assigned:false,equipped:false,progressed:false,eligible:true,...(flag?{[flag]:true}:{})}));
const params=new URLSearchParams(location.search),practice=params.get('mode')==='practice',large=params.get('inventory')==='large';
const rawUnits=large?Array.from({length:5001},(_,i)=>({id:String(i+1),form:String(i<3000?10:100+Math.floor((i-3000)/20)),name:i<3000?'Mass Demo':`Unit ${String(Math.floor((i-3000)/20)).padStart(3,'0')}`,type:'Swift',typeKey:'Swift',level:1,protectionKnown:true,locked:false,favorite:false,assigned:false,equipped:false,progressed:false,eligible:true})):smallUnits;
const el=id=>document.getElementById(id),target=el('target'),grid=el('grid'),detail=el('detail'),message=el('message'),reviewPanel=el('review');
let grouped=true,active=null,page=0,copyPage=0,revision=1;const limit=5,pageSize=24,copyPageSize=30;
let state=Q.snapshot({revision:String(revision),target:'1',units:rawUnits}),plan=Q.selection(state,limit),store=null,save=null,pending=false;
const selected=()=>new Set(plan.picks.map(x=>x.id));const byId=id=>state.units.find(u=>u.id===id);
const tone={Swift:'#386f9a',Sturdy:'#7973a7',Balanced:'#4f7a69',Fierce:'#94604e'};
const make=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
const status=document.querySelector('.status');status.lastChild.textContent=Q.energyText('99999',true,true);
function targetOptions(){const current=state.target,q=el('target-search').value.trim().toLocaleLowerCase(),all=state.units.filter(u=>!q||`${u.name} ${u.type} #${u.id}`.toLocaleLowerCase().includes(q));const shown=all.slice(0,50);if(!shown.some(u=>u.id===current)){const old=byId(current);if(old)shown.unshift(old)}target.replaceChildren();for(const u of shown){const o=make('option','',`${u.name} · ${u.type} · #${u.id}`);o.value=u.id;target.append(o)}target.value=current;el('target-search').hidden=state.units.length<=50;}
function useSave(s,preferred){save=s;const chosen=s.units.some(u=>u.id===preferred)?preferred:s.units[0]?.id;if(!chosen)throw new Error('Practice save has no target');state=Q.snapshot({revision:s.revision,target:chosen,units:s.units});plan=Q.selection(state,limit);active=null;page=0;copyPage=0;targetOptions();const u=s.units.find(u=>u.id===chosen);el('practice-status').textContent=`Practice credits: ${s.credits} · Target XP: ${u.xp} · Save revision: ${s.revision}`;status.lastChild.textContent=Q.energyText(s.energy,true,true);}
async function init(){targetOptions();if(practice){if(location.protocol!=='http:'&&location.protocol!=='https:'){message.textContent='Practice save requires a local HTTP origin.';return}el('mode-label').textContent='Practice save · synthetic data only';el('practice-status').hidden=false;try{store=await PracticeStore.open(PracticeStore.initial(rawUnits),large?'original-inventory-practice-v1-large':undefined);useSave(await store.read(),state.target)}catch(e){message.textContent=e.message;return}}render()}

function closeReview(){reviewPanel.hidden=true;reviewPanel.replaceChildren()}
function apply(change,msg){if(pending)return;try{plan=change();closeReview();message.textContent=msg||'';render()}catch(e){message.textContent=e.message}}
function render(){
 const chosen=selected();const groups=Q.groups(state,el('search').value,grouped),pageCount=Math.max(1,Math.ceil(groups.length/pageSize));page=Math.min(page,pageCount-1);grid.replaceChildren();
 el('summary').textContent=`${groups.length} matching cards · ${state.units.length} owned copies`;
 el('pagination').hidden=pageCount===1;el('pageNumber').textContent=`Page ${page+1} of ${pageCount}`;el('prevPage').disabled=page===0;el('nextPage').disabled=page+1>=pageCount;
 if(!groups.length)grid.append(make('p','caption','No matching units.'));
 for(const {key:k,units:copies} of groups.slice(page*pageSize,(page+1)*pageSize)){
  const u=copies[0],card=make('button',`card${active===k?' active':''}`);card.dataset.key=k;card.setAttribute('aria-label',`${u.name}, ${u.type}, ${copies.length} copies`);card.setAttribute('aria-pressed',String(active===k));
  const p=make('span','portrait',u.name.split(' ').map(t=>t[0]).join(''));p.style.setProperty('--tone',tone[u.type]||'#466379');p.append(make('span','count',`×${copies.length}`));
  card.append(p,make('span','typing',u.type),make('span','name',u.name),make('span','sub',`${copies.filter(u=>Q.bulk(u,state)&&!chosen.has(u.id)).length} available`));
  card.onclick=()=>{active=k;copyPage=0;message.textContent='';closeReview();render()};grid.append(card);
 }renderDetail(groups);renderPreview();
}
function renderDetail(groups){
 detail.replaceChildren();const activeGroup=groups.find(g=>g.key===active);if(!activeGroup){detail.append(make('p','caption','Choose a visible card to inspect individual copies.'));return}
 const copies=activeGroup.units,chosen=selected();detail.append(make('h2','',`${copies[0].name} · ${copies[0].type}`));
 const row=make('div','row'),available=Q.available(state,plan,active);const qty=make('input');qty.type='number';qty.min=1;qty.max=Math.min(available.length,limit-plan.picks.length);qty.value=1;qty.id='quantity';qty.setAttribute('aria-label','Number of copies to select');
 const add=make('button','','Add quantity');add.id='add';add.disabled=Number(qty.max)<1;add.onclick=()=>apply(()=>Q.addQuantity(state,plan,active,Number(qty.value)),`Selected ${qty.value} safe copies.`);
 row.append(make('span','caption',`${available.length} available`),qty,add);detail.append(row);
 const pages=Math.max(1,Math.ceil(copies.length/copyPageSize));copyPage=Math.min(copyPage,pages-1);const list=make('ul','list');
 for(const u of copies.slice(copyPage*copyPageSize,(copyPage+1)*copyPageSize)){
  const li=make('li'),label=make('label'),cb=make('input');cb.type='checkbox';cb.checked=chosen.has(u.id);cb.disabled=!Q.manual(u,state)||(!cb.checked&&plan.picks.length>=limit);cb.setAttribute('aria-label',`Select copy ${u.id}`);
  cb.onchange=()=>apply(()=>cb.checked?Q.addExplicit(state,plan,u.id):Q.remove(state,plan,u.id),u.progressed&&cb.checked?'Invested copy: extra confirmation required during review.':'');
  label.append(cb,make('span','',`#${u.id} · Lv ${u.level}`));const reason=Q.reason(u,state);li.append(label,make('span',reason==='Available'?'caption':'warning',reason));list.append(li);
 }detail.append(list);
 if(pages>1){const nav=make('div','row pagination'),prev=make('button','','Previous copies'),next=make('button','','Next copies');prev.disabled=copyPage===0;next.disabled=copyPage+1===pages;prev.onclick=()=>{copyPage--;render()};next.onclick=()=>{copyPage++;render()};nav.append(prev,make('span','caption',`${copyPage+1}/${pages}`),next);detail.append(nav)}
}
function renderPreview(){const p=el('preview');p.replaceChildren(make('strong','',`${plan.picks.length}/${limit} materials selected`));if(plan.picks.length){const list=make('ul','list');for(const {id} of plan.picks){const u=byId(id),li=make('li'),b=make('button','','Remove');b.setAttribute('aria-label',`Remove copy ${id}`);b.onclick=()=>apply(()=>Q.remove(state,plan,id));li.append(make('span','',`${u.name} · ${u.type} · #${id}`),b);list.append(li)}p.append(list)}el('confirm').disabled=plan.picks.length===0;el('clear').disabled=plan.picks.length===0;}
function review(){try{const r=Q.review(state,plan);closeReview();reviewPanel.hidden=false;reviewPanel.append(make('h2','','Confirm material selection'),make('p','',`Exact copy IDs: ${r.ids.join(', ')}`));const ack=make('input');ack.type='checkbox';ack.id='investment-ack';const b=make('button','primary',practice?'Confirm practice fusion':'Confirm review');if(practice)reviewPanel.append(make('p','caption',`Uses ${r.ids.length} practice credits and consumes these synthetic copies only.`));if(r.invested.length){const label=make('label','warning');label.append(ack,make('span','',`I understand these invested copies are selected: ${r.invested.join(', ')}`));reviewPanel.append(label);b.disabled=true;ack.onchange=()=>{b.disabled=!ack.checked}}
 b.onclick=async()=>{if(pending)return;try{const ids=Q.confirm(state,plan,ack.checked);if(!practice){message.textContent=`Reviewed exact IDs ${ids.join(', ')}. No units consumed.`;closeReview();return}if(!store)throw new Error('Practice save not initialized');pending=true;b.disabled=true;const cmd={requestId:crypto.randomUUID(),revision:state.revision,target:state.target,picks:plan.picks,investedApproved:ack.checked};const receipt=await store.commit(cmd);useSave(await store.read(),cmd.target);closeReview();message.textContent=`Practice fusion committed: ${receipt.consumed.length} copies, +${receipt.xp} XP. Saved.`;render()}catch(e){message.textContent=e.message;if(practice&&store){try{useSave(await store.read(),state.target);closeReview();render()}catch{}}}finally{pending=false}};reviewPanel.append(b);message.textContent='Review the exact copies below.';}catch(e){message.textContent=e.message}}
el('search').oninput=()=>{page=0;active=null;closeReview();render()};el('group').onclick=()=>{grouped=!grouped;active=null;page=0;closeReview();el('group').textContent=grouped?'Stacked':'Individual';el('group').setAttribute('aria-pressed',String(grouped));render()};el('prevPage').onclick=()=>{page--;render()};el('nextPage').onclick=()=>{page++;render()};
el('target-search').oninput=targetOptions;
target.onchange=()=>{if(pending){target.value=state.target;return}if(practice&&save)useSave(save,target.value);else{state=Q.snapshot({revision:String(++revision),target:target.value,units:rawUnits});plan=Q.selection(state,limit)}closeReview();message.textContent='Target changed. Selection cleared.';render()};el('clear').onclick=()=>apply(()=>Q.selection(state,limit),'Selection cleared.');el('confirm').onclick=()=>{if(!pending)review()};init();
