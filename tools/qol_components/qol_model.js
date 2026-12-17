/* Original inventory presentation model, usable by browser or Node. No persistent writes. */
(function(root,factory){'use strict';const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.InventoryQoL=api;})(typeof globalThis==='object'?globalThis:this,function(){'use strict';
const maxId=18446744073709551615n;
const requireThat=(c,m)=>{if(!c)throw new Error(m);};
const id=v=>{requireThat(typeof v==='string'&&/^[1-9][0-9]{0,19}$/.test(v)&&BigInt(v)<=maxId,'Invalid exact ID');return v;};
const compareId=(a,b)=>a.length-b.length||(a<b?-1:a>b?1:0);
const str=v=>typeof v==='string'&&v.trim().length>0;
const bool=v=>typeof v==='boolean';
const key=u=>JSON.stringify([u.form,u.typeKey]);
const unitOrder=(a,b)=>a.level-b.level||compareId(a.id,b.id);
function snapshot(raw){
 requireThat(raw&&typeof raw==='object','Missing snapshot');
 requireThat(typeof raw.revision==='string'&&/^(0|[1-9][0-9]{0,19})$/.test(raw.revision)&&BigInt(raw.revision)<=maxId,'Invalid revision');
 requireThat(Array.isArray(raw.units),'Missing owned units');
 const seen=new Set(),labels=new Map();
 const units=raw.units.map(u=>{
  requireThat(u&&typeof u==='object','Invalid unit');id(u.id);id(u.form);requireThat(!seen.has(u.id),'Duplicate owned ID');seen.add(u.id);
  requireThat(str(u.name)&&str(u.typeKey)&&str(u.type)&&Number.isSafeInteger(u.level)&&u.level>=0,'Incomplete unit identity');
  const u2=Object.freeze({id:u.id,form:u.form,name:u.name,typeKey:u.typeKey,type:u.type,level:u.level,
   protectionKnown:u.protectionKnown===true&&['locked','favorite','assigned','equipped','progressed','eligible'].every(x=>bool(u[x])),
   locked:u.locked===true,favorite:u.favorite===true,assigned:u.assigned===true,equipped:u.equipped===true,progressed:u.progressed!==false,eligible:u.eligible===true});
  const label=JSON.stringify([u2.name,u2.type]);requireThat(!labels.has(key(u2))||labels.get(key(u2))===label,'Inconsistent group label');labels.set(key(u2),label);return u2;
 });
 requireThat(raw.target===null||(typeof raw.target==='string'&&seen.has(raw.target)),'Unknown fusion target');
 return Object.freeze({revision:raw.revision,target:raw.target,units:Object.freeze(units)});
}
function manual(u,s){return s.target!==null&&u.id!==s.target&&u.protectionKnown&&!u.locked&&!u.favorite&&!u.assigned&&!u.equipped&&u.eligible;}
function bulk(u,s){return manual(u,s)&&!u.progressed;}
function reason(u,s){if(u.id===s.target)return 'Target';if(!u.protectionKnown)return 'Unknown protection';if(u.locked)return 'Locked';if(u.favorite)return 'Favorite';if(u.assigned)return 'In squad';if(u.equipped)return 'Equipped';if(!u.eligible)return 'Ineligible';if(u.progressed)return 'Progressed';return 'Available';}
function groups(s,query='',grouped=true){
 const m=new Map(),q=query.trim().toLocaleLowerCase();
 for(const u of s.units){if(q&&!u.name.toLocaleLowerCase().includes(q)&&!u.type.toLocaleLowerCase().includes(q))continue;
  const k=grouped?key(u):'id:'+u.id;if(!m.has(k))m.set(k,[]);m.get(k).push(u);}
 return [...m].map(([k,units])=>({key:k,units:units.sort(unitOrder)})).sort((a,b)=>a.units[0].name.localeCompare(b.units[0].name)||a.units[0].type.localeCompare(b.units[0].type)||compareId(a.units[0].id,b.units[0].id));
}
function selection(s,limit){requireThat(Number.isSafeInteger(limit)&&limit>0,'Invalid material limit');requireThat(s.target!==null,'Choose target');return Object.freeze({revision:s.revision,target:s.target,limit,picks:Object.freeze([])});}
function validate(s,p){requireThat(p&&p.revision===s.revision&&p.target===s.target&&s.target!==null,'Stale selection');requireThat(Number.isSafeInteger(p.limit)&&p.limit>0&&Array.isArray(p.picks)&&p.picks.length<=p.limit,'Invalid material limit');const seen=new Set(),byId=new Map(s.units.map(u=>[u.id,u]));for(const pick of p.picks){requireThat(!seen.has(pick.id),'Duplicate pick');seen.add(pick.id);const u=byId.get(pick.id);requireThat(u&&bool(pick.explicit)&&(pick.explicit?manual(u,s):bulk(u,s)),'Protected or no longer eligible material');}return byId;}
const withPicks=(p,picks)=>Object.freeze({...p,picks:Object.freeze(picks.map(x=>Object.freeze({...x})))});
function available(s,p,groupKey){validate(s,p);const chosen=new Set(p.picks.map(x=>x.id));return s.units.filter(u=>(groupKey.startsWith('id:')?'id:'+u.id===groupKey:key(u)===groupKey)&&bulk(u,s)&&!chosen.has(u.id)).sort(unitOrder);}
function addQuantity(s,p,k,n){const a=available(s,p,k);requireThat(Number.isSafeInteger(n)&&n>0&&n<=p.limit-p.picks.length&&n<=a.length,'Invalid quantity or insufficient eligible copies');return withPicks(p,[...p.picks,...a.slice(0,n).map(u=>({id:u.id,explicit:false}))]);}
function addExplicit(s,p,idValue){validate(s,p);const next=withPicks(p,[...p.picks,{id:idValue,explicit:true}]);validate(s,next);return next;}
function remove(s,p,idValue){validate(s,p);return withPicks(p,p.picks.filter(x=>x.id!==idValue));}
function review(s,p){const byId=validate(s,p);requireThat(p.picks.length>0,'Select material');return Object.freeze({ids:Object.freeze(p.picks.map(x=>x.id)),invested:Object.freeze(p.picks.filter(x=>byId.get(x.id).progressed).map(x=>x.id))});}
function confirm(s,p,investedApproved=false){const r=review(s,p);requireThat(!r.invested.length||investedApproved===true,'Confirm invested copies explicitly');return r.ids;}
function energyText(actual,unlimited,glyph){requireThat(typeof actual==='string'&&/^(0|[1-9][0-9]*)$/.test(actual),'Invalid numeric energy');return unlimited?(glyph?'∞':'Unlimited'):actual;}
return Object.freeze({snapshot,key,groups,manual,bulk,reason,selection,validate,available,addQuantity,addExplicit,remove,review,confirm,energyText});
});
