/* BF_GLOBAL_QOL_SQUAD_PRESETS_V10000 */
(() => {
 'use strict';
 // User-triggered loadouts for EXISTING owned base IDs. No new save schema,
 // extra unit slots, unit creation, auto-application or original balance edits.
 if(window.BFGlobalQoLSquadPresetsV10000||typeof P==='undefined'||P.version!==7||
   typeof S==='undefined'||typeof saveProgress!=='function'||
   typeof reset!=='function'||typeof renderProgress!=='function'||
   !Array.isArray(P.squad)||!Array.isArray(P.roster))return;
 const anchor=document.getElementById('squadpicker');
 if(!anchor)return;
 const key='bf_global_offline_qol_squad_presets_v100';
 const freeze=Object.freeze,max=5;
 function goodIds(ids,checkOwnership=true){
   return Array.isArray(ids)&&ids.length>=1&&ids.length<=6&&
     ids.every(id=>Number.isSafeInteger(id)&&id>0&&
       (!checkOwnership||(Array.isArray(P.roster)&&P.roster.includes(id))))&&
     new Set(ids).size===ids.length;
 }
 function normalizeName(v,index){
   const s=String(v??'').trim().replace(/\s+/g,' ').slice(0,28);
   return s||'Squad '+(index+1);
 }
 function load(){
   try{
     const raw=localStorage.getItem(key);
     const data=JSON.parse(raw||'null');
     if(!data||data.version!==1||!Array.isArray(data.slots)||
       data.slots.length!==max)return Array(max).fill(null);
     return data.slots.map((slot,i)=>{
       if(!slot||!goodIds(slot.squad,false))return null;
       return {name:normalizeName(slot.name,i),squad:slot.squad.slice()};
     });
   }catch(_){return Array(max).fill(null);}
 }
 function store(slots){
   try{localStorage.setItem(key,JSON.stringify({version:1,slots}));return true}
   catch(_){return false}
 }
 // A truthy native save response is not a durable receipt. Only reset the
 // live battle if the canonical v7 record confirms the selected squad.
 function committedSquad(ids){
   try{
     const raw=localStorage.getItem('bf_global_offline_demo_v7');
     if(typeof raw!=='string'||raw.length<2||raw.length>1048576)return false;
     const data=JSON.parse(raw);
     return data?.version===7&&Array.isArray(data.squad)&&
       data.squad.length===ids.length&&
       data.squad.every((id,i)=>id===ids[i]);
   }catch(_){return false;}
 }
 // Never reset a live archived victory from a preset while its latest
 // clear/rewards are still uncommitted. A success flag or in-memory count
 // alone is insufficient; use the existing read-only result/receipt APIs.
 // Older embeds with no receipt provider fail closed ONLY at victory.
 function victoryReceiptCommitted(){
   if(S.mode!=='archive'||!S.over||S.phase!=='Victory')return true;
   try{
     const results=window.BFGlobalBattleResultsV3000;
     const quest=typeof QUEST==='undefined'?null:QUEST;
     if(!results||typeof results.snapshot!=='function'||
        typeof results.committedClearCount!=='function'||
        !Number.isSafeInteger(quest?.missionId)||quest.missionId<=0)
       return false;
     const result=results.snapshot(),count=P.questClears?.[quest.missionId];
     return result?.done===true&&result.victory===true&&
       result.archive===true&&result.stored===true&&
       result.missionId===quest.missionId&&
       Number.isSafeInteger(count)&&count>0&&
       results.committedClearCount(quest.missionId)===count;
   }catch(_){return false;}
 }
 let slots=load(),message='Preset changes are manual and local to this installation.';
 function info(){
   return freeze(slots.map((slot,index)=>freeze({
     slot:index+1,name:slot?.name||null,ids:freeze(slot?.squad.slice()||[]),
     available:!!slot&&goodIds(slot.squad,true)
   })));
 }
 function savePreset(index,name=''){
   if(!Number.isInteger(index)||index<0||index>=max||
      !goodIds(P.squad,true)||S.busy)return false;
   const next=slots.slice();
   next[index]={name:normalizeName(name,index),squad:P.squad.slice()};
   if(!store(next)){message='Could not store preset; current team unchanged.';refresh();return false;}
   slots=next;message='Saved current owned squad in preset '+(index+1)+'.';
   refresh();return true;
 }
 function deletePreset(index){
   if(!Number.isInteger(index)||index<0||index>=max||!slots[index]||S.busy)return false;
   const next=slots.slice();next[index]=null;
   if(!store(next))return false;
   slots=next;message='Deleted preset '+(index+1)+'; active squad unchanged.';
   refresh();return true;
 }
 // Local-only organization: rename without replacing units or applying a squad.
 function renamePreset(index,name){
   if(!Number.isInteger(index)||index<0||index>=max||!slots[index]||
      S.busy||typeof name!=='string'||!name.trim())return false;
   const next=slots.slice();
   next[index]={name:normalizeName(name,index),squad:slots[index].squad.slice()};
   if(!store(next)){message='Could not rename preset; unchanged.';refresh();return false;}
   slots=next;message='Renamed preset '+(index+1)+' without changing squad.';
   refresh();return true;
 }
 // Duplicate only into the first empty slot. Never overwrite another preset.
 function duplicatePreset(index){
   if(!Number.isInteger(index)||index<0||index>=max||!slots[index]||S.busy)return false;
   const target=slots.findIndex(slot=>slot===null);
   if(target<0){message='All five preset slots are occupied.';refresh();return false;}
   const next=slots.slice(),source=slots[index];
   next[target]={name:normalizeName(source.name+' Copy',target),squad:source.squad.slice()};
   if(!store(next)){message='Could not duplicate preset; unchanged.';refresh();return false;}
   slots=next;message='Copied preset '+(index+1)+' to empty preset '+(target+1)+'.';
   refresh();return true;
 }
 function applyPreset(index){
   if(!Number.isInteger(index)||index<0||index>=max||S.busy||
      typeof saveRecoveryPending==='boolean'&&saveRecoveryPending)return false;
   // S.busy can be false BETWEEN automatically scheduled turns. Swapping
   // squads there would reset the live battle while native Auto still owns it.
   // Wait until Auto is stopped or the result screen is reached.
   if(S.auto===true&&!S.over){
     message='Stop Auto Battle before applying a squad preset.';
     refresh();return false;
   }
   if(!victoryReceiptCommitted()){
     message='Victory is not saved. Retry Save or export your progress before switching squads.';
     refresh();return false;
   }
   const slot=slots[index];
   if(!slot||!goodIds(slot.squad,true)){
     message='Preset contains an unowned or invalid unit. Nothing changed.';
     refresh();return false;
   }
   // A damaged live squad/roster must not be overwritten by a preset
   // or passed into the canonical save adapter. Leave player state intact.
   if(!goodIds(P.squad,true)){
     message='Active squad state unavailable; no save or battle reset.';
     refresh();return false;
   }
   const previous=P.squad.slice();
   if(previous.length===slot.squad.length&&
      previous.every((id,i)=>id===slot.squad[i])){
     message='This squad is already active.';refresh();return true;
   }
   P.squad=slot.squad.slice();
   // Apply through the existing canonical save function. Even if a
   // storage adapter throws, revert the in-memory party before any reset.
   let saved=false;
   try{saved=!!saveProgress();}catch(_){saved=false;}
   if(!saved||!committedSquad(slot.squad)){
     P.squad=previous;
     message=saved?'Canonical v7 squad save not verified; no battle reset. Export your current save.':
       'Active save unavailable; squad was not changed.';
     refresh();return false;
   }
   reset();renderProgress();
   message='Applied preset '+(index+1)+'. Original battle restarted as usual.';
   refresh();return true;
 }
 const panel=document.createElement('details');panel.id='bf10000-squad-presets';
 panel.style.cssText='margin:10px 3px;padding:10px;border:1px solid #bd9f73;'+
   'border-radius:7px;background:#2e302d;color:#fff0d9;font:12px/1.5 system-ui,sans-serif';
 const heading=document.createElement('summary');heading.textContent='QoL · SAVED SQUAD PRESETS';
 heading.style.cssText='cursor:pointer;min-height:44px;font-weight:800';
 const explanation=document.createElement('p');
 explanation.textContent='Store up to five current squad loadouts. Applying a preset '+
   'only selects owned units, uses the original save system, and restarts '+
   'the current battle just like manual squad changes. Presets are local.';
 const selected=document.createElement('select');selected.id='bf10000-slot';
 selected.style.cssText='min-height:44px;padding:7px;color:white;background:#334253;'+
   'border:1px solid #bdaa87;border-radius:5px';
 for(let i=0;i<max;i++){
   const opt=document.createElement('option');opt.value=String(i);
   opt.textContent='Preset '+(i+1);selected.append(opt);
 }
 const name=document.createElement('input');name.id='bf10000-name';
 name.type='text';name.maxLength=28;name.placeholder='Preset name';
 name.setAttribute('aria-label','Squad preset name');
 name.style.cssText='min-height:44px;padding:7px;box-sizing:border-box;'+
   'color:#fff;background:#334253;border:1px solid #bdaa87;border-radius:5px';
 const buttons=document.createElement('div');buttons.style.cssText='margin:8px 0;display:flex;flex-wrap:wrap;gap:6px';
 const mk=(id,label,fn)=>{
   const b=document.createElement('button');b.type='button';b.id=id;
   b.textContent=label;b.style.cssText='min-height:44px;padding:8px;'+
     'border:1px solid #cfb88b;background:#574a37;color:#fff;border-radius:5px';
   b.addEventListener('click',fn);buttons.append(b);return b;
 };
 const saveButton=mk('bf10000-save','SAVE CURRENT',()=>savePreset(Number(selected.value),name.value));
 const equipButton=mk('bf10000-apply','APPLY PRESET',()=>applyPreset(Number(selected.value)));
 const removeButton=mk('bf10000-delete','DELETE PRESET',()=>deletePreset(Number(selected.value)));
 const renameButton=mk('bf10000-rename','RENAME PRESET',()=>renamePreset(Number(selected.value),name.value));
 const copyButton=mk('bf10000-copy','COPY TO EMPTY',()=>duplicatePreset(Number(selected.value)));
 const status=document.createElement('p');status.id='bf10000-status';status.setAttribute('role','status');
 const preview=document.createElement('p');preview.id='bf10000-preview';
 preview.setAttribute('role','status');preview.setAttribute('aria-live','polite');
 const help=document.createElement('small');
 help.textContent='Preset labels do not travel inside exported v7 saves. '+
   'No automatic selection or extra original unit slots.';
 panel.append(heading,explanation,selected,name,buttons,status,preview,help);anchor.after(panel);
 // v402: Home's read-only preset overview is a navigation convenience, not
 // a one-tap squad application. All existing canonical save/reset/victory
 // checks remain exclusively inside the MANUAL APPLY PRESET control in Units.
 const home=document.getElementById('bf-home');
 const homeTools=home?.querySelector('.bf-scene-tools');
 const homeShortcut=homeTools ? document.createElement('section') : null;
 let homeText=null,homeOpen=null;
 if(homeShortcut){
   homeShortcut.id='bf10000-home-presets';
   homeShortcut.setAttribute('aria-label','Saved squad presets overview');
   homeShortcut.style.cssText='box-sizing:border-box;max-width:100%;min-width:0;'+
     'margin:8px 0;padding:9px;border:1px solid #ab8957;border-radius:6px;'+
     'background:linear-gradient(#263b4e,#142235);color:#f5e2ba;'+
     'font:12px/1.4 Arial,sans-serif';
   homeText=document.createElement('p');homeText.id='bf10000-home-count';
   homeText.setAttribute('role','status');homeText.style.cssText='margin:0 0 6px';
   homeOpen=document.createElement('button');homeOpen.type='button';
   homeOpen.id='bf10000-home-manage';
   homeOpen.textContent='MANAGE SAVED SQUADS ›';
   homeOpen.style.cssText='box-sizing:border-box;max-width:100%;min-height:44px;'+
     'padding:8px 10px;border:1px solid #cda965;border-radius:5px;'+
     'background:linear-gradient(#8b6940,#4d3826);color:#fff4d7;'+
     'font:800 11px Arial,sans-serif;cursor:pointer';
   homeOpen.addEventListener('click',()=>{
     const nav=window.BF_homeNav;
     if(!nav||typeof nav.go!=='function'||nav.go('units')!==true)return;
     panel.open=true;refresh();
     if(typeof panel.scrollIntoView==='function')panel.scrollIntoView({block:'start'});
   });
   homeShortcut.append(homeText,homeOpen);homeTools.after(homeShortcut);
 }
 function refreshHome(){
   if(!homeShortcut)return;
   const saved=slots.filter(Boolean).length;
   const active=slots.findIndex(slot=>slot&&goodIds(slot.squad,true)&&
     Array.isArray(P.squad)&&slot.squad.length===P.squad.length&&
     slot.squad.every((id,i)=>P.squad[i]===id));
   homeText.textContent='SAVED SQUADS · '+saved+' / '+max+
     (active>=0?' · ACTIVE: '+slots[active].name:' · No saved preset matches active squad');
   homeOpen.disabled=!window.BF_homeNav||
     typeof window.BF_homeNav.go!=='function';
 }
 function refresh(){
   const index=Number(selected.value)||0,slot=slots[index];
   const unavailable=!!S.busy,validActive=goodIds(P.squad,true);
   saveButton.disabled=unavailable||!validActive;
   equipButton.disabled=unavailable||!validActive||(S.auto===true&&!S.over)||
     (typeof saveRecoveryPending==='boolean'&&saveRecoveryPending)||
     !victoryReceiptCommitted()||!slot||!goodIds(slot.squad,true);
   removeButton.disabled=unavailable||!slot;
   renameButton.disabled=unavailable||!slot;
   copyButton.disabled=unavailable||!slot||!slots.some(s=>s===null);
   selected.querySelectorAll('option').forEach((o,i)=>{
     o.textContent='Preset '+(i+1)+(slots[i]?' · '+slots[i].name:' · Empty');
   });
   status.textContent=message+(slot?' · '+slot.squad.length+' units saved.':' · Empty slot.');
   // Preview the exact team difference without changing the canonical save.
   // Missing units are displayed, never silently substituted.
   if(!validActive){
     preview.textContent='Preview unavailable: active squad or owned roster is invalid. No changes allowed.';
   }else if(!slot){preview.textContent='Preview: empty preset; no squad changes.';}
   else{
     const active=P.squad.slice(),wanted=slot.squad;
     const added=wanted.filter(id=>!active.includes(id));
     const removed=active.filter(id=>!wanted.includes(id));
     const missing=wanted.filter(id=>!P.roster.includes(id));
     const reordered=!added.length&&!removed.length&&
       wanted.some((id,i)=>id!==active[i]);
     preview.textContent='Preview · '+wanted.length+' units · '+
       (added.length?'Add #'+added.join(', #'):'No additions')+' · '+
       (removed.length?'Remove #'+removed.join(', #'):'No removals')+
       (reordered?' · Reorder existing units':'')+
       (missing.length?' · UNOWNED #'+missing.join(', #')+'; cannot apply':'')+
       (!added.length&&!removed.length&&!reordered?' · Already active':'');
   }
   refreshHome();
   return info();
 }
 selected.addEventListener('change',()=>{
   name.value=slots[Number(selected.value)]?.name||'';
   refresh();
 });
 if(homeShortcut)window.addEventListener('bf-route-change',refreshHome);
 panel.addEventListener('toggle',()=>{if(panel.open)refresh()});
 setInterval(()=>{if(!document.hidden&&panel.open)refresh()},1400);
 refresh();
 window.BFGlobalQoLSquadPresetsV10000=freeze({
   key,info,savePreset,applyPreset,deletePreset,renamePreset,duplicatePreset,refresh
 });
})();
