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
  const PENDING = 'pendingVictory';
  const LS_KEY = 'bf_reborn_save_v1_fallback';
  // A complete authoritative fallback snapshot, not a flag written separately.
  const LS_AUTH = LS_KEY + '_authoritative';
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const snapshot = s => E.validateStored(JSON.parse(JSON.stringify(s)));
  const conflict = () => new Error('Save changed; reload before retrying.');
  const valid = value => { try { E.validateStored(value); return true; } catch (_) { return false; } };

  // Keep the exact base for conflict checks but store only changed/added
  // units in the victory candidate. Old pending {base,next} remains readable.
  function journalFor(base, next, outcome) {
    if (next.units.length < base.units.length) throw conflict();
    const changed = [];
    for (let i = 0; i < base.units.length; i++) {
      if (base.units[i].id !== next.units[i].id) throw conflict();
      if (!same(base.units[i], next.units[i])) changed.push([i, next.units[i]]);
    }
    const { units, ...fields } = next;
    const journal = { base, delta: { fields, changed, added: units.slice(base.units.length) } };
    if (outcome !== undefined) journal.outcome = outcome;
    if (!same(journalNext(journal), next)) throw conflict();
    return journal;
  }

  function journalNext(pending) {
    E.validateStored(pending.base);
    if (pending.next !== undefined) return E.validateBattleOutcome(pending.base, pending.next, pending.outcome);
    const d = pending.delta;
    if (!d || !d.fields || !Array.isArray(d.changed) || !Array.isArray(d.added)) throw conflict();
    const units = pending.base.units.slice(), seen = new Set();
    for (const pair of d.changed) {
      if (!Array.isArray(pair) || pair.length !== 2) throw conflict();
      const [i, u] = pair;
      if (!Number.isInteger(i) || i < 0 || i >= units.length || seen.has(i) || !u || u.id !== units[i].id) throw conflict();
      seen.add(i);
      units[i] = u;
    }
    return E.validateBattleOutcome(pending.base, { ...pending.base, ...d.fields, units: units.concat(d.added) }, pending.outcome);
  }

  function openDb(name) {
    return new Promise((resolve, reject) => {
      const req = indexedDB.open(name, 1);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains(STORE)) req.result.createObjectStore(STORE);
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }

  // Resolve ONLY on transaction completion, never on a successful put request.
  // Reads and conditional writes share a single transaction to avoid stale writes.
  async function transaction(name, action, mode = 'readwrite') {
    const db = await openDb(name);
    try {
      return await new Promise((resolve, reject) => {
        const tx = db.transaction(STORE, mode);
        const os = tx.objectStore(STORE);
        let result, failure;
        tx.oncomplete = () => resolve(result);
        tx.onabort = () => reject(failure || tx.error || new Error('Save transaction aborted'));
        const cur = os.get(KEY);
        const pending = os.get(PENDING);
        const currentCount = os.count(KEY);
        const pendingCount = os.count(PENDING);
        pendingCount.onsuccess = () => {
          try { result = action(os, cur.result, pending.result, pendingCount.result > 0, currentCount.result > 0); }
          catch (err) { failure = err; tx.abort(); }
        };
      });
    } finally { db.close(); }
  }

  function readLocal(key) {
    const raw = localStorage.getItem(key);
    return raw === null ? null : E.validateStored(JSON.parse(raw));
  }

  function mirror(state) {
    try { localStorage.setItem(LS_KEY, JSON.stringify(state)); } catch (_) {}
  }

  // The fallback is authoritative only when IndexedDB is genuinely absent.
  // An IndexedDB read/write error is NOT proof that a previous save is absent.
  function fallbackLoad() {
    const existing = readLocal(LS_AUTH) || readLocal(LS_KEY);
    if (existing) return existing;
    const fresh = E.seed();
    localStorage.setItem(LS_AUTH, JSON.stringify(fresh));
    mirror(fresh);
    return fresh;
  }

  function fallbackSave(next, expected) {
    const current = readLocal(LS_AUTH) || readLocal(LS_KEY);
    if (expected && !same(current, expected) && !same(current, next)) throw conflict();
    localStorage.setItem(LS_AUTH, JSON.stringify(next));
    mirror(next);
    return next;
  }

  async function load(name = DB_NAME) {
    if (typeof indexedDB === 'undefined') return fallbackLoad();
    let localAuth = null;
    // An inaccessible local mirror must not prevent reading a healthy IDB save.
    try {
      const raw = localStorage.getItem(LS_AUTH);
      if (raw !== null) localAuth = E.validateStored(JSON.parse(raw));
    } catch (err) {
      if (err.name !== 'SecurityError') throw err;
    }
    let changed = false;
    const result = await transaction(name, (os, current, pending, hasPending, hasCurrent) => {
      if (hasPending) {
        changed = true;
        if (localAuth) throw conflict();
        E.validateStored(current);
        if (!same(current, pending.base)) throw conflict();
        const next = journalNext(pending);
        os.put(next, KEY);
        os.delete(PENDING);
        return next;
      }
      if (localAuth) {
        changed = true;
        os.put(localAuth, KEY);
        return localAuth;
      }
      if (hasCurrent) return E.validateStored(current);
      // M1–M3 fallback-only saves migrate without changing their schema.
      const next = readLocal(LS_KEY) || E.seed();
      changed = true;
      os.put(next, KEY);
      return next;
    });
    // If interrupted before this removal, loading the same full snapshot again
    // is harmless. Never allow another IDB write while the marker remains.
    if (localAuth) localStorage.removeItem(LS_AUTH);
    if (changed) mirror(result);
    return result;
  }

  function checkFallbackMarker() {
    try {
      if (localStorage.getItem(LS_AUTH) !== null) throw conflict();
    } catch (err) { if (err.name !== 'SecurityError') throw err; }
  }

  async function save(state, name = DB_NAME, expected = null) {
    const next = snapshot(state);
    const base = expected && snapshot(expected);
    if (typeof indexedDB === 'undefined') return fallbackSave(next, base);
    checkFallbackMarker();
    const result = await transaction(name, (os, current, pending, hasPending, hasCurrent) => {
      if (hasPending) throw new Error('A quest reward is pending; recover it before saving.');
      if (base && !same(current, base)) throw conflict();
      os.put(next, KEY);
      return next;
    });
    mirror(result);
    return result;
  }

  // Persist a complete, immutable victory candidate before publishing it.
  // The final transaction replaces current AND removes the journal atomically.
  // A retry after commit is idempotent; a restart after staging resumes it.
  async function settleVictory(previous, candidate, name = DB_NAME, outcome) {
    const base = snapshot(previous), next = snapshot(candidate);
    const tag = outcome === undefined ? undefined : JSON.parse(JSON.stringify(outcome));
    E.validateBattleOutcome(base, next, tag);
    if (typeof indexedDB === 'undefined') return fallbackSave(next, base);
    checkFallbackMarker();
    const journal = journalFor(base, next, tag);
    await transaction(name, (os, current, pending, hasPending, hasCurrent) => {
      if (!hasPending && same(current, next)) return;
      if (!same(current, base)) throw conflict();
      if (hasPending && (!same(pending.base, base) || !same(journalNext(pending), next))) throw conflict();
      if (!hasPending) os.put(journal, PENDING);
    });
    const result = await transaction(name, (os, current, pending, hasPending, hasCurrent) => {
      if (!hasPending && same(current, next)) return next;
      if (!hasPending || !same(current, base) || !same(pending.base, base) || !same(journalNext(pending), next)) throw conflict();
      os.put(next, KEY);
      os.delete(PENDING);
      return next;
    });
    mirror(result);
    return result;
  }

  // Never silently fall back to an older mirror when current is corrupt.
  // Offer a valid mirror only for explicit owner confirmation; preserve the
  // corrupt record in the same atomic transaction before replacing it.
  async function recoveryCandidate(name = DB_NAME) {
    if (typeof indexedDB === 'undefined') return null;
    checkFallbackMarker();
    const candidate = readLocal(LS_KEY);
    if (!candidate) return null;
    return transaction(name, (_os, current, _pending, hasPending, hasCurrent) =>
      hasCurrent && !hasPending && !valid(current) ? candidate : null);
  }

  async function restoreCorrupt(candidate, name = DB_NAME) {
    const next = snapshot(candidate);
    checkFallbackMarker();
    if (!same(readLocal(LS_KEY), next)) throw conflict();
    const result = await transaction(name, (os, current, pending, hasPending, hasCurrent) => {
      if (!hasCurrent || valid(current) || hasPending) throw conflict();
      os.add(current, 'quarantine:' + Date.now());
      os.put(next, KEY);
      return next;
    });
    mirror(result);
    return result;
  }

  // The diagnostic envelope is NOT an importable save. JSON-compatible
  // records are copied exactly, including malformed values. Unsupported
  // structured-clone values are identified instead of silently altered.
  function encodeRecord(present, value) {
    if (!present) return { present: false };
    if (value === undefined) return { present: true, encoding: 'undefined' };
    try {
      const raw = JSON.stringify(value, function (key, item) {
        const original = this[key];
        if (typeof original === 'undefined' || typeof original === 'bigint' ||
            (typeof original === 'number' && !Number.isFinite(original)) ||
            (original && typeof original === 'object' &&
              !Array.isArray(original) && Object.getPrototypeOf(original) !== Object.prototype))
          throw new Error('Non-JSON stored value');
        return item;
      });
      return { present: true, encoding: 'json', value: JSON.parse(raw) };
    } catch (_) { return { present: true, encoding: 'unsupported' }; }
  }

  function classify(current, pending, hasPending, hasCurrent) {
    if (!hasCurrent || !valid(current)) return hasCurrent ? 'CURRENT_CORRUPT' : 'CURRENT_MISSING';
    if (!hasPending) return 'CURRENT_VALID';
    try {
      const next = journalNext(pending);
      return same(current, pending.base) ? 'PENDING_VALID' :
        same(current, next) ? 'PENDING_ALREADY_COMMITTED' : 'PENDING_BASE_MISMATCH';
    } catch (_) { return 'PENDING_INVALID'; }
  }

  function localDiagnostic(key) {
    try { return { readable: true, raw: localStorage.getItem(key) }; }
    catch (_) { return { readable: false }; }
  }

  async function inspectRecovery(name = DB_NAME) {
    const fallback = localDiagnostic(LS_KEY), authoritative = localDiagnostic(LS_AUTH);
    const report = {
      format: 'bf-reborn-recovery-v1', capturedAt: new Date().toISOString(),
      fallback, authoritative, database: 'unavailable', diagnosis: 'DATABASE_UNAVAILABLE',
      current: { present: false }, pending: { present: false }, quarantine: []
    };
    if (typeof indexedDB === 'undefined') return report;
    try {
      const records = await transaction(name, (os, current, pending, hasPending, hasCurrent) => {
        const result = {
          current: encodeRecord(hasCurrent, current), pending: encodeRecord(hasPending, pending),
          diagnosis: classify(current, pending, hasPending, hasCurrent), quarantine: []
        };
        const keys = os.getAllKeys();
        keys.onsuccess = () => {
          for (const key of keys.result.filter(k => typeof k === 'string' && k.startsWith('quarantine:'))) {
            const req = os.get(key);
            req.onsuccess = () => result.quarantine.push({ key, record: encodeRecord(true, req.result) });
          }
        };
        return result;
      }, 'readonly');
      Object.assign(report, records, { database: 'readable' });
      if (!authoritative.readable || authoritative.raw !== null) report.authorityConflict = true;
      report.canKeepCurrent = !report.authorityConflict &&
        ['PENDING_INVALID','PENDING_BASE_MISMATCH','PENDING_ALREADY_COMMITTED'].includes(report.diagnosis) &&
        report.current.encoding === 'json' && report.pending.encoding !== 'unsupported';
    } catch (_) { /* No write, no inferred absence. */ }
    return report;
  }

  // Explicitly abandon only an invalid/conflicting journal. Preserve its
  // exact raw IDB value in quarantine and leave the committed state untouched.
  async function quarantinePending(report, name = DB_NAME) {
    if (!report || !report.canKeepCurrent) throw conflict();
    const local = localDiagnostic(LS_AUTH);
    if (!local.readable || local.raw !== null) throw conflict();
    return transaction(name, (os, current, pending, hasPending, hasCurrent) => {
      const diagnosis = classify(current, pending, hasPending, hasCurrent);
      if (!['PENDING_INVALID','PENDING_BASE_MISMATCH','PENDING_ALREADY_COMMITTED'].includes(diagnosis) ||
          !hasPending || !valid(current) ||
          !same(encodeRecord(hasCurrent, current), report.current) ||
          !same(encodeRecord(hasPending, pending), report.pending) ||
          report.pending.encoding === 'unsupported') throw conflict();
      os.add(pending, 'quarantine:pending:' + Date.now());
      os.delete(PENDING);
      return current;
    });
  }

  return Object.freeze({ load, save, settleVictory, recoveryCandidate, restoreCorrupt, inspectRecovery, quarantinePending });
});

