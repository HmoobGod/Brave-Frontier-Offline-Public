/* Original independent collection application. No existing-game data or mechanics. */
(function(root,factory){'use strict';const api=factory(typeof module==='object'&&module.exports?require('../qol_model.js'):root.InventoryQoL);if(typeof module==='object'&&module.exports)module.exports=api;else root.CollectionModel=api;})(typeof globalThis==='object'?globalThis:this,function(Q){'use strict';
const MAX=18446744073709551615n, MAX_XP=9900, MAX_IMP=100, MAX_BB=10;
const BACKUP_FORMAT='haven-collection-backup', BACKUP_VERSION=1;
const FORMS=Object.freeze([
 {id:'1',name:'Ember Warden',rarity:5,element:'Ember',glyph:'✦',color:'#bd623f',hp:850,atk:120,def:90},
 {id:'2',name:'Vale Sentinel',rarity:4,element:'Grove',glyph:'❈',color:'#478b76',hp:970,atk:85,def:120},
 {id:'3',name:'Tide Seer',rarity:4,element:'Tide',glyph:'✧',color:'#477aa8',hp:780,atk:105,def:80},
 {id:'4',name:'Dusk Harrier',rarity:5,element:'Dusk',glyph:'✴',color:'#8b65a8',hp:720,atk:145,def:65},
 {id:'5',name:'Dawn Weaver',rarity:3,element:'Dawn',glyph:'☀',color:'#b79a54',hp:900,atk:90,def:95},
 {id:'6',name:'Storm Rook',rarity:4,element:'Storm',glyph:'ϟ',color:'#618ba3',hp:820,atk:125,def:85}
].map(Object.freeze));
const TYPES=Object.freeze(['Balanced','Vital','Force','Guard','Swift']);
const FORMMAP=new Map(FORMS.map(f=>[f.id,f])), clone=x=>JSON.parse(JSON.stringify(x)), fail=(c,m)=>{if(!c)throw Error(m)}, uint=n=>Number.isSafeInteger(n)&&n>=0, counter=x=>typeof x==='string'&&/^(0|[1-9][0-9]{0,19})$/.test(x)&&BigInt(x)<=MAX, owned=x=>counter(x)&&x!=='0';
const compareId=(a,b)=>a.length-b.length||(a<b?-1:a>b?1:0);
const level=u=>1+Math.floor(u.xp/100);
const protectedUnit=u=>u.locked||u.favorite||u.assigned||u.equipped;
const invested=u=>u.xp>0||u.imp>0||u.bb>1||u.sp>0||u.omni>0;
const untouched=u=>!protectedUnit(u)&&!invested(u);
function makeUnit(id,form,type){return {id,form,type,xp:0,imp:0,bb:1,sp:0,omni:0,locked:false,favorite:false,assigned:false,equipped:false};}
function canonicalState(s){
 return {
  schema:s.schema,revision:s.revision,lastOwnedId:s.lastOwnedId,energy:s.energy,credits:s.credits,
  stock:{exp:s.stock.exp,imp:s.stock.imp,bb:s.stock.bb},
  units:s.units.map(u=>({id:u.id,form:u.form,type:u.type,xp:u.xp,imp:u.imp,bb:u.bb,sp:u.sp,omni:u.omni,locked:u.locked,favorite:u.favorite,assigned:u.assigned,equipped:u.equipped}))
 };
}
function checksumState(s){
 const str=JSON.stringify(canonicalState(s));
 let h1=0xcbf29ce484222325n,h2=0x84222325cbf29ce4n;
 for(let i=0;i<str.length;i++){
  const ch=BigInt(str.charCodeAt(i));
  h1=((h1^ch)*0x100000001b3n)&MAX;
  h2=((h2^(ch+BigInt(i&255)))*0x100000001b3n)&MAX;
 }
 return h1.toString(16).padStart(16,'0')+h2.toString(16).padStart(16,'0');
}
function validate(s){
 fail(s&&typeof s==='object'&&s.schema===1&&counter(s.revision)&&counter(s.lastOwnedId)&&uint(s.credits)&&counter(s.energy)&&Array.isArray(s.units),'Invalid collection');
 fail(s.stock&&typeof s.stock==='object'&&['exp','imp','bb'].every(k=>uint(s.stock[k])),'Invalid stock');
 const seen=new Set();
 for(const u of s.units){
  fail(u&&typeof u==='object'&&owned(u.id)&&BigInt(u.id)<=BigInt(s.lastOwnedId)&&FORMMAP.has(u.form)&&TYPES.includes(u.type),'Invalid ownership');
  fail(!seen.has(u.id),'Duplicate owned ID');
  seen.add(u.id);
  fail(uint(u.xp)&&u.xp<=MAX_XP&&uint(u.imp)&&u.imp<=MAX_IMP&&uint(u.bb)&&u.bb>=1&&u.bb<=MAX_BB&&uint(u.sp)&&u.sp<=100&&uint(u.omni)&&u.omni<=3,'Invalid progression');
  fail(['locked','favorite','assigned','equipped'].every(k=>typeof u[k]==='boolean'),'Unknown protection');
 }
 Q.snapshot({revision:s.revision,target:null,units:s.units.map(u=>({id:u.id,form:u.form,name:FORMMAP.get(u.form).name,typeKey:u.type,type:u.type,level:level(u),protectionKnown:true,locked:u.locked,favorite:u.favorite,assigned:u.assigned,equipped:u.equipped,progressed:invested(u),eligible:true}))});
 return s;
}
function seed(){
 const units=[];const add=(form,type,n,patch={})=>{for(let i=0;i<n;i++)units.push({...makeUnit(String(units.length+1),form,type),...patch});};
 add('1','Force',32);add('1','Force',1,{xp:2500,favorite:true});add('1','Guard',13);
 add('2','Vital',24);add('2','Vital',1,{locked:true});add('3','Balanced',18);add('3','Balanced',1,{xp:900,equipped:true});
 add('4','Swift',7);add('5','Guard',12);add('6','Force',16);add('6','Force',1,{bb:3,assigned:true});
 return validate({schema:1,revision:'1',lastOwnedId:String(units.length),energy:'99999',credits:50000,stock:{exp:120,imp:150,bb:25},units});
}
function summarize(s){
 validate(s);
 const stacks=new Set();let protectedCount=0,investedCount=0;
 for(const u of s.units){
  if(protectedUnit(u))protectedCount++;
  if(invested(u))investedCount++;
  stacks.add(untouched(u)?u.form+':'+u.type:'id:'+u.id);
 }
 return {units:s.units.length,stacks:stacks.size,protectedCount,investedCount,credits:s.credits,energy:s.energy,stock:{...s.stock},lastOwnedId:s.lastOwnedId,revision:s.revision};
}
function exportBackup(s,exportedAt=new Date().toISOString()){
 validate(s);
 const state=canonicalState(s);
 const checksum=checksumState(state);
 return {format:BACKUP_FORMAT,backupVersion:BACKUP_VERSION,exportedAt:String(exportedAt),checksum,summary:summarize(state),state};
}
function parseBackup(raw){
 let obj=raw;
 if(typeof raw==='string'){
  fail(raw.trim().length>0,'Backup data is empty');
  try{obj=JSON.parse(raw)}catch{throw Error('Malformed backup JSON')}
 }
 fail(obj&&typeof obj==='object'&&!Array.isArray(obj),'Invalid backup envelope');
 fail(obj.format===BACKUP_FORMAT,'Unsupported backup format');
 fail(obj.backupVersion===BACKUP_VERSION,'Unsupported backup version');
 fail(typeof obj.checksum==='string'&&/^[0-9a-f]{32}$/.test(obj.checksum),'Invalid backup checksum');
 fail(obj.state&&typeof obj.state==='object','Missing backup state');
 const state=canonicalState(validate(obj.state));
 fail(checksumState(state)===obj.checksum,'Backup checksum mismatch (corrupted or modified file)');
 return {format:BACKUP_FORMAT,backupVersion:BACKUP_VERSION,exportedAt:typeof obj.exportedAt==='string'?obj.exportedAt:'',checksum:obj.checksum,summary:summarize(state),state};
}
function previewRestore(currentState,rawBackup){
 validate(currentState);
 const backup=parseBackup(rawBackup);
 const nextRev=BigInt(currentState.revision)+1n;
 fail(nextRev<=MAX,'Revision exhausted');
 const curHigh=BigInt(currentState.lastOwnedId),inHigh=BigInt(backup.state.lastOwnedId);
 const nextHigh=curHigh>=inHigh?curHigh:inHigh;
 const nextState=canonicalState({...backup.state,revision:String(nextRev),lastOwnedId:String(nextHigh)});
 validate(nextState);
 return {
  current:summarize(currentState),
  incoming:backup.summary,
  exportedAt:backup.exportedAt,
  checksum:backup.checksum,
  nextRevision:String(nextRev),
  nextLastOwnedId:String(nextHigh),
  monotonicPreserved:nextHigh>=curHigh&&nextHigh>=inHigh,
  state:nextState
 };
}
function cards(s,query='',sort='name'){
 validate(s);const map=new Map(),q=query.trim().toLocaleLowerCase();
 for(const u of s.units){const f=FORMMAP.get(u.form);if(!f.name.toLocaleLowerCase().includes(q))continue;
  const key=untouched(u)?JSON.stringify([u.form,u.type]):'id:'+u.id;
  if(!map.has(key))map.set(key,[]);map.get(key).push(u);
 }
 const c=[...map].map(([key,units])=>({key,units:units.sort((a,b)=>compareId(a.id,b.id)),form:FORMMAP.get(units[0].form)}));
 const fallback=(a,b)=>a.form.name.localeCompare(b.form.name)||a.units[0].type.localeCompare(b.units[0].type)||compareId(a.units[0].id,b.units[0].id);
 const cmp={name:()=>0,rarity:(a,b)=>b.form.rarity-a.form.rarity,level:(a,b)=>level(b.units[0])-level(a.units[0]),recent:(a,b)=>compareId(b.units.at(-1).id,a.units.at(-1).id),quantity:(a,b)=>b.units.length-a.units.length};
 fail(Object.hasOwn(cmp,sort),'Unknown sort');return c.sort((a,b)=>cmp[sort](a,b)||fallback(a,b));
}
function stats(u){const f=FORMMAP.get(u.form),lv=level(u)-1;return {level:lv+1,hp:f.hp+lv*20+u.imp*4,atk:f.atk+lv*3+u.imp,def:f.def+lv*2+u.imp,bb:u.bb,imp:u.imp,sp:u.sp,omni:u.omni};}
function get(s,id){const u=s.units.find(u=>u.id===id);fail(u,'Unknown owned copy');return u;}
function eligible(s,target){return s.units.filter(u=>u.id!==target.id&&u.form===target.form&&u.type===target.type&&untouched(u)).sort((a,b)=>level(a)-level(b)||compareId(a.id,b.id));}
function request(c){fail(c&&typeof c.requestId==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(c.requestId)&&counter(c.revision),'Invalid request');const {requestId,revision,kind}=c;const b={requestId,revision,kind};
 if(kind==='acquire'){fail(FORMMAP.has(c.form)&&TYPES.includes(c.type)&&Number.isSafeInteger(c.quantity)&&c.quantity>0&&c.quantity<=1000,'Invalid acquisition batch');return {...b,form:c.form,type:c.type,quantity:c.quantity};}
 if(kind==='restore'){const parsed=parseBackup(c.backup);return {...b,backup:{format:parsed.format,backupVersion:parsed.backupVersion,exportedAt:parsed.exportedAt,checksum:parsed.checksum,state:parsed.state}};}
 fail(owned(c.target),'Invalid target');
 if(kind==='flag'){fail(['favorite','locked'].includes(c.flag)&&typeof c.value==='boolean','Invalid flag');return {...b,target:c.target,flag:c.flag,value:c.value};}
 if(kind==='fusion'){fail(Number.isSafeInteger(c.quantity)&&c.quantity>0&&Array.isArray(c.ids)&&c.ids.length===c.quantity&&c.ids.every(owned),'Invalid exact material list');return {...b,target:c.target,quantity:c.quantity,ids:[...c.ids]};}
 if(kind==='enhance'){fail(['exp','imp','bb','all'].includes(c.mode),'Invalid enhancement mode');return {...b,target:c.target,mode:c.mode};}
 throw Error('Unknown action');
}
function previewFusion(s,targetId,quantity){
 validate(s);const target=get(s,targetId),available=eligible(s,target),max=Math.min(available.length,Math.floor((MAX_XP-target.xp)/20),Math.floor(s.credits/2));
 fail(Number.isSafeInteger(quantity)&&quantity>0&&quantity<=max,'Quantity exceeds available copies, credits or useful XP');
 const ids=available.slice(0,quantity).map(u=>u.id),after={...target,xp:target.xp+20*quantity};return {ids,cost:quantity*2,after:stats(after),before:stats(target),quantity,max};
}
function maximum(s,id){const target=get(s,id);return Math.min(eligible(s,target).length,Math.floor((MAX_XP-target.xp)/20),Math.floor(s.credits/2));}
function previewEnhance(s,targetId,mode){
 validate(s);fail(['exp','imp','bb','all'].includes(mode),'Invalid mode');const target=get(s,targetId),after={...target},used={exp:0,imp:0,bb:0};let remaining=s.credits;
 for(const [key,field,cap,gain,price] of [['exp','xp',MAX_XP,100,3],['imp','imp',MAX_IMP,1,2],['bb','bb',MAX_BB,1,5]]){
  if(mode!==key&&mode!=='all')continue;
  used[key]=Math.min(s.stock[key],Math.floor((cap-after[field])/gain),Math.floor(remaining/price));after[field]+=used[key]*gain;remaining-=used[key]*price;
 }
 const cost=s.credits-remaining;fail(cost>0,'No useful affordable materials');return {used,cost,before:stats(target),after:stats(after),updated:after};
}
function propose(s,raw){
 validate(s);const c=request(raw);fail(s.revision===c.revision,'Stale inventory revision');const rev=BigInt(s.revision)+1n;fail(rev<=MAX,'Revision exhausted');
 if(c.kind==='restore'){
  const p=previewRestore(s,c.backup);
  return {state:p.state,receipt:{kind:'restore',requestId:c.requestId,revision:p.state.revision,restoredUnits:p.state.units.length,previousRevision:s.revision,lastOwnedId:p.state.lastOwnedId,checksum:p.checksum}};
 }
 const next=clone(s);next.revision=String(rev);let receipt={kind:c.kind,requestId:c.requestId,revision:next.revision};
 if(c.kind==='acquire'){const high=BigInt(s.lastOwnedId)+BigInt(c.quantity);fail(high<=MAX,'Ownership ID space exhausted');const created=Array.from({length:c.quantity},(_,i)=>makeUnit(String(BigInt(s.lastOwnedId)+BigInt(i)+1n),c.form,c.type));next.units.push(...created);next.lastOwnedId=String(high);receipt.acquired=created.map(u=>u.id);}
 else if(c.kind==='flag'){get(next,c.target)[c.flag]=c.value;receipt.target=c.target;}
 else if(c.kind==='fusion'){const p=previewFusion(s,c.target,c.quantity);fail(p.ids.every((id,i)=>id===c.ids[i]),'Reviewed material IDs changed');const ids=new Set(p.ids);get(next,c.target).xp+=20*c.quantity;next.units=next.units.filter(u=>!ids.has(u.id));next.credits-=p.cost;receipt={...receipt,target:c.target,consumed:p.ids,cost:p.cost};}
 else {const p=previewEnhance(s,c.target,c.mode);Object.assign(get(next,c.target),p.updated);for(const k of Object.keys(p.used))next.stock[k]-=p.used[k];next.credits-=p.cost;receipt={...receipt,target:c.target,used:p.used,cost:p.cost};}
 validate(next);return {state:next,receipt};
}
return Object.freeze({FORMS,TYPES,MAX_XP,BACKUP_FORMAT,BACKUP_VERSION,seed,validate,makeUnit,level,untouched,invested,protectedUnit,summarize,exportBackup,parseBackup,previewRestore,cards,stats,get,eligible,maximum,previewFusion,previewEnhance,request,propose,energyText:Q.energyText,compareId});
});
