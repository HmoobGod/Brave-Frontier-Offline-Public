'use strict';
const assert = require('node:assert/strict');
const M = require('./model.js');

let checks = 0;
const ok = (value, msg) => { assert.ok(value, msg); checks++; };
const eq = (a, b) => { assert.deepEqual(a, b); checks++; };
const reject = (fn, pattern) => { assert.throws(fn, pattern); checks++; };

const cmd = (state, kind, extra = {}) => ({
  kind,
  revision: state.revision,
  requestId: 'backup-' + state.revision + '-' + checks,
  ...extra,
});
const apply = (state, kind, extra = {}) => M.propose(state, cmd(state, kind, extra));

// 1. Export & exact round-trip preservation of every field
let s = M.seed();
const target = M.cards(s, 'Ember', 'quantity')[0].units[0].id;
s = apply(s, 'flag', { target, flag: 'favorite', value: true }).state;
s = apply(s, 'flag', { target, flag: 'locked', value: true }).state;
const second = M.cards(s, 'Ember', 'quantity')[0].units[0].id;
const fp = M.previewFusion(s, second, 10);
s = apply(s, 'fusion', { target: second, quantity: 10, ids: fp.ids }).state;
s = apply(s, 'enhance', { target: second, mode: 'all' }).state;

const backupA = M.exportBackup(s, '2026-12-17T00:00:00.000Z');
eq(backupA.format, M.BACKUP_FORMAT);
eq(backupA.backupVersion, M.BACKUP_VERSION);
ok(/^[0-9a-f]{32}$/.test(backupA.checksum), 'valid 128-bit hex checksum');
eq(backupA.summary.units, s.units.length);
eq(backupA.summary.credits, s.credits);
eq(backupA.summary.energy, s.energy);
eq(backupA.summary.stock, s.stock);

const jsonA = JSON.stringify(backupA);
const parsedA = M.parseBackup(jsonA);
eq(parsedA.checksum, backupA.checksum);
eq(parsedA.state.units, s.units);
eq(parsedA.state.credits, s.credits);
eq(parsedA.state.energy, s.energy);
eq(parsedA.state.stock, s.stock);
eq(parsedA.state.lastOwnedId, s.lastOwnedId);

// 2. Monotonic ID allocation across restore from older backup
const higher = apply(s, 'acquire', { form: '2', type: 'Guard', quantity: 50 }).state;
ok(BigInt(higher.lastOwnedId) === BigInt(s.lastOwnedId) + 50n, 'higher state advanced lastOwnedId');

const preview = M.previewRestore(higher, jsonA);
eq(preview.incoming.units, s.units.length);
eq(preview.current.units, higher.units.length);
eq(preview.nextLastOwnedId, higher.lastOwnedId);
eq(preview.nextRevision, String(BigInt(higher.revision) + 1n));
ok(preview.monotonicPreserved, 'monotonic ID ceiling preserved');

const restoredRes = apply(higher, 'restore', { backup: jsonA });
const restored = restoredRes.state;
eq(restored.units, s.units);
eq(restored.credits, s.credits);
eq(restored.energy, s.energy);
eq(restored.stock, s.stock);
eq(restored.lastOwnedId, higher.lastOwnedId);
eq(restored.revision, String(BigInt(higher.revision) + 1n));
eq(restoredRes.receipt.kind, 'restore');
eq(restoredRes.receipt.checksum, backupA.checksum);

// Subsequent acquisition allocates strictly above monotonic ceiling (no ID reuse)
const afterAcq = apply(restored, 'acquire', { form: '3', type: M.TYPES[2], quantity: 5 });
eq(afterAcq.receipt.acquired[0], String(BigInt(higher.lastOwnedId) + 1n));
eq(afterAcq.state.lastOwnedId, String(BigInt(higher.lastOwnedId) + 5n));

// Stale revision rejection for restore
reject(() => M.propose(restored, { kind: 'restore', revision: higher.revision, requestId: 'stale-restore', backup: jsonA }), /Stale/);

// 3. Corrupted / malformed / tampered backup validation
reject(() => M.parseBackup(''), /empty/);
reject(() => M.parseBackup('   '), /empty/);
reject(() => M.parseBackup('{not json'), /Malformed/);
reject(() => M.parseBackup([]), /envelope/);
reject(() => M.parseBackup({ ...backupA, format: 'wrong-app' }), /format/);
reject(() => M.parseBackup({ ...backupA, backupVersion: 99 }), /version/);
reject(() => M.parseBackup({ ...backupA, checksum: 'not-hex' }), /checksum/);
reject(() => M.parseBackup({ ...backupA, checksum: '0'.repeat(32) }), /mismatch/);

// Tampered progression value (even with mismatched checksum)
const tamperedUnit = JSON.parse(jsonA);
tamperedUnit.state.units[0].xp += 100;
reject(() => M.parseBackup(tamperedUnit), /mismatch/);

// Duplicate owned IDs inside backup state (even if checksum were recomputed, validate catches it)
const dupBackup = JSON.parse(jsonA);
dupBackup.state.units.push({ ...dupBackup.state.units[0] });
reject(() => M.parseBackup(dupBackup), /Duplicate/);

// Out-of-range progression inside backup state
const badXp = JSON.parse(jsonA);
badXp.state.units[0].xp = M.MAX_XP + 1;
reject(() => M.parseBackup(badXp), /Invalid progression/);

// Missing protection flag inside backup state
const missingFlag = JSON.parse(jsonA);
delete missingFlag.state.units[0].locked;
reject(() => M.parseBackup(missingFlag), /Unknown protection/);

// Invalid negative credits
const negCredits = JSON.parse(jsonA);
negCredits.state.credits = -1;
reject(() => M.parseBackup(negCredits), /Invalid collection/);

// 4. Large inventory (>10,000 copies) backup & restore round-trip
let large = M.seed();
for (let i = 0; i < 10; i++) {
  large = apply(large, 'acquire', { form: '1', type: 'Force', quantity: 1000 }).state;
}
ok(large.units.length > 10000, 'large inventory exceeds 10,000 copies');
const largeBackup = M.exportBackup(large, '2026-12-17T00:01:00.000Z');
const largeJson = JSON.stringify(largeBackup);
const largeParsed = M.parseBackup(largeJson);
eq(largeParsed.summary.units, large.units.length);
eq(largeParsed.checksum, largeBackup.checksum);

const freshSeed = M.seed();
const largeRestore = apply(freshSeed, 'restore', { backup: largeJson }).state;
eq(largeRestore.units.length, large.units.length);
eq(largeRestore.lastOwnedId, large.lastOwnedId);
eq(largeRestore.units[0], large.units[0]);
eq(largeRestore.units.at(-1), large.units.at(-1));

console.log(checks + ' backup/restore model checks PASS');
