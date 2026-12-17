'use strict';
const assert = require('node:assert/strict');
const C = require('../web/catalog.js');
const E = require('../web/engine.js');

let checks = 0;
const ok = (v, m) => { assert.ok(v, m); checks++; };
const eq = (a, b) => { assert.deepEqual(a, b); checks++; };

let s = E.seed();
eq(s.energy, '99999');
eq(s.squad.length, 6);
ok(s.units.length >= 60, 'seeded with starter squad, duplicates, and materials');

// 1. Untouched duplicate stacking & search
const vargasCards = E.buildCards(s, 'Vargas', 'quantity', false);
ok(vargasCards.some(c => c.units.length === 18), '18 untouched Vargas collapse into 1 stack');
ok(vargasCards.some(c => c.units.length === 1 && E.isInSquad(s, c.units[0].id)), 'squad Vargas stays separate');

// 2. Unlimited duplicate fusion (15 duplicates at once — above 5-slot cap)
const stackVargas = vargasCards.find(c => c.units.length === 18).units[0];
const fPlan = E.previewDuplicateFusion(s, stackVargas.id, 15);
eq(fPlan.quantity, 15);
eq(fPlan.ids.length, 15);
ok(!fPlan.ids.includes(stackVargas.id), 'target excluded');
ok(fPlan.after.level > fPlan.before.level, 'fusion raises level');
eq(fPlan.after.bb, E.MAX_BB);

const afterFuse = E.applyDuplicateFusion(s, stackVargas.id, 15, fPlan.ids).state;
eq(afterFuse.units.length, s.units.length - 15);
s = afterFuse;

// 3. Auto Enhance consumes real untouched Crystals, Imps, and Burst Frogs
const squadLeader = s.squad[0];
const ePlan = E.previewAutoEnhance(s, squadLeader, 'all');
ok(ePlan.expUsed > 0 && ePlan.impUsed > 0 && ePlan.bbUsed > 0, 'uses EXP, Imp, and BB materials');
const afterEnh = E.applyAutoEnhance(s, squadLeader, 'all', ePlan.ids).state;
ok(E.statsOf(afterEnh.units.find(u => u.id === squadLeader)).hp > E.statsOf(s.units.find(u => u.id === squadLeader)).hp, 'HP increased');
s = afterEnh;

// 4. Multi-Summon ×10 adds 10 unique monotonic IDs
const beforeCount = s.units.length;
const sumRes = E.summon(s, 10, () => 0.1);
eq(sumRes.pulled.length, 10);
eq(sumRes.state.units.length, beforeCount + 10);
s = sumRes.state;

// 5. Quest victory awards Zel, Gems, EXP, and material drops while preserving infinite energy
const qRes = E.applyQuestVictory(s, 'vortex-exp', () => 0.2);
eq(qRes.state.energy, '99999');
ok(qRes.state.zel > s.zel && qRes.state.gems > s.gems && qRes.dropped.length === 4, 'quest rewards & drops applied');
s = qRes.state;

// 6. Sphere equip boosts stats, marks EQP-protected, and transfers cleanly
const baseLeaderStats = E.statsOf(s.units.find(u => u.id === squadLeader));
s = E.equipSphere(s, squadLeader, 'heavens_edge');
const eqLeader = s.units.find(u => u.id === squadLeader);
const eqStats = E.statsOf(eqLeader);
ok(eqStats.atk > baseLeaderStats.atk && eqStats.hp > baseLeaderStats.hp, 'Heaven Edge boosts stats');
ok(E.protectionLabel(s, eqLeader).includes('EQP'), 'equipped unit displays EQP protection');
ok(eqStats.sbbUnlocked === true, '7★ BB Lv.10 unlocks SBB');

// 7. Unit Evolution (2★ Vargas -> 6★ Holy Flame Vargas -> 7★ Blazing Soul Vargas)
const evoRes = E.applyEvolution(s, stackVargas.id);
eq(evoRes.plan.toDef.id, 10016);
eq(evoRes.state.units.find(u => u.id === stackVargas.id).unitId, 10016);
s = evoRes.state;

// 8. Elemental multiplier chart
eq(C.elementMultiplier('fire', 'earth'), 1.5);
eq(C.elementMultiplier('fire', 'water'), 0.75);
eq(C.elementMultiplier('light', 'dark'), 1.3);
eq(C.elementMultiplier('fire', 'light'), 1.0);

// 9. Summoner name + Portable Save Export/Import & corrupted rejection
s = E.setSummonerName(s, 'HmoobGod');
eq(s.summonerName, 'HmoobGod');
const exported = E.exportSave(s);
const restored = E.importSave(exported);
eq(restored.summonerName, 'HmoobGod');
eq(restored.units.length, s.units.length);
assert.throws(() => E.importSave('{bad json'), /Invalid JSON/);
checks++;

console.log('PASS: ' + checks + ' Brave Frontier Reborn engine checks verified');
