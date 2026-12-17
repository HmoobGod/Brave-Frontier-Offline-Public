(function (root, factory) {
  'use strict';
  const C = typeof module === 'object' && module.exports ? require('./catalog.js') : root.BFRebornCatalog;
  const api = factory(C);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.BFRebornEngine = api;
})(typeof globalThis === 'object' ? globalThis : this, function (C) {
  'use strict';

  const VERSION = 1;
  const MAX_BB = 10;
  const IMP_CAP_HP = 1500;
  const IMP_CAP_STAT = 600;
  const DUP_EXP = 400;
  const DUP_ZEL = 100;
  const ENH_ZEL = 100;
  const SUMMON_COST = 5;

  const clone = x => JSON.parse(JSON.stringify(x));
  const fail = (cond, msg) => { if (!cond) throw new Error(msg); };

  function makeOwned(id, unitId, typing = 'Lord', extra = {}) {
    const def = C.getUnit(unitId);
    fail(!!def, 'Unknown unitId: ' + unitId);
    fail(C.TYPINGS.includes(typing), 'Invalid typing: ' + typing);
    return {
      id: String(id),
      unitId: def.id,
      typing,
      xp: extra.xp || 0,
      impHp: extra.impHp || 0,
      impAtk: extra.impAtk || 0,
      impDef: extra.impDef || 0,
      impRec: extra.impRec || 0,
      bb: Math.max(1, Math.min(MAX_BB, extra.bb || 1)),
      favorite: !!extra.favorite,
      locked: !!extra.locked,
      sphereId: extra.sphereId || null
    };
  }

  function levelOf(u) {
    const def = C.getUnit(u.unitId);
    const maxLv = def ? def.maxLv : 100;
    if (maxLv <= 1) return 1;
    return Math.min(maxLv, 1 + Math.floor(Math.max(0, u.xp || 0) / 100));
  }

  function statsOf(u) {
    const def = C.getUnit(u.unitId);
    const lv = levelOf(u);
    const ratio = def.maxLv <= 1 ? 1 : (0.35 + 0.65 * ((lv - 1) / Math.max(1, def.maxLv - 1)));
    const tMod = {
      Lord:     [1.00, 1.00, 1.00, 1.00],
      Anima:    [1.15, 1.00, 1.00, 0.90],
      Breaker:  [1.00, 1.12, 0.92, 1.00],
      Guardian: [1.00, 0.92, 1.12, 1.00],
      Oracle:   [0.95, 1.00, 0.95, 1.18]
    }[u.typing] || [1, 1, 1, 1];
    const sp = C.getSphere(u.sphereId);
    const spPicks = Array.isArray(u.sp) ? u.sp.map(id => C.getSpOption(id)).filter(Boolean) : [];
    const spHp  = spPicks.reduce((a, o) => a + (o.hp  || 0), 0);
    const spAtk = spPicks.reduce((a, o) => a + (o.atk || 0), 0);
    const spDef = spPicks.reduce((a, o) => a + (o.def || 0), 0);
    const spRec = spPicks.reduce((a, o) => a + (o.rec || 0), 0);
    const spSpark = spPicks.reduce((a, o) => a + (o.spark || 0), 0);
    const spCrit  = spPicks.reduce((a, o) => a + (o.crit  || 0), 0);
    const spBcTurn = spPicks.reduce((a, o) => a + (o.bcTurn || 0), 0);
    const spStatusImmune = spPicks.some(o => !!o.statusImmune);
    const spSpent = spPicks.reduce((a, o) => a + (o.cost || 0), 0);
    const baseHp  = Math.round(def.hp  * ratio * tMod[0]) + (u.impHp  || 0);
    const baseAtk = Math.round(def.atk * ratio * tMod[1]) + (u.impAtk || 0);
    const baseDef = Math.round(def.def * ratio * tMod[2]) + (u.impDef || 0);
    const baseRec = Math.round(def.rec * ratio * tMod[3]) + (u.impRec || 0);
    return {
      level: lv,
      maxLv: def.maxLv,
      hp:  Math.round(baseHp  * (1 + (sp ? sp.hp  : 0) + spHp)),
      atk: Math.round(baseAtk * (1 + (sp ? sp.atk : 0) + spAtk)),
      def: Math.round(baseDef * (1 + (sp ? sp.def : 0) + spDef)),
      rec: Math.round(baseRec * (1 + (sp ? sp.rec : 0) + spRec)),
      bb:  u.bb || 1,
      sbbUnlocked: (u.bb || 1) >= MAX_BB && def.rarity >= 6,
      sphereId: sp ? sp.id : null,
      sphere: sp,
      spPicks: spPicks.map(o => o.id),
      spSpent,
      spSpark,
      spCrit,
      spBcTurn,
      spStatusImmune,
      impHp: u.impHp || 0,
      impAtk: u.impAtk || 0,
      impDef: u.impDef || 0,
      impRec: u.impRec || 0
    };
  }

  function isInSquad(s, id) {
    return Array.isArray(s.squad) && s.squad.includes(String(id));
  }

  function isProtected(s, u) {
    return !!(u.favorite || u.locked || u.sphereId || isInSquad(s, u.id));
  }

  function isInvested(u) {
    return (u.xp || 0) > 0 || (u.impHp || 0) > 0 || (u.impAtk || 0) > 0
      || (u.impDef || 0) > 0 || (u.impRec || 0) > 0 || (u.bb || 1) > 1;
  }

  function isUntouched(s, u) {
    return !isProtected(s, u) && !isInvested(u);
  }

  function protectionLabel(s, u) {
    const out = [];
    if (isInSquad(s, u.id)) out.push('PARTY');
    if (u.favorite) out.push('★');
    if (u.locked) out.push('LOCK');
    if (u.sphereId) out.push('EQP');
    if (isInvested(u)) out.push('INV');
    return out.join(' ');
  }

  function seed() {
    let seq = 1000n;
    const nextId = () => { seq += 1n; return String(seq); };
    const units = [];

    // Starter 6-unit iconic squad (leveled slightly so you can jump straight into quests!)
    const starters = [
      [10017, 'Anima',    { xp: 2400, bb: 4, favorite: true }],
      [20017, 'Anima',    { xp: 2200, bb: 3, favorite: true }],
      [30017, 'Guardian', { xp: 2000, bb: 3 }],
      [40017, 'Breaker',  { xp: 2300, bb: 4 }],
      [50017, 'Lord',     { xp: 2100, bb: 3 }],
      [60017, 'Anima',    { xp: 2200, bb: 3 }]
    ];
    const squad = [];
    for (const [uid, typ, extra] of starters) {
      const u = makeOwned(nextId(), uid, typ, extra);
      units.push(u);
      squad.push(u.id);
    }

    // Reserve units + untouched duplicates to immediately showcase stacking & unlimited fusion
    for (let i = 0; i < 18; i++) units.push(makeOwned(nextId(), 10011, 'Anima'));
    for (let i = 0; i < 12; i++) units.push(makeOwned(nextId(), 20011, 'Breaker'));
    for (let i = 0; i < 8; i++)  units.push(makeOwned(nextId(), 60435, 'Anima'));
    units.push(makeOwned(nextId(), 30415, 'Anima', { xp: 1500, bb: 5, favorite: true }));
    units.push(makeOwned(nextId(), 50696, 'Lord',  { xp: 3000, bb: 7, locked: true }));

    // Starter enhancement materials (Crystals, Imps, Omni/Burst Frogs)
    for (let i = 0; i < 6; i++) units.push(makeOwned(nextId(), 60085, 'Lord'));
    for (let i = 0; i < 4; i++) units.push(makeOwned(nextId(), 50612, 'Lord'));
    for (let i = 0; i < 5; i++) units.push(makeOwned(nextId(), 750003, 'Lord'));
    for (let i = 0; i < 2; i++) units.push(makeOwned(nextId(), 750004, 'Lord'));

    return {
      version: VERSION,
      revision: '1',
      summonerName: 'Summoner',
      summonerLv: 15,
      summonerExp: 0,
      energy: '99999', // Numeric reserve preserved; displayed as ∞
      zel: 250000,
      karma: 50000,
      gems: 150,
      autoBattle: true,
      battleSpeed: 2,
      clears: 0,
      lastOwnedId: String(seq),
      squad,
      units
    };
  }

  function validate(s) {
    fail(s && typeof s === 'object' && s.version === VERSION, 'Invalid save state');
    fail(Array.isArray(s.units) && Array.isArray(s.squad), 'Corrupt unit/squad lists');
    const seen = new Set();
    for (const u of s.units) {
      fail(u && typeof u.id === 'string' && !seen.has(u.id), 'Duplicate or invalid unit ID');
      fail(!!C.getUnit(u.unitId), 'Unknown unit ID in save: ' + u.unitId);
      seen.add(u.id);
    }
    return s;
  }

  // Persistence boundary: keep the v1 shape, reject values that would
  // break ID allocation, economy or protection before they reach gameplay.
  // Earlier v1 saves may omit optional name, sphere and settings fields.
  function validateStored(s) {
    validate(s);
    const natural = n => Number.isSafeInteger(n) && n >= 0;
    const decimal = n => typeof n === 'string' && /^\d+$/.test(n);
    for (const key of ['zel', 'karma', 'gems', 'summonerExp'])
      fail(natural(s[key]), 'Invalid saved ' + key);
    fail(natural(s.summonerLv) && s.summonerLv > 0, 'Invalid saved level');
    fail(s.clears === undefined || natural(s.clears), 'Invalid saved clears');
    fail(decimal(s.revision) && decimal(s.lastOwnedId), 'Invalid saved ID counter');
    fail(decimal(s.energy), 'Invalid saved energy reserve');
    fail(s.summonerName === undefined || typeof s.summonerName === 'string', 'Invalid saved name');
    fail(s.autoBattle === undefined || typeof s.autoBattle === 'boolean', 'Invalid Auto setting');
    fail(s.battleSpeed === undefined || [1, 2, 3].includes(s.battleSpeed), 'Invalid battle speed');
    fail(s.bgmEnabled === undefined || typeof s.bgmEnabled === 'boolean', 'Invalid BGM setting');
    fail(s.sfxEnabled === undefined || typeof s.sfxEnabled === 'boolean', 'Invalid SFX setting');
    if (s.items !== undefined) {
      fail(s.items && typeof s.items === 'object' && !Array.isArray(s.items), 'Invalid saved items');
      for (const [k, v] of Object.entries(s.items)) fail(!!C.getItem(k) && natural(v), 'Invalid saved item count: ' + k);
    }
    if (s.craftedSpheres !== undefined) {
      fail(Array.isArray(s.craftedSpheres), 'Invalid saved craftedSpheres');
      for (const sid of s.craftedSpheres) fail(!!C.getSphere(sid), 'Invalid crafted sphere: ' + sid);
    }
    if (s.town !== undefined) {
      fail(s.town && typeof s.town === 'object' && !Array.isArray(s.town), 'Invalid saved town');
      if (s.town.levels !== undefined) {
        fail(s.town.levels && typeof s.town.levels === 'object', 'Invalid town levels');
        for (const [k, v] of Object.entries(s.town.levels)) fail(natural(v) && v >= 1 && v <= 10, 'Invalid town level: ' + k);
      }
      if (s.town.mats !== undefined) {
        fail(s.town.mats && typeof s.town.mats === 'object', 'Invalid town mats');
        for (const [k, v] of Object.entries(s.town.mats)) fail(natural(v), 'Invalid town mat: ' + k);
      }
    }
    if (s.arena !== undefined) {
      fail(s.arena && typeof s.arena === 'object' && !Array.isArray(s.arena), 'Invalid saved arena');
      for (const k of ['abp', 'wins', 'losses']) fail(s.arena[k] === undefined || natural(s.arena[k]), 'Invalid arena ' + k);
      fail(s.arena.orbs === undefined || (natural(s.arena.orbs) && s.arena.orbs <= 3), 'Invalid arena orbs');
    }
    if (s.fh !== undefined) {
      fail(s.fh && typeof s.fh === 'object' && !Array.isArray(s.fh), 'Invalid saved fh');
      for (const k of ['totalScore', 'bestScore', 'runs']) fail(s.fh[k] === undefined || natural(s.fh[k]), 'Invalid fh ' + k);
      fail(s.fh.hr === undefined || (natural(s.fh.hr) && s.fh.hr >= 1 && s.fh.hr <= 50), 'Invalid fh hr');
    }
    if (s.milestoneClaims !== undefined) {
      fail(Array.isArray(s.milestoneClaims) && new Set(s.milestoneClaims).size === s.milestoneClaims.length &&
        s.milestoneClaims.every(id => MILESTONES.some(m => m.id === id)), 'Invalid saved milestone claims');
    }
    if (s.battlecraft !== undefined) validateBattlecraft(s.battlecraft);
    if (s.activePreset !== undefined) {
      fail(natural(s.activePreset) && s.activePreset < 5, 'Invalid activePreset');
    }
    if (s.presets !== undefined) {
      fail(Array.isArray(s.presets) && s.presets.length <= 5, 'Invalid saved presets');
    }
    const owned = new Map(), spheres = new Set();
    let highest = 0n;
    for (const u of s.units) {
      fail(decimal(u.id), 'Invalid owned ID');
      const n = BigInt(u.id);
      if (n > highest) highest = n;
      fail(C.TYPINGS.includes(u.typing), 'Invalid saved typing');
      for (const key of ['xp', 'impHp', 'impAtk', 'impDef', 'impRec'])
        fail(natural(u[key]), 'Invalid saved unit ' + key);
      fail(Number.isInteger(u.bb) && u.bb >= 1 && u.bb <= MAX_BB, 'Invalid saved BB');
      fail(typeof u.favorite === 'boolean' && typeof u.locked === 'boolean', 'Invalid unit protection flags');
      if (u.sphereId != null) {
        fail(!!C.getSphere(u.sphereId) && !spheres.has(u.sphereId), 'Invalid or duplicate equipped sphere');
        spheres.add(u.sphereId);
      }
      if (u.sp !== undefined) {
        fail(Array.isArray(u.sp), 'Invalid saved unit sp');
        for (const optId of u.sp) fail(!!C.getSpOption(optId), 'Unknown SP option: ' + optId);
      }
      owned.set(u.id, u);
    }
    fail(BigInt(s.lastOwnedId) >= highest, 'Saved ID counter is behind owned units');
    fail(s.squad.length <= 6 && new Set(s.squad).size === s.squad.length, 'Invalid squad slots');
    for (const id of s.squad)
      fail(owned.has(id) && C.getUnit(owned.get(id).unitId).maxLv > 1, 'Invalid saved squad member');
    return s;
  }

  function compareId(a, b) {
    const ba = BigInt(a), bb = BigInt(b);
    return ba < bb ? -1 : ba > bb ? 1 : 0;
  }

  function buildCards(s, query = '', sort = 'level', individual = false, filter = null) {
    validate(s);
    const q = String(query || '').trim().toLowerCase();
    const fEl = filter && filter.element && filter.element !== 'all' ? filter.element : null;
    const fRar = filter && filter.rarity ? Number(filter.rarity) : 0;
    const fFav = !!(filter && filter.favOnly);
    const map = new Map();
    for (const u of s.units) {
      const def = C.getUnit(u.unitId);
      if (q && !def.name.toLowerCase().includes(q) && !String(u.unitId).includes(q)) continue;
      if (fEl && def.element !== fEl) continue;
      if (fRar && def.rarity < fRar) continue;
      if (fFav && !u.favorite) continue;
      const key = (!individual && isUntouched(s, u)) ? (u.unitId + ':' + u.typing) : ('id:' + u.id);
      if (!map.has(key)) map.set(key, []);
      map.get(key).push(u);
    }
    const cards = [...map.entries()].map(([key, units]) => {
      units.sort((a, b) => compareId(a.id, b.id));
      return { key, units, def: C.getUnit(units[0].unitId) };
    });
    const elemOrder = { fire: 0, water: 1, earth: 2, thunder: 3, light: 4, dark: 5 };
    cards.sort((a, b) => {
      const ua = a.units[0], ub = b.units[0];
      let c = 0;
      if (sort === 'quantity') c = b.units.length - a.units.length;
      else if (sort === 'rarity') c = b.def.rarity - a.def.rarity;
      else if (sort === 'name') c = a.def.name.localeCompare(b.def.name);
      else if (sort === 'recent') c = compareId(b.units[b.units.length - 1].id, a.units[a.units.length - 1].id);
      else if (sort === 'element') c = (elemOrder[a.def.element] ?? 9) - (elemOrder[b.def.element] ?? 9);
      else c = (isInSquad(s, ub.id) ? 1 : 0) - (isInSquad(s, ua.id) ? 1 : 0) || (levelOf(ub) - levelOf(ua));
      return c || b.def.rarity - a.def.rarity || a.def.name.localeCompare(b.def.name) || compareId(ua.id, ub.id);
    });
    return cards;
  }

  function eligibleDuplicates(s, targetId) {
    const target = s.units.find(u => u.id === String(targetId));
    fail(!!target, 'Target unit not found');
    return s.units
      .filter(u => u.id !== target.id && u.unitId === target.unitId && isUntouched(s, u))
      .sort((a, b) => levelOf(a) - levelOf(b) || compareId(a.id, b.id));
  }

  function previewDuplicateFusion(s, targetId, quantity) {
    validate(s);
    const target = s.units.find(u => u.id === String(targetId));
    fail(!!target, 'Target unit not found');
    const def = C.getUnit(target.unitId);
    fail(def.maxLv > 1, 'Material units cannot be fused as targets');
    const elig = eligibleDuplicates(s, target.id);
    const maxQty = Math.min(elig.length, Math.floor((s.zel || 0) / DUP_ZEL));
    fail(maxQty > 0, 'No eligible untouched duplicates or insufficient Zel');
    fail(Number.isSafeInteger(quantity) && quantity >= 1 && quantity <= maxQty, 'Quantity must be between 1 and ' + maxQty);

    const ids = elig.slice(0, quantity).map(u => u.id);
    const before = statsOf(target);
    const nextTarget = {
      ...target,
      xp: target.xp + quantity * DUP_EXP,
      bb: Math.min(MAX_BB, target.bb + quantity)
    };
    return {
      targetId: target.id,
      quantity,
      maxQty,
      ids,
      cost: quantity * DUP_ZEL,
      before,
      after: statsOf(nextTarget)
    };
  }

  function applyDuplicateFusion(s, targetId, quantity, expectedIds) {
    const plan = previewDuplicateFusion(s, targetId, quantity);
    fail(Array.isArray(expectedIds) && expectedIds.length === plan.ids.length
      && expectedIds.every((id, i) => String(id) === plan.ids[i]), 'Reviewed material IDs changed');
    const next = clone(s);
    const removeSet = new Set(plan.ids);
    next.units = next.units.filter(u => !removeSet.has(u.id));
    const t = next.units.find(u => u.id === plan.targetId);
    t.xp += plan.quantity * DUP_EXP;
    t.bb = Math.min(MAX_BB, t.bb + plan.quantity);
    next.zel -= plan.cost;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validate(next), plan };
  }

  function previewAutoEnhance(s, targetId, mode) {
    validate(s);
    fail(['exp', 'imp', 'bb', 'all'].includes(mode), 'Invalid enhance mode');
    const target = s.units.find(u => u.id === String(targetId));
    fail(!!target, 'Target unit not found');
    const def = C.getUnit(target.unitId);
    fail(def.maxLv > 1, 'Material units cannot be enhanced');

    const after = { ...target };
    const ids = [];
    let expUsed = 0, impUsed = 0, bbUsed = 0, zelLeft = s.zel || 0;
    const sorted = [...s.units].sort((a, b) => compareId(a.id, b.id));

    for (const u of sorted) {
      if (u.id === target.id || !isUntouched(s, u)) continue;
      if (zelLeft < ENH_ZEL) break;
      const mDef = C.getUnit(u.unitId);
      if ((mode === 'exp' || mode === 'all') && mDef.role === 'exp' && levelOf(after) < def.maxLv) {
        after.xp += mDef.expGain || 2500;
        ids.push(u.id); expUsed++; zelLeft -= ENH_ZEL; continue;
      }
      if ((mode === 'imp' || mode === 'all') && mDef.role === 'imp' && mDef.imp) {
        const useful = (mDef.imp.hp > 0 && after.impHp < IMP_CAP_HP)
          || (mDef.imp.atk > 0 && after.impAtk < IMP_CAP_STAT)
          || (mDef.imp.def > 0 && after.impDef < IMP_CAP_STAT)
          || (mDef.imp.rec > 0 && after.impRec < IMP_CAP_STAT);
        if (useful) {
          after.impHp = Math.min(IMP_CAP_HP, after.impHp + mDef.imp.hp);
          after.impAtk = Math.min(IMP_CAP_STAT, after.impAtk + mDef.imp.atk);
          after.impDef = Math.min(IMP_CAP_STAT, after.impDef + mDef.imp.def);
          after.impRec = Math.min(IMP_CAP_STAT, after.impRec + mDef.imp.rec);
          ids.push(u.id); impUsed++; zelLeft -= ENH_ZEL; continue;
        }
      }
      if ((mode === 'bb' || mode === 'all') && mDef.role === 'bb' && after.bb < MAX_BB) {
        after.bb = Math.min(MAX_BB, after.bb + (mDef.bbGain || 1));
        ids.push(u.id); bbUsed++; zelLeft -= ENH_ZEL;
      }
    }
    fail(ids.length > 0, 'No useful untouched enhancement materials in box (farm Vortex Parade!)');
    return {
      targetId: target.id,
      mode,
      ids,
      expUsed,
      impUsed,
      bbUsed,
      cost: ids.length * ENH_ZEL,
      before: statsOf(target),
      after: statsOf(after),
      updated: after
    };
  }

  function applyAutoEnhance(s, targetId, mode, expectedIds) {
    const plan = previewAutoEnhance(s, targetId, mode);
    fail(Array.isArray(expectedIds) && expectedIds.length === plan.ids.length
      && expectedIds.every((id, i) => String(id) === plan.ids[i]), 'Reviewed fodder IDs changed');
    const next = clone(s);
    const removeSet = new Set(plan.ids);
    next.units = next.units.filter(u => !removeSet.has(u.id));
    const idx = next.units.findIndex(u => u.id === plan.targetId);
    next.units[idx] = plan.updated;
    next.zel -= plan.cost;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validate(next), plan };
  }

  function toggleFlag(s, targetId, flag) {
    fail(flag === 'favorite' || flag === 'locked', 'Invalid flag');
    const next = clone(s);
    const u = next.units.find(x => x.id === String(targetId));
    fail(!!u, 'Unit not found');
    u[flag] = !u[flag];
    next.revision = String(BigInt(next.revision) + 1n);
    return validate(next);
  }

  function setSquadSlot(s, slotIndex, ownedId) {
    fail(slotIndex >= 0 && slotIndex < 6, 'Invalid squad slot');
    const next = clone(s);
    const id = String(ownedId);
    const u = next.units.find(x => x.id === id);
    fail(!!u && C.getUnit(u.unitId).maxLv > 1, 'Select a playable hero unit');
    const existing = next.squad.indexOf(id);
    if (existing >= 0) next.squad.splice(existing, 1);
    while (next.squad.length <= slotIndex) next.squad.push(id);
    next.squad[slotIndex] = id;
    next.squad = [...new Set(next.squad)].slice(0, 6);
    next.revision = String(BigInt(next.revision) + 1n);
    return validate(next);
  }

  function summon(s, count, rng = Math.random) {
    fail(count === 1 || count === 10, 'Summon count must be 1 or 10');
    const cost = count * SUMMON_COST;
    fail((s.gems || 0) >= cost, 'Need ' + cost + ' Gems (earn Gems from Quests!)');
    const next = clone(s);
    let seq = BigInt(next.lastOwnedId);
    const pulled = [];
    for (let i = 0; i < count; i++) {
      const def = C.SUMMON_POOL[Math.floor(rng() * C.SUMMON_POOL.length)];
      const typ = C.TYPINGS[Math.floor(rng() * C.TYPINGS.length)];
      seq += 1n;
      const u = makeOwned(String(seq), def.id, typ);
      next.units.push(u);
      pulled.push({ owned: u, def, door: def.rarity >= 8 ? 'Omni' : def.rarity >= 7 ? 'Rainbow' : 'Red' });
    }
    next.lastOwnedId = String(seq);
    next.gems -= cost;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validate(next), pulled };
  }

  function applyQuestVictory(s, questId, rng = Math.random) {
    const q = C.QUESTS.find(x => x.id === questId);
    fail(!!q, 'Unknown quest');
    const next = clone(s);
    next.zel += q.zel;
    next.karma += q.karma;
    next.gems += q.gems;
    next.clears = (next.clears || 0) + 1;
    next.summonerExp = (next.summonerExp || 0) + q.exp;
    while (next.summonerExp >= next.summonerLv * 250) {
      next.summonerExp -= next.summonerLv * 250;
      next.summonerLv += 1;
    }
    // Squad units gain EXP
    for (const id of next.squad) {
      const u = next.units.find(x => x.id === id);
      if (u && C.getUnit(u.unitId).maxLv > 1) u.xp += Math.round(q.exp / 2);
    }
    // Award 2–3 real material drops into box
    let seq = BigInt(next.lastOwnedId);
    const dropped = [];
    const dropCount = q.region === 'Vortex' ? 4 : 2;
    for (let i = 0; i < dropCount; i++) {
      const dropId = q.drops[Math.floor(rng() * q.drops.length)];
      seq += 1n;
      const u = makeOwned(String(seq), dropId, 'Lord');
      next.units.push(u);
      dropped.push(C.getUnit(dropId));
    }
    next.lastOwnedId = String(seq);
    next.energy = '99999'; // Infinite energy reserve preserved
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validate(next), quest: q, dropped };
  }

  // A structurally valid pending candidate is not necessarily an actual
  // quest reward. Reconstruct it using only its observed drops and the
  // existing deterministic reward engine, without rolling new randomness.
  function validateVictory(base, next) {
    validateStored(base);
    validateStored(next);
    const added = next.units.slice(base.units.length);
    const matches = C.QUESTS.filter(q =>
      next.zel - base.zel === q.zel &&
      next.karma - base.karma === q.karma &&
      next.gems - base.gems === q.gems &&
      added.length === (q.region === 'Vortex' ? 4 : 2) &&
      added.every(u => q.drops.includes(u.unitId)));
    const expected = JSON.stringify(next);
    for (const q of matches) {
      let i = 0;
      const replay = applyQuestVictory(base, q.id, () =>
        (q.drops.indexOf(added[i++].unitId) + 0.5) / q.drops.length).state;
      if (JSON.stringify(replay) === expected) return next;
    }
    throw new Error('Pending quest reward does not match a valid victory');
  }

  function equipSphere(s, ownedId, sphereId) {
    const next = clone(s);
    const u = next.units.find(x => x.id === String(ownedId));
    fail(!!u, 'Unit not found');
    if (sphereId) {
      fail(!!C.getSphere(sphereId), 'Unknown sphere: ' + sphereId);
      // Unequip this unique sphere from any other unit currently holding it
      for (const other of next.units) {
        if (other.id !== u.id && other.sphereId === sphereId) other.sphereId = null;
      }
      u.sphereId = String(sphereId);
    } else {
      u.sphereId = null;
    }
    next.revision = String(BigInt(next.revision) + 1n);
    return validate(next);
  }

  function previewEvolution(s, ownedId) {
    const u = s.units.find(x => x.id === String(ownedId));
    fail(!!u, 'Unit not found');
    const evo = C.getEvolution(u.unitId);
    fail(!!evo, 'This unit is already at max evolution');
    const lv = levelOf(u);
    fail(lv >= evo.minLv, 'Needs Lv.' + evo.minLv + ' to evolve (currently Lv.' + lv + ')');
    fail((s.zel || 0) >= evo.zel, 'Need ' + evo.zel.toLocaleString() + ' Zel to evolve');
    const before = statsOf(u);
    const nextUnit = { ...clone(u), unitId: evo.to, xp: 0, bb: Math.max(1, Math.floor((u.bb || 1) / 2)) };
    const after = statsOf(nextUnit);
    return {
      ownedId: u.id,
      fromDef: C.getUnit(u.unitId),
      toDef: C.getUnit(evo.to),
      zel: evo.zel,
      before,
      after
    };
  }

  function applyEvolution(s, ownedId) {
    const plan = previewEvolution(s, ownedId);
    const next = clone(s);
    const u = next.units.find(x => x.id === String(ownedId));
    u.unitId = plan.toDef.id;
    u.xp = 0;
    u.bb = Math.max(1, Math.floor((u.bb || 1) / 2));
    next.zel -= plan.zel;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validate(next), plan };
  }

  function setSummonerName(s, name) {
    const clean = String(name || '').trim().slice(0, 18);
    fail(clean.length >= 1, 'Summoner name cannot be empty');
    const next = clone(s);
    next.summonerName = clean;
    next.revision = String(BigInt(next.revision) + 1n);
    return validate(next);
  }

  const DEFAULT_ITEMS = Object.freeze({ high_cure: 5, fujin: 3, revive: 2, ares_flute: 2, holy_water: 3 });
  const DEFAULT_TOWN_LEVELS = Object.freeze({ river: 1, mountain: 1, farm: 1, tree: 1 });
  const DEFAULT_TOWN_MATS = Object.freeze({ herb: 8, ore: 8, feather: 6, crystal: 6 });

  function getItems(s) {
    return Object.assign({}, DEFAULT_ITEMS, (s && s.items) || {});
  }

  function getTown(s) {
    const t = (s && s.town) || {};
    return {
      levels: Object.assign({}, DEFAULT_TOWN_LEVELS, t.levels || {}),
      mats: Object.assign({}, DEFAULT_TOWN_MATS, t.mats || {})
    };
  }

  function getUnlockedSpheres(s) {
    const crafted = new Set((s && Array.isArray(s.craftedSpheres)) ? s.craftedSpheres : []);
    return C.SPHERES.filter(sp => !sp.craftable || crafted.has(sp.id));
  }

  function harvestTown(s, facilityId) {
    const fac = C.TOWN_FACILITIES.find(f => f.id === facilityId);
    fail(!!fac, 'Unknown town facility: ' + facilityId);
    const next = clone(s);
    const town = getTown(next);
    const lv = town.levels[fac.id] || 1;
    const gain = 2 + lv;
    town.mats[fac.mat] = (town.mats[fac.mat] || 0) + gain;
    next.town = town;
    next.karma = (next.karma || 0) + lv * 150;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), mat: fac.mat, matName: fac.matName, gain, karmaGain: lv * 150 };
  }

  function upgradeFacility(s, facilityId) {
    const fac = C.TOWN_FACILITIES.find(f => f.id === facilityId);
    fail(!!fac, 'Unknown town facility: ' + facilityId);
    const next = clone(s);
    const town = getTown(next);
    const lv = town.levels[fac.id] || 1;
    fail(lv < 10, fac.name + ' is already Max Level');
    const cost = fac.baseKarma * lv;
    fail((next.karma || 0) >= cost, 'Need ' + cost.toLocaleString() + ' Karma');
    next.karma -= cost;
    town.levels[fac.id] = lv + 1;
    next.town = town;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), facility: fac, newLevel: lv + 1, cost };
  }

  function craftItem(s, itemId, qty = 1) {
    const item = C.getItem(itemId);
    fail(!!item, 'Unknown item: ' + itemId);
    const n = Number(qty);
    fail(Number.isInteger(n) && n >= 1 && n <= 20, 'Invalid craft quantity');
    const next = clone(s);
    const town = getTown(next);
    const items = getItems(next);
    const zelCost = item.zel * n;
    fail((next.zel || 0) >= zelCost, 'Need ' + zelCost.toLocaleString() + ' Zel');
    for (const [m, req] of Object.entries(item.mats || {})) {
      fail((town.mats[m] || 0) >= req * n, 'Not enough ' + m + ' (need ' + (req * n) + ')');
    }
    next.zel -= zelCost;
    for (const [m, req] of Object.entries(item.mats || {})) town.mats[m] -= req * n;
    items[item.id] = (items[item.id] || 0) + n;
    next.town = town;
    next.items = items;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), item, qty: n, count: items[item.id] };
  }

  function craftSphere(s, sphereId) {
    const recipe = C.SPHERE_RECIPES.find(r => r.sphereId === sphereId);
    const sp = C.getSphere(sphereId);
    fail(!!recipe && !!sp, 'Unknown sphere recipe: ' + sphereId);
    const next = clone(s);
    const crafted = Array.isArray(next.craftedSpheres) ? [...next.craftedSpheres] : [];
    fail(!crafted.includes(sp.id), sp.name + ' is already crafted');
    const town = getTown(next);
    fail((next.zel || 0) >= recipe.zel, 'Need ' + recipe.zel.toLocaleString() + ' Zel');
    fail((next.karma || 0) >= recipe.karma, 'Need ' + recipe.karma.toLocaleString() + ' Karma');
    for (const [m, req] of Object.entries(recipe.mats || {})) {
      fail((town.mats[m] || 0) >= req, 'Not enough ' + m + ' (need ' + req + ')');
    }
    next.zel -= recipe.zel;
    next.karma -= recipe.karma;
    for (const [m, req] of Object.entries(recipe.mats || {})) town.mats[m] -= req;
    crafted.push(sp.id);
    next.town = town;
    next.craftedSpheres = crafted;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), sphere: sp };
  }

  function consumeItem(s, itemId) {
    const item = C.getItem(itemId);
    fail(!!item, 'Unknown item: ' + itemId);
    const next = clone(s);
    const items = getItems(next);
    fail((items[item.id] || 0) >= 1, 'Out of ' + item.name);
    items[item.id] -= 1;
    next.items = items;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), item, remaining: items[item.id] };
  }

  const DEFAULT_ARENA = Object.freeze({ abp: 0, wins: 0, losses: 0, orbs: 3 });
  const DEFAULT_FH = Object.freeze({ totalScore: 0, bestScore: 0, hr: 1, runs: 0 });
  const DEFAULT_PRESET_NAMES = Object.freeze(['Quest', 'Trial', 'Arena', 'Vortex', 'Custom']);

  function getArena(s) {
    return Object.assign({}, DEFAULT_ARENA, (s && s.arena) || {});
  }

  function refillArenaOrbs(s) {
    const next = clone(s);
    const a = getArena(next);
    a.orbs = 3;
    next.arena = a;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), arena: a };
  }

  function applyArenaResult(s, oppId, won) {
    const opp = C.ARENA_OPPONENTS.find(o => o.id === oppId);
    fail(!!opp, 'Unknown Arena opponent: ' + oppId);
    const next = clone(s);
    const a = getArena(next);
    fail(a.orbs >= 1, 'No Arena Orbs left — tap Recharge Orbs!');
    const prevRank = C.getArenaRank(a.abp);
    a.orbs -= 1;
    let abpGain = 0, zelGain = 0, karmaGain = 0, gemBonus = 0;
    if (won) {
      a.wins += 1;
      abpGain = opp.abpWin;
      a.abp += abpGain;
      zelGain = opp.zel;
      karmaGain = opp.karma;
      next.zel = (next.zel || 0) + zelGain;
      next.karma = (next.karma || 0) + karmaGain;
    } else {
      a.losses += 1;
      abpGain = 25;
      a.abp += abpGain;
    }
    const newRank = C.getArenaRank(a.abp);
    if (newRank.index > prevRank.index) {
      for (let i = prevRank.index + 1; i <= newRank.index; i++) {
        gemBonus += C.ARENA_RANKS[i].gemReward || 0;
      }
      next.gems = (next.gems || 0) + gemBonus;
    }
    next.arena = a;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), arena: a, abpGain, zelGain, karmaGain, gemBonus, rankedUp: newRank.index > prevRank.index, rank: newRank };
  }

  function getFh(s) {
    return Object.assign({}, DEFAULT_FH, (s && s.fh) || {});
  }

  function applyFhRun(s, stageId, rawScore) {
    const stg = C.FH_STAGES.find(x => x.id === stageId);
    fail(!!stg, 'Unknown Frontier Hunter stage: ' + stageId);
    const score = Math.max(0, Math.min(5000000, Math.round(Number(rawScore) || 0)));
    const next = clone(s);
    const fh = getFh(next);
    const prevHr = fh.hr;
    fh.runs += 1;
    fh.totalScore += score;
    if (score > fh.bestScore) fh.bestScore = score;
    fh.hr = Math.min(50, 1 + Math.floor(fh.totalScore / 150000));
    const hrUp = fh.hr > prevHr;
    const bonusMult = score >= stg.targetScore ? 1.5 : 1.0;
    const zelGain = Math.round(stg.zel * bonusMult);
    const karmaGain = Math.round(stg.karma * bonusMult);
    const gemGain = stg.gems + (hrUp ? (fh.hr - prevHr) * 2 : 0);
    next.zel = (next.zel || 0) + zelGain;
    next.karma = (next.karma || 0) + karmaGain;
    next.gems = (next.gems || 0) + gemGain;
    next.fh = fh;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), fh, score, zelGain, karmaGain, gemGain, hrUp, targetHit: score >= stg.targetScore };
  }

  // Original account progression: milestones are explicitly claimed, never
  // granted automatically, and eligibility derives from existing saved totals.
  const MILESTONES = Object.freeze([
    { id: 'pathfinder', name: 'Pathfinder', goal: 5, reward: 3, progress: s => s.clears || 0 },
    { id: 'wayfarer', name: 'Wayfarer', goal: 25, reward: 8, progress: s => s.clears || 0 },
    { id: 'trailblazer', name: 'Trailblazer', goal: 100, reward: 15, progress: s => s.clears || 0 },
    { id: 'steady-hand', name: 'Steady Hand', goal: 10, reward: 5, progress: s => getArena(s).wins },
    { id: 'high-water', name: 'High Water', goal: 250000, reward: 6, progress: s => getFh(s).bestScore },
    { id: 'caretaker', name: 'Caretaker', goal: 12, reward: 5,
      progress: s => Object.values(DEFAULT_TOWN_LEVELS).length + Object.keys(DEFAULT_TOWN_LEVELS)
        .reduce((sum, id) => sum + getTown(s).levels[id] - 1, 0) }
  ].map(Object.freeze));

  function getMilestones(s) {
    const claims = s.milestoneClaims || [];
    return MILESTONES.map(m => ({ id: m.id, name: m.name, goal: m.goal, reward: m.reward,
      progress: m.progress(s), claimed: claims.includes(m.id) }));
  }

  function claimMilestone(s, id) {
    validateStored(s);
    const m = getMilestones(s).find(x => x.id === id);
    fail(m && !m.claimed && m.progress >= m.goal, 'Milestone is not claimable');
    const next = clone(s);
    next.milestoneClaims = [...(next.milestoneClaims || []), id];
    next.gems += m.reward;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), milestone: m };
  }

  // Original tactical progression. Rank purchases and loadout are saved;
  // charge and armed effects exist only within the current battle.
  const CRAFTS = Object.freeze([
    Object.freeze({ id: 'surge', name: 'Surge', trigger: 'attack',
      description: 'Next successful attack gains damage', power: Object.freeze([20, 35, 50]) }),
    Object.freeze({ id: 'ward', name: 'Ward', trigger: 'enemy-phase',
      description: 'Next enemy phase reduces direct damage', power: Object.freeze([15, 25, 35]) }),
    Object.freeze({ id: 'renewal', name: 'Renewal', trigger: 'activate',
      description: 'Restore living allies’ max HP', power: Object.freeze([12, 18, 24]) })
  ]);
  const CRAFT_COSTS = Object.freeze([2000, 5000, 10000]);
  const CRAFT_GOALS = Object.freeze([5, 20, 50]);
  const CRAFT_CAP = 6;

  function validateBattlecraft(c) {
    fail(c && typeof c === 'object' && !Array.isArray(c) &&
      Object.keys(c).length === 2 && Object.prototype.hasOwnProperty.call(c, 'ranks') && Object.prototype.hasOwnProperty.call(c, 'active'),
      'Invalid battlecraft record');
    fail(c.ranks && typeof c.ranks === 'object' && !Array.isArray(c.ranks), 'Invalid battlecraft ranks');
    for (const [id, rank] of Object.entries(c.ranks))
      fail(CRAFTS.some(x => x.id === id) && Number.isInteger(rank) && rank >= 1 && rank <= 3, 'Invalid battlecraft rank');
    fail(c.active === null || (CRAFTS.some(x => x.id === c.active) &&
      Object.prototype.hasOwnProperty.call(c.ranks, c.active)), 'Invalid active battlecraft discipline');
  }

  function getBattlecraft(s) {
    const c = s.battlecraft === undefined ? { ranks: {}, active: null } : s.battlecraft;
    validateBattlecraft(c);
    return { active: c.active, disciplines: CRAFTS.map(d => {
      const rank = c.ranks[d.id] || 0;
      return { id: d.id, name: d.name, description: d.description, rank,
        power: rank ? d.power[rank - 1] : 0,
        nextPower: rank < 3 ? d.power[rank] : null,
        nextCost: rank < 3 ? CRAFT_COSTS[rank] : null,
        nextGoal: rank < 3 ? CRAFT_GOALS[rank] : null,
        canTrain: rank < 3 && (s.clears || 0) >= CRAFT_GOALS[rank] && s.karma >= CRAFT_COSTS[rank] };
    }) };
  }

  function trainBattlecraft(s, id) {
    validateStored(s);
    const d = getBattlecraft(s).disciplines.find(x => x.id === id);
    fail(d && d.canTrain, 'Battlecraft training requirements not met');
    const next = clone(s);
    if (!next.battlecraft) next.battlecraft = { ranks: {}, active: null };
    next.battlecraft.ranks[id] = d.rank + 1;
    next.karma -= d.nextCost;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function equipBattlecraft(s, id) {
    validateStored(s);
    const c = getBattlecraft(s);
    fail(id === null || c.disciplines.some(d => d.id === id && d.rank > 0), 'Train discipline first');
    if (id === c.active) return s;
    const next = clone(s);
    next.battlecraft.active = id;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function newBattlecraft(s) {
    const c = getBattlecraft(s);
    if (c.active === null) return null;
    const d = c.disciplines.find(x => x.id === c.active);
    return { id: d.id, name: d.name, rank: d.rank, power: d.power, charge: 0, armed: false };
  }

  function chargeBattlecraft(t, action) {
    if (!t || t.armed) return t;
    const gain = action === 'guard' ? 2 : action === 'attack' ? 1 : 0;
    return { ...t, charge: Math.min(CRAFT_CAP, t.charge + gain) };
  }

  function activateBattlecraft(t) {
    fail(t && !t.armed && t.charge === CRAFT_CAP, 'Battlecraft is not ready');
    const immediate = t.id === 'renewal';
    return { tactic: { ...t, charge: 0, armed: !immediate }, percent: immediate ? t.power : 0 };
  }

  function consumeBattlecraft(t, trigger) {
    const d = t && CRAFTS.find(x => x.id === t.id);
    if (!d || !t.armed || d.trigger !== trigger) return { tactic: t, percent: 0 };
    return { tactic: { ...t, armed: false }, percent: t.power };
  }

  function battlecraftHeal(hp, maxHp, percent) {
    return hp > 0 ? Math.min(maxHp, hp + Math.round(maxHp * percent / 100)) : hp;
  }

  // Tagged result journals use deterministic replay, not arbitrary state
  // replacement. Untagged legacy quest journals retain their existing gate.
  function validateBattleOutcome(base, next, outcome) {
    if (outcome === undefined) return validateVictory(base, next);
    validateStored(base); validateStored(next);
    fail(outcome && typeof outcome === 'object' && !Array.isArray(outcome), 'Invalid battle outcome');
    let expected;
    if (outcome.kind === 'arena') {
      fail(Object.keys(outcome).length === 3 && typeof outcome.won === 'boolean' &&
        typeof outcome.id === 'string', 'Invalid arena outcome');
      expected = applyArenaResult(base, outcome.id, outcome.won).state;
    } else if (outcome.kind === 'fh') {
      fail(Object.keys(outcome).length === 3 && Number.isSafeInteger(outcome.score) &&
        outcome.score >= 0 && outcome.score <= 5000000 && typeof outcome.id === 'string', 'Invalid score outcome');
      expected = applyFhRun(base, outcome.id, outcome.score).state;
    } else throw new Error('Unknown battle outcome');
    fail(JSON.stringify(expected) === JSON.stringify(next), 'Pending battle result does not match replay');
    return next;
  }

  function getPresets(s) {
    const active = Number.isInteger(s && s.activePreset) ? s.activePreset : 0;
    const raw = Array.isArray(s && s.presets) ? s.presets : [];
    const ownedSet = new Set((s && Array.isArray(s.units)) ? s.units.map(u => u.id) : []);
    const list = [];
    for (let i = 0; i < 5; i++) {
      const p = raw[i];
      const baseSquad = i === active
        ? (s && Array.isArray(s.squad) ? [...s.squad] : [])
        : (p && Array.isArray(p.squad) ? p.squad.filter(id => ownedSet.has(id)).slice(0, 6) : (s && Array.isArray(s.squad) ? [...s.squad] : []));
      list.push({
        name: (p && typeof p.name === 'string' && p.name.trim()) ? p.name.trim() : DEFAULT_PRESET_NAMES[i],
        squad: baseSquad
      });
    }
    return { active, list };
  }

  function selectPreset(s, idx) {
    const i = Number(idx);
    fail(Number.isInteger(i) && i >= 0 && i < 5, 'Invalid squad preset slot');
    const next = clone(s);
    const { active, list } = getPresets(next);
    list[active].squad = [...next.squad];
    next.presets = list;
    next.activePreset = i;
    const targetSquad = list[i].squad.filter(id => next.units.some(u => u.id === id && C.getUnit(u.unitId).maxLv > 1)).slice(0, 6);
    if (targetSquad.length) next.squad = targetSquad;
    else list[i].squad = [...next.squad];
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), active: i, preset: list[i] };
  }

  function unlockUnitSp(s, targetId, optId) {
    const opt = C.getSpOption(optId);
    fail(!!opt, 'Unknown SP option: ' + optId);
    const next = clone(s);
    const u = next.units.find(x => x.id === String(targetId));
    fail(!!u, 'Unit not found');
    const def = C.getUnit(u.unitId);
    fail(def && def.rarity >= 8, 'SP Enhancements are for ★8 Omni units only');
    const picks = Array.isArray(u.sp) ? [...u.sp] : [];
    fail(!picks.includes(opt.id), opt.name + ' is already unlocked');
    const spent = picks.reduce((a, id) => a + (C.getSpOption(id)?.cost || 0), 0);
    fail(spent + opt.cost <= 100, 'Exceeds 100 SP limit');
    fail((next.zel || 0) >= opt.zel, 'Need ' + opt.zel.toLocaleString() + ' Zel');
    fail((next.karma || 0) >= opt.karma, 'Need ' + opt.karma.toLocaleString() + ' Karma');
    next.zel -= opt.zel;
    next.karma -= opt.karma;
    picks.push(opt.id);
    u.sp = picks;
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), unit: u, option: opt, spent: spent + opt.cost };
  }

  function exportSave(s) {
    const valid = validate(clone(s));
    return JSON.stringify({
      format: 'bf-reborn-backup-v1',
      exportedAt: new Date().toISOString(),
      state: valid
    }, null, 2);
  }

  function importSave(jsonText) {
    let parsed;
    try { parsed = JSON.parse(String(jsonText || '')); }
    catch { throw new Error('Invalid JSON backup file'); }
    const raw = (parsed && parsed.format === 'bf-reborn-backup-v1' && parsed.state) ? parsed.state : parsed;
    const valid = validate(clone(raw));
    // Ensure monotonic lastOwnedId covers every unit in the imported save
    let maxId = BigInt(valid.lastOwnedId || '0');
    for (const u of valid.units) {
      fail(/^\d+$/.test(u.id), 'Invalid non-numeric unit ID in backup: ' + u.id);
      if (BigInt(u.id) > maxId) maxId = BigInt(u.id);
      if (u.sphereId) fail(!!C.getSphere(u.sphereId), 'Unknown sphere in backup: ' + u.sphereId);
    }
    valid.lastOwnedId = String(maxId);
    return validateStored(valid);
  }

  return Object.freeze({
    VERSION,
    MAX_BB,
    DUP_EXP,
    DUP_ZEL,
    ENH_ZEL,
    SUMMON_COST,
    seed,
    validate,
    validateStored,
    validateVictory,
    validateBattleOutcome,
    getMilestones,
    getBattlecraft,
    trainBattlecraft,
    equipBattlecraft,
    newBattlecraft,
    chargeBattlecraft,
    activateBattlecraft,
    consumeBattlecraft,
    battlecraftHeal,
    CRAFT_CAP,
    claimMilestone,
    makeOwned,
    levelOf,
    statsOf,
    isInSquad,
    isProtected,
    isInvested,
    isUntouched,
    protectionLabel,
    buildCards,
    eligibleDuplicates,
    previewDuplicateFusion,
    applyDuplicateFusion,
    previewAutoEnhance,
    applyAutoEnhance,
    toggleFlag,
    setSquadSlot,
    summon,
    applyQuestVictory,
    equipSphere,
    previewEvolution,
    applyEvolution,
    setSummonerName,
    getItems,
    getTown,
    getUnlockedSpheres,
    harvestTown,
    upgradeFacility,
    craftItem,
    craftSphere,
    consumeItem,
    getArena,
    refillArenaOrbs,
    applyArenaResult,
    getFh,
    applyFhRun,
    getPresets,
    selectPreset,
    unlockUnitSp,
    exportSave,
    importSave
  });
});

