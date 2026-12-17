/* Atomic state + receipt storage, adapted from the verified QOL4 transaction pattern. */
(function(root,factory){'use strict';const api=factory(typeof module==='object'&&module.exports?require('./model.js'):root.CollectionModel);if(typeof module==='object'&&module.exports)module.exports=api;else root.CollectionStore=api;})(typeof globalThis==='object'?globalThis:this,function(M){'use strict';
const DB='original-collection-v1';
function dbOpen(name){return new Promise((resolve,reject)=>{const r=indexedDB.open(name,1);r.onupgradeneeded=()=>{r.result.createObjectStore('state');r.result.createObjectStore('journal')};r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error('Collection database blocked'));});}
function read(db){return new Promise((resolve,reject)=>{const tx=db.transaction('state','readonly'),r=tx.objectStore('state').get('current');let value,error;r.onsuccess=()=>{try{value=M.validate(r.result)}catch(e){error=e;tx.abort()}};tx.oncomplete=()=>resolve(value);tx.onabort=()=>reject(error||tx.error||Error('Read rolled back'));});}
function readPreviousBackup(db){return new Promise((resolve,reject)=>{const tx=db.transaction('state','readonly'),r=tx.objectStore('state').get('previous_backup');let value=null,error;r.onsuccess=()=>{try{value=r.result===undefined?null:M.parseBackup(r.result)}catch(e){error=e;tx.abort()}};tx.oncomplete=()=>resolve(value);tx.onabort=()=>reject(error||tx.error||Error('Previous backup read rolled back'));});}
async function open(name=DB){
 if(!/^original-collection-v1(?:-test-[a-zA-Z0-9_-]+)?$/.test(name))throw Error('Invalid collection namespace');
 const db=await dbOpen(name);
 try{await new Promise((res,rej)=>{const tx=db.transaction('state','readwrite'),st=tx.objectStore('state'),r=st.get('current');let err;r.onsuccess=()=>{try{if(r.result===undefined)st.add(M.seed(),'current');else M.validate(r.result)}catch(e){err=e;tx.abort()}};tx.oncomplete=res;tx.onabort=()=>rej(err||tx.error||Error('Initialization rolled back'));});}catch(e){db.close();throw e}
 const commit=(raw,options={})=>new Promise((resolve,reject)=>{
  let c,fp;try{c=M.request(raw);fp=JSON.stringify(c)}catch(e){reject(e);return}
  const tx=db.transaction(['state','journal'],'readwrite'),st=tx.objectStore('state'),j=tx.objectStore('journal');let result,error;
  const abort=e=>{error=e;try{tx.abort()}catch{}};
  tx.oncomplete=()=>resolve(result);tx.onabort=()=>reject(error||tx.error||Error('Transaction rolled back'));
  const old=j.get(c.requestId);old.onsuccess=()=>{
   if(old.result!==undefined){if(old.result.fp!==fp){abort(Error('Request ID conflict'));return}result={...old.result.receipt,replayed:true};return}
   const cur=st.get('current');cur.onsuccess=()=>{try{
    const p=M.propose(cur.result,c);
    const writeCurrent=()=>{
     const put=st.put(p.state,'current');
     put.onsuccess=()=>{try{if(options.testAbortAfterWrite===true){abort(Error('Injected rollback'));return}j.add({fp,receipt:p.receipt},c.requestId);result={...p.receipt,replayed:false};}catch(e){abort(e)}};
    };
    if(c.kind==='restore'){
     const prev=M.exportBackup(cur.result);
     const putPrev=st.put(prev,'previous_backup');
     putPrev.onsuccess=()=>writeCurrent();
    }else{
     writeCurrent();
    }
   }catch(e){abort(e)}};
  };
 });
 return Object.freeze({read:()=>read(db),readPreviousBackup:()=>readPreviousBackup(db),commit,close:()=>db.close()});
}
return Object.freeze({open});
});
