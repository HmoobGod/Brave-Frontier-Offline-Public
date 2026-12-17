/* Original standalone practice-save authority. No existing game data or integrations. */
(function(root,factory){'use strict';const api=factory(typeof module==='object'&&module.exports?require('./qol_model.js'):root.InventoryQoL);if(typeof module==='object'&&module.exports)module.exports=api;else root.PracticeStore=api;})(typeof globalThis==='object'?globalThis:this,function(Q){'use strict';
const LIMIT=5, ACQUISITION_BATCH=1000, DB='original-inventory-practice-v1', MAX=18446744073709551615n;
const fail=(ok,msg)=>{if(!ok)throw new Error(msg);};
const uint=n=>Number.isSafeInteger(n)&&n>=0;
const copy=x=>JSON.parse(JSON.stringify(x));
function checkedBase(s){
 fail(s&&s.schema===1&&uint(s.credits)&&typeof s.energy==='string'&&/^(0|[1-9][0-9]*)$/.test(s.energy)&&Array.isArray(s.units),'Invalid practice save');
 Q.snapshot({revision:s.revision,target:null,units:s.units});
 for(const u of s.units)fail(uint(u.xp),'Invalid practice experience');return s;
}
const validId=x=>typeof x==='string'&&/^[1-9][0-9]{0,19}$/.test(x)&&BigInt(x)<=MAX;
const validCounter=x=>x==='0'||validId(x);
function maxOwned(units){return units.reduce((max,u)=>BigInt(u.id)>max?BigInt(u.id):max,0n);}
function checkedState(s){checkedBase(s);fail(validCounter(s.lastOwnedId)&&BigInt(s.lastOwnedId)>=maxOwned(s.units),'Invalid ownership high-water mark');return s;}
function initial(units){const base=checkedBase({schema:1,revision:'1',credits:100,energy:'99999',units:units.map(u=>({...u,xp:0}))});return checkedState({...base,lastOwnedId:String(maxOwned(base.units))});}
// Recover legacy practice ID allocation from both still-owned and already-consumed IDs.
function migrateLegacy(s,entries){checkedBase(s);if(s.lastOwnedId!==undefined)return checkedState(s);let last=maxOwned(s.units);for(const entry of entries){const r=entry?.receipt;fail(r&&validId(r.target)&&Array.isArray(r.consumed)&&r.consumed.every(validId),'Invalid legacy receipt');for(const id of [r.target,...r.consumed])if(BigInt(id)>last)last=BigInt(id)}return checkedState({...s,lastOwnedId:String(last)});}

function normalize(c){
 fail(c&&typeof c.requestId==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(c.requestId),'Invalid request ID');
 fail(typeof c.revision==='string'&&/^(0|[1-9][0-9]{0,19})$/.test(c.revision)&&BigInt(c.revision)<=MAX,'Invalid revision');
 fail(validId(c.target)&&Array.isArray(c.picks)&&c.picks.length>0&&c.picks.length<=LIMIT,'Invalid target or material count');
 fail(typeof c.investedApproved==='boolean','Missing explicit investment approval');
 const picks=c.picks.map(p=>{fail(p&&validId(p.id)&&typeof p.explicit==='boolean','Invalid pick');return {id:p.id,explicit:p.explicit};});
 return {requestId:c.requestId,revision:c.revision,target:c.target,picks,investedApproved:c.investedApproved};
}
function fingerprint(c){return JSON.stringify(normalize(c));}
function propose(s,input){
 checkedState(s);const c=normalize(input);fail(s.revision===c.revision,'Stale inventory revision');
 const snap=Q.snapshot({revision:s.revision,target:c.target,units:s.units});
 const plan={revision:c.revision,target:c.target,limit:LIMIT,picks:c.picks};
 const ids=Q.confirm(snap,plan,c.investedApproved),picked=new Set(ids),byId=new Map(s.units.map(u=>[u.id,u]));
 const target=byId.get(c.target);fail(snap.units.find(u=>u.id===c.target).protectionKnown,'Unknown target protection');
 // These are deliberately synthetic practice rules, not commercial game mechanics.
 const cost=ids.length;const xp=ids.reduce((n,id)=>n+10*byId.get(id).level,0);
 fail(uint(xp)&&uint(target.xp+xp),'Practice experience overflow');fail(s.credits>=cost,'Insufficient practice credits');
 const nextRevision=BigInt(s.revision)+1n;fail(nextRevision<=MAX,'Revision exhausted');
 const next={...copy(s),revision:String(nextRevision),credits:s.credits-cost,units:s.units.filter(u=>!picked.has(u.id)).map(u=>u.id===c.target?{...u,xp:u.xp+xp,progressed:true}:{...u})};
 checkedState(next);fail(next.units.length===s.units.length-ids.length,'Ownership invariant failed');
 return {state:next,receipt:{requestId:c.requestId,target:c.target,consumed:[...ids],cost,xp,revision:next.revision,credits:next.credits}};
}
function normalizeAcquisition(c){
 fail(c&&typeof c.requestId==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(c.requestId),'Invalid request ID');fail(validCounter(c.revision),'Invalid revision');
 fail(Number.isSafeInteger(c.quantity)&&c.quantity>=1&&c.quantity<=ACQUISITION_BATCH,'Invalid acquisition batch (1–1000 per transaction)');
 return {kind:'practice-acquisition',requestId:c.requestId,revision:c.revision,quantity:c.quantity};
}
function proposeAcquisition(s,input){
 checkedState(s);const c=normalizeAcquisition(input);fail(s.revision===c.revision,'Stale inventory revision');
 const last=BigInt(s.lastOwnedId),high=last+BigInt(c.quantity),nextRevision=BigInt(s.revision)+1n;fail(high<=MAX,'Ownership ID space exhausted');fail(nextRevision<=MAX,'Revision exhausted');
 // No total ownership-capacity check. Physical limits and malformed state fail the transaction.
 // A fixed original synthetic template; the caller cannot supply or overwrite owned IDs.
 const acquired=Array.from({length:c.quantity},(_,i)=>({id:String(last+BigInt(i)+1n),form:'700001',name:'Practice unit',type:'Balanced',typeKey:'Balanced',level:1,protectionKnown:true,locked:false,favorite:false,assigned:false,equipped:false,progressed:false,eligible:true,xp:0}));
 const next={...copy(s),lastOwnedId:String(high),revision:String(nextRevision),units:[...s.units.map(copy),...acquired]};checkedState(next);
 fail(next.units.length===s.units.length+c.quantity,'Ownership invariant failed');
 return {state:next,receipt:{kind:c.kind,requestId:c.requestId,acquired:acquired.map(u=>u.id),revision:next.revision,ownedCount:next.units.length}};
}
function openDatabase(name){return new Promise((resolve,reject)=>{const req=indexedDB.open(name,1);req.onupgradeneeded=()=>{req.result.createObjectStore('state');req.result.createObjectStore('journal');};req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error);req.onblocked=()=>reject(new Error('Practice database blocked'));});}
function readState(db){return new Promise((resolve,reject)=>{const tx=db.transaction('state','readonly'),req=tx.objectStore('state').get('current');let result;req.onsuccess=()=>{try{result=checkedState(req.result)}catch(e){reject(e);tx.abort()}};tx.oncomplete=()=>resolve(result);tx.onabort=()=>reject(tx.error||new Error('Read aborted'));});}
async function open(seed,name=DB){
 fail(typeof name==='string'&&/^original-inventory-practice-v1(?:-[A-Za-z0-9_-]+)?$/.test(name),'Only practice database names permitted');
 checkedState(seed);const db=await openDatabase(name);
 try{await new Promise((resolve,reject)=>{const tx=db.transaction(['state','journal'],'readwrite'),st=tx.objectStore('state'),req=st.get('current');let error;const abort=e=>{error=e;tx.abort()};req.onsuccess=()=>{try{if(req.result===undefined){st.add(copy(seed),'current');return}if(req.result.lastOwnedId===undefined){const legacy=req.result,journal=tx.objectStore('journal').getAll();journal.onsuccess=()=>{try{st.put(migrateLegacy(legacy,journal.result),'current')}catch(e){abort(e)}}}else checkedState(req.result)}catch(e){abort(e)}};tx.oncomplete=resolve;tx.onabort=()=>reject(error||tx.error||new Error('Practice seed aborted'));});await readState(db);}catch(e){db.close();throw e}
 const transact=(kind,cmd,options={})=>new Promise((resolve,reject)=>{
  let c,fp;try{c=kind==='acquire'?normalizeAcquisition(cmd):normalize(cmd);fp=kind==='acquire'?JSON.stringify(c):fingerprint(c)}catch(e){reject(e);return}
  // Both writes share ONE readwrite transaction. IndexedDB serializes competing writers.
  const tx=db.transaction(['state','journal'],'readwrite');const state=tx.objectStore('state'),journal=tx.objectStore('journal');let error,result;
  const abort=e=>{error=e;try{tx.abort()}catch{}};
  tx.onabort=()=>reject(error||tx.error||new Error('Practice fusion rolled back'));tx.oncomplete=()=>resolve(result);
  const prior=journal.get(c.requestId);
  prior.onsuccess=()=>{
   if(prior.result!==undefined){if(prior.result.fingerprint!==fp){abort(new Error('Request ID conflicts with prior commit'));return}result={...prior.result.receipt,replayed:true};return}
   const current=state.get('current');current.onsuccess=()=>{try{
    const proposed=(kind==='acquire'?proposeAcquisition:propose)(current.result,c),put=state.put(proposed.state,'current');
    put.onsuccess=()=>{try{if(options.testAbortAfterStateWrite===true){abort(new Error('Injected rollback after state write'));return}journal.add({fingerprint:fp,receipt:proposed.receipt},c.requestId);result={...proposed.receipt,replayed:false};}catch(e){abort(e)}};
   }catch(e){abort(e)}};
  };
 });
 return Object.freeze({read:()=>readState(db),close:()=>db.close(),commit:(cmd,options)=>transact('fusion',cmd,options),acquire:(cmd,options)=>transact('acquire',cmd,options)});
}
return Object.freeze({LIMIT,ACQUISITION_BATCH,initial,propose,proposeAcquisition,migrateLegacy,normalize,fingerprint,open});
});
