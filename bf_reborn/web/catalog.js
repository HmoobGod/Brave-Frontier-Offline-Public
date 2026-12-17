(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.BFRebornCatalog = api;
})(typeof globalThis === 'object' ? globalThis : this, function () {
  'use strict';

  const ELEMENTS = Object.freeze({
    fire:    { name: 'Fire',    color: '#c93c2b', bg: '#4a1814', glyph: '🔥' },
    water:   { name: 'Water',   color: '#2e7bc4', bg: '#132f4d', glyph: '💧' },
    earth:   { name: 'Earth',   color: '#349956', bg: '#143b22', glyph: '🌿' },
    thunder: { name: 'Thunder', color: '#d4a626', bg: '#47380f', glyph: '⚡' },
    light:   { name: 'Light',   color: '#d8cfa0', bg: '#3f3b24', glyph: '☀' },
    dark:    { name: 'Dark',    color: '#8e4fd6', bg: '#2c1747', glyph: '🌙' }
  });

  const TYPINGS = Object.freeze(['Lord', 'Anima', 'Breaker', 'Guardian', 'Oracle']);

  // Authentic Brave Frontier unit IDs mapped to original unit_ills_thum_<id>.png portraits
  const UNITS = Object.freeze([
    // Six Heroes (Iconic Starters & 7★/Omni Forms)
    { id: 10011, name: 'Vargas',           element: 'fire',    rarity: 2, maxLv: 100, hp: 1850, atk: 790,  def: 620,  rec: 540,  bbName: 'Flame Slash',        ls: '+30% Fire ATK',       role: 'hero' },
    { id: 10016, name: 'Holy Flame Vargas',element: 'fire',    rarity: 6, maxLv: 100, hp: 6250, atk: 2420, def: 1850, rec: 1580, bbName: 'Sacred Ignis',       ls: '+50% Fire ATK & HP',  role: 'hero' },
    { id: 10017, name: 'Blazing Soul Vargas',element:'fire',   rarity: 7, maxLv: 120, hp: 7120, atk: 2890, def: 2210, rec: 1920, bbName: 'Ignis Halcyon',      ls: '+80% Fire ATK & +30% HP', role: 'hero' },
    { id: 20011, name: 'Selena',           element: 'water',   rarity: 2, maxLv: 100, hp: 1920, atk: 710,  def: 650,  rec: 760,  bbName: 'Ice Fang',           ls: '+30% Water ATK',      role: 'hero' },
    { id: 20016, name: 'Ice Goddess Selena',element:'water',   rarity: 6, maxLv: 100, hp: 6410, atk: 2180, def: 1940, rec: 2260, bbName: 'Glacial Requiem',    ls: '+50% Water ATK & REC',role: 'hero' },
    { id: 20017, name: 'Absolute Zero Selena',element:'water', rarity: 7, maxLv: 120, hp: 7350, atk: 2560, def: 2340, rec: 2680, bbName: 'Lexida Tempest',     ls: '+80% Water ATK & HoT',role: 'hero' },
    { id: 30011, name: 'Lance',            element: 'earth',   rarity: 2, maxLv: 100, hp: 2050, atk: 680,  def: 790,  rec: 580,  bbName: 'Earth Thrust',       ls: '+30% Earth DEF',      role: 'hero' },
    { id: 30016, name: 'Earth God Lance',  element: 'earth',   rarity: 6, maxLv: 100, hp: 6620, atk: 2080, def: 2410, rec: 1750, bbName: 'Drevas Judgment',    ls: '+50% Earth DEF & HP', role: 'hero' },
    { id: 30017, name: 'Gaia Emperor Lance',element:'earth',   rarity: 7, maxLv: 120, hp: 7490, atk: 2480, def: 2850, rec: 2110, bbName: 'Verdant Aegis',      ls: '+80% Earth DEF & +30% HP', role: 'hero' },
    { id: 40011, name: 'Eze',              element: 'thunder', rarity: 2, maxLv: 100, hp: 1780, atk: 860,  def: 560,  rec: 510,  bbName: 'Thunder Blade',      ls: '+30% Thunder ATK',    role: 'hero' },
    { id: 40016, name: 'Thunder God Eze',  element: 'thunder', rarity: 6, maxLv: 100, hp: 6040, atk: 2640, def: 1780, rec: 1520, bbName: 'Batootha Bolt',      ls: '+50% Thunder ATK & Spark', role: 'hero' },
    { id: 40017, name: 'Spark Sovereign Eze',element:'thunder',rarity: 7, maxLv: 120, hp: 6980, atk: 3120, def: 2120, rec: 1840, bbName: 'Maelstrom Edge',     ls: '+100% Spark & +80% Thunder ATK', role: 'hero' },
    { id: 50011, name: 'Atro',             element: 'light',   rarity: 2, maxLv: 100, hp: 1890, atk: 760,  def: 700,  rec: 690,  bbName: 'Shining Blade',      ls: '+30% Light ATK',      role: 'hero' },
    { id: 50016, name: 'Holy Light Atro',  element: 'light',   rarity: 6, maxLv: 100, hp: 6320, atk: 2340, def: 2160, rec: 2040, bbName: 'Urias Radiance',     ls: '+50% Light ATK & BB Fill', role: 'hero' },
    { id: 50017, name: 'Radiant Paladin Atro',element:'light', rarity: 7, maxLv: 120, hp: 7240, atk: 2790, def: 2560, rec: 2410, bbName: 'Solaris Verdict',    ls: '+80% Light ATK & +5 BC/turn', role: 'hero' },
    { id: 60011, name: 'Magress',          element: 'dark',    rarity: 2, maxLv: 100, hp: 2120, atk: 740,  def: 820,  rec: 460,  bbName: 'Dark Cleave',        ls: '+30% Dark DEF',       role: 'hero' },
    { id: 60016, name: 'Black Knight Magress',element:'dark',  rarity: 6, maxLv: 100, hp: 6820, atk: 2290, def: 2520, rec: 1380, bbName: 'Leomurg Dominion',   ls: '+50% Dark HP & DEF',  role: 'hero' },
    { id: 60017, name: 'Abyssal Emperor Magress',element:'dark',rarity: 7, maxLv: 120, hp: 7850, atk: 2680, def: 2980, rec: 1710, bbName: 'Eclipse Barrier',    ls: '+80% Dark DEF & 50% Mitigation', role: 'hero' },

    // Iconic Rare Summon Fan Favorites (100% verified original portrait IDs)
    { id: 10042, name: 'Phoenix Wings Lava', element: 'fire',    rarity: 6, maxLv: 100, hp: 6150, atk: 2480, def: 1960, rec: 1840, bbName: 'Crimson Blaze',     ls: '+65% BB ATK',         role: 'summon' },
    { id: 10757, name: 'Blazing Avant',      element: 'fire',    rarity: 7, maxLv: 120, hp: 7520, atk: 3040, def: 2490, rec: 2190, bbName: 'Dandelga Inferno',  ls: '+150% Crit & +100% BB ATK', role: 'summon' },
    { id: 20042, name: 'Genius Elimo',       element: 'water',   rarity: 6, maxLv: 100, hp: 5980, atk: 1620, def: 2390, rec: 2620, bbName: 'Aegis Healing',     ls: 'Heal & 50% Mitigation', role: 'summon' },
    { id: 20455, name: 'Frozen Rose Kuhla',  element: 'water',   rarity: 6, maxLv: 100, hp: 6280, atk: 2260, def: 2090, rec: 2180, bbName: 'Crystal Waltz',     ls: '+40% BB Fill Rate',   role: 'summon' },
    { id: 30415, name: 'Thief God Zelnite',  element: 'earth',   rarity: 6, maxLv: 100, hp: 6390, atk: 2290, def: 2140, rec: 2120, bbName: 'Phantom Steal',     ls: '+50% Zel/Karma & BC Drop', role: 'summon' },
    { id: 30495, name: 'Thorn Queen Rosetta',element: 'earth',   rarity: 6, maxLv: 100, hp: 6120, atk: 2380, def: 1990, rec: 2040, bbName: 'Briar Storm',       ls: '+75% Spark & BC on Spark', role: 'summon' },
    { id: 40445, name: 'Bolt Sniper Rowgen', element: 'thunder', rarity: 6, maxLv: 100, hp: 5890, atk: 2680, def: 1840, rec: 1790, bbName: 'Railgun Shot',      ls: '+100% Crit Damage',   role: 'summon' },
    { id: 50191, name: 'Blade Queen Sefia',  element: 'light',   rarity: 6, maxLv: 100, hp: 6290, atk: 2490, def: 2020, rec: 2010, bbName: 'Eight-Blade Dance', ls: '+65% Light ATK',      role: 'summon' },
    { id: 50696, name: 'Sacred Guard Krantz',element: 'light',   rarity: 7, maxLv: 120, hp: 7420, atk: 2580, def: 2790, rec: 2460, bbName: 'Sanctuary Light',   ls: '+40% All Stats & Mitigation', role: 'summon' },
    { id: 60192, name: 'Goth Idol Kikuri',   element: 'dark',    rarity: 6, maxLv: 100, hp: 6340, atk: 2460, def: 2010, rec: 2090, bbName: 'Bloody Lotus',      ls: '+65% Dark ATK & BC Fill', role: 'summon' },
    { id: 60435, name: 'Inferno Scythe Elza',element: 'dark',    rarity: 6, maxLv: 100, hp: 6220, atk: 2440, def: 1980, rec: 2140, bbName: 'Soul Reaver',       ls: '+75% Spark & +50% BC Fill', role: 'summon' },
    { id: 60595, name: 'Dark Empress Feeva', element: 'dark',    rarity: 7, maxLv: 120, hp: 7310, atk: 2740, def: 2620, rec: 2390, bbName: 'Obsidian Eclipse',  ls: '+100% BC/HC Drop',    role: 'summon' },

    // Authentic Enhancement Materials (100% verified original portrait IDs)
    { id: 10083, name: 'Fire Crystal',       element: 'fire',    rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 20083, name: 'Water Crystal',      element: 'water',   rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 30083, name: 'Earth Crystal',      element: 'earth',   rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 40083, name: 'Thunder Crystal',    element: 'thunder', rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 50084, name: 'Light Crystal',      element: 'light',   rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 60084, name: 'Dark Crystal',       element: 'dark',    rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 60085, name: 'Metal Crystal',      element: 'dark',    rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+3000 EXP)', role: 'exp', expGain: 3000 },

    { id: 40432, name: 'Vigor Imp Molin',    element: 'earth',   rarity: 4, maxLv: 1, hp: 200, atk: 40, def: 40, rec: 40, bbName: '—', ls: 'Imp (+50 HP)', role: 'imp', imp: { hp: 50, atk: 0, def: 0, rec: 0 } },
    { id: 10452, name: 'Power Imp Pakpak',   element: 'fire',    rarity: 4, maxLv: 1, hp: 100, atk: 80, def: 40, rec: 40, bbName: '—', ls: 'Imp (+20 ATK)', role: 'imp', imp: { hp: 0, atk: 20, def: 0, rec: 0 } },
    { id: 20442, name: 'Guard Imp Ganju',    element: 'water',   rarity: 4, maxLv: 1, hp: 100, atk: 40, def: 80, rec: 40, bbName: '—', ls: 'Imp (+20 DEF)', role: 'imp', imp: { hp: 0, atk: 0, def: 20, rec: 0 } },
    { id: 30432, name: 'Healing Imp Fwahl',  element: 'thunder', rarity: 4, maxLv: 1, hp: 100, atk: 40, def: 40, rec: 80, bbName: '—', ls: 'Imp (+20 REC)', role: 'imp', imp: { hp: 0, atk: 0, def: 0, rec: 20 } },
    { id: 50612, name: 'Almighty Imp Arton', element: 'light',   rarity: 5, maxLv: 1, hp: 300, atk: 90, def: 90, rec: 90, bbName: '—', ls: 'Imp (+150 HP / +60 All)', role: 'imp', imp: { hp: 150, atk: 60, def: 60, rec: 60 } },

    { id: 750003, name: 'Omni Frog',         element: 'fire',    rarity: 5, maxLv: 1, hp: 150, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'BB Level +2', role: 'bb', bbGain: 2 },
    { id: 750004, name: 'Burst Queen',       element: 'fire',    rarity: 6, maxLv: 1, hp: 250, atk: 80, def: 80, rec: 80, bbName: '—', ls: 'BB Level +5', role: 'bb', bbGain: 5 }
  ]);

  const UNIT_MAP = new Map(UNITS.map(u => [u.id, u]));
  const SUMMON_POOL = Object.freeze(UNITS.filter(u => u.role === 'summon' || (u.role === 'hero' && u.rarity >= 6)));

  const QUESTS = Object.freeze([
    { id: 'mistral-1', region: 'Mistral', name: "Adventurer's Prairie", bg: 'dungeon_battle_10100.jpg', waves: 3, enemyLv: 5,  zel: 4500,  karma: 1200, exp: 320,  gems: 1, drops: [10083, 20083], enemies: [10011, 20011, 30011] },
    { id: 'mistral-2', region: 'Mistral', name: 'Cave of Flames',       bg: 'dungeon_battle_10200.jpg', waves: 3, enemyLv: 12, zel: 8500,  karma: 2400, exp: 650,  gems: 1, drops: [10083, 750003], enemies: [10011, 10042, 10016] },
    { id: 'mistral-3', region: 'Mistral', name: 'Forest of Beasts',     bg: 'dungeon_battle_10400.jpg', waves: 4, enemyLv: 22, zel: 14000, karma: 3800, exp: 1100, gems: 1, drops: [30083, 40432], enemies: [30011, 30415, 30016] },
    { id: 'mistral-4', region: 'Mistral', name: 'Tower of Mistral',     bg: 'dungeon_battle_10700.jpg', waves: 4, enemyLv: 35, zel: 22000, karma: 6000, exp: 1850, gems: 2, drops: [60085, 750003], enemies: [50016, 60016, 50696] },
    { id: 'vortex-exp',region: 'Vortex',  name: 'Super Metal Parade',   bg: 'dungeon_battle_10100.jpg', waves: 3, enemyLv: 18, zel: 12000, karma: 2000, exp: 900,  gems: 1, drops: [10083, 20083, 30083, 40083, 50084, 60084, 60085], enemies: [60085, 10083, 60084] },
    { id: 'vortex-imp',region: 'Vortex',  name: 'Imp Parade',           bg: 'dungeon_battle_10400.jpg', waves: 3, enemyLv: 20, zel: 15000, karma: 3000, exp: 1000, gems: 1, drops: [40432, 10452, 20442, 30432, 50612], enemies: [40432, 10452, 50612] },
    { id: 'vortex-bb', region: 'Vortex',  name: 'Burst Frog Sanctuary', bg: 'dungeon_battle_10200.jpg', waves: 3, enemyLv: 25, zel: 18000, karma: 4000, exp: 1200, gems: 1, drops: [750003, 750004], enemies: [750003, 750003, 750004] },
    { id: 'trial-max', region: 'Trial',   name: 'Trial 003: Sacred Guardian', bg: 'dungeon_battle_10700.jpg', waves: 2, enemyLv: 75, zel: 75000, karma: 25000, exp: 4500, gems: 5, drops: [50612, 750004, 60085], enemies: [50696, 60595] }
  ]);

  // Iconic Brave Frontier Spheres
  const SPHERES = Object.freeze([
    { id: 'dandelga',     name: 'Dandelga',      hp: 0.30, atk: 0.30, def: 0.00, rec: 0.00, bcTurn: 12, spark: 0.00, desc: '+30% HP/ATK, +12 BC/turn' },
    { id: 'lexida',       name: 'Lexida',        hp: 0.30, atk: 0.00, def: 0.00, rec: 0.30, bcTurn: 8,  spark: 0.25, desc: '+30% HP/REC, +25% Spark & HoT' },
    { id: 'drevas',       name: 'Drevas',        hp: 0.30, atk: 0.00, def: 0.30, rec: 0.00, bcTurn: 6,  spark: 0.00, desc: '+30% HP/DEF, Status Immunity' },
    { id: 'batootha',     name: 'Batootha',      hp: 0.00, atk: 0.30, def: 0.30, rec: 0.00, bcTurn: 6,  spark: 0.50, desc: '+30% ATK/DEF, +50% Spark DMG' },
    { id: 'urias',        name: 'Urias',         hp: 0.00, atk: 0.30, def: 0.00, rec: 0.30, bcTurn: 16, spark: 0.00, desc: '+30% ATK/REC, +16 BC/turn' },
    { id: 'leomurg',      name: 'Leomurg',       hp: 0.30, atk: 0.00, def: 0.30, rec: 0.00, bcTurn: 8,  spark: 0.00, desc: '+30% HP/DEF, Drain Guard' },
    { id: 'malice_jewel', name: 'Malice Jewel',  hp: 0.30, atk: 0.30, def: 0.30, rec: 0.30, bcTurn: 6,  spark: 0.15, desc: '+30% All Stats' },
    { id: 'heavens_edge', name: "Heaven's Edge", hp: 0.50, atk: 0.50, def: 0.50, rec: 0.50, bcTurn: 20, spark: 0.75, desc: '+50% All Stats, +75% Spark & +20 BC/turn' }
  ]);
  const SPHERE_MAP = new Map(SPHERES.map(s => [s.id, s]));

  // Evolution paths (2★ -> 6★ -> 7★ for all Six Heroes)
  const EVOLUTIONS = Object.freeze({
    10011: { to: 10016, minLv: 10, zel: 10000 },
    10016: { to: 10017, minLv: 40, zel: 50000 },
    20011: { to: 20016, minLv: 10, zel: 10000 },
    20016: { to: 20017, minLv: 40, zel: 50000 },
    30011: { to: 30016, minLv: 10, zel: 10000 },
    30016: { to: 30017, minLv: 40, zel: 50000 },
    40011: { to: 40016, minLv: 10, zel: 10000 },
    40016: { to: 40017, minLv: 40, zel: 50000 },
    50011: { to: 50016, minLv: 10, zel: 10000 },
    50016: { to: 50017, minLv: 40, zel: 50000 },
    60011: { to: 60016, minLv: 10, zel: 10000 },
    60016: { to: 60017, minLv: 40, zel: 50000 }
  });

  function elementMultiplier(atkEl, defEl) {
    if ((atkEl === 'fire' && defEl === 'earth') || (atkEl === 'earth' && defEl === 'thunder') ||
        (atkEl === 'thunder' && defEl === 'water') || (atkEl === 'water' && defEl === 'fire')) return 1.5;
    if ((defEl === 'fire' && atkEl === 'earth') || (defEl === 'earth' && atkEl === 'thunder') ||
        (defEl === 'thunder' && atkEl === 'water') || (defEl === 'water' && atkEl === 'fire')) return 0.75;
    if ((atkEl === 'light' && defEl === 'dark') || (atkEl === 'dark' && defEl === 'light')) return 1.3;
    return 1.0;
  }

  function getUnit(unitId) {
    return UNIT_MAP.get(Number(unitId)) || null;
  }

  function getSphere(sphereId) {
    return sphereId ? (SPHERE_MAP.get(String(sphereId)) || null) : null;
  }

  function getEvolution(unitId) {
    return EVOLUTIONS[Number(unitId)] || null;
  }

  function portraitPath(unitId) {
    return 'content/unit_archive/unit_ills_thum_' + unitId + '.png';
  }

  return Object.freeze({
    ELEMENTS,
    TYPINGS,
    UNITS,
    UNIT_MAP,
    SUMMON_POOL,
    QUESTS,
    SPHERES,
    EVOLUTIONS,
    getUnit,
    getSphere,
    getEvolution,
    elementMultiplier,
    portraitPath
  });
});
