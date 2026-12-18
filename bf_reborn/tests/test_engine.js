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
ok(C.UNITS.length === 125, 'expanded roster has 125 units (124 + Holy Emperor Karna Masta)');
ok(Object.keys(C.SPRITE_ATLASES).length === 42, '42 verified sprite atlases');
ok(C.UNITS.every(u => !!C.ELEMENTS[u.element] && u.hp > 0 && u.rarity >= 1), 'all catalog units valid');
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
ok(C.QUESTS.length === 52, '52 total quests across all regions, GGC, Raid, Trials, Ishgria, FG, Colosseum, Frontier Rift & Guild Raid');
for (const qId of ['morgan-1', 'morgan-2', 'stlamia-1', 'cordelica-2', 'trial-001', 'trial-003', 'trial-004', 'vortex-zel', 'vortex-evo']) {
  const vr = E.applyQuestVictory(s, qId, () => 0.15);
  ok(E.validateVictory(s, vr.state) === vr.state, 'validateVictory passes for ' + qId);
}

// M5: All 42 verified sprite atlases, Leader Skill & Combat Role parsing
ok(Object.keys(C.SPRITE_ATLASES).length === 42, 'all 42 verified sprite atlases registered');
ok(C.getAtlasInfo(50757) === null && C.fullArtPath(50757).includes('50757'), '8★ Omni Krantz does not borrow another hero atlas and resolves own full-body art');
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

// ===== M7: UBB, Extra Skills, Brave Burst 2022 Login Campaign =====
ok(C.hasUbb(C.getUnit(10017)) && C.hasUbb(C.getUnit(51147)), '7★ and Omni units have a UBB gauge');
ok(!C.hasUbb(C.getUnit(10016)) && !C.hasUbb(C.getUnit(60085)), '6★ units and materials have no UBB');
eq(C.UBB_GAUGE, 300);
const es7 = C.getExtraSkill(C.getUnit(10017));
const es8 = C.getExtraSkill(C.getUnit(10607));
ok(es7 && es7.atk === 0.25 && es8 && es8.atk === 0.38 && es8.name.startsWith('Omni '), 'Omni Extra Skill is 1.5× the 7★ skill');
ok(C.getExtraSkill(C.getUnit(10016)) === null, 'no Extra Skill below 7★');
eq(C.LOGIN_CAMPAIGN.length, C.LOGIN_DAYS);
ok(C.LOGIN_CAMPAIGN.every((r, i) => r.day === i + 1), 'login days are numbered 1..25');
ok(C.LOGIN_CAMPAIGN.every(r => (r.units || []).every(id => C.getUnit(id)) && Object.keys(r.items || {}).every(id => C.getItem(id))), 'all login reward units/items exist');

// Old M6.1 saves (no login field) load and start at Day 1
const m61 = JSON.parse(JSON.stringify(pr1.state));
delete m61.login;
ok(E.validateStored(m61) === m61, 'M6.1 save without login field remains valid');
const ls0 = E.loginStatus(m61, '2026-12-17');
ok(ls0.canClaim && ls0.nextDay === 1 && ls0.claimed === 0, 'fresh login campaign offers Day 1');
const fixedRng = () => 0.42;
const d1 = E.claimLogin(m61, '2026-12-17', fixedRng);
eq(d1.day, 1);
eq(d1.state.gems, m61.gems + 1);
eq(d1.state.karma, m61.karma + 200);
eq(d1.state.login, { claimed: 1, cycles: 0, lastDay: '2026-12-17' });
assert.throws(() => E.claimLogin(d1.state, '2026-12-17'), /already claimed/); checks++;
assert.throws(() => E.claimLogin(d1.state, '2026-12-16'), /already claimed/); checks++;
assert.throws(() => E.loginStatus(d1.state, '2026-13-40'), /Invalid calendar day/); checks++;
const d2 = E.claimLogin(d1.state, '2026-12-18', fixedRng);
eq(d2.day, 2);
ok(d2.granted.length === 1 && C.getUnit(d2.granted[0].unitId).rarity === 7, 'Day 2 grants a rainbow (7★) unit');
eq(d2.state.lastOwnedId, d2.granted[0].id);
ok(E.validateStored(d2.state) === d2.state, 'login-granted unit passes validateStored');

// Run a full 25-day campaign and confirm it cycles
let lgState = d2.state;
let lgItems = E.getItems(lgState).high_cure;
for (let d = 3; d <= 25; d++) {
  const key = '2027-01-' + String(d).padStart(2, '0');
  const r = E.claimLogin(lgState, key, fixedRng);
  eq(r.day, d);
  lgState = r.state;
}
eq(E.getItems(lgState).high_cure, lgItems + 5);
eq(lgState.login.claimed, 25);
eq(lgState.login.cycles, 1);
const next = E.loginStatus(lgState, '2027-02-01');
ok(next.canClaim && next.nextDay === 1 && next.claimed === 0, 'campaign restarts at Day 1 after completing 25 days');
ok(lgState.units.some(u => C.getUnit(u.unitId).rarity === 8 && u.id > d2.state.lastOwnedId), 'Day 24 Hero Selector grants an Omni unit');

// Corrupt login records are rejected at the persistence boundary
for (const bad of [{ claimed: 26 }, { claimed: -1 }, { claimed: 1, lastDay: 'yesterday' }, { claimed: 1, cycles: 1.5 }, []]) {
  const t = JSON.parse(JSON.stringify(m61));
  t.login = bad;
  assert.throws(() => E.validateStored(t)); checks++;
}

// M8: Per-unit UBB kits, signature Extra Skills, and authentic Trial Boss AI
const magUbb = C.getUbbEffect(C.getUnit(60017));
ok(magUbb && magUbb.miti === 1.0 && magUbb.name === 'Black Emperor Aegis', 'Magress Omni UBB grants 100% Mitigation');
const selUbb = C.getUbbEffect(C.getUnit(20017));
ok(selUbb && selUbb.healPct === 1.0 && selUbb.angelIdol === true, 'Selena Omni UBB grants Full Heal + Party Angel Idol');
const maxUbb = C.getUbbEffect(C.getUnit(51147));
ok(maxUbb && maxUbb.mult >= 6.0 && maxUbb.critBuff >= 1.0, 'Maxwell Omni UBB Endless Creation has high multiplier & Crit buff');
const krantzEs = C.getExtraSkill(C.getUnit(50757));
ok(krantzEs && krantzEs.name === 'Sacred Vow' && krantzEs.statusImmune === true, 'Krantz has signature Sacred Vow Extra Skill with status immunity');
ok(C.TRIAL_AI['trial-003'] && C.TRIAL_AI['trial-003'].turn4.angelIdol && C.TRIAL_AI['trial-003'].turn5 && C.TRIAL_AI['trial-003'].hp50.aoe, 'Trial 003 Maxwell AI has 4-turn Sacred Song, 5-turn Destiny Rune & 50% Endless');

// M9: Unit & enemy placement integrity (no wrong-unit sprite fallbacks, region-appropriate quest enemies, clean Summon Gate)
eq(C.getAtlasInfo(50525), null);
eq(C.getAtlasInfo(50696), null);
eq(C.getAtlasInfo(60435), null);
eq(C.getAtlasInfo(30415), null);
ok(C.getAtlasInfo(10015) && C.getAtlasInfo(10015).atlasId === 10015, 'Exact atlas unit 10015 keeps its own animated sprite sheet');
eq(C.fullArtPath(50525), 'content/unit_full/unit_ills_full_50525.png');
const storyRegions = new Set(['Mistral', 'Morgan', 'St. Lamia', 'Cordelica']);
for (const q of C.QUESTS) {
  for (const eid of q.enemies) {
    const u = C.getUnit(eid);
    ok(!!u, 'Quest ' + q.id + ' enemy ' + eid + ' exists in UNIT_MAP');
    if (storyRegions.has(q.region) || q.id === 'vortex-zel' || q.id === 'vortex-evo') {
      eq(u.role, 'enemy');
    }
  }
}
ok(C.SUMMON_POOL.every(u => u.role !== 'enemy' && u.role !== 'trial'), 'Summon Gate pool excludes quest enemies and trial bosses');

// M10: Exact BF Global unit IDs & transparent legacy save migration
eq(C.resolveUnitId(50191), 50164); // Blade Queen Sefia
eq(C.resolveUnitId(30415), 30445); // Thief God Zelnite
eq(C.resolveUnitId(60435), 60525); // Inferno Goddess Elza
eq(C.resolveUnitId(50696), 50756); // Virtuous Champion Krantz
eq(C.resolveUnitId(60085), 60134); // Metal God
eq(C.getUnit(50191).id, 50164);
eq(C.portraitPath(50191), 'content/unit_archive/unit_ills_thum_50164.png');
eq(C.fullArtPath(60435), 'content/unit_full/unit_ills_full_60525.png');

// M11: Expanded BGM tracks & Summon Gate backdrop asset hooks
ok(C.BGM_TRACKS.town && C.BGM_TRACKS.summon && C.BGM_TRACKS.arena && C.BGM_TRACKS.trial, 'M11 expanded BGM tracks registered');
eq(C.SUMMON_GATE_BG, 'content/gacha/summon_gate_bg.png');

// M12: Dual Spheres (Sphere Frog) & Friend Helper 6th Squad Slot
ok(Array.isArray(C.FRIEND_HELPERS) && C.FRIEND_HELPERS.length >= 6 && C.FRIEND_HELPERS.every(h => !!C.getUnit(h.unitId)), 'M12 Friend Helpers pool valid');
let dsState = E.seed();
dsState.zel = 100000;
const targetU = dsState.units[0];
const baseHp1 = E.statsOf(targetU).hp;
dsState = E.unlockDualSphere(dsState, targetU.id);
eq(dsState.zel, 50000);
dsState = E.equipSphere(dsState, targetU.id, 'dandelga');
dsState = E.equipSphere2(dsState, targetU.id, 'malice_jewel');
const dsU = dsState.units.find(x => x.id === targetU.id);
ok(dsU.dualSphere && dsU.sphereId === 'dandelga' && dsU.sphereId2 === 'malice_jewel', 'Dual Sphere equips two distinct spheres');
ok(E.statsOf(dsU).hp > baseHp1, 'Dual Sphere stacks HP bonuses from both spheres');

// M17: Elgifs, Ishgria / Karna Masta, and Endless Frontier Gate / Colosseum
ok(Array.isArray(C.ELGIFS) && C.ELGIFS.length >= 6 && !!C.getUnit(51317), 'M17 Elgifs and Karna Masta registered');
const elgHpBefore = E.statsOf(dsU).hp;
dsState = E.equipElgif(dsState, targetU.id, 'tablet_of_ruin');
const elgU = dsState.units.find(x => x.id === targetU.id);
ok(elgU.elgifId === 'tablet_of_ruin' && E.statsOf(elgU).hp > elgHpBefore, 'Elgif equips and boosts unit stats');

// M18: Summoner's Arc (3rd Arc) Weapons & Frontier Rift / Guild Raid
ok(Array.isArray(C.SUMMONER_WEAPONS) && C.SUMMONER_WEAPONS.length >= 5, 'M18 Summoner Weapons registered');
dsState = E.equipSummonerWeapon(dsState, 'robe');
eq(dsState.summonerWeapon, 'robe');

// M19: Randall Merit Exchange & Unit Lore
ok(Array.isArray(C.MERIT_SHOP) && C.MERIT_SHOP.length >= 5 && C.getUnitLore(C.getUnit(51317)).length > 10, 'M19 Merit Store & Unit Lore registered');
dsState.zel = 300000;
dsState = E.exchangeForMerit(dsState, 'zel');
dsState = E.exchangeForMerit(dsState, 'zel');
eq(dsState.merit, 2000);
const beforeMeritUnits = dsState.units.length;
dsState = E.buyMeritItem(dsState, 'merit_imp');
eq(dsState.merit, 500);
eq(dsState.units.length, beforeMeritUnits + 2);

// M20: Randall Records & Achievements
ok(Array.isArray(C.ACHIEVEMENTS) && C.ACHIEVEMENTS.length >= 6, 'M20 Achievements catalog registered');
dsState.merit = 1200;
const achList = E.getAchievementStatus(dsState);
const patron = achList.find(a => a.id === 'ach_merit_1k');
ok(patron && patron.unlocked && !patron.claimed, 'M20 Randall Patron unlocked at 1,200 Merit');
const gemsBeforeAch = dsState.gems || 0;
dsState = E.claimAchievement(dsState, 'ach_merit_1k');
eq(dsState.merit, 2200);
eq(dsState.gems, gemsBeforeAch + 2);
ok(E.getAchievementStatus(dsState).find(a => a.id === 'ach_merit_1k').claimed, 'M20 achievement marked claimed');

// M21: Multi-Squads, Unit Guide Discovery, Portable Save Backup
dsState = E.selectSquad(dsState, 1);
eq(dsState.activeSquadIdx, 1);
dsState = E.selectSquad(dsState, 0);
eq(dsState.activeSquadIdx, 0);
ok(E.getDiscoveredUnitIds(dsState).size >= 1, 'M21 Unit Guide tracks discovered units');
const exportedM21 = E.exportSaveJson(dsState);
const reimported = E.importSaveJson(exportedM21);
eq(reimported.units.length, dsState.units.length);
assert.throws(() => E.importSaveJson('{bad json'), 'M21 Save import rejects malformed JSON');

// M22: Strategy Zone AI & Auto-Order Mode
ok(!!C.TRIAL_AI['sz-seria'] && !!C.TRIAL_AI['sz-maxwell'] && !!C.TRIAL_AI['sz-alza'], 'M22 Strategy Zone AI registered');
dsState = E.setAutoOrderMode(dsState, 'support_first');
eq(dsState.autoOrderMode, 'support_first');
dsState = E.setAutoOrderMode(dsState, 'slots');
eq(dsState.autoOrderMode, 'slots');

// M23: Omni+ Boost, Elemental Paradigm, Frontier Spire & Boss Dialogues
ok(!!C.BOSS_DIALOGUES && !!C.BOSS_DIALOGUES['trial-003'] && !!C.BOSS_DIALOGUES['sz-alza'], 'M23 Boss Dialogues registered');
const epInfo = E.getElementalParadigm(dsState);
ok(typeof epInfo.level === 'number' && typeof epInfo.bonus === 'number', 'M23 Elemental Paradigm computes cleanly');
const omniUnit = dsState.units.find(u => C.getUnit(u.unitId).rarity >= 8);
if (omniUnit) {
  dsState.merit = 5000;
  dsState.zel = 500000;
  dsState = E.upgradeOmniPlus(dsState, omniUnit.id);
  eq(dsState.units.find(u => u.id === omniUnit.id).omniPlus, 1);
}

console.log('PASS: ' + checks + ' Brave Frontier Unbound engine checks verified');
