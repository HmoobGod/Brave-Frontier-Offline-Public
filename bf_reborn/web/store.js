(function (root, factory) {
  'use strict';
  const E = typeof module === 'object' && module.exports ? require('./engine.js') : root.BFRebornEngine;
  const api = factory(E);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.BFRebornStore = api;
})(typeof globalThis === 'object' ? globalThis : this, function (E) {
  'use strict';

  const DB_NAME = 'bf-reborn-save-v1';
  const STORE = 'saves';
  const KEY = 'current';
  const LS_KEY = 'bf_reborn_save_v1_fallback';

  function openDb(name = DB_NAME) {
    return new Promise((resolve, reject) => {
      if (typeof indexedDB === 'undefined') { resolve(null); return; }
      const req = indexedDB.open(name, 1);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains(STORE)) req.result.createObjectStore(STORE);
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }

  async function load(name = DB_NAME) {
    try {
      const db = await openDb(name);
      if (db) {
        const val = await new Promise((res, rej) => {
          const tx = db.transaction(STORE, 'readonly');
          const r = tx.objectStore(STORE).get(KEY);
          r.onsuccess = () => res(r.result);
          r.onerror = () => rej(r.error);
        });
        db.close();
        if (val) return E.validate(val);
      }
    } catch (_) {}
    try {
      const raw = localStorage.getItem(LS_KEY);
      if (raw) return E.validate(JSON.parse(raw));
    } catch (_) {}
    const fresh = E.seed();
    await save(fresh, name);
    return fresh;
  }

  async function save(state, name = DB_NAME) {
    E.validate(state);
    try { localStorage.setItem(LS_KEY, JSON.stringify(state)); } catch (_) {}
    try {
      const db = await openDb(name);
      if (db) {
        await new Promise((res, rej) => {
          const tx = db.transaction(STORE, 'readwrite');
          tx.objectStore(STORE).put(state, KEY);
          tx.oncomplete = () => res();
          tx.onabort = () => rej(tx.error || new Error('Save aborted'));
        });
        db.close();
      }
    } catch (_) {}
    return state;
  }

  return Object.freeze({ load, save });
});
