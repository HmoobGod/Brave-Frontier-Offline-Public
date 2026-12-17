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

// 10. M4 Expanded Roster, 12 Battle Sprite Atlases, Omni Evolutions & New Quests
ok(C.UNITS.length === 81, 'expanded roster has 81 units');
ok(Object.keys(C.SPRITE_ATLASES).length === 42, '42 verified sprite atlases');
ok(C.UNITS.every(u => !!C.ELEMENTS[u.element] && u.hp > 0 && u.rarity >= 2), 'all catalog units valid');
for (const starterId of [10011, 20011, 30011, 40011, 50011, 60011, 10017, 60025]) {
  const atlas = C.getAtlasInfo(starterId);
  ok(atlas && C.atlasPath(atlas.atlasId).includes(String(atlas.atlasId)), 'sprite atlas resolved for ' + starterId);
}

// Maxwell & Cardes 6★ -> 8★ Omni evolution
let evoTest = E.clone ? E.clone(s) : JSON.parse(JSON.stringify(s));
const mx = E.makeOwned('999001', 50525, 'Lord', { xp: 7000 });
evoTest.units.push(mx);
evoTest.lastOwnedId = '999001';
evoTest.zel = 500000;
const mxEvo = E.applyEvolution(evoTest, '999001');
eq(mxEvo.plan.toDef.id, 51147);
eq(E.statsOf(mxEvo.state.units.find(u => u.id === '999001')).maxLv, 150);

// Every M4 & M5 quest (Mistral, Morgan, St. Lamia, Cordelica, Vortex, Trials) validates deterministically through validateVictory
ok(C.QUESTS.length === 20, '20 total quests across Mistral, Morgan, St. Lamia, Cordelica, Vortex, Trial');
for (const qId of ['morgan-1', 'morgan-2', 'stlamia-1', 'cordelica-2', 'trial-001', 'trial-003', 'trial-004', 'vortex-zel', 'vortex-evo']) {
  const vr = E.applyQuestVictory(s, qId, () => 0.15);
  ok(E.validateVictory(s, vr.state) === vr.state, 'validateVictory passes for ' + qId);
}

// M5: All 42 verified sprite atlases, Leader Skill & Combat Role parsing
ok(Object.keys(C.SPRITE_ATLASES).length === 42, 'all 42 verified sprite atlases registered');
ok(C.getAtlasInfo(50757) !== null, 'fallback animated sprite atlas resolved for 8★ Omni Krantz');
const krantzLs = C.parseLeaderSkill(C.getUnit(50757));
ok(krantzLs.hp >= 0.5 && krantzLs.mitigate > 0, 'Krantz Leader Skill parses All Stats & Mitigation');
const krantzRole = C.getCombatRole(C.getUnit(50757));
ok(krantzRole.mitigate && krantzRole.heal && krantzRole.cleanse, 'Krantz BB role includes mitigation, heal, and cleanse');

// M5: Town harvest, facility upgrade, item synthesis, battle item consume, and sphere crafting
let ts = JSON.parse(JSON.stringify(s));
const h1 = E.harvestTown(ts, 'river');
ok(h1.gain === 3 && E.getTown(h1.state).mats.herb === 11, 'Town River harvest grants +3 herb');
const u1 = E.upgradeFacility(h1.state, 'river');
ok(E.getTown(u1.state).levels.river === 2, 'Town River upgrades to Lv.2');
const c1 = E.craftItem(u1.state, 'high_cure', 1);
ok(E.getItems(c1.state).high_cure === 6, 'Synthesis crafts High Cure');
const use1 = E.consumeItem(c1.state, 'high_cure');
ok(E.getItems(use1.state).high_cure === 5, 'Battle item consumption decrements count');
const sp1 = E.craftSphere(use1.state, 'sacred_jewel');
ok(E.getUnlockedSpheres(sp1.state).some(x => x.id === 'sacred_jewel'), 'Sphere House unlocks Sacred Jewel');
ok(E.validateStored(sp1.state) === sp1.state, 'M5 state with Town, Items & Crafted Spheres passes validateStored');

// M6: Arena, Frontier Hunter, Squad Presets, Unit Box filters & Omni SP Enhancements
const a1 = E.applyArenaResult(sp1.state, 'arena-champion', true);
ok(a1.arena.wins === 1 && a1.arena.orbs === 2 && a1.rankedUp && a1.rank.name === 'Tactician', 'Arena win grants ABP, rank-up & decrements orb');
const a2 = E.refillArenaOrbs(a1.state);
ok(a2.arena.orbs === 3, 'Arena Orbs recharge to 3/3');
const fh1 = E.applyFhRun(a2.state, 'fh-middle', 200000);
ok(fh1.fh.runs === 1 && fh1.fh.hr >= 2 && fh1.targetHit, 'Frontier Hunter run awards HR rank-up and target bonus');
const pr1 = E.selectPreset(fh1.state, 2);
ok(pr1.state.activePreset === 2 && E.getPresets(pr1.state).list.length === 5, 'Squad Preset switching preserves 5 presets');
const fireCards = E.buildCards(pr1.state, '', 'level', false, { element: 'fire' });
ok(fireCards.length > 0 && fireCards.every(c => c.def.element === 'fire'), 'Unit Box element filter returns only Fire units');
let spState = JSON.parse(JSON.stringify(pr1.state));
spState.units.push(E.makeOwned('999002', 50757, 'Lord', { xp: 1000 }));
spState.lastOwnedId = '999002';
const beforeSp = E.statsOf(spState.units.find(u => u.id === '999002'));
const spUnlock = E.unlockUnitSp(spState, '999002', 'sp_all20');
const afterSp = E.statsOf(spUnlock.state.units.find(u => u.id === '999002'));
ok(afterSp.hp > beforeSp.hp && afterSp.spSpent === 20, 'Omni SP +20% All Stats increases HP and records 20 SP');
ok(E.validateStored(spUnlock.state) === spUnlock.state, 'Full M6 state passes validateStored');

// M6.2: original explicit milestone progression and tagged battle outcomes.
const legacyMilestoneState = E.seed();
ok(E.getMilestones(legacyMilestoneState).every(m => !m.claimed), 'legacy saves have no claimed milestones');
assert.throws(() => E.claimMilestone(legacyMilestoneState, 'pathfinder'), /not claimable/); checks++;
const eligible = { ...legacyMilestoneState, clears: 25 };
const claimed = E.claimMilestone(eligible, 'pathfinder').state;
eq(claimed.gems, eligible.gems + 3);
eq(claimed.milestoneClaims, ['pathfinder']);
ok(eligible.milestoneClaims === undefined, 'claim does not mutate previous save');
assert.throws(() => E.claimMilestone(claimed, 'pathfinder'), /not claimable/); checks++;
eq(E.importSave(E.exportSave(claimed)), claimed);
assert.throws(() => E.validateStored({ ...claimed, milestoneClaims: ['pathfinder', 'pathfinder'] }), /milestone/); checks++;
assert.throws(() => E.validateStored({ ...claimed, milestoneClaims: ['unknown'] }), /milestone/); checks++;
for (const won of [true, false]) {
  const outcome = { kind: 'arena', id: 'arena-champion', won };
  const result = E.applyArenaResult(claimed, outcome.id, won).state;
  eq(E.validateBattleOutcome(claimed, result, outcome), result);
  assert.throws(() => E.validateBattleOutcome(claimed, { ...result, gems: result.gems + 1 }, outcome), /replay/); checks++;
  assert.throws(() => E.validateBattleOutcome(claimed, result, { ...outcome, won: !won }), /replay/); checks++;
}
const scoreOutcome = { kind: 'fh', id: 'fh-middle', score: 200000 };
const scoreState = E.applyFhRun(claimed, scoreOutcome.id, scoreOutcome.score).state;
eq(E.validateBattleOutcome(claimed, scoreState, scoreOutcome), scoreState);
assert.throws(() => E.validateBattleOutcome(claimed, scoreState, { ...scoreOutcome, score: 5000001 }), /Invalid score/); checks++;
assert.throws(() => E.validateBattleOutcome(claimed, scoreState, { kind: 'unknown' }), /Unknown battle outcome/); checks++;
assert.throws(() => E.validateBattleOutcome(claimed, scoreState), /valid victory/); checks++;
const altered = JSON.parse(JSON.stringify(scoreState)); altered.units[0].favorite = !altered.units[0].favorite;
assert.throws(() => E.validateBattleOutcome(claimed, altered, scoreOutcome), /replay/); checks++;
// All six milestone thresholds and their isolated exact rewards.
const fullProgress = { ...E.seed(), clears: 100, arena: { wins: 10 }, fh: {bestScore: 250000},
  town: {levels: {farm: 3, tree: 3, river: 3, mountain: 3}} };
let progressed = fullProgress;
for (const m of E.getMilestones(fullProgress)) {
  const before = progressed;
  progressed = E.claimMilestone(progressed, m.id).state;
  eq(progressed.gems, before.gems + m.reward);
}
ok(E.getMilestones(progressed).every(m => m.claimed), 'all six claims retained');
eq(fullProgress.gems, legacyMilestoneState.gems);
// M6.3 original Battlecraft: explicit purchase, choice, ranks and ephemeral charge.
const craftBase = E.seed();
eq(E.getBattlecraft(craftBase).active, null);
eq(E.newBattlecraft(craftBase), null);
eq(E.equipBattlecraft(craftBase, null), craftBase);
assert.throws(() => E.trainBattlecraft(craftBase, 'surge'), /requirements/); checks++;
assert.throws(() => E.equipBattlecraft(craftBase, 'surge'), /Train/); checks++;
const craftReady = { ...craftBase, clears: 50, karma: 60000 };
let craftSave = craftReady;
for (const id of ['surge', 'ward', 'renewal']) {
  for (const [i, cost] of [2000, 5000, 10000].entries()) {
    const before = craftSave;
    craftSave = E.trainBattlecraft(before, id);
    eq(craftSave.karma, before.karma - cost);
    eq(craftSave.battlecraft.ranks[id], i + 1);
    eq(craftSave.revision, String(BigInt(before.revision) + 1n));
  }
  assert.throws(() => E.trainBattlecraft(craftSave, id), /requirements/); checks++;
}
eq(craftSave.karma, 9000);
ok(craftReady.battlecraft === undefined, 'training never mutates legacy state');
eq(craftSave.units, craftReady.units);
eq(craftSave.gems, craftReady.gems);
assert.throws(() => E.trainBattlecraft({ ...craftBase, clears: 50, karma: 1999 }, 'surge'), /requirements/); checks++;
const rank1 = E.trainBattlecraft({ ...craftBase, clears: 5, karma: 10000 }, 'surge');
assert.throws(() => E.trainBattlecraft(rank1, 'surge'), /requirements/); checks++;
assert.throws(() => E.trainBattlecraft(craftReady, 'invented'), /requirements/); checks++;
for (const bad of [null, [], {ranks:{surge:4},active:null}, {ranks:{bogus:1},active:null},
    {ranks:{},active:'surge'}, {ranks:{surge:1.5},active:null}, {ranks:{surge:1},active:null,extra:1}]) {
  assert.throws(() => E.validateStored({...craftReady, battlecraft:bad}), /battlecraft/); checks++;
}
for (const [id, trigger, power] of [['surge','attack',50],['ward','enemy-phase',35],['renewal','activate',24]]) {
  const equipped = E.equipBattlecraft(craftSave,id);
  eq(equipped.karma, craftSave.karma);
  eq(E.importSave(E.exportSave(equipped)),equipped);
  let t = E.newBattlecraft(equipped);
  eq(t.charge, 0);
  assert.throws(() => E.activateBattlecraft(t), /not ready/); checks++;
  t = E.chargeBattlecraft(t,'attack'); eq(t.charge,1);
  t = E.chargeBattlecraft(t,'guard'); eq(t.charge,3);
  t = E.chargeBattlecraft(t,'guard'); eq(t.charge,5);
  t = E.chargeBattlecraft(t,'invalid'); eq(t.charge,5);
  t = E.chargeBattlecraft(t,'guard'); eq(t.charge,6);
  t = E.chargeBattlecraft(t,'guard'); eq(t.charge,6);
  const result = E.activateBattlecraft(t);
  eq(result.tactic.charge,0);
  if (id === 'renewal') {
    eq(result.percent,power); eq(result.tactic.armed,false);
  } else {
    eq(result.percent,0); eq(result.tactic.armed,true);
    eq(E.chargeBattlecraft(result.tactic,'guard'),result.tactic);
    eq(E.consumeBattlecraft(result.tactic,'invalid').percent,0);
    const consumed = E.consumeBattlecraft(result.tactic,trigger);
    eq(consumed.percent,power); eq(consumed.tactic.armed,false);
    eq(E.consumeBattlecraft(consumed.tactic,trigger).percent,0);
  }
  eq(E.newBattlecraft(equipped).charge,0);
  eq(E.equipBattlecraft(equipped,null).battlecraft.active,null);
  const victory = E.applyQuestVictory(equipped,C.QUESTS[0].id,()=>0.1).state;
  eq(victory.battlecraft,equipped.battlecraft);
  eq(E.validateVictory(equipped,victory),victory);
}
eq(E.battlecraftHeal(50,100,24),74);
eq(E.battlecraftHeal(90,100,24),100);
eq(E.battlecraftHeal(0,100,24),0);
console.log('PASS: ' + checks + ' Brave Frontier Unbound engine checks verified');

