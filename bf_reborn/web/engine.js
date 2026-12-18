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
    const sp2 = u.dualSphere ? C.getSphere(u.sphereId2) : null;
    const elg = C.getElgif ? C.getElgif(u.elgifId) : null;
    const spPicks = Array.isArray(u.sp) ? u.sp.map(id => C.getSpOption(id)).filter(Boolean) : [];
    const spHp  = spPicks.reduce((a, o) => a + (o.hp  || 0), 0) + (elg ? (elg.hp  || 0) : 0);
    const spAtk = spPicks.reduce((a, o) => a + (o.atk || 0), 0) + (elg ? (elg.atk || 0) : 0);
    const spDef = spPicks.reduce((a, o) => a + (o.def || 0), 0) + (elg ? (elg.def || 0) : 0);
    const spRec = spPicks.reduce((a, o) => a + (o.rec || 0), 0) + (elg ? (elg.rec || 0) : 0);
    const spSpark = spPicks.reduce((a, o) => a + (o.spark || 0), 0) + (sp2 ? (sp2.spark || 0) : 0) + (elg ? (elg.spark || 0) : 0);
    const spCrit  = spPicks.reduce((a, o) => a + (o.crit  || 0), 0) + (elg ? (elg.crit || 0) : 0);
    const spBcTurn = spPicks.reduce((a, o) => a + (o.bcTurn || 0), 0) + (sp2 ? (sp2.bcTurn || 0) : 0) + (elg ? (elg.bcTurn || 0) : 0);
    const spStatusImmune = spPicks.some(o => !!o.statusImmune) || !!(sp2 && sp2.statusImmune) || !!(elg && elg.statusImmune);
    const spSpent = spPicks.reduce((a, o) => a + (o.cost || 0), 0);
    const baseHp  = Math.round(def.hp  * ratio * tMod[0]) + (u.impHp  || 0);
    const baseAtk = Math.round(def.atk * ratio * tMod[1]) + (u.impAtk || 0);
    const baseDef = Math.round(def.def * ratio * tMod[2]) + (u.impDef || 0);
    const baseRec = Math.round(def.rec * ratio * tMod[3]) + (u.impRec || 0);
    return {
      level: lv,
      maxLv: def.maxLv,
      hp:  Math.round(baseHp  * (1 + (sp ? sp.hp  : 0) + (sp2 ? sp2.hp  : 0) + spHp)),
      atk: Math.round(baseAtk * (1 + (sp ? sp.atk : 0) + (sp2 ? sp2.atk : 0) + spAtk)),
      def: Math.round(baseDef * (1 + (sp ? sp.def : 0) + (sp2 ? sp2.def : 0) + spDef)),
      rec: Math.round(baseRec * (1 + (sp ? sp.rec : 0) + (sp2 ? sp2.rec : 0) + spRec)),
      bb:  u.bb || 1,
      sbbUnlocked: (u.bb || 1) >= MAX_BB && def.rarity >= 6,
      sphereId: sp ? sp.id : null,
      sphere: sp,
      dualSphere: !!u.dualSphere,
      sphereId2: sp2 ? sp2.id : null,
      sphere2: sp2,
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
    for (let i = 0; i < 8; i++)  units.push(makeOwned(nextId(), 60525, 'Anima'));
    units.push(makeOwned(nextId(), 30445, 'Anima', { xp: 1500, bb: 5, favorite: true }));
    units.push(makeOwned(nextId(), 50756, 'Lord',  { xp: 3000, bb: 7, locked: true }));

    // Starter enhancement materials (Crystals, Imps, Omni/Burst Frogs)
    for (let i = 0; i < 6; i++) units.push(makeOwned(nextId(), 60134, 'Lord'));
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
    if (s.login !== undefined) {
      fail(s.login && typeof s.login === 'object' && !Array.isArray(s.login), 'Invalid saved login');
      fail(natural(s.login.claimed) && s.login.claimed <= C.LOGIN_DAYS, 'Invalid login progress');
      fail(s.login.cycles === undefined || natural(s.login.cycles), 'Invalid login cycles');
      fail(s.login.lastDay === null || s.login.lastDay === undefined || isDayKey(s.login.lastDay), 'Invalid login day');
    }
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

  function unlockDualSphere(s, ownedId) {
    const next = clone(s);
    const u = next.units.find(x => x.id === String(ownedId));
    fail(!!u, 'Unit not found');
    fail(!u.dualSphere, '2nd Sphere slot already unlocked');
    const cost = 50000;
    fail(next.zel >= cost, 'Need 50,000 Zel for Sphere Frog unlock');
    next.zel -= cost;
    u.dualSphere = true;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function equipSphere2(s, ownedId, sphereId) {
    const next = clone(s);
    const u = next.units.find(x => x.id === String(ownedId));
    fail(!!u, 'Unit not found');
    fail(!!u.dualSphere, 'Unlock 2nd Sphere slot (Sphere Frog) first');
    if (sphereId) {
      fail(!!C.getSphere(sphereId), 'Unknown sphere: ' + sphereId);
      fail(u.sphereId !== sphereId, 'Sphere already equipped in Slot 1');
      for (const other of next.units) {
        if (other.id !== u.id) {
          if (other.sphereId === sphereId) other.sphereId = null;
          if (other.sphereId2 === sphereId) other.sphereId2 = null;
        }
      }
      u.sphereId2 = String(sphereId);
    } else {
      u.sphereId2 = null;
    }
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function equipElgif(s, ownedId, elgifId) {
    const next = clone(s);
    const u = next.units.find(x => x.id === String(ownedId));
    fail(!!u, 'Unit not found');
    if (elgifId) {
      fail(!!(C.getElgif && C.getElgif(elgifId)), 'Unknown Elgif: ' + elgifId);
      u.elgifId = String(elgifId);
    } else {
      u.elgifId = null;
    }
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function equipSummonerWeapon(s, weaponId) {
    const next = clone(s);
    const w = C.getSummonerWeapon ? C.getSummonerWeapon(weaponId) : null;
    fail(!!w, 'Unknown Summoner Weapon: ' + weaponId);
    next.summonerWeapon = w.id;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function exchangeForMerit(s, kind) {
    const next = clone(s);
    if (kind === 'zel') {
      fail(next.zel >= 100000, 'Need 100,000 Zel for +1,000 Merit');
      next.zel -= 100000;
      next.merit = (next.merit || 0) + 1000;
    } else if (kind === 'karma') {
      fail(next.karma >= 50000, 'Need 50,000 Karma for +1,000 Merit');
      next.karma -= 50000;
      next.merit = (next.merit || 0) + 1000;
    } else {
      throw new Error('Unknown merit exchange source: ' + kind);
    }
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function buyMeritItem(s, itemId) {
    const next = clone(s);
    const it = C.getMeritItem ? C.getMeritItem(itemId) : null;
    fail(!!it, 'Unknown Merit item: ' + itemId);
    fail((next.merit || 0) >= it.merit, 'Need ' + it.merit + ' Merit Points');
    next.merit = (next.merit || 0) - it.merit;
    if (it.gems) next.gems = (next.gems || 0) + it.gems;
    if (Array.isArray(it.units)) {
      let seq = BigInt(next.lastOwnedId);
      for (const uid of it.units) {
        seq += 1n;
        next.units.push(makeOwned(String(seq), uid, 'Lord'));
      }
      next.lastOwnedId = String(seq);
    }
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function getAchievementStatus(s) {
    const claimed = new Set(Array.isArray(s.claimedAchievements) ? s.claimedAchievements : []);
    const clears = s.clears || {};
    const totalClears = Object.values(clears).reduce((acc, v) => acc + (Number(v) || 0), 0);
    const unitCount = Array.isArray(s.units) ? s.units.length : 0;
    const merit = Number(s.merit) || 0;
    return (C.ACHIEVEMENTS || []).map(a => {
      let unlocked = false;
      if (a.type === 'clears') unlocked = totalClears >= a.count;
      else if (a.type === 'quest') unlocked = (Number(clears[a.questId]) || 0) >= 1;
      else if (a.type === 'units') unlocked = unitCount >= a.count;
      else if (a.type === 'merit') unlocked = merit >= a.count;
      return { ...a, unlocked, claimed: claimed.has(a.id) };
    });
  }

  function claimAchievement(s, achId) {
    const list = getAchievementStatus(s);
    const item = list.find(x => x.id === String(achId));
    fail(!!item, 'Unknown achievement: ' + achId);
    fail(item.unlocked, 'Achievement requirements not yet met');
    fail(!item.claimed, 'Achievement already claimed');
    const next = clone(s);
    if (!Array.isArray(next.claimedAchievements)) next.claimedAchievements = [];
    next.claimedAchievements.push(item.id);
    next.merit = (next.merit || 0) + (item.merit || 0);
    next.gems = (next.gems || 0) + (item.gems || 0);
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  // M21: Multi-Squads (3 saved squads), Unit Guide discovery, Portable Save Backup
  function getSquads(s) {
    const idx = (s.activeSquadIdx === 1 || s.activeSquadIdx === 2) ? s.activeSquadIdx : 0;
    const base = Array.isArray(s.squads) && s.squads.length === 3
      ? s.squads.map(sq => Array.isArray(sq) ? sq.filter(Boolean).slice(0, 6) : [])
      : [s.squad.filter(Boolean).slice(0, 6), [], []];
    base[idx] = s.squad.filter(Boolean).slice(0, 6);
    return { activeIdx: idx, squads: base };
  }

  function selectSquad(s, targetIdx) {
    const idx = Number(targetIdx);
    fail(idx === 0 || idx === 1 || idx === 2, 'Squad index must be 0, 1, or 2');
    const next = clone(s);
    const info = getSquads(next);
    info.squads[info.activeIdx] = next.squad.filter(Boolean).slice(0, 6);
    const ownedSet = new Set(next.units.map(u => u.id));
    const chosen = [...new Set(info.squads[idx].filter(id => id && ownedSet.has(id)))].slice(0, 6);
    if (!chosen.length && next.squad[0]) chosen.push(next.squad[0]);
    next.squads = info.squads;
    next.activeSquadIdx = idx;
    next.squad = chosen;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function getDiscoveredUnitIds(s) {
    const set = new Set();
    if (Array.isArray(s.discoveredUnits)) {
      for (const uid of s.discoveredUnits) set.add(Number(uid));
    }
    if (Array.isArray(s.units)) {
      for (const u of s.units) set.add(Number(u.unitId));
    }
    return set;
  }

  function exportSaveJson(s) {
    const clean = validateStored(clone(s));
    return JSON.stringify({ format: 'bf-unbound-save-v1', exportedAt: new Date().toISOString(), state: clean }, null, 2);
  }

  function importSaveJson(rawText) {
    let parsed;
    try { parsed = JSON.parse(String(rawText || '')); }
    catch (_) { throw new Error('Invalid JSON save file'); }
    const candidate = (parsed && parsed.state && typeof parsed.state === 'object') ? parsed.state : parsed;
    fail(candidate && typeof candidate === 'object' && Array.isArray(candidate.units), 'Save file missing valid units data');
    return validateStored(clone(candidate));
  }

  function setAutoOrderMode(s, mode) {
    fail(mode === 'slots' || mode === 'support_first', 'Invalid auto order mode');
    const next = clone(s);
    next.autoOrderMode = mode;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  // M23: Omni+ Boost (+1/+2/+3) & Elemental Paradigm
  function upgradeOmniPlus(s, ownedId) {
    const next = clone(s);
    const u = next.units.find(x => x.id === String(ownedId));
    fail(!!u, 'Unit not found');
    const def = C.getUnit(u.unitId);
    fail(def && def.rarity >= 8, 'Only Omni (8★) units can be Omni+ boosted');
    const cur = Number(u.omniPlus) || 0;
    fail(cur < 3, 'Unit is already at maximum Omni+3');
    const meritCost = 1500 * (cur + 1);
    const zelCost = 200000;
    fail((next.merit || 0) >= meritCost, 'Need ' + meritCost.toLocaleString() + ' Merit for Omni+' + (cur + 1));
    fail((next.zel || 0) >= zelCost, 'Need 200,000 Zel for Omni+' + (cur + 1));
    next.merit -= meritCost;
    next.zel -= zelCost;
    u.omniPlus = cur + 1;
    next.revision = String(BigInt(next.revision) + 1n);
    return validateStored(next);
  }

  function getElementalParadigm(s) {
    const counts = {};
    for (const id of (s.squad || [])) {
      const u = (s.units || []).find(x => x.id === id);
      if (!u) continue;
      const def = C.getUnit(u.unitId);
      if (def && def.element) counts[def.element] = (counts[def.element] || 0) + 1;
    }
    let bestEl = null, bestCount = 0;
    for (const [el, cnt] of Object.entries(counts)) {
      if (cnt > bestCount) { bestEl = el; bestCount = cnt; }
    }
    const lv = bestCount >= 5 ? 3 : bestCount >= 3 ? 2 : bestCount >= 2 ? 1 : 0;
    return { element: bestEl, count: bestCount, level: lv, bonus: lv * 0.10 };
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

  // ===== M7: Brave Burst 2022 Login Campaign (offline, local calendar day) =====
  const DAY_KEY_RE = /^(\d{4})-(\d{2})-(\d{2})$/;
  const DEFAULT_LOGIN = Object.freeze({ claimed: 0, cycles: 0, lastDay: null });

  function isDayKey(k) {
    const m = typeof k === 'string' && DAY_KEY_RE.exec(k);
    if (!m) return false;
    const mo = Number(m[2]), d = Number(m[3]);
    return mo >= 1 && mo <= 12 && d >= 1 && d <= 31;
  }

  function localDayKey(date = new Date()) {
    const p = n => String(n).padStart(2, '0');
    return date.getFullYear() + '-' + p(date.getMonth() + 1) + '-' + p(date.getDate());
  }

  function getLogin(s) {
    return Object.assign({}, DEFAULT_LOGIN, (s && s.login) || {});
  }

  // Which campaign day would be claimed next, and whether it can be claimed today.
  // A day can be claimed once per local calendar day; moving the clock backwards never re-opens a claim.
  function loginStatus(s, dayKey) {
    fail(isDayKey(dayKey), 'Invalid calendar day');
    const lg = getLogin(s);
    const nextDay = lg.claimed >= C.LOGIN_DAYS ? 1 : lg.claimed + 1;
    const canClaim = lg.lastDay === null || dayKey > lg.lastDay;
    return { claimed: lg.claimed >= C.LOGIN_DAYS ? 0 : lg.claimed, cycles: lg.cycles, lastDay: lg.lastDay, nextDay, canClaim };
  }

  function claimLogin(s, dayKey, rng = Math.random) {
    const st = loginStatus(s, dayKey);
    fail(st.canClaim, 'Login reward already claimed today');
    const reward = C.LOGIN_CAMPAIGN[st.nextDay - 1];
    fail(!!reward && reward.day === st.nextDay, 'Missing login reward');
    const next = clone(s);
    let seq = BigInt(next.lastOwnedId);
    const granted = [];
    const grantUnit = (unitId, typing) => {
      fail(!!C.getUnit(unitId), 'Unknown reward unit: ' + unitId);
      seq += 1n;
      const u = makeOwned(String(seq), unitId, typing || 'Lord');
      next.units.push(u);
      granted.push(u);
    };
    if (reward.gems) next.gems = (next.gems || 0) + reward.gems;
    if (reward.karma) next.karma = (next.karma || 0) + reward.karma;
    if (reward.zel) next.zel = (next.zel || 0) + reward.zel;
    if (reward.items) {
      const items = getItems(next);
      for (const [k, v] of Object.entries(reward.items)) {
        fail(!!C.getItem(k), 'Unknown reward item: ' + k);
        items[k] = (items[k] || 0) + v;
      }
      next.items = items;
    }
    for (const uid of reward.units || []) grantUnit(uid, 'Lord');
    if (reward.randomUnit) {
      const pool = C.SUMMON_POOL.filter(d => d.rarity === reward.randomUnit);
      fail(pool.length > 0, 'Empty reward pool');
      const def = pool[Math.floor(rng() * pool.length) % pool.length];
      grantUnit(def.id, C.TYPINGS[Math.floor(rng() * C.TYPINGS.length) % C.TYPINGS.length]);
    }
    const completesCycle = st.nextDay === C.LOGIN_DAYS;
    next.login = {
      claimed: st.nextDay,
      cycles: getLogin(s).cycles + (completesCycle ? 1 : 0),
      lastDay: dayKey
    };
    next.lastOwnedId = String(seq);
    next.revision = String(BigInt(next.revision) + 1n);
    return { state: validateStored(next), day: st.nextDay, reward, granted };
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
    unlockDualSphere,
    equipSphere2,
    equipElgif,
    equipSummonerWeapon,
    exchangeForMerit,
    buyMeritItem,
    getAchievementStatus,
    claimAchievement,
    getSquads,
    selectSquad,
    getDiscoveredUnitIds,
    exportSaveJson,
    importSaveJson,
    setAutoOrderMode,
    upgradeOmniPlus,
    getElementalParadigm,
    previewEvolution,
    applyEvolution,
    setSummonerName,
    getItems,
    getLogin,
    loginStatus,
    claimLogin,
    localDayKey,
    isDayKey,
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
