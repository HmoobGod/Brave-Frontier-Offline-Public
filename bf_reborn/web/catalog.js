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

    // Iconic Rare Summon Fan Favorites (100% verified BF Global IDs)
    { id: 10126, name: 'Phoenix Wings Lava', element: 'fire',    rarity: 6, maxLv: 100, hp: 6150, atk: 2480, def: 1960, rec: 1840, bbName: 'Crimson Blaze',     ls: '+65% BB ATK',         role: 'summon' },
    { id: 10757, name: 'Blazing Avant',      element: 'fire',    rarity: 7, maxLv: 120, hp: 7520, atk: 3040, def: 2490, rec: 2190, bbName: 'Dandelga Inferno',  ls: '+150% Crit & +100% BB ATK', role: 'summon' },
    { id: 20154, name: 'Genius Elimo',       element: 'water',   rarity: 6, maxLv: 100, hp: 5980, atk: 1620, def: 2390, rec: 2620, bbName: 'Aegis Healing',     ls: 'Heal & 50% Mitigation', role: 'summon' },
    { id: 20485, name: 'Aqua Goddess Kuhla', element: 'water',   rarity: 6, maxLv: 100, hp: 6280, atk: 2260, def: 2090, rec: 2180, bbName: 'Crystal Waltz',     ls: '+40% BB Fill Rate',   role: 'summon' },
    { id: 30445, name: 'Thief God Zelnite',  element: 'earth',   rarity: 6, maxLv: 100, hp: 6390, atk: 2290, def: 2140, rec: 2120, bbName: 'Phantom Steal',     ls: '+50% Zel/Karma & BC Drop', role: 'summon' },
    { id: 30545, name: 'Jewel Floret Rosetta',element:'earth',   rarity: 6, maxLv: 100, hp: 6120, atk: 2380, def: 1990, rec: 2040, bbName: 'Briar Storm',       ls: '+75% Spark & BC on Spark', role: 'summon' },
    { id: 40475, name: 'Lightning Gun Rowgen',element:'thunder', rarity: 6, maxLv: 100, hp: 5890, atk: 2680, def: 1840, rec: 1790, bbName: 'Railgun Shot',      ls: '+100% Crit Damage',   role: 'summon' },
    { id: 50164, name: 'Blade Queen Sefia',  element: 'light',   rarity: 6, maxLv: 100, hp: 6290, atk: 2490, def: 2020, rec: 2010, bbName: 'Eight-Blade Dance', ls: '+65% Light ATK',      role: 'summon' },
    { id: 50756, name: 'Virtuous Champion Krantz',element:'light',rarity: 7, maxLv: 120, hp: 7420, atk: 2580, def: 2790, rec: 2460, bbName: 'Sanctuary Light',   ls: '+40% All Stats & Mitigation', role: 'summon' },
    { id: 60174, name: 'Goth Idol Kikuri',   element: 'dark',    rarity: 6, maxLv: 100, hp: 6340, atk: 2460, def: 2010, rec: 2090, bbName: 'Bloody Lotus',      ls: '+65% Dark ATK & BC Fill', role: 'summon' },
    { id: 60525, name: 'Inferno Goddess Elza',element:'dark',    rarity: 6, maxLv: 100, hp: 6220, atk: 2440, def: 1980, rec: 2140, bbName: 'Soul Reaver',       ls: '+75% Spark & +50% BC Fill', role: 'summon' },
    { id: 60666, name: 'Cataclysm Empress Feeva',element:'dark', rarity: 7, maxLv: 120, hp: 7310, atk: 2740, def: 2620, rec: 2390, bbName: 'Obsidian Eclipse',  ls: '+100% BC/HC Drop',    role: 'summon' },

    // Authentic Enhancement Materials (100% verified BF Global IDs)
    { id: 10344, name: 'Fire Crystal',       element: 'fire',    rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 20334, name: 'Water Crystal',      element: 'water',   rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 30324, name: 'Earth Crystal',      element: 'earth',   rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 40324, name: 'Thunder Crystal',    element: 'thunder', rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 50364, name: 'Light Crystal',      element: 'light',   rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 60334, name: 'Dark Crystal',       element: 'dark',    rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+2500 EXP)', role: 'exp', expGain: 2500 },
    { id: 60134, name: 'Metal God',          element: 'dark',    rarity: 5, maxLv: 1, hp: 100, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'EXP Material (+3000 EXP)', role: 'exp', expGain: 3000 },

    { id: 40432, name: 'Vigor Imp Molin',    element: 'earth',   rarity: 4, maxLv: 1, hp: 200, atk: 40, def: 40, rec: 40, bbName: '—', ls: 'Imp (+50 HP)', role: 'imp', imp: { hp: 50, atk: 0, def: 0, rec: 0 } },
    { id: 10452, name: 'Power Imp Pakpak',   element: 'fire',    rarity: 4, maxLv: 1, hp: 100, atk: 80, def: 40, rec: 40, bbName: '—', ls: 'Imp (+20 ATK)', role: 'imp', imp: { hp: 0, atk: 20, def: 0, rec: 0 } },
    { id: 20442, name: 'Guard Imp Ganju',    element: 'water',   rarity: 4, maxLv: 1, hp: 100, atk: 40, def: 80, rec: 40, bbName: '—', ls: 'Imp (+20 DEF)', role: 'imp', imp: { hp: 0, atk: 0, def: 20, rec: 0 } },
    { id: 30432, name: 'Healing Imp Fwahl',  element: 'thunder', rarity: 4, maxLv: 1, hp: 100, atk: 40, def: 40, rec: 80, bbName: '—', ls: 'Imp (+20 REC)', role: 'imp', imp: { hp: 0, atk: 0, def: 0, rec: 20 } },
    { id: 50612, name: 'Almighty Imp Arton', element: 'light',   rarity: 5, maxLv: 1, hp: 300, atk: 90, def: 90, rec: 90, bbName: '—', ls: 'Imp (+150 HP / +60 All)', role: 'imp', imp: { hp: 150, atk: 60, def: 60, rec: 60 } },

    { id: 750003, name: 'Omni Frog',         element: 'fire',    rarity: 5, maxLv: 1, hp: 150, atk: 50, def: 50, rec: 50, bbName: '—', ls: 'BB Level +2', role: 'bb', bbGain: 2 },
    { id: 750004, name: 'Burst Queen',       element: 'fire',    rarity: 6, maxLv: 1, hp: 250, atk: 80, def: 80, rec: 80, bbName: '—', ls: 'BB Level +5', role: 'bb', bbGain: 5 },

    // M4 Addition: Six Heroes 6★ Sprite-Atlas Forms
    { id: 10015, name: 'Holy Flame Vargas',   element: 'fire',    rarity: 6, maxLv: 100, hp: 5313, atk: 1660, def: 1456, rec: 1376, bbName: 'Final Burst',        ls: '+50% Fire ATK',               role: 'hero' },
    { id: 20015, name: 'Holy Ice Selena',     element: 'water',   rarity: 6, maxLv: 100, hp: 5097, atk: 1647, def: 1351, rec: 1701, bbName: 'Crystal Shard',      ls: '+50% Water ATK',              role: 'hero' },
    { id: 30015, name: 'Holy Earth Lance',    element: 'earth',   rarity: 6, maxLv: 100, hp: 5272, atk: 1656, def: 1603, rec: 1010, bbName: 'World Tree',         ls: '+50% Earth ATK',              role: 'hero' },
    { id: 40015, name: 'Holy Thunder Eze',    element: 'thunder', rarity: 6, maxLv: 100, hp: 5460, atk: 1806, def: 1230, rec: 971,  bbName: 'Flash Grenade',      ls: '+50% Thunder ATK',            role: 'hero' },
    { id: 50015, name: 'Holy Light Atro',     element: 'light',   rarity: 6, maxLv: 100, hp: 5035, atk: 1605, def: 1605, rec: 1605, bbName: 'Infinity Sword',     ls: '+50% Light ATK',              role: 'hero' },
    { id: 60015, name: 'Unholy Magress',      element: 'dark',    rarity: 6, maxLv: 100, hp: 5942, atk: 1483, def: 1659, rec: 960,  bbName: 'Dark End',           ls: '+50% Dark ATK',               role: 'hero' },

    // M4 Addition: Classic 6★ Animated Sprite-Atlas Warriors
    { id: 10025, name: 'Inferno Beast Zegar', element: 'fire',    rarity: 6, maxLv: 100, hp: 5663, atk: 1868, def: 1602, rec: 1555, bbName: 'Inferno Fang',       ls: '+50% Fire ATK & Injury',      role: 'summon' },
    { id: 20025, name: 'Tidal Dragoon Zephu', element: 'water',   rarity: 6, maxLv: 100, hp: 5822, atk: 1849, def: 1631, rec: 1483, bbName: 'Abyssal Lance',      ls: '+50% Water ATK & DEF',        role: 'summon' },
    { id: 30025, name: 'Gaia Bow Lario',      element: 'earth',   rarity: 6, maxLv: 100, hp: 5854, atk: 1632, def: 1698, rec: 1822, bbName: 'Emerald Volley',     ls: '+50% Spark & BC Drop',        role: 'summon' },
    { id: 40025, name: 'Gilded General Weiss',element: 'thunder', rarity: 6, maxLv: 100, hp: 5821, atk: 1554, def: 1617, rec: 2011, bbName: 'Golden Storm',       ls: '+50% ATK & BB Fill Rate',     role: 'summon' },
    { id: 50025, name: 'Radiant Goddess Luna',element: 'light',   rarity: 6, maxLv: 100, hp: 5248, atk: 1905, def: 1878, rec: 1500, bbName: 'Lunar Nova',         ls: '+65% Light ATK & Crit',       role: 'summon' },
    { id: 60025, name: 'Shadow Ronin Mifune', element: 'dark',    rarity: 6, maxLv: 100, hp: 5099, atk: 2600, def: 1353, rec: 1511, bbName: 'Iaido Zero',         ls: '+100% Dark ATK (Glass)',      role: 'summon' },

    // M4 Addition: Iconic Trial Mock Units (Earnable from Trials)
    { id: 20236, name: 'Boreal Courage Karl',     element: 'water', rarity: 7, maxLv: 120, hp: 6660, atk: 2651, def: 2183, rec: 2015, bbName: 'Blue Execution',   ls: '+40% All Stats & BC Fill',    role: 'trial' },
    { id: 60326, name: 'Effulgent Dusk Grahdens', element: 'dark',  rarity: 7, maxLv: 120, hp: 6620, atk: 2680, def: 2650, rec: 2550, bbName: 'Twilight Ruin',    ls: '+40% All Stats & Light/Dark Guard', role: 'trial' },
    { id: 50525, name: 'Creator Maxwell',         element: 'light', rarity: 6, maxLv: 100, hp: 6200, atk: 2000, def: 2000, rec: 2000, bbName: 'Endless',          ls: '+125% Crit & +100% EWD',      role: 'trial' },
    { id: 51147, name: 'Inception God Maxwell',   element: 'light', rarity: 8, maxLv: 150, hp: 8400, atk: 3300, def: 3300, rec: 3200, bbName: 'Eternal Genesis',  ls: '+150% Crit, +125% EWD & 50% ATK', role: 'trial' },
    { id: 60425, name: 'Cardes the Malevolent',   element: 'dark',  rarity: 6, maxLv: 100, hp: 6400, atk: 1900, def: 2200, rec: 1700, bbName: 'Darkest Genesis',  ls: '+30% HP & 20% Light/Dark Guard', role: 'trial' },
    { id: 61107, name: 'Sovereign God Cardes',    element: 'dark',  rarity: 8, maxLv: 150, hp: 8550, atk: 3120, def: 3560, rec: 2970, bbName: 'Deadly Calamity',  ls: '+60% HP/DEF & 15% All Guard', role: 'trial' },

    // M4 Addition: Iconic Rare Summon 7★ & Omni (8★) Legends
    { id: 51367, name: 'Loving Goddess Tilith',    element: 'light',   rarity: 8, maxLv: 150, hp: 9360, atk: 3000, def: 3360, rec: 3760, bbName: 'Prism Mirage',     ls: '+50% All Stats & Heal/BB Fill', role: 'summon' },
    { id: 10236, name: 'Solar Fervor Seria',       element: 'fire',    rarity: 7, maxLv: 120, hp: 6546, atk: 2554, def: 2212, rec: 2200, bbName: 'Crimson Phoenix',  ls: '+40% All Stats & +80% ATK',   role: 'summon' },
    { id: 30236, name: 'Seismic Fury Lugina',      element: 'earth',   rarity: 7, maxLv: 120, hp: 6700, atk: 2670, def: 2150, rec: 1930, bbName: 'Terra Breaker',    ls: '+150% ATK & DEF First 2 Turns', role: 'summon' },
    { id: 40236, name: 'Radiating Grandeur Paris', element: 'thunder', rarity: 7, maxLv: 120, hp: 6550, atk: 2400, def: 2350, rec: 2150, bbName: 'Storm Sanctuary',  ls: '+40% All Stats & BB on Hit',  role: 'summon' },
    { id: 10466, name: 'Flare Paladin Darvanshel', element: 'fire',    rarity: 7, maxLv: 120, hp: 6678, atk: 2284, def: 2385, rec: 2070, bbName: 'Pyre Aegis',       ls: '+50% DEF & Status Null',      role: 'summon' },
    { id: 40507, name: 'Radiant Guardian Shera',   element: 'thunder', rarity: 8, maxLv: 150, hp: 8035, atk: 2843, def: 3024, rec: 2418, bbName: 'Vortex Guard',     ls: '+50% HP/ATK & 50% Mitigation', role: 'summon' },
    { id: 60497, name: 'Necromancer Lilly Matah',  element: 'dark',    rarity: 8, maxLv: 150, hp: 7357, atk: 2982, def: 3024, rec: 2957, bbName: 'Nightmare Crown',  ls: '+6 BC when Hit & +40% HP',    role: 'summon' },
    { id: 10257, name: 'Vesta Padma Michele',      element: 'fire',    rarity: 8, maxLv: 150, hp: 8024, atk: 3496, def: 2352, rec: 2448, bbName: 'Lotus Duelist',    ls: '+150% ATK & +50% HP (5 Elements)', role: 'summon' },
    { id: 60117, name: 'Lovely Princess Alice',    element: 'dark',    rarity: 8, maxLv: 150, hp: 7881, atk: 3197, def: 2385, rec: 2863, bbName: 'Scythe Requiem',   ls: '+120% Dark ATK & REC',        role: 'summon' },
    { id: 50167, name: 'Hallowed Dance Sefia',     element: 'light',   rarity: 8, maxLv: 150, hp: 7278, atk: 3485, def: 3113, rec: 2444, bbName: 'Astral Blades',    ls: '+120% Light ATK & Spark',     role: 'summon' },
    { id: 60177, name: 'Nefarious Dance Kikuri',   element: 'dark',    rarity: 8, maxLv: 150, hp: 7316, atk: 3183, def: 3085, rec: 2736, bbName: 'Crimson Nightmare',ls: '+120% Dark ATK & BB Fill',    role: 'summon' },
    { id: 30447, name: 'Chivalrous Thief Zelnite', element: 'earth',   rarity: 8, maxLv: 150, hp: 8067, atk: 3086, def: 2578, rec: 2599, bbName: 'Phantom Mirage',   ls: '+60% HP/Zel & BC Drop',       role: 'summon' },
    { id: 50757, name: 'Glorious Hero Krantz',     element: 'light',   rarity: 8, maxLv: 150, hp: 7956, atk: 2816, def: 2824, rec: 2667, bbName: 'Luminous Sanctuary', ls: '+60% All Stats & Mitigation', role: 'summon' },
    { id: 60527, name: 'Graceful Princess Elza',   element: 'dark',    rarity: 8, maxLv: 150, hp: 7981, atk: 3047, def: 2635, rec: 2657, bbName: 'Scythe Nocturne',  ls: '+120% Spark & BB Fill',       role: 'summon' },
    { id: 60667, name: 'Sublime Darkness Feeva',   element: 'dark',    rarity: 8, maxLv: 150, hp: 7875, atk: 2882, def: 2814, rec: 2749, bbName: 'Abyssal Genesis',  ls: '+120% BC/HC Drop & +50% HP',  role: 'summon' },
    { id: 10607, name: 'Crimson Knight Claire',    element: 'fire',    rarity: 8, maxLv: 150, hp: 7238, atk: 3294, def: 3100, rec: 2688, bbName: 'Flare Twin-Pike',  ls: '+100% Spark & +50% HP/ATK',   role: 'summon' },
    { id: 20577, name: 'Azure Wanderer Colt',      element: 'water',   rarity: 8, maxLv: 150, hp: 7725, atk: 3416, def: 2684, rec: 2495, bbName: 'Glacier Waltz',    ls: '+150% Crit & +50% HP/ATK',    role: 'summon' },
    { id: 30567, name: 'Heroic Leader Quaid',      element: 'earth',   rarity: 8, maxLv: 150, hp: 7982, atk: 3034, def: 2806, rec: 2498, bbName: 'Fourfold Sabre',   ls: '+120% ATK & +50% HP (Rainbow)', role: 'summon' },
    { id: 50917, name: 'Sacred Emperor Sirius',    element: 'light',   rarity: 8, maxLv: 150, hp: 7976, atk: 2984, def: 2753, rec: 2602, bbName: 'Celestial Crown',  ls: '+50% All Stats & +120% Spark',role: 'summon' },

    // M9 Addition: Authentic BF Global Quest & Vortex Enemies (role: 'enemy', excluded from Summon Gate)
    { id: 10030, name: 'Burny',                    element: 'fire',    rarity: 1, maxLv: 10, hp: 620,  atk: 240,  def: 190,  rec: 180,  bbName: 'Fire Spark',       ls: '—', role: 'enemy' },
    { id: 20030, name: 'Squirty',                  element: 'water',   rarity: 1, maxLv: 10, hp: 640,  atk: 230,  def: 200,  rec: 210,  bbName: 'Water Splash',     ls: '—', role: 'enemy' },
    { id: 30030, name: 'Mossy',                    element: 'earth',   rarity: 1, maxLv: 10, hp: 680,  atk: 220,  def: 230,  rec: 180,  bbName: 'Vine Whip',        ls: '—', role: 'enemy' },
    { id: 40030, name: 'Sparky',                   element: 'thunder', rarity: 1, maxLv: 10, hp: 600,  atk: 260,  def: 180,  rec: 170,  bbName: 'Static Jolt',      ls: '—', role: 'enemy' },
    { id: 50030, name: 'Glowy',                    element: 'light',   rarity: 1, maxLv: 10, hp: 640,  atk: 240,  def: 210,  rec: 200,  bbName: 'Flash Ray',        ls: '—', role: 'enemy' },
    { id: 60030, name: 'Gloomy',                   element: 'dark',    rarity: 1, maxLv: 10, hp: 660,  atk: 250,  def: 200,  rec: 160,  bbName: 'Shadow Nib',       ls: '—', role: 'enemy' },
    { id: 10050, name: 'Goblin',                   element: 'fire',    rarity: 1, maxLv: 20, hp: 920,  atk: 380,  def: 290,  rec: 240,  bbName: 'Flame Club',       ls: '—', role: 'enemy' },
    { id: 30050, name: 'Mandragora',               element: 'earth',   rarity: 1, maxLv: 20, hp: 980,  atk: 350,  def: 340,  rec: 290,  bbName: 'Toxic Shriek',     ls: '—', role: 'enemy' },
    { id: 40050, name: 'Harpy',                    element: 'thunder', rarity: 1, maxLv: 20, hp: 940,  atk: 410,  def: 310,  rec: 300,  bbName: 'Gale Talon',       ls: '—', role: 'enemy' },
    { id: 60050, name: 'Skeleton',                 element: 'dark',    rarity: 1, maxLv: 20, hp: 960,  atk: 420,  def: 300,  rec: 220,  bbName: 'Bone Cleave',      ls: '—', role: 'enemy' },
    { id: 40071, name: 'Minotaur',                 element: 'thunder', rarity: 2, maxLv: 30, hp: 1950, atk: 780,  def: 620,  rec: 410,  bbName: 'Thunder Axe',      ls: '—', role: 'enemy' },
    { id: 10072, name: 'Cerberus',                 element: 'fire',    rarity: 3, maxLv: 40, hp: 2850, atk: 1120, def: 860,  rec: 640,  bbName: 'Hellfire Fang',    ls: '—', role: 'enemy' },
    { id: 30072, name: 'Titania',                  element: 'earth',   rarity: 3, maxLv: 40, hp: 2740, atk: 980,  def: 940,  rec: 1080, bbName: 'Fairy Gale',       ls: '—', role: 'enemy' },
    { id: 50061, name: 'Pegasus',                  element: 'light',   rarity: 3, maxLv: 40, hp: 2680, atk: 1040, def: 910,  rec: 920,  bbName: 'Radiant Charge',   ls: '—', role: 'enemy' },
    { id: 30273, name: 'Golem',                    element: 'earth',   rarity: 4, maxLv: 60, hp: 4650, atk: 1520, def: 1780, rec: 820,  bbName: 'Quake Slam',       ls: '—', role: 'enemy' },
    { id: 60233, name: 'Disciple Zebra',           element: 'dark',    rarity: 4, maxLv: 60, hp: 4920, atk: 1860, def: 1420, rec: 1150, bbName: 'Deadly Shadow',    ls: '—', role: 'enemy' },
    { id: 50131, name: 'Jewel Ghost',              element: 'light',   rarity: 2, maxLv: 1,  hp: 320,  atk: 120,  def: 900,  rec: 100,  bbName: '—',                ls: '—', role: 'enemy' },
    { id: 50132, name: 'Jewel King',               element: 'light',   rarity: 3, maxLv: 1,  hp: 650,  atk: 240,  def: 1200, rec: 150,  bbName: '—',                ls: '—', role: 'enemy' },
    { id: 50133, name: 'Jewel God',                element: 'light',   rarity: 4, maxLv: 1,  hp: 1200, atk: 420,  def: 1600, rec: 220,  bbName: '—',                ls: '—', role: 'enemy' },
    { id: 10133, name: 'Fire Totem',               element: 'fire',    rarity: 4, maxLv: 1,  hp: 3800, atk: 1320, def: 1180, rec: 600,  bbName: 'Crimson Pillar',   ls: '—', role: 'enemy' },
    { id: 20133, name: 'Water Totem',              element: 'water',   rarity: 4, maxLv: 1,  hp: 3900, atk: 1260, def: 1240, rec: 650,  bbName: 'Tidal Pillar',     ls: '—', role: 'enemy' },
    { id: 30133, name: 'Earth Totem',              element: 'earth',   rarity: 4, maxLv: 1,  hp: 4100, atk: 1220, def: 1360, rec: 600,  bbName: 'Stone Pillar',     ls: '—', role: 'enemy' },
    { id: 40133, name: 'Thunder Totem',            element: 'thunder', rarity: 4, maxLv: 1,  hp: 3750, atk: 1380, def: 1140, rec: 600,  bbName: 'Volt Pillar',      ls: '—', role: 'enemy' },
    { id: 50123, name: 'Light Totem',              element: 'light',   rarity: 4, maxLv: 1,  hp: 4050, atk: 1360, def: 1280, rec: 720,  bbName: 'Solar Pillar',     ls: '—', role: 'enemy' },
    { id: 60123, name: 'Dark Totem',               element: 'dark',    rarity: 4, maxLv: 1,  hp: 4050, atk: 1410, def: 1240, rec: 680,  bbName: 'Abyss Pillar',     ls: '—', role: 'enemy' },
    { id: 50354, name: 'Miracle Totem',            element: 'light',   rarity: 5, maxLv: 1,  hp: 5800, atk: 1920, def: 1680, rec: 950,  bbName: 'Miracle Ray',      ls: '—', role: 'enemy' },
    { id: 10354, name: 'Fire Mecha God',           element: 'fire',    rarity: 5, maxLv: 1,  hp: 6400, atk: 2150, def: 1850, rec: 900,  bbName: 'Inferno Core',     ls: '—', role: 'enemy' },

    // M14 Addition: 10 Iconic BF Global Exclusives & Omni Meta Legends (role: 'summon')
    { id: 820148, name: 'Tridon the Judicious',    element: 'water',   rarity: 8, maxLv: 150, hp: 9240, atk: 3180, def: 3420, rec: 2980, bbName: 'Oceanic Shield',   ls: '+60% HP/DEF & 15% All Mitigation', role: 'summon' },
    { id: 810148, name: 'Ultor the Unbreakable',   element: 'fire',    rarity: 8, maxLv: 150, hp: 8960, atk: 3680, def: 3240, rec: 2540, bbName: 'Blades of Ultor',  ls: '+150% ATK & +50% HP/DEF', role: 'summon' },
    { id: 850347, name: 'Mad Heretic Gazia',       element: 'light',   rarity: 7, maxLv: 120, hp: 7820, atk: 2940, def: 3120, rec: 2480, bbName: 'Demonic Atrocity', ls: '+50% HP/DEF & 50% Mitigation', role: 'summon' },
    { id: 810898, name: 'Desert Paradise Nyami',   element: 'fire',    rarity: 8, maxLv: 150, hp: 8420, atk: 3740, def: 2790, rec: 2860, bbName: 'Zoom Zooom!',      ls: '+150% Crit & +120% Spark', role: 'summon' },
    { id: 860167, name: 'Void Pasha Ensa-Taya',    element: 'dark',    rarity: 8, maxLv: 150, hp: 8680, atk: 3560, def: 2940, rec: 2990, bbName: 'Blighted Weaver',  ls: '+130% Spark & +120% BB ATK', role: 'summon' },
    { id: 850167, name: 'Empyrean Juno-Seto',      element: 'light',   rarity: 8, maxLv: 150, hp: 9120, atk: 3060, def: 3380, rec: 3440, bbName: 'Loom of Revival',  ls: '+60% HP/DEF & Heal/Mitigation', role: 'summon' },
    { id: 61097,  name: 'Disnomian Emperor Shion', element: 'dark',    rarity: 8, maxLv: 150, hp: 9040, atk: 3620, def: 3180, rec: 3020, bbName: 'Aegis of Ruin',    ls: '+65% All Stats & +15% EXP/BC', role: 'summon' },
    { id: 51127,  name: 'Pure General Regil',      element: 'light',   rarity: 8, maxLv: 150, hp: 9180, atk: 3540, def: 3320, rec: 3080, bbName: 'Grand Sovereign',  ls: '+65% All Stats & 15% Mitigation', role: 'summon' },
    { id: 830118, name: 'Infinity Starsage Zeruiah',element:'earth',   rarity: 8, maxLv: 150, hp: 8890, atk: 3290, def: 3150, rec: 3360, bbName: 'Astral Harvest',   ls: '+50% All Stats & +100% BC/HC Drop', role: 'summon' },
    { id: 850328, name: 'Ezra',                    element: 'light',   rarity: 8, maxLv: 150, hp: 9400, atk: 3590, def: 3460, rec: 3280, bbName: 'Aeterna Lux',      ls: '+70% All Stats & +150% Spark', role: 'summon' },

    // M14 Addition: Trials 005-008 Mock Units & Raid Bosses (role: 'trial')
    { id: 30907,  name: 'Ruling God Zevalhua',     element: 'earth',   rarity: 8, maxLv: 150, hp: 8820, atk: 3340, def: 3480, rec: 3060, bbName: 'Endless Dominion', ls: '+60% All Stats & +100% Spark', role: 'trial' },
    { id: 11027,  name: 'Strife God Afla Dilith',  element: 'fire',    rarity: 8, maxLv: 150, hp: 8940, atk: 3640, def: 3220, rec: 2890, bbName: 'Void Casualty',    ls: '+150% Crit & +120% Spark', role: 'trial' },
    { id: 50286,  name: 'Oracle Knight Ark',       element: 'light',   rarity: 7, maxLv: 120, hp: 7840, atk: 3080, def: 2920, rec: 2860, bbName: 'Brave Theory',     ls: '+50% All Stats & +100% Spark', role: 'trial' },
    { id: 51227,  name: 'Sacred God Lucius',       element: 'light',   rarity: 8, maxLv: 150, hp: 9320, atk: 3580, def: 3440, rec: 3320, bbName: 'Galaxy Genesis',   ls: '+65% All Stats & +120% BB ATK', role: 'trial' },
    { id: 40907,  name: 'Celestial Plate Beiorg',  element: 'thunder', rarity: 8, maxLv: 150, hp: 9280, atk: 3460, def: 3620, rec: 2840, bbName: 'Thunderous Aegis', ls: '+60% HP/DEF & HoT', role: 'trial' },
    { id: 51167,  name: 'Glorious Shine Mora',     element: 'light',   rarity: 8, maxLv: 150, hp: 8960, atk: 3420, def: 3340, rec: 3290, bbName: 'Radiant Mirage',   ls: '+60% All Stats & BC on Hit', role: 'trial' },
    { id: 51317,  name: 'Holy Emperor Karna Masta',element: 'light',   rarity: 8, maxLv: 150, hp: 9850, atk: 3920, def: 3680, rec: 3540, bbName: 'End of Creation',  ls: '+75% All Stats, +150% Spark & 20% Mitigation', role: 'trial' }
  ]);

  const UNIT_MAP = new Map(UNITS.map(u => [u.id, u]));
  const SUMMON_POOL = Object.freeze(UNITS.filter(u => u.role === 'summon' || (u.role === 'hero' && u.rarity >= 6)));

  // All 42 verified 480x400 cell sprite atlases from original unit_anime_atlas_<id>.png
  const SPRITE_ATLASES = Object.freeze({
    10013: { atlasId: 10013, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 18 },
    10014: { atlasId: 10014, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 18 },
    10015: { atlasId: 10015, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 18 },
    10023: { atlasId: 10023, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 16 },
    10024: { atlasId: 10024, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 15 },
    10025: { atlasId: 10025, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 28 },
    10042: { atlasId: 10042, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 15 },
    20013: { atlasId: 20013, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    20014: { atlasId: 20014, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    20015: { atlasId: 20015, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    20023: { atlasId: 20023, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 15 },
    20024: { atlasId: 20024, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 15 },
    20025: { atlasId: 20025, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 28 },
    20042: { atlasId: 20042, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 14 },
    30013: { atlasId: 30013, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    30014: { atlasId: 30014, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    30015: { atlasId: 30015, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 13 },
    30023: { atlasId: 30023, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 14 },
    30024: { atlasId: 30024, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 14 },
    30025: { atlasId: 30025, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 23 },
    30042: { atlasId: 30042, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 14 },
    40013: { atlasId: 40013, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 13 },
    40014: { atlasId: 40014, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 13 },
    40015: { atlasId: 40015, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 13 },
    40023: { atlasId: 40023, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 16 },
    40024: { atlasId: 40024, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 16 },
    40025: { atlasId: 40025, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 27 },
    40042: { atlasId: 40042, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 18 },
    50013: { atlasId: 50013, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    50014: { atlasId: 50014, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 12 },
    50015: { atlasId: 50015, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 13 },
    50023: { atlasId: 50023, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 16 },
    50024: { atlasId: 50024, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 16 },
    50025: { atlasId: 50025, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 29 },
    50042: { atlasId: 50042, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 15 },
    60013: { atlasId: 60013, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 29 },
    60014: { atlasId: 60014, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 30 },
    60015: { atlasId: 60015, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 20 },
    60023: { atlasId: 60023, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 14 },
    60024: { atlasId: 60024, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 14 },
    60025: { atlasId: 60025, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 18 },
    60042: { atlasId: 60042, cols: 5, frameW: 480, frameH: 400, idleFrames: 4, totalFrames: 16 }
  });

  // M10: Automatic legacy save migration map (M3-M9 mismatched IDs -> exact BF Global IDs)
  const LEGACY_UNIT_ID_MAP = Object.freeze({
    10042: 10126, 20042: 20154, 20455: 20485, 30415: 30445, 30495: 30545, 40445: 40475,
    50191: 50164, 50696: 50756, 60192: 60174, 60435: 60525, 60595: 60666,
    10083: 10344, 20083: 20334, 30083: 30324, 40083: 40324, 50084: 50364, 60084: 60334, 60085: 60134, 60024: 60134
  });

  const UNIT_ATLAS_MAP = Object.freeze({
    10011: 10013, 10015: 10015, 10016: 10014, 10017: 10015,
    20011: 20013, 20015: 20015, 20016: 20014, 20017: 20015,
    30011: 30013, 30015: 30015, 30016: 30014, 30017: 30015,
    40011: 40013, 40015: 40015, 40016: 40014, 40017: 40015,
    50011: 50013, 50015: 50015, 50016: 50014, 50017: 50015,
    60011: 60013, 60015: 60015, 60016: 60014, 60017: 60015,
    10025: 10025, 20025: 20025, 30025: 30025, 40025: 40025, 50025: 50025, 60025: 60025
  });

  // M9/M10: Authentic BF Global enemy rosters & verified crystal drops per region/vortex
  const QUESTS = Object.freeze([
    { id: 'mistral-1', region: 'Mistral', name: "Adventurer's Prairie", bg: 'dungeon_battle_10100.jpg', waves: 3, enemyLv: 5,  zel: 4500,  karma: 1200, exp: 320,  gems: 1, drops: [10344, 20334], enemies: [10030, 20030, 30030] },
    { id: 'mistral-2', region: 'Mistral', name: 'Cave of Flames',       bg: 'dungeon_battle_10200.jpg', waves: 3, enemyLv: 12, zel: 8500,  karma: 2400, exp: 650,  gems: 1, drops: [10344, 750003], enemies: [10030, 10050, 10072] },
    { id: 'mistral-3', region: 'Mistral', name: 'Forest of Beasts',     bg: 'dungeon_battle_10400.jpg', waves: 4, enemyLv: 22, zel: 14000, karma: 3800, exp: 1100, gems: 1, drops: [30324, 40432], enemies: [30030, 30050, 30072] },
    { id: 'mistral-4', region: 'Mistral', name: 'Tower of Mistral',     bg: 'dungeon_battle_10700.jpg', waves: 4, enemyLv: 35, zel: 22000, karma: 6000, exp: 1850, gems: 2, drops: [60134, 750003], enemies: [40050, 60050, 50061] },
    { id: 'vortex-exp',region: 'Vortex',  name: 'Super Metal Parade',   bg: 'dungeon_battle_10100.jpg', waves: 3, enemyLv: 18, zel: 12000, karma: 2000, exp: 900,  gems: 1, drops: [10344, 20334, 30324, 40324, 50364, 60334, 60134], enemies: [60134, 10344, 60334] },
    { id: 'vortex-imp',region: 'Vortex',  name: 'Imp Parade',           bg: 'dungeon_battle_10400.jpg', waves: 3, enemyLv: 20, zel: 15000, karma: 3000, exp: 1000, gems: 1, drops: [40432, 10452, 20442, 30432, 50612], enemies: [40432, 10452, 50612] },
    { id: 'vortex-bb', region: 'Vortex',  name: 'Burst Frog Sanctuary', bg: 'dungeon_battle_10200.jpg', waves: 3, enemyLv: 25, zel: 18000, karma: 4000, exp: 1200, gems: 1, drops: [750003, 750004], enemies: [750003, 750003, 750004] },
    { id: 'trial-max', region: 'Trial',   name: 'Trial EX: Sacred Guardian', bg: 'dungeon_battle_10700.jpg', waves: 2, enemyLv: 75, zel: 75000, karma: 25000, exp: 4500, gems: 5, drops: [50612, 750004, 60134], enemies: [50756, 60666] },
    // M4 Regions & Iconic Trials (unique reward signatures for strict journal validation)
    { id: 'morgan-1',    region: 'Morgan',    name: 'Kagan Desert',                 bg: 'dungeon_battle_20100.jpg', waves: 3, enemyLv: 38,  zel: 28000,  karma: 7500,  exp: 2200, gems: 2,  drops: [10344, 20334, 40432], enemies: [10050, 40071, 30273], ailment: 'poison' },
    { id: 'morgan-2',    region: 'Morgan',    name: 'Tower of Morgan',              bg: 'dungeon_battle_20700.jpg', waves: 4, enemyLv: 46,  zel: 36000,  karma: 9500,  exp: 2800, gems: 2,  drops: [60134, 10452, 750003], enemies: [60050, 10072, 40071], ailment: 'paralysis' },
    { id: 'stlamia-1',   region: 'St. Lamia', name: 'Blood Forest',                 bg: 'dungeon_battle_30100.jpg', waves: 4, enemyLv: 54,  zel: 44000,  karma: 12000, exp: 3400, gems: 2,  drops: [30324, 20442, 750003], enemies: [30072, 60050, 30273], ailment: 'poison' },
    { id: 'stlamia-2',   region: 'St. Lamia', name: 'St. Lamia Palace',             bg: 'dungeon_battle_30700.jpg', waves: 4, enemyLv: 62,  zel: 55000,  karma: 15000, exp: 4200, gems: 3,  drops: [60134, 50612, 750003], enemies: [60050, 10072, 60233], ailment: 'curse' },
    { id: 'cordelica-1', region: 'Cordelica', name: 'Lomass Forest',                bg: 'dungeon_battle_40100.jpg', waves: 4, enemyLv: 70,  zel: 65000,  karma: 18000, exp: 5000, gems: 3,  drops: [50364, 30432, 50612], enemies: [30273, 40071, 50061], ailment: 'paralysis' },
    { id: 'cordelica-2', region: 'Cordelica', name: 'Tower of the Gods',            bg: 'dungeon_battle_40700.jpg', waves: 4, enemyLv: 80,  zel: 82000,  karma: 22000, exp: 6200, gems: 3,  drops: [60134, 50612, 750004], enemies: [50123, 60123, 50354], ailment: 'curse' },
    { id: 'trial-001',   region: 'Trial',     name: 'Trial 001: Ice Apostle Karl',  bg: 'dungeon_battle_2000000.jpg', waves: 1, enemyLv: 60, zel: 60000, karma: 18000, exp: 3800, gems: 5,  drops: [20236, 50612, 750004], enemies: [20236], ailment: 'paralysis' },
    { id: 'trial-002',   region: 'Trial',     name: 'Trial 002: Elder Grahdens',    bg: 'dungeon_battle_20700.jpg', waves: 1, enemyLv: 70,  zel: 70000,  karma: 22000, exp: 4400, gems: 5,  drops: [60326, 50612, 750004], enemies: [60326], ailment: 'curse' },
    { id: 'trial-003',   region: 'Trial',     name: 'Trial 003: Creator Maxwell',   bg: 'dungeon_battle_3000000.jpg', waves: 3, enemyLv: 95, zel: 120000, karma: 40000, exp: 7500, gems: 8, drops: [50525, 50612, 750004], enemies: [30273, 60233, 50525], ailment: 'curse' },
    { id: 'trial-004',   region: 'Trial',     name: 'Trial 004: Cardes the Malevolent', bg: 'dungeon_battle_50400.jpg', waves: 2, enemyLv: 105, zel: 145000, karma: 50000, exp: 9000, gems: 10, drops: [60425, 50612, 750004], enemies: [60233, 60425], ailment: 'paralysis' },
    // M5 Vortex Parades (unique reward tuples)
    { id: 'vortex-zel',  region: 'Vortex',    name: 'Golden Vault (Jewel Parade)',  bg: 'dungeon_battle_100200.jpg', waves: 3, enemyLv: 22, zel: 180000, karma: 6500,  exp: 1400, gems: 1,  drops: [50364, 60334, 60134], enemies: [50131, 50132, 50133] },
    { id: 'vortex-evo',  region: 'Vortex',    name: 'Totem & Mecha Ruins',          bg: 'dungeon_battle_100500.jpg', waves: 4, enemyLv: 48, zel: 48000,  karma: 16500, exp: 3100, gems: 2,  drops: [60134, 50612, 750003, 750004], enemies: [10133, 20133, 30133, 10354] },
    // M14/M16 Trials 005-008 (unique reward tuples, authentic wave enemies)
    { id: 'trial-005',   region: 'Trial',     name: 'Trial 005: Ruling God Zevalhua',   bg: 'dungeon_battle_30700.jpg', waves: 2, enemyLv: 112, zel: 160000, karma: 55000, exp: 10500, gems: 10, drops: [30907, 50612, 750004], enemies: [60050, 30907], ailment: 'curse' },
    { id: 'trial-006',   region: 'Trial',     name: 'Trial 006: Strife God Afla Dilith',bg: 'dungeon_battle_10200.jpg', waves: 2, enemyLv: 118, zel: 175000, karma: 60000, exp: 11500, gems: 10, drops: [11027, 50612, 750004], enemies: [10072, 11027], ailment: 'paralysis' },
    { id: 'trial-007',   region: 'Trial',     name: 'Trial 007: Oracle Knight Ark',     bg: 'dungeon_battle_40700.jpg', waves: 2, enemyLv: 124, zel: 190000, karma: 65000, exp: 12500, gems: 12, drops: [50286, 50612, 750004], enemies: [50061, 50286], ailment: 'curse' },
    { id: 'trial-008',   region: 'Trial',     name: 'Trial 008: Sacred God Lucius',     bg: 'dungeon_battle_3000000.jpg',waves: 2, enemyLv: 135, zel: 220000, karma: 75000, exp: 15000, gems: 15, drops: [51227, 50612, 750004], enemies: [50286, 51227], ailment: 'curse' },
    // M14 Grand Gaia Chronicles (Six Heroes GGC)
    { id: 'ggc-vargas',  region: 'GGC',       name: 'GGC: Six Heroes — Vargas',     bg: 'dungeon_battle_10200.jpg', waves: 3, enemyLv: 85,  zel: 110000, karma: 30000, exp: 6800, gems: 3, drops: [10016, 10344, 750004], enemies: [10015, 10016, 10017] },
    { id: 'ggc-selena',  region: 'GGC',       name: 'GGC: Six Heroes — Selena',     bg: 'dungeon_battle_10400.jpg', waves: 3, enemyLv: 86,  zel: 112000, karma: 31000, exp: 6900, gems: 3, drops: [20016, 20334, 750004], enemies: [20015, 20016, 20017] },
    { id: 'ggc-lance',   region: 'GGC',       name: 'GGC: Six Heroes — Lance',      bg: 'dungeon_battle_30100.jpg', waves: 3, enemyLv: 87,  zel: 114000, karma: 32000, exp: 7000, gems: 3, drops: [30016, 30324, 750004], enemies: [30015, 30016, 30017] },
    { id: 'ggc-eze',     region: 'GGC',       name: 'GGC: Six Heroes — Eze',        bg: 'dungeon_battle_20100.jpg', waves: 3, enemyLv: 88,  zel: 116000, karma: 33000, exp: 7100, gems: 3, drops: [40016, 40324, 750004], enemies: [40015, 40016, 40017] },
    { id: 'ggc-atro',    region: 'GGC',       name: 'GGC: Six Heroes — Atro',       bg: 'dungeon_battle_40700.jpg', waves: 3, enemyLv: 89,  zel: 118000, karma: 34000, exp: 7200, gems: 3, drops: [50016, 50364, 750004], enemies: [50015, 50016, 50017] },
    { id: 'ggc-magress', region: 'GGC',       name: 'GGC: Six Heroes — Magress',    bg: 'dungeon_battle_50400.jpg', waves: 3, enemyLv: 90,  zel: 122000, karma: 35000, exp: 7400, gems: 3, drops: [60016, 60334, 750004], enemies: [60015, 60016, 60017] },
    // M14/M16 Raid Battle (RC1-RC3)
    { id: 'raid-rc1',    region: 'Raid',      name: 'RC1: Mistzug — Shadow of Ishgria', bg: 'dungeon_battle_20700.jpg', waves: 2, enemyLv: 92,  zel: 135000, karma: 42000, exp: 8200, gems: 4, drops: [60134, 50612, 750003], enemies: [60050, 60233], ailment: 'poison' },
    { id: 'raid-rc2',    region: 'Raid',      name: 'RC2: Celestial Plate Beiorg',      bg: 'dungeon_battle_40100.jpg', waves: 2, enemyLv: 110, zel: 165000, karma: 52000, exp: 9800, gems: 5, drops: [40907, 50612, 750004], enemies: [40071, 40907], ailment: 'paralysis' },
    { id: 'raid-rc3',    region: 'Raid',      name: 'RC3: Glorious Shine Mora',         bg: 'dungeon_battle_3000000.jpg',waves: 2, enemyLv: 125, zel: 205000, karma: 68000, exp: 13000,gems: 6, drops: [51167, 50612, 750004], enemies: [50061, 51167], ailment: 'curse' },
    // M17 Ishgria Story Arc (Celgrad, Lem, Beiorg, Menon — Karna Masta)
    { id: 'ishgria-1',   region: 'Ishgria',   name: 'Celgrad: Demon Frontier',          bg: 'dungeon_battle_20100.jpg', waves: 3, enemyLv: 100, zel: 142000, karma: 44000, exp: 8800,  gems: 3, drops: [10344, 50612, 750003], enemies: [10072, 40071, 30273], ailment: 'poison' },
    { id: 'ishgria-2',   region: 'Ishgria',   name: 'Lem: Demon Capital',               bg: 'dungeon_battle_30700.jpg', waves: 3, enemyLv: 114, zel: 168000, karma: 54000, exp: 10800, gems: 3, drops: [60334, 50612, 750004], enemies: [60050, 60233, 51167], ailment: 'curse' },
    { id: 'ishgria-3',   region: 'Ishgria',   name: 'Beiorg: Mechanical Fortress',      bg: 'dungeon_battle_40100.jpg', waves: 3, enemyLv: 128, zel: 196000, karma: 64000, exp: 13200, gems: 4, drops: [40324, 50612, 750004], enemies: [10354, 40071, 40907], ailment: 'paralysis' },
    { id: 'ishgria-4',   region: 'Ishgria',   name: 'Menon: Holy Emperor Karna Masta',  bg: 'dungeon_battle_3000000.jpg',waves: 3, enemyLv: 150, zel: 280000, karma: 95000, exp: 19500, gems: 15,drops: [51317, 50612, 750004], enemies: [50286, 51167, 51317], ailment: 'curse' },
    // M17 Endless Frontier Gate & Colosseum
    { id: 'fg-endless',  region: 'Endgame',   name: 'Endless Frontier Gate (F1–100)',   bg: 'dungeon_battle_40700.jpg', waves: 5, enemyLv: 140, zel: 260000, karma: 88000, exp: 17500, gems: 10,drops: [50612, 750004, 60134], enemies: [30907, 11027, 50525, 51227, 51317], ailment: 'curse' },
    { id: 'colo-champ',  region: 'Endgame',   name: 'Colosseum: 2-Round Championship',  bg: 'dungeon_battle_2000000.jpg',waves: 2, enemyLv: 132, zel: 240000, karma: 80000, exp: 16000, gems: 8, drops: [50612, 750004, 60134], enemies: [810148, 820148, 850167, 61097], ailment: 'paralysis' },
    // M18 Frontier Rift & Guild Raid Guardians
    { id: 'rift-enigmatic', region: 'Endgame', name: 'Frontier Rift: The Enigmatic',    bg: 'dungeon_battle_30700.jpg', waves: 4, enemyLv: 145, zel: 295000, karma: 98000,  exp: 21000, gems: 12, drops: [850328, 50612, 750004], enemies: [860167, 850167, 850328], ailment: 'curse' },
    { id: 'rift-void',      region: 'Endgame', name: 'Frontier Rift: Void Mirage',      bg: 'dungeon_battle_50400.jpg', waves: 4, enemyLv: 148, zel: 310000, karma: 105000, exp: 22500, gems: 12, drops: [860167, 50612, 750004], enemies: [850347, 810898, 860167], ailment: 'paralysis' },
    { id: 'guild-raid-1',   region: 'Endgame', name: 'Guild Raid: Rift Guardian Boss',  bg: 'dungeon_battle_3000000.jpg',waves: 3, enemyLv: 150, zel: 350000, karma: 120000, exp: 25000, gems: 15, drops: [51317, 50612, 750004],  enemies: [40907, 51167, 51317], ailment: 'curse' },
    // M21 Grand Quests (Multi-Squad Relay Expeditions)
    { id: 'gq-karl',        region: 'Endgame', name: 'Grand Quest: Courage Anew (Karl)', bg: 'dungeon_battle_10400.jpg',  waves: 3, enemyLv: 115, zel: 185000, karma: 60000,  exp: 12500, gems: 6,  drops: [20236, 50612, 750004],  enemies: [20236, 50286, 40907], ailment: 'paralysis' },
    { id: 'gq-grah',        region: 'Endgame', name: 'Grand Quest: Old Dawn General',    bg: 'dungeon_battle_50400.jpg',  waves: 3, enemyLv: 130, zel: 230000, karma: 75000,  exp: 16500, gems: 8,  drops: [60326, 50612, 750004],  enemies: [60326, 50525, 51167], ailment: 'curse' },
    { id: 'gq-paris',       region: 'Endgame', name: 'Grand Quest: Imperial Ambition',   bg: 'dungeon_battle_40700.jpg',  waves: 3, enemyLv: 142, zel: 275000, karma: 92000,  exp: 19800, gems: 10, drops: [40236, 50612, 750004],  enemies: [40236, 30236, 51317], ailment: 'poison' },
    // M22 Strategy Zone (Omni-Era Endgame Bosses)
    { id: 'sz-seria',       region: 'Trial',   name: 'Strategy Zone: Solar Fervor Seria', bg: 'dungeon_battle_10200.jpg',  waves: 2, enemyLv: 155, zel: 320000, karma: 110000, exp: 24000, gems: 12, drops: [10236, 50612, 750004],  enemies: [10236, 11027], ailment: 'paralysis' },
    { id: 'sz-maxwell',     region: 'Trial',   name: 'Strategy Zone: Inception Maxwell',  bg: 'dungeon_battle_3000000.jpg',waves: 2, enemyLv: 165, zel: 380000, karma: 130000, exp: 28000, gems: 15, drops: [51147, 50612, 750004],  enemies: [50525, 51147], ailment: 'curse' },
    { id: 'sz-alza',        region: 'Trial',   name: 'Strategy Zone: Alza Masta',         bg: 'dungeon_battle_50400.jpg',  waves: 3, enemyLv: 175, zel: 450000, karma: 160000, exp: 35000, gems: 20, drops: [51317, 50612, 750004],  enemies: [51167, 51317, 61097], ailment: 'curse' },
    // M23 Frontier Spire (Tower Climb) & Randall Training Ground
    { id: 'spire-f1',       region: 'Endgame', name: 'Frontier Spire: Floor 1–3',         bg: 'dungeon_battle_10100.jpg',  waves: 3, enemyLv: 120, zel: 210000, karma: 70000,  exp: 15000, gems: 5,  drops: [60134, 50612, 750003],  enemies: [10017, 20017, 30017] },
    { id: 'spire-f5',       region: 'Endgame', name: 'Frontier Spire: Floor 4–7',         bg: 'dungeon_battle_40700.jpg',  waves: 4, enemyLv: 150, zel: 340000, karma: 115000, exp: 26000, gems: 10, drops: [50612, 750004, 850328], enemies: [40017, 50017, 60017, 40907], ailment: 'paralysis' },
    { id: 'spire-f10',      region: 'Endgame', name: 'Frontier Spire: Apex Floor 10',     bg: 'dungeon_battle_3000000.jpg',waves: 4, enemyLv: 180, zel: 500000, karma: 180000, exp: 40000, gems: 25, drops: [51317, 51147, 750004],  enemies: [50525, 51147, 51167, 51317], ailment: 'curse' },
    { id: 'training-dummy', region: 'Vortex',  name: 'Randall Training Ground (Dummy)',   bg: 'dungeon_battle_100200.jpg', waves: 1, enemyLv: 10,  zel: 1000,   karma: 500,    exp: 100,   gems: 0,  drops: [60134],                 enemies: [60134, 50612] }
  ]);

  // M18 Summoner's Arc (3rd Arc) Weapons — grant global party combat bonuses
  const SUMMONER_WEAPONS = Object.freeze([
    { id: 'ex_deus', name: 'Ex Deus Gladius (Sword)',  hp: 0.15, atk: 0.25, def: 0.15, spark: 0.20, desc: '+25% Party ATK, +15% HP/DEF, +20% Spark' },
    { id: 'longbow', name: 'Aether Longbow (Bow)',     hp: 0.10, atk: 0.20, def: 0.10, spark: 0.45, desc: '+45% Party Spark DMG & +20% ATK' },
    { id: 'spear',   name: 'Valkyrie Spear (Spear)',   hp: 0.20, atk: 0.20, def: 0.20, spark: 0.15, desc: '+20% Party HP/ATK/DEF & +15% Spark' },
    { id: 'axe',     name: 'Titan Battleaxe (Axe)',    hp: 0.25, atk: 0.30, def: 0.10, spark: 0.10, desc: '+30% Party ATK & +25% HP' },
    { id: 'robe',    name: "Summoner's Robe (Robe)",   hp: 0.35, atk: 0.15, def: 0.35, spark: 0.25, desc: '+35% Party HP/DEF & +25% Spark' }
  ]);
  const WEAPON_MAP = new Map(SUMMONER_WEAPONS.map(w => [w.id, w]));
  function getSummonerWeapon(id) { return WEAPON_MAP.get(String(id || '')) || SUMMONER_WEAPONS[0]; }

  // M19 Randall Capital — Achievement Store & Merit Exchange
  const MERIT_SHOP = Object.freeze([
    { id: 'merit_imp',   name: 'Almighty Imp Arton ×2', merit: 1500, units: [50612, 50612], desc: 'Stat-cap Imps (+150 HP / +60 All each)' },
    { id: 'merit_frog',  name: 'Burst Queen ×1',        merit: 2000, units: [750004],       desc: 'BB Level +5 enhancement frog' },
    { id: 'merit_omni',  name: 'Omni Frog ×2',          merit: 1800, units: [750003, 750003], desc: 'BB Level +2 enhancement frogs' },
    { id: 'merit_metal', name: 'Metal God ×3',          merit: 1200, units: [60134, 60134, 60134], desc: 'High-EXP fusion materials' },
    { id: 'merit_gems',  name: 'Summon Ticket (5 Gems)',merit: 4000, gems: 5,               desc: 'Exchange Merit for 5 Summon Gems' }
  ]);
  const MERIT_MAP = new Map(MERIT_SHOP.map(m => [m.id, m]));
  function getMeritItem(id) { return MERIT_MAP.get(String(id || '')) || null; }

  function getUnitLore(def) {
    if (!def) return '';
    const el = (ELEMENTS[def.element] && ELEMENTS[def.element].name) || 'Elemental';
    if (def.role === 'trial') return '“A legendary Trial entity of Grand Gaia whose power tests the resolve of all Summoners.” (' + el + ' · ★' + def.rarity + ')';
    if (def.role === 'hero') return '“One of the Six Heroes of Grand Gaia who stood against the gods in the Great War.” (' + el + ' · ★' + def.rarity + ')';
    if (def.role === 'summon') return '“A famed warrior summoned from the records of Elgaia and Ishgria, wielding ' + def.bbName + '.” (' + el + ' · ★' + def.rarity + ')';
    return '“A native inhabitant encountered across the realms of Grand Gaia and Ishgria.” (' + el + ' · ★' + def.rarity + ')';
  }

  // M20 Randall Capital — Records & Achievements
  const ACHIEVEMENTS = Object.freeze([
    { id: 'ach_first_quest', name: 'First Steps in Grand Gaia', desc: 'Clear any 1 Quest',                    merit: 1000, gems: 2,  type: 'clears', count: 1 },
    { id: 'ach_ten_quests',  name: 'Veteran Summoner',          desc: 'Clear 10 Quests',                      merit: 2500, gems: 5,  type: 'clears', count: 10 },
    { id: 'ach_maxwell',     name: 'Fall of the Creator',       desc: 'Clear Trial 003: Creator Maxwell',     merit: 3000, gems: 5,  type: 'quest',  questId: 't_maxwell' },
    { id: 'ach_karna',       name: 'Emperor of Ishgria',        desc: 'Clear Menon: Holy Emperor Karna Masta',merit: 5000, gems: 10, type: 'quest',  questId: 'i_menon' },
    { id: 'ach_units_20',    name: 'Growing Squad',             desc: 'Own 20 or more Units in Unit Box',     merit: 1500, gems: 3,  type: 'units',  count: 20 },
    { id: 'ach_merit_1k',    name: 'Randall Patron',            desc: 'Hold 1,000 or more Merit Points',      merit: 1000, gems: 2,  type: 'merit',  count: 1000 }
  ]);
  const ACHIEVEMENT_MAP = new Map(ACHIEVEMENTS.map(a => [a.id, a]));
  function getAchievement(id) { return ACHIEVEMENT_MAP.get(String(id || '')) || null; }

  // M17 Elgifs (Equipable 2nd Passive Extra Skills)
  const ELGIFS = Object.freeze([
    { id: 'brave_contemplation', name: 'Brave Contemplation', hp: 0.20, atk: 0.20, def: 0.20, rec: 0.20, spark: 0.25, crit: 0.10, bcTurn: 6,  desc: '+20% All Stats, +25% Spark, +6 BC/turn' },
    { id: 'raging_blade',        name: 'Raging Blade Lv.5',   hp: 0.15, atk: 0.45, def: 0.00, rec: 0.00, spark: 0.50, crit: 0.25, bcTurn: 4,  desc: '+45% ATK, +15% HP, +50% Spark & +25% Crit' },
    { id: 'divine_oracle',       name: 'Divine Oracle Lv.3',  hp: 0.30, atk: 0.30, def: 0.30, rec: 0.30, spark: 0.20, crit: 0.15, bcTurn: 8,  desc: '+30% All Stats, +20% Spark & +8 BC/turn' },
    { id: 'heavenly_bud',        name: 'Heavenly Bud',        hp: 0.10, atk: 0.20, def: 0.10, rec: 0.10, spark: 0.75, crit: 0.10, bcTurn: 6,  desc: '+75% Spark DMG & +20% ATK' },
    { id: 'demonic_life',        name: 'Demonic Life',        hp: 0.40, atk: 0.15, def: 0.40, rec: 0.25, spark: 0.00, crit: 0.00, bcTurn: 10, statusImmune: true, desc: '+40% HP/DEF, +10 BC/turn & Status Immunity' },
    { id: 'tablet_of_ruin',      name: 'Tablet of Ruin',      hp: 0.50, atk: 0.50, def: 0.50, rec: 0.50, spark: 0.50, crit: 0.30, bcTurn: 12, statusImmune: true, desc: '+50% All Stats, +50% Spark & Status Immunity' }
  ]);
  const ELGIF_MAP = new Map(ELGIFS.map(e => [e.id, e]));
  function getElgif(id) { return ELGIF_MAP.get(String(id || '')) || null; }

  // Iconic Brave Frontier Spheres (base + M5 Town Sphere House + M14 Raid craftables)
  const SPHERES = Object.freeze([
    { id: 'dandelga',       name: 'Dandelga',        hp: 0.30, atk: 0.30, def: 0.00, rec: 0.00, bcTurn: 12, spark: 0.00, desc: '+30% HP/ATK, +12 BC/turn' },
    { id: 'lexida',         name: 'Lexida',          hp: 0.30, atk: 0.00, def: 0.00, rec: 0.30, bcTurn: 8,  spark: 0.25, desc: '+30% HP/REC, +25% Spark & HoT' },
    { id: 'drevas',         name: 'Drevas',          hp: 0.30, atk: 0.00, def: 0.30, rec: 0.00, bcTurn: 6,  spark: 0.00, desc: '+30% HP/DEF, Status Immunity', statusImmune: true },
    { id: 'batootha',       name: 'Batootha',        hp: 0.00, atk: 0.30, def: 0.30, rec: 0.00, bcTurn: 6,  spark: 0.50, desc: '+30% ATK/DEF, +50% Spark DMG' },
    { id: 'urias',          name: 'Urias',           hp: 0.00, atk: 0.30, def: 0.00, rec: 0.30, bcTurn: 16, spark: 0.00, desc: '+30% ATK/REC, +16 BC/turn' },
    { id: 'leomurg',        name: 'Leomurg',         hp: 0.30, atk: 0.00, def: 0.30, rec: 0.00, bcTurn: 8,  spark: 0.00, desc: '+30% HP/DEF, Drain Guard' },
    { id: 'malice_jewel',   name: 'Malice Jewel',    hp: 0.30, atk: 0.30, def: 0.30, rec: 0.30, bcTurn: 6,  spark: 0.15, desc: '+30% All Stats' },
    { id: 'heavens_edge',   name: "Heaven's Edge",   hp: 0.50, atk: 0.50, def: 0.50, rec: 0.50, bcTurn: 20, spark: 0.75, desc: '+50% All Stats, +75% Spark & +20 BC/turn' },
    { id: 'sacred_jewel',   name: 'Sacred Jewel',    hp: 0.15, atk: 0.15, def: 0.15, rec: 0.15, bcTurn: 4,  spark: 0.10, desc: '+15% All Stats (Craftable)', craftable: true },
    { id: 'legwand_gem',    name: 'Legwand Gem',     hp: 0.25, atk: 0.25, def: 0.25, rec: 0.25, bcTurn: 8,  spark: 0.20, desc: '+25% All Stats & +8 BC/turn (Craftable)', craftable: true },
    { id: 'buffer_jewel',   name: 'Buffer Jewel',    hp: 0.35, atk: 0.35, def: 0.35, rec: 0.35, bcTurn: 10, spark: 0.25, desc: '+35% All Stats & +25% Spark (Craftable)', craftable: true },
    { id: 'occult_treasure',name: 'Occult Treasure', hp: 0.40, atk: 0.40, def: 0.40, rec: 0.40, bcTurn: 14, spark: 0.35, desc: '+40% All Stats & Status Immunity (Craftable)', craftable: true, statusImmune: true },
    { id: 'beiorgs_armor',  name: "Beiorg's Armor",  hp: 0.45, atk: 0.45, def: 0.45, rec: 0.45, bcTurn: 16, spark: 0.40, desc: '+45% All Stats & +16 BC/turn (Raid Craftable)', craftable: true },
    { id: 'sky_orb',        name: 'Sky Orb',         hp: 0.60, atk: 0.60, def: 0.60, rec: 0.60, bcTurn: 25, spark: 1.00, desc: '+60% All Stats, +100% Spark & Status Immunity (Raid Craftable)', craftable: true, statusImmune: true }
  ]);
  const SPHERE_MAP = new Map(SPHERES.map(s => [s.id, s]));

  // M5/M15 Battle Items (5 classic BF combat consumables with original item_thum icons)
  const BATTLE_ITEMS = Object.freeze([
    { id: 'high_cure',  name: 'High Cure',   icon: '🧪', iconImg: 'content/items/item_high_cure.png',  desc: 'Heal all allies +1,800 HP',              zel: 1500, mats: { herb: 2 } },
    { id: 'fujin',      name: 'Fujin Potion',icon: '⚡', iconImg: 'content/items/item_fujin.png',      desc: 'Fill 1 ally BB gauge to 100%',           zel: 4000, mats: { crystal: 2, feather: 1 } },
    { id: 'revive',     name: 'Revive',      icon: '✨', iconImg: 'content/items/item_revive.png',     desc: 'Revive 1 KO ally at 60% HP',             zel: 3500, mats: { herb: 2, feather: 2 } },
    { id: 'ares_flute', name: "Ares' Flute", icon: '🎵', iconImg: 'content/items/item_ares_flute.png', desc: '+60% BC drop rate for 2 turns',          zel: 2500, mats: { ore: 2, crystal: 1 } },
    { id: 'holy_water', name: 'Holy Water',  icon: '💧', iconImg: 'content/items/item_holy_water.png', desc: 'Cure Poison, Curse & Paralysis (party)', zel: 1200, mats: { herb: 1, ore: 1 } }
  ]);
  const ITEM_MAP = new Map(BATTLE_ITEMS.map(it => [it.id, it]));

  // M5 Town Harvest Facilities & Sphere House Recipes
  const TOWN_FACILITIES = Object.freeze([
    { id: 'river',    name: 'Crystal River',    icon: '🌊', mat: 'herb',    matName: 'Green Herb',   baseKarma: 3000 },
    { id: 'mountain', name: 'Iron Mountain',    icon: '⛰️', mat: 'ore',     matName: 'Karma Ore',    baseKarma: 3500 },
    { id: 'farm',     name: 'Zephyr Farm',      icon: '🌾', mat: 'feather', matName: 'Sky Feather',  baseKarma: 3500 },
    { id: 'tree',     name: 'World Tree',       icon: '🌳', mat: 'crystal', matName: 'Blue Crystal', baseKarma: 4000 }
  ]);

  const SPHERE_RECIPES = Object.freeze([
    { sphereId: 'sacred_jewel',    zel: 12000, karma: 5000,  mats: { herb: 3, ore: 3 } },
    { sphereId: 'legwand_gem',     zel: 28000, karma: 12000, mats: { ore: 5, crystal: 4 } },
    { sphereId: 'buffer_jewel',    zel: 48000, karma: 22000, mats: { ore: 6, crystal: 6, feather: 4 } },
    { sphereId: 'occult_treasure', zel: 80000,  karma: 35000, mats: { herb: 6, ore: 8, crystal: 8, feather: 6 } },
    { sphereId: 'beiorgs_armor',   zel: 140000, karma: 60000, mats: { herb: 8, ore: 10, crystal: 10, feather: 8 } },
    { sphereId: 'sky_orb',         zel: 250000, karma: 100000,mats: { herb: 12, ore: 14, crystal: 14, feather: 12 } }
  ]);

  // Authentic offline Brave Frontier BGM tracks (M5 base + M11 expanded tracks)
  const BGM_TRACKS = Object.freeze({
    home:   'content/sound/bf010_map_grass.mp3',
    battle: 'content/sound/bf011_map_firecave.mp3',
    boss:   'content/sound/bf006_btl_boss.mp3',
    town:   'content/bgm/bgm_town.mp3',
    summon: 'content/bgm/bgm_summon.mp3',
    arena:  'content/bgm/bgm_arena.mp3',
    trial:  'content/bgm/bgm_trial.mp3'
  });

  const SUMMON_GATE_BG = 'content/gacha/summon_gate_bg.png';

  // M12: Friend / Helper 6th Squad Slot Leaders (Dual Leader Skill)
  const FRIEND_HELPERS = Object.freeze([
    { id: 'helper-avant',   friendName: 'LeonZai',   unitId: 10757, typing: 'Breaker',  sphereId: 'dandelga' },
    { id: 'helper-krantz',  friendName: 'Ushi',      unitId: 50757, typing: 'Anima',    sphereId: 'malice_jewel' },
    { id: 'helper-zelnite', friendName: 'Xerte',     unitId: 30447, typing: 'Anima',    sphereId: 'heavens_edge' },
    { id: 'helper-maxwell', friendName: 'Linathan',  unitId: 51147, typing: 'Lord',     sphereId: 'heavens_edge' },
    { id: 'helper-selena',  friendName: 'CakesXD',   unitId: 20017, typing: 'Anima',    sphereId: 'lexida' },
    { id: 'helper-vargas',  friendName: 'Milko',     unitId: 10017, typing: 'Breaker',  sphereId: 'dandelga' }
  ]);

  // Evolution paths (Six Heroes 2★/6★ -> 7★, plus Trial Bosses -> 8★ Omni)
  const EVOLUTIONS = Object.freeze({
    10011: { to: 10016, minLv: 10, zel: 10000 },
    10015: { to: 10016, minLv: 40, zel: 30000 },
    10016: { to: 10017, minLv: 40, zel: 50000 },
    20011: { to: 20016, minLv: 10, zel: 10000 },
    20015: { to: 20016, minLv: 40, zel: 30000 },
    20016: { to: 20017, minLv: 40, zel: 50000 },
    30011: { to: 30016, minLv: 10, zel: 10000 },
    30015: { to: 30016, minLv: 40, zel: 30000 },
    30016: { to: 30017, minLv: 40, zel: 50000 },
    40011: { to: 40016, minLv: 10, zel: 10000 },
    40015: { to: 40016, minLv: 40, zel: 30000 },
    40016: { to: 40017, minLv: 40, zel: 50000 },
    50011: { to: 50016, minLv: 10, zel: 10000 },
    50015: { to: 50016, minLv: 40, zel: 30000 },
    50016: { to: 50017, minLv: 40, zel: 50000 },
    60011: { to: 60016, minLv: 10, zel: 10000 },
    60015: { to: 60016, minLv: 40, zel: 30000 },
    60016: { to: 60017, minLv: 40, zel: 50000 },
    50525: { to: 51147, minLv: 60, zel: 100000 },
    60425: { to: 61107, minLv: 60, zel: 100000 }
  });

  function elementMultiplier(atkEl, defEl) {
    if ((atkEl === 'fire' && defEl === 'earth') || (atkEl === 'earth' && defEl === 'thunder') ||
        (atkEl === 'thunder' && defEl === 'water') || (atkEl === 'water' && defEl === 'fire')) return 1.5;
    if ((defEl === 'fire' && atkEl === 'earth') || (defEl === 'earth' && atkEl === 'thunder') ||
        (defEl === 'thunder' && atkEl === 'water') || (defEl === 'water' && atkEl === 'fire')) return 0.75;
    if ((atkEl === 'light' && defEl === 'dark') || (atkEl === 'dark' && defEl === 'light')) return 1.3;
    return 1.0;
  }

  function resolveUnitId(unitId) {
    const id = Number(unitId);
    return LEGACY_UNIT_ID_MAP[id] || id;
  }

  function getUnit(unitId) {
    return UNIT_MAP.get(resolveUnitId(unitId)) || null;
  }

  function getSphere(sphereId) {
    return sphereId ? (SPHERE_MAP.get(String(sphereId)) || null) : null;
  }

  function getItem(itemId) {
    return itemId ? (ITEM_MAP.get(String(itemId)) || null) : null;
  }

  function getEvolution(unitId) {
    return EVOLUTIONS[Number(unitId)] || null;
  }

  function getAtlasInfo(unitId) {
    const id = Number(unitId);
    const direct = UNIT_ATLAS_MAP[id];
    if (direct && SPRITE_ATLASES[direct]) return SPRITE_ATLASES[direct];
    return null;
  }

  // Parse a unit's Leader Skill string into structured combat modifiers
  function parseLeaderSkill(def) {
    const out = { name: (def && def.ls) || 'None', hp: 0, atk: 0, def: 0, rec: 0, spark: 0, crit: 0, bcFill: 0, mitigate: 0 };
    if (!def || !def.ls) return out;
    const txt = String(def.ls);
    const pct = (re) => { const m = txt.match(re); return m ? Math.min(1.5, parseInt(m[1], 10) / 100) : 0; };
    const allM = pct(/\+(\d+)%\s*All/i);
    if (allM) { out.hp += allM; out.atk += allM; out.def += allM; out.rec += allM; }
    const hpAtk = pct(/\+(\d+)%\s*(?:Fire|Water|Earth|Thunder|Light|Dark)?\s*HP\/ATK/i);
    if (hpAtk) { out.hp += hpAtk; out.atk += hpAtk; }
    const atkDef = pct(/\+(\d+)%\s*(?:Fire|Water|Earth|Thunder|Light|Dark)?\s*ATK\/DEF/i);
    if (atkDef) { out.atk += atkDef; out.def += atkDef; }
    if (!allM && !hpAtk) out.hp += pct(/\+(\d+)%\s*(?:Fire|Water|Earth|Thunder|Light|Dark)?\s*HP(?!\/)/i);
    if (!allM && !hpAtk && !atkDef) out.atk += pct(/\+(\d+)%\s*(?:Fire|Water|Earth|Thunder|Light|Dark)?\s*ATK(?!\/)/i);
    if (!allM && !atkDef) out.def += pct(/\+(\d+)%\s*(?:Fire|Water|Earth|Thunder|Light|Dark)?\s*DEF/i);
    out.spark += pct(/\+(\d+)%\s*Spark/i);
    out.crit += pct(/\+(\d+)%\s*Crit/i);
    if (/BB\s*Fill|BC|Gauge/i.test(txt)) out.bcFill += 0.25;
    if (/Mitigat/i.test(txt)) out.mitigate = 0.15;
    // Ensure every playable leader provides at least a modest stat aura
    if (!out.hp && !out.atk && !out.spark && !out.crit && !out.bcFill) {
      out.hp = 0.20; out.atk = 0.20;
    }
    return out;
  }

  // Determine BB/SBB tactical role (50% Mitigation, Heal/Cleanse, Spark/Crit buff)
  function getCombatRole(def) {
    if (!def) return { mitigate: false, heal: false, cleanse: false };
    const txt = `${def.name || ''} ${def.bbName || ''} ${def.ls || ''}`.toLowerCase();
    const mitigate = /mitigat|magress|krantz|elimo|darvanshel|shera|aegis|sanctuary|fortress|guardian|shield|emperor magress/.test(txt);
    const heal = /selena|elimo|krantz|tree|altri|tilith|heal|sanctuary|blessing|grace|aqua|zero/.test(txt);
    const cleanse = heal || /drevas|lance|sanctuary|holy|purif/.test(txt);
    return { mitigate, heal, cleanse };
  }

  // M6: Offline Arena Ranks & AI Challengers
  const ARENA_RANKS = Object.freeze([
    { name: 'Novice',     minAbp: 0,     gemReward: 0 },
    { name: 'Tactician',  minAbp: 1000,  gemReward: 2 },
    { name: 'Gladiator',  minAbp: 3000,  gemReward: 3 },
    { name: 'Archmage',   minAbp: 7000,  gemReward: 4 },
    { name: 'Khaos',      minAbp: 15000, gemReward: 5 },
    { name: 'Skywalker',  minAbp: 30000, gemReward: 8 },
    { name: 'Thanatos',   minAbp: 60000, gemReward: 15 }
  ]);

  const ARENA_OPPONENTS = Object.freeze([
    { id: 'arena-rookie',     name: 'Vanguard Squad',    tier: 'Rookie',     lv: 28, abpWin: 350, zel: 12000, karma: 3000, bg: 'dungeon_battle_arena.jpg', enemies: [10015, 20015, 30015, 40015, 50015] },
    { id: 'arena-challenger', name: 'Imperial Guard',    tier: 'Challenger', lv: 58, abpWin: 650, zel: 26000, karma: 6500, bg: 'dungeon_battle_arena.jpg', enemies: [10025, 20025, 40025, 50025, 60025] },
    { id: 'arena-champion',   name: 'Omni Legends',      tier: 'Champion',   lv: 92, abpWin: 1100, zel: 52000, karma: 14000, bg: 'dungeon_battle_arena.jpg', enemies: [50757, 60527, 10607, 20577, 50917] }
  ]);

  // M6: Frontier Hunter Multi-Stage Courses
  const FH_STAGES = Object.freeze([
    { id: 'fh-entrance', name: 'FH Entrance',  waves: 3, enemyLv: 30, bg: 'dungeon_battle_colosseum.jpg', targetScore: 80000,  zel: 25000,  karma: 8000,  gems: 2, enemies: [10015, 20015, 30015, 40015] },
    { id: 'fh-middle',   name: 'FH Middle',    waves: 4, enemyLv: 55, bg: 'dungeon_battle_colosseum.jpg', targetScore: 180000, zel: 48000,  karma: 16000, gems: 3, enemies: [10025, 20025, 30025, 50025, 60025] },
    { id: 'fh-end',      name: 'FH End',       waves: 4, enemyLv: 78, bg: 'dungeon_battle_colosseum.jpg', targetScore: 320000, zel: 85000,  karma: 28000, gems: 5, enemies: [30447, 50757, 60527, 60667] },
    { id: 'fh-terminus', name: 'FH Terminus',  waves: 5, enemyLv: 100,bg: 'dungeon_battle_colosseum.jpg', targetScore: 550000, zel: 140000, karma: 48000, gems: 8, enemies: [50525, 60425, 50917, 50757, 60527] }
  ]);

  // M6: Omni (8★) SP Enhancement Options (max 100 SP per unit)
  const OMNI_SP_OPTIONS = Object.freeze([
    { id: 'sp_all20',  name: '+20% All Stats',              cost: 20, zel: 25000, karma: 8000,  hp: 0.20, atk: 0.20, def: 0.20, rec: 0.20, spark: 0,    crit: 0,    bcTurn: 0, statusImmune: false },
    { id: 'sp_spark50',name: '+50% Spark Damage',           cost: 30, zel: 35000, karma: 12000, hp: 0,    atk: 0,    def: 0,    rec: 0,    spark: 0.50, crit: 0,    bcTurn: 0, statusImmune: false },
    { id: 'sp_critbc', name: '+30% Crit & +10 BC/turn',     cost: 25, zel: 30000, karma: 10000, hp: 0,    atk: 0,    def: 0,    rec: 0,    spark: 0,    crit: 0.30, bcTurn: 10,statusImmune: false },
    { id: 'sp_immune', name: 'Status Immunity & +15% HP',   cost: 25, zel: 30000, karma: 10000, hp: 0.15, atk: 0,    def: 0,    rec: 0,    spark: 0,    crit: 0,    bcTurn: 0, statusImmune: true }
  ]);
  const SP_OPT_MAP = new Map(OMNI_SP_OPTIONS.map(o => [o.id, o]));

  function getSpOption(optId) {
    return optId ? (SP_OPT_MAP.get(String(optId)) || null) : null;
  }

  function getArenaRank(abp) {
    const val = Number(abp || 0);
    let rank = ARENA_RANKS[0];
    for (const r of ARENA_RANKS) { if (val >= r.minAbp) rank = r; }
    const idx = ARENA_RANKS.indexOf(rank);
    const next = ARENA_RANKS[idx + 1] || null;
    return { index: idx, name: rank.name, minAbp: rank.minAbp, nextAbp: next ? next.minAbp : null, nextName: next ? next.name : 'MAX' };
  }

  // M7/M8: Ultimate Brave Burst — third BB gauge tier for 7★ and Omni (8★) units
  const UBB_MIN_RARITY = 7;
  const UBB_GAUGE = 300;

  function hasUbb(def) {
    return !!def && def.maxLv > 1 && def.rarity >= UBB_MIN_RARITY;
  }

  // M8: Authentic per-unit UBB profiles (Six Heroes, Mitigators, Trial Bosses, Fan Favorites)
  const UBB_KITS = Object.freeze({
    10016: { name: 'Ignis Halcyon',       mult: 5.4, miti: 0.75, atkBuff: 1.50, sparkBuff: 1.00, critBuff: 0,    healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.4× AoE · +150% ATK · +100% Spark · 75% MITI (2t)' },
    10017: { name: 'Flame Legend',        mult: 5.8, miti: 0.75, atkBuff: 1.80, sparkBuff: 1.20, critBuff: 0,    healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.8× AoE · +180% ATK · +120% Spark · 75% MITI (2t)' },
    20016: { name: 'Absolute Zero',       mult: 4.5, miti: 0.75, atkBuff: 1.00, sparkBuff: 0,    critBuff: 0,    healPct: 1.00, turns: 2, angelIdol: true,  bcFill: 25, desc: '4.5× AoE · Full Heal + Cleanse · Party Angel Idol · 75% MITI (2t)' },
    20017: { name: 'Crystalline Grace',   mult: 4.8, miti: 0.75, atkBuff: 1.00, sparkBuff: 0,    critBuff: 0,    healPct: 1.00, turns: 3, angelIdol: true,  bcFill: 35, desc: '4.8× AoE · Full Heal + Cleanse · Party Angel Idol · 75% MITI (3t)' },
    30016: { name: "Gaia's Verdict",      mult: 4.8, miti: 0.75, atkBuff: 1.10, sparkBuff: 0,    critBuff: 0,    healPct: 0.65, turns: 3, angelIdol: false, bcFill: 20, desc: '4.8× AoE · 75% MITI (3t) · 65% Heal + Status Immunity' },
    30017: { name: 'Drevas Sanctuary',    mult: 5.0, miti: 0.75, atkBuff: 1.25, sparkBuff: 0.50, critBuff: 0,    healPct: 0.75, turns: 3, angelIdol: false, bcFill: 25, desc: '5.0× AoE · 75% MITI (3t) · 75% Heal + Cleanse + +50% Spark' },
    40016: { name: 'Spark Sovereign',     mult: 5.5, miti: 0.75, atkBuff: 1.20, sparkBuff: 1.50, critBuff: 0.80, healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.5× AoE · +150% Spark · +80% Crit · 75% MITI (2t)' },
    40017: { name: 'Batootha Tempest',    mult: 5.9, miti: 0.75, atkBuff: 1.40, sparkBuff: 1.80, critBuff: 1.00, healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.9× AoE · +180% Spark · +100% Crit · 75% MITI (2t)' },
    50016: { name: 'Radiant Dawn',        mult: 5.0, miti: 0.75, atkBuff: 1.25, sparkBuff: 0.40, critBuff: 0,    healPct: 0.50, turns: 2, angelIdol: false, bcFill: 60, desc: '5.0× AoE · +60 BC Party Fill · +125% ATK · 75% MITI (2t)' },
    50017: { name: 'Urias Ascendant',     mult: 5.3, miti: 0.75, atkBuff: 1.40, sparkBuff: 0.60, critBuff: 0,    healPct: 0.60, turns: 3, angelIdol: false, bcFill: 80, desc: '5.3× AoE · +80 BC Party Fill · +140% ATK · 75% MITI (3t)' },
    60016: { name: 'Abyssal Fortress',    mult: 4.6, miti: 1.00, atkBuff: 1.00, sparkBuff: 0,    critBuff: 0,    healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '4.6× AoE · 100% MITIGATION (2t) · 50% Heal + Cleanse' },
    60017: { name: 'Black Emperor Aegis', mult: 4.9, miti: 1.00, atkBuff: 1.20, sparkBuff: 0,    critBuff: 0,    healPct: 0.60, turns: 2, angelIdol: false, bcFill: 15, desc: '4.9× AoE · 100% MITIGATION (2t) · 60% Heal + Cleanse' },
    50757: { name: 'Luminous Sanctuary',  mult: 4.8, miti: 0.75, atkBuff: 1.00, sparkBuff: 0,    critBuff: 0,    healPct: 1.00, turns: 3, angelIdol: true,  bcFill: 30, desc: '4.8× AoE · 75% MITI (3t) · Full Heal + Cleanse + Angel Idol' },
    51147: { name: 'Endless Creation',    mult: 6.2, miti: 0.75, atkBuff: 1.60, sparkBuff: 1.20, critBuff: 1.50, healPct: 0.50, turns: 2, angelIdol: false, bcFill: 20, desc: '6.2× AoE · +160% ATK · +150% Crit · +120% Spark (2t)' },
    61107: { name: 'Malevolent Endless',  mult: 5.4, miti: 0.75, atkBuff: 1.30, sparkBuff: 0.60, critBuff: 0,    healPct: 0.60, turns: 3, angelIdol: false, bcFill: 30, desc: '5.4× AoE · 75% MITI (3t) · +130% ATK · +30 BC Fill' },
    60527: { name: 'Scythe Nocturne',     mult: 5.4, miti: 0.75, atkBuff: 1.30, sparkBuff: 1.40, critBuff: 0,    healPct: 0.50, turns: 3, angelIdol: false, bcFill: 40, desc: '5.4× AoE · +140% Spark · +40 BC Fill · 75% MITI (3t)' },
    30447: { name: 'Phantom Mirage',      mult: 5.0, miti: 0.75, atkBuff: 1.15, sparkBuff: 0.50, critBuff: 0,    healPct: 0.70, turns: 3, angelIdol: false, bcFill: 75, desc: '5.0× AoE · +75 BC Fill · 70% Heal · 75% MITI (3t)' },
    50917: { name: 'Celestial Crown',     mult: 5.5, miti: 0.75, atkBuff: 1.50, sparkBuff: 1.30, critBuff: 0.50, healPct: 0.60, turns: 3, angelIdol: false, bcFill: 50, desc: '5.5× AoE · +150% ATK · +130% Spark · +50 BC (3t)' }
  });

  const ELEMENT_UBB_FALLBACK = Object.freeze({
    fire:    { name: 'Inferno Overdrive',  mult: 5.3, miti: 0.75, atkBuff: 1.40, sparkBuff: 0.60, critBuff: 0.30, healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.3× AoE · +140% ATK · +60% Spark · 75% MITI (2t)' },
    water:   { name: 'Tidal Aegis',        mult: 4.8, miti: 0.75, atkBuff: 1.00, sparkBuff: 0,    critBuff: 0,    healPct: 0.85, turns: 3, angelIdol: true,  bcFill: 20, desc: '4.8× AoE · 85% Heal + Cleanse · Party Angel Idol · 75% MITI (3t)' },
    earth:   { name: 'Terra Bastion',      mult: 5.0, miti: 0.75, atkBuff: 1.15, sparkBuff: 0.40, critBuff: 0,    healPct: 0.65, turns: 3, angelIdol: false, bcFill: 25, desc: '5.0× AoE · 75% MITI (3t) · 65% Heal + Cleanse' },
    thunder: { name: 'Volt Cataclysm',     mult: 5.4, miti: 0.75, atkBuff: 1.25, sparkBuff: 1.20, critBuff: 0.60, healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.4× AoE · +120% Spark · +60% Crit · 75% MITI (2t)' },
    light:   { name: 'Solar Benediction',  mult: 5.1, miti: 0.75, atkBuff: 1.20, sparkBuff: 0.50, critBuff: 0,    healPct: 0.70, turns: 2, angelIdol: false, bcFill: 50, desc: '5.1× AoE · +50 BC Fill · 70% Heal · 75% MITI (2t)' },
    dark:    { name: 'Eclipse Oblivion',   mult: 5.6, miti: 0.75, atkBuff: 1.50, sparkBuff: 0.80, critBuff: 0.40, healPct: 0.50, turns: 2, angelIdol: false, bcFill: 0,  desc: '5.6× AoE · +150% ATK · +80% Spark · 75% MITI (2t)' }
  });

  function getUbbEffect(def) {
    if (!hasUbb(def)) return null;
    return UBB_KITS[def.id] || ELEMENT_UBB_FALLBACK[def.element] || ELEMENT_UBB_FALLBACK.fire;
  }

  // M7/M8: Extra Skills — element baseline + signature named Extra Skills for iconic 7★/Omni units
  const EXTRA_SKILLS = Object.freeze({
    fire:    { name: 'Blazing Resolve',   atk: 0.25, hp: 0.10, def: 0,    rec: 0,    crit: 0.10, spark: 0,    bcTurn: 0, desc: '+25% ATK, +10% HP, +10% Crit' },
    water:   { name: 'Glacial Bastion',   atk: 0,    hp: 0.15, def: 0.20, rec: 0.10, crit: 0,    spark: 0,    bcTurn: 4, desc: '+15% HP, +20% DEF, +10% REC, +4 BC/turn' },
    earth:   { name: 'Verdant Fortitude', atk: 0,    hp: 0.25, def: 0.15, rec: 0,    crit: 0,    spark: 0,    bcTurn: 0, desc: '+25% HP, +15% DEF' },
    thunder: { name: 'Storm Momentum',    atk: 0.15, hp: 0,    def: 0,    rec: 0,    crit: 0.15, spark: 0.20, bcTurn: 0, desc: '+15% ATK, +15% Crit, +20% Spark' },
    light:   { name: 'Radiant Grace',     atk: 0.10, hp: 0.10, def: 0.10, rec: 0.20, crit: 0,    spark: 0,    bcTurn: 2, desc: '+10% ATK/HP/DEF, +20% REC, +2 BC/turn' },
    dark:    { name: 'Abyssal Hunger',    atk: 0.30, hp: 0,    def: 0,    rec: 0,    crit: 0,    spark: 0.15, bcTurn: 0, desc: '+30% ATK, +15% Spark' }
  });

  const SIGNATURE_EXTRA_SKILLS = Object.freeze({
    10017: { name: 'Dandelga Resonance',  atk: 0.25, hp: 0.20, def: 0,    rec: 0,    crit: 0.20, spark: 0.20, bcTurn: 4, desc: '+25% ATK, +20% HP/Crit/Spark, +4 BC/turn' },
    20017: { name: 'Lexida Grace',        atk: 0,    hp: 0.25, def: 0.25, rec: 0.20, crit: 0,    spark: 0.15, bcTurn: 6, angelIdol: true, desc: '+25% HP/DEF, +20% REC, +6 BC/turn & Self Angel Idol' },
    30017: { name: 'Drevas Oath',         atk: 0.10, hp: 0.35, def: 0.25, rec: 0,    crit: 0,    spark: 0,    bcTurn: 4, statusImmune: true, desc: '+35% HP, +25% DEF, Status Immunity & +4 BC/turn' },
    40017: { name: 'Batootha Surge',      atk: 0.30, hp: 0.10, def: 0,    rec: 0,    crit: 0.25, spark: 0.40, bcTurn: 0, desc: '+30% ATK, +25% Crit, +40% Spark DMG' },
    50017: { name: 'Urias Radiance',      atk: 0.20, hp: 0.20, def: 0.20, rec: 0.20, crit: 0,    spark: 0.15, bcTurn: 8, desc: '+20% All Stats, +15% Spark & +8 BC/turn' },
    60017: { name: 'Leomurg Aegis',       atk: 0.25, hp: 0.30, def: 0.30, rec: 0,    crit: 0,    spark: 0,    bcTurn: 4, desc: '+30% HP/DEF, +25% ATK & +4 BC/turn' },
    50757: { name: 'Sacred Vow',          atk: 0.20, hp: 0.25, def: 0.25, rec: 0.25, crit: 0,    spark: 0,    bcTurn: 8, statusImmune: true, desc: '+25% HP/DEF/REC, Status Immunity & +8 BC/turn' },
    51147: { name: 'Power of Creation',   atk: 0.40, hp: 0.25, def: 0.15, rec: 0.15, crit: 0.35, spark: 0.30, bcTurn: 6, desc: '+40% ATK, +35% Crit, +30% Spark & +6 BC/turn' },
    60527: { name: 'Scythe Mistress',     atk: 0.35, hp: 0.20, def: 0,    rec: 0,    crit: 0.15, spark: 0.35, bcTurn: 6, desc: '+35% ATK/Spark, +20% HP & +6 BC/turn' }
  });

  function getExtraSkill(def) {
    if (!hasUbb(def)) return null;
    if (SIGNATURE_EXTRA_SKILLS[def.id]) return SIGNATURE_EXTRA_SKILLS[def.id];
    const base = EXTRA_SKILLS[def.element];
    if (!base) return null;
    // Omni (8★) units carry an empowered Extra Skill (+50% potency)
    const k = def.rarity >= 8 ? 1.5 : 1;
    const r = v => Math.round(v * k * 100) / 100;
    return Object.freeze({
      name: (def.rarity >= 8 ? 'Omni ' : '') + base.name,
      atk: r(base.atk), hp: r(base.hp), def: r(base.def), rec: r(base.rec),
      crit: r(base.crit), spark: r(base.spark), bcTurn: Math.round(base.bcTurn * k),
      desc: def.rarity >= 8 ? base.desc + ' (Omni ×1.5)' : base.desc
    });
  }

  // M8: Authentic Trial Boss Turn-Count & HP-Threshold AI
  const TRIAL_AI = Object.freeze({
    'trial-001': { hp50: { name: 'Blue Execution',  mult: 2.1, aoe: true,  desc: 'Karl unleashes Blue Execution!' } },
    'trial-002': { hp50: { name: 'Apocalypse Zero', mult: 2.3, aoe: true,  desc: 'Grahdens unleashes Apocalypse Zero!' } },
    'trial-003': {
      turn4: { name: 'Sacred Song',  angelIdol: true, mult: 1.5, aoe: false, desc: 'Maxwell chants Sacred Song (Angel Idol granted)!' },
      turn5: { name: 'Destiny Rune', mult: 2.4, aoe: false, desc: 'Maxwell casts Destiny Rune! (Guard/Mitigate!)' },
      hp50:  { name: 'Endless',      mult: 2.6, aoe: true,  desc: 'MAXWELL UNLEASHES ENDLESS!' }
    },
    'trial-004': {
      turn4: { name: 'Deadly End',   mult: 2.2, aoe: false, desc: 'Cardes strikes with Deadly End!' },
      hp50:  { name: 'Endless',      mult: 2.5, aoe: true,  desc: 'CARDES UNLEASHES ENDLESS!' }
    },
    'trial-005': {
      turn4: { name: 'Glorious',     mult: 2.6, aoe: true,  desc: 'Zevalhua unleashes Glorious! (Mitigate!)' },
      hp50:  { name: 'Endless',      mult: 2.7, aoe: true,  desc: 'ZEVALHUA UNLEASHES ENDLESS!' }
    },
    'trial-006': {
      turn5: { name: 'Void Casualty',mult: 2.8, aoe: false, desc: 'Afla Dilith strikes with Void Casualty!' },
      hp50:  { name: 'Endless',      mult: 2.8, aoe: true,  desc: 'AFLA DILITH UNLEASHES ENDLESS!' }
    },
    'trial-007': {
      turn4: { name: 'Radiant Blink',mult: 2.5, aoe: true,  desc: 'Oracle Knight Ark unleashes Radiant Blink!' },
      hp50:  { name: 'Brave Theory', mult: 2.9, aoe: true,  desc: 'ARK UNLEASHES BRAVE THEORY!' }
    },
    'trial-008': {
      turn4: { name: 'Lost Soul',    mult: 2.7, aoe: false, desc: 'Sacred God Lucius casts Lost Soul!' },
      hp50:  { name: 'Galaxy',       mult: 3.1, aoe: true,  desc: 'LUCIUS UNLEASHES GALAXY!' }
    },
    'ishgria-4': {
      turn4: { name: 'End of Creation', mult: 3.0, aoe: true, desc: 'KARNA MASTA CASTS END OF CREATION! (Mitigate!)' },
      hp50:  { name: "Holy Emperor's Wrath", mult: 3.4, aoe: true, desc: 'KARNA MASTA UNLEASHES HOLY EMPEROR WRATH!' }
    },
    'sz-seria': {
      turn4: { name: 'Crimson Phoenix', mult: 2.9, aoe: true, desc: 'SERIA UNLEASHES CRIMSON PHOENIX!' },
      hp50:  { name: 'Blazing Pride',   mult: 3.3, aoe: true, desc: 'SERIA IGNITES BLAZING PRIDE!' }
    },
    'sz-maxwell': {
      turn4: { name: 'Sacred Song EX',  angelIdol: true, mult: 1.8, aoe: false, desc: 'INCEPTION MAXWELL CHANTS SACRED SONG EX!' },
      hp50:  { name: 'Eternal Genesis', mult: 3.6, aoe: true, desc: 'INCEPTION MAXWELL CASTS ETERNAL GENESIS!' }
    },
    'sz-alza': {
      turn4: { name: 'Divine Judgment', mult: 3.2, aoe: true, desc: 'ALZA MASTA DECREES DIVINE JUDGMENT!' },
      hp50:  { name: 'Ruinous Creation',mult: 3.8, aoe: true, desc: 'ALZA MASTA UNLEASHES RUINOUS CREATION!' }
    }
  });

  // M23 Classic Story & Boss Dialogue Cutscenes
  const BOSS_DIALOGUES = Object.freeze({
    'q1':             { speaker: 'Tilith',          line: 'Welcome to Grand Gaia, Summoner! Let’s test your squad in Mistral!' },
    'trial-001':      { speaker: 'Karl',            line: 'No holding back, my friend — show me the strength of your Summoner arts!' },
    'trial-002':      { speaker: 'Elder Grahdens',  line: 'Ho ho ho! Let us see if your squad can weather Apocalypse Zero!' },
    'trial-003':      { speaker: 'Creator Maxwell', line: 'I am the Creator. Witness the Endless judgment of the Four Fallen Gods!' },
    'ishgria-4':      { speaker: 'Karna Masta',     line: 'Foolish mortal... you dare challenge the Holy Emperor in Menon?!' },
    'sz-seria':       { speaker: 'Seria',           line: 'Don’t get cocky just because you’re a Summoner! Here I come!' },
    'sz-maxwell':     { speaker: 'Inception Maxwell', line: 'Creation begins anew. Show me the resolve of the Omni era!' },
    'sz-alza':        { speaker: 'Alza Masta',      line: 'All realms bow before Divine Judgment. Face the true ruler of the gods!' },
    'training-dummy': { speaker: 'Randall Instructor', line: 'Training Ground active! Practice Spark chains, Overdrive, and UBB nukes freely.' }
  });

  // M7: Brave Burst 2022 Login Campaign (25 days; original Feb 2022 Global calendar art).
  // Rewards are this offline build's equivalents of the icons shown.
  const LOGIN_DAYS = 25;
  const LOGIN_CAMPAIGN = Object.freeze([
    { day: 1,  label: '1 Gem + 200 Karma',       gems: 1, karma: 200 },
    { day: 2,  label: 'Mystery Rainbow Unit',    randomUnit: 7 },
    { day: 3,  label: '1 Gem + 200 Karma',       gems: 1, karma: 200 },
    { day: 4,  label: 'Fujin ×1 + Ares\' Flute ×2', items: { fujin: 1, ares_flute: 2 } },
    { day: 5,  label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 6,  label: 'Summon Ticket (5 Gems)',  gems: 5 },
    { day: 7,  label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 8,  label: 'Imp Trio',                units: [40432, 10452, 20442] },
    { day: 9,  label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 10, label: '200,000 Zel',             zel: 200000 },
    { day: 11, label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 12, label: 'Summon Ticket (5 Gems)',  gems: 5 },
    { day: 13, label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 14, label: 'Burst Queen',             units: [750004] },
    { day: 15, label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 16, label: 'Almighty Imp ×3',         units: [50612, 50612, 50612] },
    { day: 17, label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 18, label: 'Metal God ×5 + High Cure ×5', units: [60134, 60134, 60134, 60134, 60134], items: { high_cure: 5 } },
    { day: 19, label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 20, label: 'Summon Ticket (5 Gems)',  gems: 5 },
    { day: 21, label: '1 Gem + 400 Karma',       gems: 1, karma: 400 },
    { day: 22, label: 'Omni Frog',               units: [750003] },
    { day: 23, label: '1 Gem + 500 Karma',       gems: 1, karma: 500 },
    { day: 24, label: 'Hero Selector (Omni Unit)', randomUnit: 8 },
    { day: 25, label: '1 Gem + 500 Karma',       gems: 1, karma: 500 }
  ]);

  function loginIconPath(day) {
    return 'content/logincampaign/Feb2022_login_icon_day' + day + '.png';
  }

  function portraitPath(unitId) {
    return 'content/unit_archive/unit_ills_thum_' + resolveUnitId(unitId) + '.png';
  }

  function fullArtPath(unitId) {
    return 'content/unit_full/unit_ills_full_' + resolveUnitId(unitId) + '.png';
  }

  function atlasPath(atlasId) {
    return 'content/sprite_atlas/unit_anime_atlas_' + atlasId + '.png';
  }

  return Object.freeze({
    ELEMENTS,
    TYPINGS,
    UNITS,
    UNIT_MAP,
    SUMMON_POOL,
    SPRITE_ATLASES,
    LEGACY_UNIT_ID_MAP,
    UNIT_ATLAS_MAP,
    QUESTS,
    SPHERES,
    ELGIFS,
    SUMMONER_WEAPONS,
    MERIT_SHOP,
    ACHIEVEMENTS,
    BATTLE_ITEMS,
    TOWN_FACILITIES,
    SPHERE_RECIPES,
    BGM_TRACKS,
    SUMMON_GATE_BG,
    FRIEND_HELPERS,
    ARENA_RANKS,
    ARENA_OPPONENTS,
    FH_STAGES,
    OMNI_SP_OPTIONS,
    EVOLUTIONS,
    UBB_MIN_RARITY,
    UBB_GAUGE,
    UBB_KITS,
    EXTRA_SKILLS,
    SIGNATURE_EXTRA_SKILLS,
    TRIAL_AI,
    BOSS_DIALOGUES,
    LOGIN_DAYS,
    LOGIN_CAMPAIGN,
    hasUbb,
    getUbbEffect,
    getExtraSkill,
    loginIconPath,
    resolveUnitId,
    getUnit,
    getSphere,
    getElgif,
    getSummonerWeapon,
    getMeritItem,
    getAchievement,
    getUnitLore,
    getItem,
    getSpOption,
    getArenaRank,
    getEvolution,
    getAtlasInfo,
    parseLeaderSkill,
    getCombatRole,
    elementMultiplier,
    portraitPath,
    fullArtPath,
    atlasPath
  });
});
