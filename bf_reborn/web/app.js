'use strict';
(() => {
  const C = window.BFRebornCatalog;
  const E = window.BFRebornEngine;
  const Store = window.BFRebornStore;
  const $ = id => document.getElementById(id);

  let state = null;
  let saving = false;
  let recovering = false;
  let activeScreen = 'home';
  let boxPage = 0;
  let individualMode = false;
  let selectedSquadSlot = 0;
  let pendingConfirm = null;
  let battle = null;
  let battleAnimId = null;

  const num = n => Number(n || 0).toLocaleString();
  function toast(msg) {
    $('toast').textContent = msg || '';
    if (msg) setTimeout(() => { if ($('toast').textContent === msg) $('toast').textContent = ''; }, 3200);
  }
  function el(tag, cls, txt) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt !== undefined) n.textContent = txt;
    return n;
  }

  // Recovery snapshots stay local. Android uses the system document picker;
  // browsers use a local Blob download. Neither path uploads anything.
  function saveRecoveryFile(text) {
    if (window.RebornRecovery && typeof window.RebornRecovery.saveJson === 'function') {
      window.RebornRecovery.saveJson(text);
      return;
    }
    const url = URL.createObjectURL(new Blob([text], { type: 'application/json' }));
    const a = el('a');
    a.href = url;
    a.download = 'BF_Reborn_Recovery.json';
    // The startup recovery dialog deliberately blocks background clicks.
    // Keep the download activation within that permitted dialog surface.
    a.hidden = true;
    const dialog = $('dlg-confirm');
    (dialog.open ? dialog : document.body).append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  window.bfRebornRecoveryExportResult = message => toast(String(message));

  function addRecoveryExport(parent, report) {
    const text = JSON.stringify(report, null, 2);
    const box = el('textarea', 'save-textarea');
    box.id = 'recovery-json';
    box.rows = 5;
    box.readOnly = true;
    box.hidden = true;
    box.setAttribute('aria-label', 'Recovery diagnostic JSON');
    const row = el('div', 'formrow');
    const show = el('button', 'bf-btn sm', 'View recovery JSON');
    show.id = 'btn-view-recovery';
    show.onclick = () => { box.value = text; box.hidden = false; box.select(); };
    const file = el('button', 'bf-btn sm gold', 'Save recovery file');
    file.id = 'btn-save-recovery-file';
    file.onclick = () => saveRecoveryFile(text);
    row.append(show, file);
    parent.append(el('p', 'muted', 'Recovery JSON is diagnostic, not a normal import. Keep it private. Unsupported structured-clone values are marked, not silently changed.'), row, box);
  }


  function makePortrait(unitId, element) {
    const wrap = el('div', 'u-port');
    const em = C.ELEMENTS[element] || C.ELEMENTS.fire;
    const img = document.createElement('img');
    img.src = C.portraitPath(unitId);
    img.alt = '';
    img.loading = 'lazy';
    img.onerror = () => { img.remove(); wrap.append(el('span', 'u-fb', em.glyph)); };
    wrap.append(img);
    return wrap;
  }

  function makeUnitCard(u, count, onClick) {
    const def = C.getUnit(u.unitId);
    const em = C.ELEMENTS[def.element] || C.ELEMENTS.fire;
    const btn = el('button', 'u-card');
    btn.type = 'button';
    btn.style.setProperty('--el-col', em.color);
    btn.style.setProperty('--el-bg', em.bg);
    btn.dataset.protected = String(E.isProtected(state, u));
    btn.dataset.rarity = String(def.rarity);
    const port = makePortrait(u.unitId, def.element);
    const fl = E.protectionLabel(state, u);
    if (fl) port.append(el('span', 'u-flag', fl));
    port.append(el('span', 'u-lv', 'Lv.' + E.levelOf(u)));
    if (count > 1) port.append(el('span', 'u-qty', '×' + num(count)));
    const meta = el('div', 'u-meta');
    meta.append(el('strong', '', def.name), el('small', '', u.typing + ' · ★' + def.rarity));
    btn.append(port, meta);
    if (onClick) btn.addEventListener('click', onClick);
    return btn;
  }

  async function persist(next, msg) {
    if (saving) throw new Error('Save in progress. Please wait.');
    saving = true;
    try {
      state = await Store.save(next, undefined, state);
      renderAll();
      if (msg) toast(msg);
    } catch (err) {
      toast('Save failed: ' + err.message);
      throw err;
    } finally { saving = false; }
  }

  // ===== M5 OFFLINE AUDIO ENGINE (BUNDLED BGM MP3 + WEBAUDIO SFX) =====
  let bgmAudio = null;
  let bgmTrackKey = null;
  let audioCtx = null;
  let audioUnlocked = false;

  function isBgmOn() { return !state || state.bgmEnabled !== false; }
  function isSfxOn() { return !state || state.sfxEnabled !== false; }

  function syncBgm(trackKey) {
    if (trackKey) bgmTrackKey = trackKey;
    const key = bgmTrackKey || 'home';
    if (!isBgmOn() || document.hidden) {
      if (bgmAudio) { try { bgmAudio.pause(); } catch (_) {} }
      return;
    }
    const src = C.BGM_TRACKS && C.BGM_TRACKS[key];
    if (!src) return;
    if (!bgmAudio) {
      bgmAudio = new Audio();
      bgmAudio.loop = true;
      bgmAudio.volume = 0.35;
    }
    if (!bgmAudio.dataset || bgmAudio.dataset.track !== key) {
      bgmAudio.src = src;
      if (bgmAudio.dataset) bgmAudio.dataset.track = key;
    }
    if (audioUnlocked) {
      try { const pr = bgmAudio.play(); if (pr && pr.catch) pr.catch(() => {}); } catch (_) {}
    }
  }

  function playSfx(kind) {
    if (!isSfxOn() || !audioUnlocked) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === 'suspended') audioCtx.resume().catch(() => {});
      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      if (kind === 'bb') {
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(220, now);
        osc.frequency.exponentialRampToValueAtTime(880, now + 0.18);
        gain.gain.setValueAtTime(0.10, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
        osc.start(now); osc.stop(now + 0.23);
      } else if (kind === 'spark') {
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(1120, now);
        osc.frequency.exponentialRampToValueAtTime(1760, now + 0.08);
        gain.gain.setValueAtTime(0.08, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.10);
        osc.start(now); osc.stop(now + 0.11);
      } else if (kind === 'heal') {
        osc.type = 'sine';
        osc.frequency.setValueAtTime(520, now);
        osc.frequency.exponentialRampToValueAtTime(1040, now + 0.16);
        gain.gain.setValueAtTime(0.08, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
        osc.start(now); osc.stop(now + 0.19);
      } else if (kind === 'guard') {
        osc.type = 'square';
        osc.frequency.setValueAtTime(310, now);
        osc.frequency.exponentialRampToValueAtTime(190, now + 0.10);
        gain.gain.setValueAtTime(0.06, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
        osc.start(now); osc.stop(now + 0.13);
      } else {
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(420, now);
        osc.frequency.exponentialRampToValueAtTime(160, now + 0.07);
        gain.gain.setValueAtTime(0.06, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
        osc.start(now); osc.stop(now + 0.09);
      }
    } catch (_) {}
  }

  document.addEventListener('pointerdown', () => {
    if (!audioUnlocked) {
      audioUnlocked = true;
      syncBgm();
    }
  }, { passive: true });
  document.addEventListener('visibilitychange', () => syncBgm());

  const HOME_GATES = [
    { id: 'vortex', label: 'Vortex Gate', img: 'content/home/home_win_gate.png', nav: 'quest', region: 'Vortex' },
    { id: 'quest', label: 'Quest', img: 'content/home/home_win_quest.png', nav: 'quest', region: 'All' },
    { id: 'arena', label: 'Arena', img: 'content/home/home_win_arena.png', nav: 'arena', tab: 'arena' },
    { id: 'raid', label: 'Frontier Hunter', img: 'content/home/home_win_raid_open.png', nav: 'arena', tab: 'fh' },
    { id: 'randall', label: 'Imperial Capital Randall (Town)', img: 'content/home/home_win_randall.png', nav: 'town' },
    { id: 'akras', label: 'Akras Summoners Hall', img: 'content/home/home_win_akras_smn_hall.png', nav: 'squad' },
  ];
  const TICKER_TEXT = {
    home: 'Brave Frontier Unbound — Select a Menu.',
    unit: 'Unit Box — Filter, Search, Stack, Fuse & Omni SP.',
    squad: 'Manage Squad — Switch Presets or Tap a Slot to Swap.',
    quest: 'Select a Quest, Vortex Parade, or Trial.',
    town: 'Town — Harvest materials, synthesize battle items & forge Spheres.',
    arena: 'Offline Arena & Frontier Hunter — Climb Ranks for Gem Rewards.',
    summon: 'Rare Summon Gate — Summon 6★–8★ Heroes.',
    menu: 'Settings, Audio & Offline Save Recovery.',
    battle: 'Battle — Tap or Swipe UP (BB), RIGHT (SBB), DOWN (Guard).',
  };
  let gateIndex = 0;
  let questRegion = 'All';
  let townTab = 'harvest';
  let arenaTab = 'arena';
  let boxFilter = { element: 'all', rarity: 0, favOnly: false };
  let questRepeatCount = 0; // Pre-battle Auto-Repeat setting: 0 = OFF, 3/5/10 = total runs, -1 = infinite
  let repeatRemaining = 0; // 0 = OFF, >0 = remaining auto-repeats, -1 = infinite

  function setScreen(name, opts) {
    if (battle && name !== 'battle') return; // stay in battle until finished or retreated
    if (name === 'quest') questRegion = (opts && opts.region) ? opts.region : 'All';
    if (name === 'arena' && opts && opts.tab) arenaTab = opts.tab;
    activeScreen = name;
    for (const s of document.querySelectorAll('.screen')) s.classList.toggle('active', s.id === 'screen-' + name);
    for (const b of document.querySelectorAll('.nav-btn')) b.classList.toggle('active', b.dataset.nav === name);
    const tk = $('bf-ticker');
    if (tk) tk.textContent = TICKER_TEXT[name] || 'Select a Menu.';
    if (name !== 'battle') syncBgm(name === 'town' ? 'town' : name === 'summon' ? 'summon' : name === 'arena' ? 'arena' : 'home');
    renderScreen();
  }

  function renderHud() {
    if (!state) return;
    $('hud-name').textContent = state.summonerName || 'Summoner';
    $('hud-lv').textContent = String(state.summonerLv);
    const req = state.summonerLv * 250;
    const pct = Math.min(100, Math.round((state.summonerExp / Math.max(1, req)) * 100));
    $('hud-exp-fill').style.width = pct + '%';
    $('hud-exp-text').textContent = num(state.summonerExp) + ' / ' + num(req);
    $('hud-energy').textContent = '∞';
    $('hud-gems').textContent = num(state.gems);
    $('hud-zel').textContent = num(state.zel);
    $('hud-karma').textContent = num(state.karma);
    const ar = E.getArena(state);
    const rk = C.getArenaRank(ar.abp);
    if ($('hud-arena-rank')) $('hud-arena-rank').textContent = rk.name;
    const orbs = $('hud-arena-orbs');
    if (orbs) {
      const dots = orbs.querySelectorAll('i');
      dots.forEach((d, idx) => d.classList.toggle('empty', idx >= ar.orbs));
    }
  }

  function renderGateCarousel() {
    const stage = $('gate-stage');
    const dots = $('gate-dots');
    if (!stage || !dots) return;
    const n = HOME_GATES.length;
    const prevIdx = (gateIndex - 1 + n) % n;
    const nextIdx = (gateIndex + 1) % n;
    stage.replaceChildren();
    for (const [idx, pos] of [[prevIdx, 'left'], [gateIndex, 'center'], [nextIdx, 'right']]) {
      const g = HOME_GATES[idx];
      const btn = el('button', 'gate-item ' + pos);
      btn.type = 'button';
      btn.setAttribute('aria-label', g.label);
      const img = document.createElement('img');
      img.src = g.img;
      img.alt = g.label;
      btn.append(img);
      btn.onclick = () => {
        if (pos === 'center') setScreen(g.nav, { region: g.region, tab: g.tab });
        else { gateIndex = idx; renderGateCarousel(); }
      };
      stage.append(btn);
    }
    dots.replaceChildren();
    HOME_GATES.forEach((g, idx) => {
      const d = el('button', 'gate-dot' + (idx === gateIndex ? ' active' : ''));
      d.type = 'button';
      d.setAttribute('aria-label', g.label);
      d.onclick = () => { gateIndex = idx; renderGateCarousel(); };
      dots.append(d);
    });
  }

  function renderHome() {
    const leaderId = state.squad[0];
    const leader = state.units.find(u => u.id === leaderId);
    const lDef = leader ? C.getUnit(leader.unitId) : null;
    $('home-ls-text').textContent = lDef ? (lDef.name + ' · ' + lDef.ls) : 'Six Heroes 7★ Rate Up';
    const stage = $('home-squad-stage');
    const orbs = $('home-orbs-layer');
    stage.replaceChildren();
    if (orbs) orbs.replaceChildren();
    // Classic Brave Frontier 5-unit vertical showcase matching character_frame.png
    for (let i = 0; i < 5; i++) {
      const id = state.squad[i];
      const u = state.units.find(x => x.id === id);
      const slot = el('button', 'home-slot u-card');
      slot.type = 'button';
      const orbCell = el('div', 'home-orb-cell');
      if (u) {
        const def = C.getUnit(u.unitId);
        const em = C.ELEMENTS[def.element] || C.ELEMENTS.fire;
        slot.setAttribute('aria-label', def.name);
        const img = document.createElement('img');
        img.src = C.portraitPath(u.unitId);
        img.alt = def.name;
        img.onerror = () => { img.remove(); slot.append(el('span', 'slot-fb', em.glyph)); };
        slot.append(img);
        orbCell.append(el('span', 'el-orb el-' + def.element));
        slot.onclick = () => openUnitDetail(u.id);
      } else {
        slot.onclick = () => setScreen('squad');
      }
      stage.append(slot);
      if (orbs) orbs.append(orbCell);
    }
    renderGateCarousel();
    renderHomeLogin();
  }

  // ===== M7 BRAVE BURST 2022 LOGIN CAMPAIGN =====
  function loginStatusToday() {
    try { return E.loginStatus(state, E.localDayKey()); } catch (_) { return null; }
  }

  function renderHomeLogin() {
    const btn = $('btn-home-login');
    if (!btn || !state) return;
    const st = loginStatusToday();
    btn.classList.toggle('ready', !!(st && st.canClaim));
    $('home-login-text').textContent = st && st.canClaim ? ('DAY ' + st.nextDay + '!') : 'LOGIN';
  }

  function renderLoginCampaign() {
    const st = loginStatusToday();
    const grid = $('login-grid');
    grid.replaceChildren();
    if (!st) { $('login-status').textContent = 'Device date unavailable.'; $('btn-login-claim').disabled = true; return; }
    for (const r of C.LOGIN_CAMPAIGN) {
      const done = r.day <= st.claimed;
      const today = st.canClaim && r.day === st.nextDay;
      const cell = el('div', 'login-cell' + (done ? ' done' : '') + (today ? ' today' : ''));
      cell.dataset.day = String(r.day);
      cell.title = 'Day ' + r.day + ': ' + r.label;
      const img = document.createElement('img');
      img.src = C.loginIconPath(r.day);
      img.alt = 'Day ' + r.day;
      img.onerror = () => { img.remove(); cell.prepend(el('b', 'login-day-fb', String(r.day))); };
      cell.append(img, el('small', '', r.label));
      if (done) cell.append(el('i', 'login-stamp', '✔'));
      grid.append(cell);
    }
    $('login-status').textContent = st.canClaim
      ? ('Day ' + st.nextDay + ' reward is ready: ' + C.LOGIN_CAMPAIGN[st.nextDay - 1].label)
      : ('Claimed ' + st.claimed + '/' + C.LOGIN_DAYS + ' today. Come back tomorrow for Day ' + st.nextDay + '.')
        + (st.cycles ? ' · Campaigns completed: ' + st.cycles : '');
    $('btn-login-claim').disabled = !st.canClaim || saving;
  }

  function openLoginCampaign() {
    if (!state) return;
    renderLoginCampaign();
    if (!$('dlg-login').open) $('dlg-login').showModal();
  }

  async function claimLoginReward() {
    if (!state || saving) return;
    let res;
    try { res = E.claimLogin(state, E.localDayKey()); } catch (err) { toast(err.message); renderLoginCampaign(); return; }
    try {
      await persist(res.state, 'Day ' + res.day + ' claimed: ' + res.reward.label
        + (res.granted.length && res.reward.randomUnit ? ' → ' + C.getUnit(res.granted[0].unitId).name : ''));
    } catch (_) { /* persist already reported the failure; nothing granted */ }
    if ($('dlg-login').open) renderLoginCampaign();
    renderHomeLogin();
  }

  function renderUnitBox() {
    const query = $('box-search').value;
    const sort = $('box-sort').value;
    const cards = E.buildCards(state, query, sort, individualMode, boxFilter);
    const PAGE = 50;
    const pages = Math.max(1, Math.ceil(cards.length / PAGE));
    boxPage = Math.min(boxPage, pages - 1);
    $('box-count').textContent = num(state.units.length) + ' owned · ' + num(cards.length) + ' cards';
    $('btn-individual').setAttribute('aria-pressed', String(individualMode));

    const frag = document.createDocumentFragment();
    for (const c of cards.slice(boxPage * PAGE, (boxPage + 1) * PAGE)) {
      frag.append(makeUnitCard(c.units[0], c.units.length, () => {
        if (c.units.length > 1) openStackModal(c);
        else openUnitDetail(c.units[0].id);
      }));
    }
    if (!cards.length) frag.append(el('p', 'muted', 'No matching units found.'));
    $('box-grid').replaceChildren(frag);
    $('box-page').textContent = (boxPage + 1) + ' / ' + pages;
    $('box-prev').disabled = boxPage === 0;
    $('box-next').disabled = boxPage >= pages - 1;
  }

  function openStackModal(card) {
    $('dlg-unit-err').textContent = '';
    $('dlg-unit-title').textContent = card.def.name + ' · ' + card.units[0].typing + ' (×' + card.units.length + ')';
    const body = $('dlg-unit-body');
    body.replaceChildren(el('p', 'muted', card.units.length + ' untouched copies. Open any copy to fuse, enhance, or protect:'));
    for (const u of card.units.slice(0, 40)) {
      const row = el('div', 'copy-row');
      row.append(el('span', '', 'Copy #' + u.id + ' · Lv.' + E.levelOf(u) + ' · BB ' + u.bb));
      const b = el('button', 'bf-btn sm gold', 'Open');
      b.type = 'button';
      b.onclick = () => openUnitDetail(u.id);
      row.append(b);
      body.append(row);
    }
    if (!$('dlg-unit').open) $('dlg-unit').showModal();
  }

  function statBox(label, val, before) {
    const up = before !== undefined && val !== before;
    const d = el('div', up ? 'stat-box up' : 'stat-box');
    d.append(el('small', '', label), el('b', '', up ? (num(val) + ' (+' + num(val - before) + ')') : num(val)));
    return d;
  }

  function openUnitDetail(ownedId) {
    const u = state.units.find(x => x.id === String(ownedId));
    if (!u) { $('dlg-unit').close(); return; }
    const def = C.getUnit(u.unitId);
    const st = E.statsOf(u);
    $('dlg-unit-err').textContent = '';
    $('dlg-unit-title').textContent = def.name + ' (★' + def.rarity + ')';

    const body = $('dlg-unit-body');
    body.replaceChildren();

    if (C.fullArtPath) {
      const fullWrap = el('div');
      fullWrap.style.cssText = 'text-align:center;margin-bottom:6px;background:radial-gradient(circle,rgba(255,215,100,0.14),transparent 70%);border-radius:10px;padding:4px 0;';
      const fullImg = document.createElement('img');
      fullImg.src = C.fullArtPath(u.unitId);
      fullImg.alt = def.name;
      fullImg.style.cssText = 'max-height:150px;max-width:100%;object-fit:contain;filter:drop-shadow(0 4px 10px rgba(0,0,0,0.65));';
      fullImg.onerror = () => { fullWrap.style.display = 'none'; };
      fullWrap.append(fullImg);
      body.append(fullWrap);
    }

    const header = el('div', 'formrow');
    const port = makePortrait(u.unitId, def.element);
    port.style.width = '64px'; port.style.height = '64px'; port.style.borderRadius = '8px';
    const info = el('div');
    const hasAtlas = !!C.getAtlasInfo(u.unitId);
    info.append(
      el('strong', '', u.typing + ' · Copy #' + u.id + (E.protectionLabel(state, u) ? ' · ' + E.protectionLabel(state, u) : '')),
      el('div', 'muted', 'BB: ' + def.bbName + ' (Lv.' + st.bb + '/' + E.MAX_BB + ')' + (hasAtlas ? ' · ✦ Animated Sprite' : '')),
      el('div', 'muted', 'LS: ' + def.ls + (st.sbbUnlocked ? ' · ★ SBB UNLOCKED' : ''))
    );
    const es = C.getExtraSkill(def);
    const ubb = C.getUbbEffect(def);
    if (es) {
      info.append(
        el('div', 'muted es-line', 'ES: ' + es.name + ' — ' + es.desc),
        el('div', 'muted ubb-line', 'UBB: ' + (ubb ? (ubb.name + ' (' + ubb.desc + ')') : ('Ultimate ' + def.bbName)) + (st.sbbUnlocked ? ' · ★ UBB READY (3rd gauge)' : ' · unlocks with SBB'))
      );
    }
    header.append(port, info);
    body.append(header);

    if (C.getUnitLore) {
      const lore = el('div', 'muted', C.getUnitLore(def));
      lore.style.cssText = 'font-style:italic;font-size:11px;margin:6px 0 8px;padding:6px 8px;background:rgba(255,215,100,0.06);border-left:2px solid #d4af37;border-radius:4px;';
      body.append(lore);
    }

    const sg = el('div', 'stat-grid');
    sg.append(
      statBox('LEVEL', st.level + '/' + st.maxLv),
      statBox('HP', st.hp),
      statBox('ATK', st.atk),
      statBox('DEF', st.def),
      statBox('REC', st.rec),
      statBox('IMPS', st.impHp + '/' + st.impAtk + '/' + st.impDef + '/' + st.impRec)
    );
    body.append(sg);

    // Protection buttons
    const protRow = el('div', 'formrow');
    const favBtn = el('button', 'bf-btn sm', u.favorite ? '★ Unfavorite' : '☆ Favorite');
    if (def.rarity >= 8 && E.upgradeOmniPlus) {
      const opTier = Number(u.omniPlus) || 0;
      const opBtn = el('button', 'bf-btn sm gold', opTier >= 3 ? '✦ Omni+3 MAX' : ('✦ Omni+' + (opTier + 1) + ' (' + num(1500 * (opTier + 1)) + ' M)'));
      opBtn.type = 'button';
      opBtn.disabled = opTier >= 3 || (state.merit || 0) < 1500 * (opTier + 1) || (state.zel || 0) < 200000;
      opBtn.onclick = async () => {
        try {
          playSfx('bb');
          await persist(E.upgradeOmniPlus(state, u.id), def.name + ' boosted to Omni+' + (opTier + 1) + '!');
          if ($('dlg-unit').open) openUnitDetail(u.id);
        } catch (err) { toast(err.message); }
      };
      protRow.append(opBtn);
    }
    favBtn.onclick = async () => { try { await persist(E.toggleFlag(state, u.id, 'favorite'), 'Updated favorite'); if ($('dlg-unit').open) openUnitDetail(u.id); } catch (_) {} };
    const lockBtn = el('button', 'bf-btn sm', u.locked ? 'Unlock' : 'Lock');
    lockBtn.onclick = async () => { try { await persist(E.toggleFlag(state, u.id, 'locked'), 'Updated lock'); if ($('dlg-unit').open) openUnitDetail(u.id); } catch (_) {} };
    protRow.append(favBtn, lockBtn);
    body.append(protRow);

    if (def.maxLv > 1) {
      // Sphere Equipment (marks unit EQP-protected & boosts stats + battle BC/Spark)
      const ssec = el('section', 'sec');
      ssec.append(el('h4', '', 'EQUIP SPHERE'));
      const srow = el('div', 'formrow');
      const sel = document.createElement('select');
      sel.id = 'sphere-select';
      sel.style.flex = '1';
      sel.append(Object.assign(document.createElement('option'), { value: '', textContent: '— No Sphere Equipped —' }));
      for (const sp of E.getUnlockedSpheres(state)) {
        const holder = state.units.find(x => x.sphereId === sp.id && x.id !== u.id);
        const hName = holder ? (' [on ' + C.getUnit(holder.unitId).name + ']') : '';
        const opt = document.createElement('option');
        opt.value = sp.id;
        opt.textContent = sp.name + ' (' + sp.desc + ')' + hName;
        if (u.sphereId === sp.id) opt.selected = true;
        sel.append(opt);
      }
      const spBtn = el('button', 'bf-btn sm gold', 'Equip');
      spBtn.onclick = async () => {
        try {
          await persist(E.equipSphere(state, u.id, sel.value || null), sel.value ? ('Equipped ' + C.getSphere(sel.value).name) : 'Unequipped sphere');
          if ($('dlg-unit').open) openUnitDetail(u.id);
        } catch (err) { $('dlg-unit-err').textContent = err.message; }
      };
      srow.append(sel, spBtn);
      ssec.append(srow);
      body.append(ssec);

      // M12: Dual Sphere Slot (Sphere Frog)
      const dsSec = el('section', 'sec');
      if (!u.dualSphere) {
        dsSec.append(el('h4', '', '2ND SPHERE SLOT (SPHERE FROG)'));
        const unlockBtn = el('button', 'bf-btn sm gold', '🐸 Unlock 2nd Sphere Slot (50,000 Zel)');
        unlockBtn.type = 'button';
        unlockBtn.disabled = (state.zel || 0) < 50000;
        unlockBtn.onclick = async () => {
          $('dlg-unit-err').textContent = '';
          try {
            const next = E.unlockDualSphere(state, u.id);
            playSfx('bb');
            await persist(next, 'Unlocked 2nd Sphere slot on ' + def.name);
            if ($('dlg-unit').open) openUnitDetail(u.id);
          } catch (err) { $('dlg-unit-err').textContent = err.message; }
        };
        dsSec.append(unlockBtn);
      } else {
        dsSec.append(el('h4', '', 'SPHERE SLOT 2 (DUAL SPHERE ACTIVE)'));
        const sel2 = document.createElement('select');
        sel2.className = 'bf-input';
        const noneOpt = document.createElement('option');
        noneOpt.value = ''; noneOpt.textContent = '— None —';
        sel2.append(noneOpt);
        const crafted = new Set(state.craftedSpheres || []);
        for (const sp of C.SPHERES) {
          if (sp.craftable && !crafted.has(sp.id)) continue;
          if (sp.id === u.sphereId) continue;
          const o = document.createElement('option');
          o.value = sp.id;
          o.textContent = sp.name + ' (' + sp.desc + ')';
          if (u.sphereId2 === sp.id) o.selected = true;
          sel2.append(o);
        }
        sel2.onchange = async () => {
          $('dlg-unit-err').textContent = '';
          try {
            const next = E.equipSphere2(state, u.id, sel2.value || null);
            await persist(next, sel2.value ? 'Equipped 2nd Sphere' : 'Unequipped 2nd Sphere');
            if ($('dlg-unit').open) openUnitDetail(u.id);
          } catch (err) { $('dlg-unit-err').textContent = err.message; }
        };
        dsSec.append(sel2);
      }
      body.append(dsSec);

      // M17: Elgif (Equipable 2nd Passive Extra Skill)
      if (C.ELGIFS && E.equipElgif) {
        const elgSec = el('section', 'sec');
        elgSec.append(el('h4', '', 'ELGIF (2ND PASSIVE EXTRA SKILL)'));
        const eSel = document.createElement('select');
        eSel.className = 'bf-input';
        const noneE = document.createElement('option');
        noneE.value = ''; noneE.textContent = '— None —';
        eSel.append(noneE);
        for (const eg of C.ELGIFS) {
          const o = document.createElement('option');
          o.value = eg.id;
          o.textContent = eg.name + ' (' + eg.desc + ')';
          if (u.elgifId === eg.id) o.selected = true;
          eSel.append(o);
        }
        eSel.onchange = async () => {
          $('dlg-unit-err').textContent = '';
          try {
            const next = E.equipElgif(state, u.id, eSel.value || null);
            await persist(next, eSel.value ? 'Equipped Elgif' : 'Removed Elgif');
            if ($('dlg-unit').open) openUnitDetail(u.id);
          } catch (err) { $('dlg-unit-err').textContent = err.message; }
        };
        elgSec.append(eSel);
        body.append(elgSec);
      }

      // M6: Omni SP Enhancements (★8 units)
      if (def.rarity >= 8) {
        const spSec = el('section', 'sec');
        spSec.append(el('h4', '', 'OMNI SP ENHANCEMENTS (' + (st.spSpent || 0) + ' / 100 SP)'));
        const ownedPicks = new Set(st.spPicks || []);
        for (const opt of C.OMNI_SP_OPTIONS) {
          const has = ownedPicks.has(opt.id);
          const canBuy = !has && (st.spSpent || 0) + opt.cost <= 100 && (state.zel || 0) >= opt.zel && (state.karma || 0) >= opt.karma;
          const row = el('div', 'sp-row');
          const info = el('div');
          info.append(
            el('strong', '', opt.name + ' (' + opt.cost + ' SP)'),
            el('small', '', num(opt.zel) + ' Zel · ' + num(opt.karma) + ' Karma')
          );
          const btn = el('button', 'bf-btn sm ' + (has ? '' : 'gold'), has ? 'Active' : 'Unlock');
          btn.type = 'button';
          btn.disabled = !canBuy;
          btn.onclick = async () => {
            $('dlg-unit-err').textContent = '';
            try {
              const res = E.unlockUnitSp(state, u.id, opt.id);
              playSfx('bb');
              await persist(res.state, 'Unlocked Omni SP: ' + opt.name);
              if ($('dlg-unit').open) openUnitDetail(u.id);
            } catch (err) { $('dlg-unit-err').textContent = err.message; }
          };
          row.append(info, btn);
          spSec.append(row);
        }
        body.append(spSec);
      }

      // Unit Evolution (Six Heroes 2★ -> 6★ -> 7★)
      const evo = C.getEvolution(u.unitId);
      if (evo) {
        const toDef = C.getUnit(evo.to);
        const evsec = el('section', 'sec');
        evsec.append(el('h4', '', 'EVOLVE UNIT'));
        const evBox = el('div', 'evo-box');
        const eImg = document.createElement('img');
        eImg.src = C.portraitPath(toDef.id);
        eImg.alt = toDef.name;
        const eInfo = el('div', '', '');
        eInfo.style.flex = '1';
        eInfo.append(
          el('strong', '', '→ ' + toDef.name + ' (★' + toDef.rarity + ')'),
          el('div', 'muted', 'Requires Lv.' + evo.minLv + ' & ' + num(evo.zel) + ' Zel (current Lv.' + st.level + ')')
        );
        const evBtn = el('button', 'bf-btn sm gold', 'Evolve');
        evBtn.id = 'btn-evolve-unit';
        evBtn.disabled = st.level < evo.minLv || (state.zel || 0) < evo.zel;
        evBtn.onclick = () => {
          $('dlg-unit-err').textContent = '';
          try {
            const plan = E.previewEvolution(state, u.id);
            openConfirmModal('Confirm Evolution',
              'Evolve ' + plan.fromDef.name + ' into ' + plan.toDef.name + ' (★' + plan.toDef.rarity + ') for ' + num(plan.zel) + ' Zel?',
              plan.before, plan.after, [u.id],
              async () => {
                const res = E.applyEvolution(state, u.id);
                await persist(res.state, 'Evolved into ' + res.plan.toDef.name + '!');
                if ($('dlg-unit').open) openUnitDetail(u.id);
              });
          } catch (err) { $('dlg-unit-err').textContent = err.message; }
        };
        evBox.append(eImg, eInfo, evBtn);
        evsec.append(evBox);
        body.append(evsec);
      }
      // Duplicate Fusion (No 5-slot cap)
      const fsec = el('section', 'sec');
      fsec.append(el('h4', '', 'DUPLICATE FUSION (NO 5-SLOT CAP)'));
      const elig = E.eligibleDuplicates(state, u.id);
      const protDups = state.units.filter(x => x.id !== u.id && x.unitId === u.unitId && !E.isUntouched(state, x)).length;
      const maxQty = Math.min(elig.length, Math.floor((state.zel || 0) / E.DUP_ZEL));
      fsec.append(el('div', 'muted', elig.length + ' eligible untouched duplicates · ' + protDups + ' protected/invested excluded'));

      const frow = el('div', 'formrow');
      const qty = document.createElement('input');
      qty.id = 'fuse-qty'; qty.type = 'number'; qty.min = '1'; qty.max = String(maxQty);
      qty.value = String(maxQty ? 1 : 0); qty.disabled = maxQty === 0;
      const step = d => { qty.value = String(Math.min(maxQty, Math.max(0, (Number(qty.value) || 0) + d))); };
      const b1 = el('button', 'bf-btn sm', '+1'); b1.disabled = !maxQty; b1.onclick = () => step(1);
      const b10 = el('button', 'bf-btn sm', '+10'); b10.disabled = maxQty < 10; b10.onclick = () => step(10);
      const bMax = el('button', 'bf-btn sm', 'Max'); bMax.disabled = !maxQty; bMax.onclick = () => { qty.value = String(maxQty); };
      const bClr = el('button', 'bf-btn sm', 'Clear'); bClr.disabled = !maxQty; bClr.onclick = () => { qty.value = '0'; };
      const bRev = el('button', 'bf-btn sm gold', 'Review'); bRev.disabled = !maxQty;
      bRev.onclick = () => {
        $('dlg-unit-err').textContent = '';
        try {
          const plan = E.previewDuplicateFusion(state, u.id, Number(qty.value));
          openConfirmModal('Confirm Duplicate Fusion',
            def.name + ': fuse ' + plan.quantity + ' untouched duplicates for ' + num(plan.cost) + ' Zel.',
            plan.before, plan.after, plan.ids,
            async () => {
              const res = E.applyDuplicateFusion(state, u.id, plan.quantity, plan.ids);
              await persist(res.state, 'Fused ' + plan.quantity + ' duplicates into ' + def.name);
              if ($('dlg-unit').open) openUnitDetail(u.id);
            });
        } catch (err) { $('dlg-unit-err').textContent = err.message; }
      };
      frow.append(qty, b1, b10, bMax, bClr, bRev);
      fsec.append(frow);
      body.append(fsec);

      // Auto Enhance (consumes real untouched Crystals, Imps, Burst Frogs)
      const esec = el('section', 'sec');
      esec.append(el('h4', '', 'AUTO ENHANCE (REAL BOX MATERIALS)'));
      esec.append(el('div', 'muted', 'Consumes untouched Crystals, Imps & Burst Frogs. Protected copies are never touched.'));
      const erow = el('div', 'formrow');
      for (const [mode, label] of [['exp', 'Auto EXP'], ['imp', 'Auto Imps'], ['bb', 'Auto BB'], ['all', 'Auto All']]) {
        const b = el('button', 'bf-btn sm', label);
        b.onclick = () => {
          $('dlg-unit-err').textContent = '';
          try {
            const plan = E.previewAutoEnhance(state, u.id, mode);
            openConfirmModal('Confirm Auto Enhance',
              def.name + ': consume ' + plan.expUsed + ' EXP, ' + plan.impUsed + ' Imp, ' + plan.bbUsed + ' BB materials (' + num(plan.cost) + ' Zel).',
              plan.before, plan.after, plan.ids,
              async () => {
                const res = E.applyAutoEnhance(state, u.id, mode, plan.ids);
                await persist(res.state, 'Enhanced ' + def.name + ' (Lv.' + res.plan.after.level + ' · BB ' + res.plan.after.bb + ')');
                if ($('dlg-unit').open) openUnitDetail(u.id);
              });
          } catch (err) { $('dlg-unit-err').textContent = err.message; }
        };
        erow.append(b);
      }
      esec.append(erow);
      body.append(esec);
    }

    if (!$('dlg-unit').open) $('dlg-unit').showModal();
  }

  function openConfirmModal(title, summaryText, before, after, ids, onOk) {
    $('dlg-confirm-title').textContent = title;
    $('dlg-confirm-err').textContent = '';
    pendingConfirm = onOk;
    const body = $('dlg-confirm-body');
    const sg = el('div', 'stat-grid');
    sg.append(
      statBox('LEVEL', after.level, before.level),
      statBox('BB', after.bb, before.bb),
      statBox('HP', after.hp, before.hp),
      statBox('ATK', after.atk, before.atk),
      statBox('DEF', after.def, before.def),
      statBox('REC', after.rec, before.rec)
    );
    const det = document.createElement('details');
    det.append(el('summary', 'muted', 'Exact consumed IDs (' + ids.length + ')'), el('p', 'muted', ids.join(', ')));
    body.replaceChildren(el('p', '', summaryText), sg, det);
    $('dlg-confirm').showModal();
  }

  function renderSquad() {
    const pBar = $('squad-presets');
    if (pBar) {
      const ps = E.getPresets(state);
      pBar.replaceChildren();
      ps.list.forEach((p, idx) => {
        const b = el('button', 'f-chip' + (idx === ps.active ? ' active' : ''), (idx + 1) + ': ' + p.name);
        b.type = 'button';
        b.dataset.preset = String(idx);
        b.onclick = async () => {
          try {
            const res = E.selectPreset(state, idx);
            playSfx('tap');
            await persist(res.state, 'Switched to Squad ' + (idx + 1) + ' (' + res.preset.name + ')');
          } catch (err) { toast(err.message); }
        };
        pBar.append(b);
      });
    }
    const lsBanner = $('squad-ls-banner');
    if (lsBanner) {
      const ldr = state.squad[0] ? state.units.find(x => x.id === state.squad[0]) : null;
      const lDef = ldr ? C.getUnit(ldr.unitId) : null;
      const sqInfo = E.getSquads ? E.getSquads(state) : { activeIdx: 0 };
      lsBanner.replaceChildren();
      const sqRow = el('div');
      sqRow.style.cssText = 'display:flex;gap:6px;margin-bottom:6px;';
      for (let idx = 0; idx < 3; idx++) {
        const sb = el('button', 'bf-btn sm ' + (sqInfo.activeIdx === idx ? 'gold' : ''), 'Squad ' + (idx + 1));
        sb.type = 'button';
        sb.onclick = async () => {
          try { await persist(E.selectSquad(state, idx), 'Switched to Squad ' + (idx + 1)); }
          catch (err) { toast(err.message); }
        };
        sqRow.append(sb);
      }
      const aoMode = state.autoOrderMode === 'support_first' ? 'support_first' : 'slots';
      const aoBtn = el('button', 'bf-btn sm', aoMode === 'support_first' ? 'Auto: Support 1st' : 'Auto: Slot 1→6');
      aoBtn.type = 'button';
      aoBtn.onclick = async () => {
        try {
          const nextMode = aoMode === 'support_first' ? 'slots' : 'support_first';
          await persist(E.setAutoOrderMode(state, nextMode), 'Auto-Battle order: ' + (nextMode === 'support_first' ? 'Support/Mitigator First' : 'Slot 1→6'));
        } catch (err) { toast(err.message); }
      };
      sqRow.append(aoBtn);
      const ep = E.getElementalParadigm ? E.getElementalParadigm(state) : { level: 0 };
      const epText = ep.level > 0 ? (' · ✦ Elemental Paradigm Lv.' + ep.level + ' (' + String(ep.element).toUpperCase() + ' +' + Math.round(ep.bonus * 100) + '% All Stats)') : '';
      lsBanner.append(sqRow, el('div', '', (lDef ? ('★ Leader Skill (' + lDef.name + '): ' + lDef.ls) : '★ Leader Skill: Assign a Leader to Slot 1') + epText));
    }
    const slots = $('squad-slots');
    slots.replaceChildren();
    for (let i = 0; i < 6; i++) {
      const id = state.squad[i];
      const u = id ? state.units.find(x => x.id === id) : null;
      const box = el('div', 'squad-slot' + (i === selectedSquadSlot ? ' selected' : ''));
      box.append(el('span', 'slot-tag', i === 0 ? '★ LEADER' : ('SLOT ' + (i + 1))));
      if (u) box.append(makeUnitCard(u, 1));
      else box.append(el('div', 'muted', 'Empty'));
      box.onclick = () => { selectedSquadSlot = i; renderSquad(); };
      slots.append(box);
    }
    const picker = $('squad-picker');
    picker.replaceChildren();
    const heroes = E.buildCards(state, '', 'level', false).filter(c => c.def.maxLv > 1);
    for (const c of heroes.slice(0, 40)) {
      picker.append(makeUnitCard(c.units[0], c.units.length, async () => {
        try {
          await persist(E.setSquadSlot(state, selectedSquadSlot, c.units[0].id), 'Assigned ' + c.def.name + ' to Slot ' + (selectedSquadSlot + 1));
        } catch (err) { toast(err.message); }
      }));
    }
  }

  function renderTown() {
    const town = E.getTown(state);
    const items = E.getItems(state);
    const crafted = new Set(Array.isArray(state.craftedSpheres) ? state.craftedSpheres : []);
    const matsBox = $('town-mats');
    if (matsBox) {
      matsBox.replaceChildren();
      for (const f of C.TOWN_FACILITIES) {
        matsBox.append(el('span', 'mat-chip', f.icon + ' ' + f.matName + ': ' + num(town.mats[f.mat] || 0)));
      }
    }
    for (const b of document.querySelectorAll('[data-town-tab]')) {
      b.classList.toggle('active', b.dataset.townTab === townTab);
    }
    const box = $('town-content');
    if (!box) return;
    box.replaceChildren();

    if (townTab === 'harvest') {
      for (const f of C.TOWN_FACILITIES) {
        const lv = town.levels[f.id] || 1;
        const upCost = f.baseKarma * lv;
        const card = el('div', 'town-card');
        const info = el('div', 'town-card-info');
        info.append(
          el('strong', '', f.icon + ' ' + f.name + ' (Lv.' + lv + ')'),
          el('small', '', 'Harvest +' + (2 + lv) + ' ' + f.matName + ' & +' + (lv * 150) + ' Karma')
        );
        const btns = el('div', 'town-card-btns');
        const hBtn = el('button', 'bf-btn sm gold', 'Harvest');
        hBtn.type = 'button';
        hBtn.onclick = async () => {
          try {
            const res = E.harvestTown(state, f.id);
            playSfx('heal');
            await persist(res.state, 'Harvested +' + res.gain + ' ' + res.matName + ' & +' + res.karmaGain + ' Karma');
          } catch (err) { toast(err.message); }
        };
        const uBtn = el('button', 'bf-btn sm', lv >= 10 ? 'MAX' : ('Lv+ (' + num(upCost) + ' K)'));
        uBtn.type = 'button';
        uBtn.disabled = lv >= 10 || (state.karma || 0) < upCost;
        uBtn.onclick = async () => {
          try {
            const res = E.upgradeFacility(state, f.id);
            playSfx('spark');
            await persist(res.state, f.name + ' upgraded to Lv.' + res.newLevel + '!');
          } catch (err) { toast(err.message); }
        };
        btns.append(hBtn, uBtn);
        card.append(info, btns);
        box.append(card);
      }
    } else if (townTab === 'synth') {
      for (const it of C.BATTLE_ITEMS) {
        const owned = items[it.id] || 0;
        const matReq = Object.entries(it.mats).map(([k, v]) => v + ' ' + k).join(', ');
        const canCraft = (state.zel || 0) >= it.zel && Object.entries(it.mats).every(([k, v]) => (town.mats[k] || 0) >= v);
        const card = el('div', 'town-card');
        const info = el('div', 'town-card-info');
        info.append(
          el('strong', '', it.icon + ' ' + it.name + ' (Owned: ' + num(owned) + ')'),
          el('small', '', it.desc + ' · Cost: ' + num(it.zel) + ' Zel, ' + matReq)
        );
        const btns = el('div', 'town-card-btns');
        const cBtn = el('button', 'bf-btn sm gold', 'Craft ×1');
        cBtn.type = 'button';
        cBtn.disabled = !canCraft;
        cBtn.onclick = async () => {
          try {
            const res = E.craftItem(state, it.id, 1);
            playSfx('spark');
            await persist(res.state, 'Synthesized ' + it.name + ' (Owned: ' + res.count + ')');
          } catch (err) { toast(err.message); }
        };
        btns.append(cBtn);
        card.append(info, btns);
        box.append(card);
      }
    } else if (townTab === 'spheres') {
      for (const rec of C.SPHERE_RECIPES) {
        const sp = C.getSphere(rec.sphereId);
        const isCrafted = crafted.has(sp.id);
        const matReq = Object.entries(rec.mats).map(([k, v]) => v + ' ' + k).join(', ');
        const canCraft = !isCrafted && (state.zel || 0) >= rec.zel && (state.karma || 0) >= rec.karma
          && Object.entries(rec.mats).every(([k, v]) => (town.mats[k] || 0) >= v);
        const card = el('div', 'town-card');
        const info = el('div', 'town-card-info');
        info.append(
          el('strong', '', '🔮 ' + sp.name + (isCrafted ? ' [CRAFTED]' : '')),
          el('small', '', sp.desc + ' · ' + num(rec.zel) + ' Zel, ' + num(rec.karma) + ' Karma, ' + matReq)
        );
        const btns = el('div', 'town-card-btns');
        const sBtn = el('button', 'bf-btn sm ' + (isCrafted ? '' : 'gold'), isCrafted ? 'Owned' : 'Forge');
        sBtn.type = 'button';
        sBtn.disabled = !canCraft;
        sBtn.onclick = async () => {
          try {
            const res = E.craftSphere(state, sp.id);
            playSfx('bb');
            await persist(res.state, 'Forged ' + sp.name + '! Equip it in Unit Box.');
          } catch (err) { toast(err.message); }
        };
        btns.append(sBtn);
        card.append(info, btns);
        box.append(card);
      }
    } else if (townTab === 'merit') {
      const balCard = el('div', 'town-card');
      const balInfo = el('div', 'town-card-info');
      balInfo.append(
        el('strong', '', '🏛️ Randall Merit Exchange · Balance: ' + num(state.merit || 0) + ' Merit'),
        el('small', '', 'Trade surplus Zel or Karma for Merit Points, then redeem rare frogs, imps, or gems.')
      );
      const balBtns = el('div', 'town-card-btns');
      const zBtn = el('button', 'bf-btn sm gold', '100k Zel → +1k M');
      zBtn.type = 'button';
      zBtn.disabled = (state.zel || 0) < 100000;
      zBtn.onclick = async () => {
        try {
          await persist(E.exchangeForMerit(state, 'zel'), 'Exchanged 100,000 Zel for +1,000 Merit!');
        } catch (err) { toast(err.message); }
      };
      const kBtn = el('button', 'bf-btn sm gold', '50k Karma → +1k M');
      kBtn.type = 'button';
      kBtn.disabled = (state.karma || 0) < 50000;
      kBtn.onclick = async () => {
        try {
          await persist(E.exchangeForMerit(state, 'karma'), 'Exchanged 50,000 Karma for +1,000 Merit!');
        } catch (err) { toast(err.message); }
      };
      balBtns.append(zBtn, kBtn);
      balCard.append(balInfo, balBtns);
      box.append(balCard);

      for (const it of (C.MERIT_SHOP || [])) {
        const card = el('div', 'town-card');
        const info = el('div', 'town-card-info');
        info.append(
          el('strong', '', '🏅 ' + it.name),
          el('small', '', it.desc + ' · Cost: ' + num(it.merit) + ' Merit')
        );
        const btns = el('div', 'town-card-btns');
        const bBtn = el('button', 'bf-btn sm gold', 'Redeem');
        bBtn.type = 'button';
        bBtn.disabled = (state.merit || 0) < it.merit;
        bBtn.onclick = async () => {
          try {
            playSfx('bb');
            await persist(E.buyMeritItem(state, it.id), 'Redeemed ' + it.name + '!');
          } catch (err) { toast(err.message); }
        };
        btns.append(bBtn);
        card.append(info, btns);
        box.append(card);
      }
    } else if (townTab === 'achievements') {
      const list = E.getAchievementStatus ? E.getAchievementStatus(state) : [];
      for (const a of list) {
        const card = el('div', 'town-card');
        const info = el('div', 'town-card-info');
        info.append(
          el('strong', '', (a.claimed ? '✅ ' : a.unlocked ? '🏆 ' : '🔒 ') + a.name),
          el('small', '', a.desc + ' · Reward: +' + num(a.merit) + ' Merit, +' + a.gems + ' Gems')
        );
        const btns = el('div', 'town-card-btns');
        const cBtn = el('button', 'bf-btn sm ' + (a.unlocked && !a.claimed ? 'gold' : ''), a.claimed ? 'Claimed' : a.unlocked ? 'Claim' : 'Locked');
        cBtn.type = 'button';
        cBtn.disabled = !a.unlocked || a.claimed;
        cBtn.onclick = async () => {
          try {
            playSfx('spark');
            await persist(E.claimAchievement(state, a.id), 'Claimed ' + a.name + ' (+' + num(a.merit) + ' Merit, +' + a.gems + ' Gems)!');
          } catch (err) { toast(err.message); }
        };
        btns.append(cBtn);
        card.append(info, btns);
        box.append(card);
      }
    } else if (townTab === 'guide') {
      const discovered = E.getDiscoveredUnitIds ? E.getDiscoveredUnitIds(state) : new Set();
      const total = C.UNITS.length;
      const pct = total ? Math.round((discovered.size / total) * 100) : 0;
      const hdr = el('div', 'town-card');
      const hInfo = el('div', 'town-card-info');
      hInfo.append(
        el('strong', '', '📖 Unit Guide — ' + discovered.size + ' / ' + total + ' Discovered (' + pct + '%)'),
        el('small', '', 'Tap any discovered hero to inspect Full Art, Stats, BB/UBB, Extra Skill & Lore.')
      );
      hdr.append(hInfo);
      box.append(hdr);

      if (!window._guideElFilter) window._guideElFilter = 'all';
      const fRow = el('div');
      fRow.style.cssText = 'display:flex;flex-wrap:wrap;gap:4px;margin:6px 0;';
      for (const ef of ['all', 'fire', 'water', 'earth', 'thunder', 'light', 'dark']) {
        const fb = el('button', 'bf-btn sm ' + (window._guideElFilter === ef ? 'gold' : ''), ef.toUpperCase());
        fb.type = 'button';
        fb.onclick = () => { window._guideElFilter = ef; renderTown(); };
        fRow.append(fb);
      }
      box.append(fRow);

      const grid = el('div');
      grid.style.cssText = 'display:grid;grid-template-columns:repeat(auto-fill,minmax(64px,1fr));gap:6px;margin-top:4px;';
      for (const def of C.UNITS) {
        if (window._guideElFilter !== 'all' && def.element !== window._guideElFilter) continue;
        const seen = discovered.has(Number(def.id));
        const cell = el('div');
        cell.style.cssText = 'background:#101a2e;border:1px solid ' + (seen ? '#c9a653' : '#2a3550') + ';border-radius:8px;padding:4px;text-align:center;font-size:10px;' + (seen ? 'cursor:pointer;' : '');
        const port = makePortrait(def.id, def.element);
        port.style.width = '48px'; port.style.height = '48px'; port.style.margin = '0 auto';
        if (!seen) port.style.filter = 'brightness(0.15) grayscale(1)';
        cell.append(port, el('div', 'muted', seen ? (def.name.slice(0, 10)) : '???'));
        if (seen) {
          cell.onclick = () => {
            $('dlg-unit-err').textContent = '';
            $('dlg-unit-title').textContent = def.name + ' (★' + def.rarity + ' · Guide)';
            const body = $('dlg-unit-body');
            body.replaceChildren();
            if (C.fullArtPath) {
              const fw = el('div');
              fw.style.cssText = 'text-align:center;margin-bottom:6px;background:radial-gradient(circle,rgba(255,215,100,0.14),transparent 70%);border-radius:10px;padding:4px 0;';
              const fi = document.createElement('img');
              fi.src = C.fullArtPath(def.id);
              fi.alt = def.name;
              fi.style.cssText = 'max-height:170px;max-width:100%;object-fit:contain;';
              fi.onerror = () => { fw.style.display = 'none'; };
              fw.append(fi);
              body.append(fw);
            }
            if (C.getUnitLore) {
              const lore = el('div', 'muted', C.getUnitLore(def));
              lore.style.cssText = 'font-style:italic;font-size:11px;margin:6px 0 8px;padding:6px 8px;background:rgba(255,215,100,0.06);border-left:2px solid #d4af37;border-radius:4px;';
              body.append(lore);
            }
            body.append(
              el('div', 'muted', 'BB: ' + def.bbName + ' · LS: ' + def.ls),
              el('div', 'muted', 'Base Stats (Max Lv.' + def.maxLv + '): HP ' + def.hp + ' / ATK ' + def.atk + ' / DEF ' + def.def + ' / REC ' + def.rec)
            );
            const es = C.getExtraSkill(def);
            if (es) body.append(el('div', 'muted es-line', 'ES: ' + es.name + ' — ' + es.desc));
            $('dlg-unit').showModal();
          };
        }
        grid.append(cell);
      }
      box.append(grid);
    } else if (townTab === 'settings') {
      const audCard = el('div', 'town-card');
      const audInfo = el('div', 'town-card-info');
      audInfo.append(
        el('strong', '', '🔊 Audio Controls'),
        el('small', '', 'Toggle background music & battle sound effects (Battle Speed is controlled in Battle).')
      );
      const audBtns = el('div', 'town-card-btns');
      const muteBtn = el('button', 'bf-btn sm gold', audioMuted ? 'Unmute Audio' : 'Mute Audio');
      muteBtn.type = 'button';
      muteBtn.onclick = () => {
        audioMuted = !audioMuted;
        if (audioMuted) stopBgm(); else playBgm(activeScreen);
        renderTown();
      };
      audBtns.append(muteBtn);
      audCard.append(audInfo, audBtns);
      box.append(audCard);

      const expCard = el('div', 'town-card');
      const expInfo = el('div', 'town-card-info');
      expInfo.append(
        el('strong', '', '💾 Portable Save Backup (JSON)'),
        el('small', '', 'Export your full Brave Frontier Unbound save or restore from a previous JSON backup.')
      );
      const expBtns = el('div', 'town-card-btns');
      const expBtn = el('button', 'bf-btn sm gold', 'Export JSON');
      expBtn.type = 'button';
      expBtn.onclick = () => {
        try {
          const json = E.exportSaveJson(state);
          const blob = new Blob([json], { type: 'application/json' });
          const a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          a.download = 'bf_unbound_save.json';
          a.click();
          toast('Exported bf_unbound_save.json!');
        } catch (err) { toast(err.message); }
      };
      expBtns.append(expBtn);
      expCard.append(expInfo, expBtns);
      box.append(expCard);

      const impCard = el('div', 'town-card');
      impCard.style.flexDirection = 'column';
      impCard.style.alignItems = 'stretch';
      const ta = document.createElement('textarea');
      ta.placeholder = 'Paste exported bf_unbound_save.json here to restore...';
      ta.rows = 3;
      ta.style.cssText = 'width:100%;background:#0a1120;color:#e6eefc;border:1px solid #35476e;border-radius:6px;padding:6px;font-size:11px;';
      const impBtn = el('button', 'bf-btn sm', 'Restore Save Backup');
      impBtn.type = 'button';
      impBtn.style.marginTop = '6px';
      impBtn.onclick = async () => {
        try {
          const restored = E.importSaveJson(ta.value);
          await persist(restored, 'Save restored successfully!');
          ta.value = '';
        } catch (err) { toast('Restore failed: ' + err.message); }
      };
      impCard.append(ta, impBtn);
      box.append(impCard);
    }
  }

  const QUEST_REGIONS = ['All', 'Mistral', 'Morgan', 'St. Lamia', 'Cordelica', 'Ishgria', 'Vortex', 'GGC', 'Raid', 'Trial', 'Endgame'];
  const AREA_PLATES = {
    Mistral: 'content/area/area_plate_0001.png',
    Morgan: 'content/area/area_plate_0002.png',
    'St. Lamia': 'content/area/area_plate_0003.png'
  };

  function renderQuests() {
    const qScreen = $('screen-quest');
    if (qScreen) qScreen.dataset.region = questRegion;
    const regBar = $('quest-regions');
    if (regBar) {
      regBar.replaceChildren();
      for (const reg of QUEST_REGIONS) {
        const b = el('button', 'q-tab' + (questRegion === reg ? ' active' : ''), reg);
        b.type = 'button';
        b.dataset.region = reg;
        b.setAttribute('aria-pressed', String(questRegion === reg));
        b.onclick = () => { questRegion = reg; renderQuests(); };
        regBar.append(b);
      }
    }
    const plateBox = $('quest-area-plate');
    if (plateBox) {
      const plateSrc = AREA_PLATES[questRegion];
      if (plateSrc) {
        plateBox.hidden = false;
        const pImg = document.createElement('img');
        pImg.src = plateSrc;
        pImg.alt = questRegion;
        plateBox.replaceChildren(pImg);
      } else {
        plateBox.hidden = true;
        plateBox.replaceChildren();
      }
    }
    const list = $('quest-list');
    list.replaceChildren();
    // M13: Friend Helper (Dual Leader Skill) selector bar
    if (C.FRIEND_HELPERS && C.FRIEND_HELPERS.length) {
      if (!window.__bfHelperId) window.__bfHelperId = C.FRIEND_HELPERS[0].id;
      const hBar = el('div', 'formrow');
      hBar.style.cssText = 'margin:6px 0 8px;padding:6px 8px;background:rgba(15,24,42,0.85);border:1px solid #3c5480;border-radius:8px;align-items:center;gap:8px;';
      const hLbl = el('span', 'muted', '🤝 Friend Helper (Dual LS):');
      hLbl.style.cssText = 'font-size:11px;font-weight:700;white-space:nowrap;color:#ffe082;';
      const hSel = document.createElement('select');
      hSel.className = 'bf-input';
      hSel.style.cssText = 'flex:1;font-size:12px;padding:4px 6px;';
      for (const h of C.FRIEND_HELPERS) {
        const hd = C.getUnit(h.unitId);
        if (!hd) continue;
        const opt = document.createElement('option');
        opt.value = h.id;
        opt.textContent = h.friendName + ' · ' + hd.name + ' (' + hd.ls + ')';
        if (window.__bfHelperId === h.id) opt.selected = true;
        hSel.append(opt);
      }
      hSel.onchange = () => { window.__bfHelperId = hSel.value; };
      hBar.append(hLbl, hSel);
      list.append(hBar);
    }
    // M18: Summoner's Arc (3rd Arc) Weapon selector bar
    if (C.SUMMONER_WEAPONS && E.equipSummonerWeapon) {
      const curW = C.getSummonerWeapon(state.summonerWeapon);
      const wBar = el('div', 'formrow');
      wBar.style.cssText = 'margin:0 0 8px;padding:6px 8px;background:rgba(22,16,38,0.88);border:1px solid #6b4c9a;border-radius:8px;align-items:center;gap:8px;';
      const wLbl = el('span', 'muted', '⚔️ 3rd Arc Weapon:');
      wLbl.style.cssText = 'font-size:11px;font-weight:700;white-space:nowrap;color:#d6b4ff;';
      const wSel = document.createElement('select');
      wSel.className = 'bf-input';
      wSel.style.cssText = 'flex:1;font-size:12px;padding:4px 6px;';
      for (const w of C.SUMMONER_WEAPONS) {
        const opt = document.createElement('option');
        opt.value = w.id;
        opt.textContent = w.name + ' (' + w.desc + ')';
        if (curW.id === w.id) opt.selected = true;
        wSel.append(opt);
      }
      wSel.onchange = async () => {
        try { await persist(E.equipSummonerWeapon(state, wSel.value), 'Equipped ' + C.getSummonerWeapon(wSel.value).name); } catch (_) {}
      };
      wBar.append(wLbl, wSel);
      list.append(wBar);
    }
    const filtered = questRegion === 'All' ? C.QUESTS : C.QUESTS.filter(q => q.region === questRegion);
    for (const q of filtered) {
      const card = el('div', 'quest-card');
      card.style.backgroundImage = "url('content/dungeon/" + q.bg + "')";
      const info = el('div', 'quest-info');
      const head = el('strong');
      head.append(el('span', 'q-badge reg-' + q.region.replace(/[^A-Za-z]/g, ''), q.region), document.createTextNode(q.name));
      if (state.clears > 0) {
        const clr = document.createElement('img');
        clr.src = 'content/mission_select/clear.png';
        clr.alt = 'CLEAR';
        clr.className = 'q-clear-img';
        head.append(clr);
      }
      info.append(head, el('small', '', q.waves + ' Waves · Lv.' + q.enemyLv + ' · +' + num(q.zel) + ' Zel · +' + q.gems + ' Gem(s) · Energy: ∞'));
      const go = el('button', 'bf-btn bf-play-btn sm', 'PLAY');
      go.type = 'button';
      go.onclick = () => {
        repeatRemaining = questRepeatCount === -1 ? -1 : Math.max(0, questRepeatCount - 1);
        startBattle(q);
      };
      card.append(info, go);
      list.append(card);
    }
  }

  let rollbackSnapshot = null;

  function renderMenu() {
    if ($('opt-name')) $('opt-name').value = state.summonerName || 'Summoner';
    $('opt-auto').textContent = state.autoBattle ? 'ON' : 'OFF';
    $('opt-speed').textContent = state.battleSpeed + '×';
    if ($('opt-bgm')) $('opt-bgm').textContent = isBgmOn() ? 'ON' : 'OFF';
    if ($('opt-sfx')) $('opt-sfx').textContent = isSfxOn() ? 'ON' : 'OFF';
    $('menu-clears').textContent = num(state.clears);
    $('menu-units').textContent = num(state.units.length);
    if ($('btn-rollback-save')) $('btn-rollback-save').disabled = !rollbackSnapshot;
  }

  function renderArena() {
    for (const b of document.querySelectorAll('[data-arena-tab]')) {
      b.classList.toggle('active', b.dataset.arenaTab === arenaTab);
    }
    const sum = $('arena-summary');
    const list = $('arena-content');
    if (!sum || !list) return;
    sum.replaceChildren();
    list.replaceChildren();

    if (arenaTab === 'arena') {
      const ar = E.getArena(state);
      const rk = C.getArenaRank(ar.abp);
      const left = el('div');
      left.append(
        el('strong', '', '⚔️ Arena Rank: ' + rk.name + ' (' + num(ar.abp) + ' ABP)'),
        el('small', '', 'Record: ' + num(ar.wins) + 'W - ' + num(ar.losses) + 'L · Orbs: ' + ar.orbs + '/3' + (rk.nextAbp ? (' · Next: ' + rk.nextName + ' at ' + num(rk.nextAbp) + ' ABP') : ' · MAX RANK'))
      );
      const rBtn = el('button', 'bf-btn sm gold', 'Recharge Orbs (∞)');
      rBtn.type = 'button';
      rBtn.id = 'btn-arena-refill';
      rBtn.disabled = ar.orbs >= 3;
      rBtn.onclick = async () => {
        try {
          const res = E.refillArenaOrbs(state);
          playSfx('heal');
          await persist(res.state, 'Arena Orbs recharged (3/3)!');
        } catch (err) { toast(err.message); }
      };
      sum.append(left, rBtn);

      for (const opp of C.ARENA_OPPONENTS) {
        const card = el('div', 'town-card');
        const info = el('div', 'town-card-info');
        info.append(
          el('strong', '', '[' + opp.tier + '] ' + opp.name + ' (Lv.' + opp.lv + ')'),
          el('small', '', 'Win: +' + num(opp.abpWin) + ' ABP · +' + num(opp.zel) + ' Zel · +' + num(opp.karma) + ' Karma')
        );
        const ports = el('div', 'arena-opp-portraits');
        for (const uid of opp.enemies) {
          const im = document.createElement('img');
          im.src = C.portraitPath(uid);
          im.alt = '';
          im.onerror = () => { im.style.display = 'none'; };
          ports.append(im);
        }
        info.append(ports);
        const fight = el('button', 'bf-btn sm gold', 'FIGHT');
        fight.type = 'button';
        fight.disabled = ar.orbs < 1;
        fight.onclick = () => startArenaBattle(opp);
        card.append(info, fight);
        list.append(card);
      }
    } else {
      const fh = E.getFh(state);
      const left = el('div');
      left.append(
        el('strong', '', '🏆 Hunter Rank: HR ' + fh.hr + ' / 50'),
        el('small', '', 'Total Esteem: ' + num(fh.totalScore) + ' · Best Run: ' + num(fh.bestScore) + ' · Runs: ' + num(fh.runs))
      );
      sum.append(left);

      for (const stg of C.FH_STAGES) {
        const card = el('div', 'quest-card');
        card.style.backgroundImage = "url('content/dungeon/" + stg.bg + "')";
        const info = el('div', 'quest-info');
        const head = el('strong');
        head.append(el('span', 'q-badge reg-Trial', 'FH'), document.createTextNode(stg.name));
        info.append(head, el('small', '', stg.waves + ' Stages · Lv.' + stg.enemyLv + ' · Target: ' + num(stg.targetScore) + ' pts · +' + stg.gems + ' Gem(s)'));
        const go = el('button', 'bf-btn bf-play-btn sm', 'RUN');
        go.type = 'button';
        go.onclick = () => startFhBattle(stg);
        card.append(info, go);
        list.append(card);
      }
    }
  }

  function renderScreen() {
    if (!state) return;
    renderHud();
    if (activeScreen === 'home') renderHome();
    else if (activeScreen === 'unit') renderUnitBox();
    else if (activeScreen === 'squad') renderSquad();
    else if (activeScreen === 'quest') renderQuests();
    else if (activeScreen === 'town') renderTown();
    else if (activeScreen === 'arena') renderArena();
    else if (activeScreen === 'summon' && $('summon-pool-count')) {
      $('summon-pool-count').textContent = 'Summon ' + C.SUMMON_POOL.length + ' iconic 6★–8★ Brave Frontier heroes directly into your Unit Box.';
    }
    else if (activeScreen === 'menu') renderMenu();
  }

  function renderAll() { renderHud(); renderScreen(); }

  // ===== LIVE 6-UNIT CANVAS BATTLE ENGINE (SBB, SPARK, ELEMENTAL ADVANTAGE, SPHERES) =====
  const imgCache = new Map();
  function cachedImg(src) {
    if (imgCache.has(src)) return imgCache.get(src);
    const img = new Image();
    img.src = src;
    imgCache.set(src, img);
    return img;
  }

  // Encounter-scoped timer ownership. A delayed action belongs only to the
  // encounter (and auto schedule) that queued it, never the next encounter.
  function clearBattleTimers(owner, autoOnly = false) {
    if (!owner) return;
    const timers = autoOnly ? owner.autoTimers : owner.timers;
    for (const id of timers) {
      clearTimeout(id);
      owner.timers.delete(id);
      owner.autoTimers.delete(id);
    }
  }

  function battleLater(owner, action, delay, auto = false) {
    if (owner !== battle) return;
    const id = setTimeout(() => {
      owner.timers.delete(id);
      owner.autoTimers.delete(id);
      if (owner !== battle) return;
      if (auto && (!owner.auto || owner.busy || owner.over)) return;
      action();
    }, delay);
    owner.timers.add(id);
    if (auto) owner.autoTimers.add(id);
  }

  function closeBattle(owner, allowRepeat = false) {
    if (!owner || owner !== battle) return;
    const mode = owner.mode || 'quest';
    const nextQuest = (allowRepeat && mode === 'quest' && repeatRemaining !== 0) ? owner.quest : null;
    if (!allowRepeat) repeatRemaining = 0;
    clearBattleTimers(owner);
    battle = null;
    if (battleAnimId !== null) {
      cancelAnimationFrame(battleAnimId);
      battleAnimId = null;
    }
    if (nextQuest) {
      if (repeatRemaining > 0) repeatRemaining--;
      startBattle(nextQuest);
      return;
    }
    setScreen(mode === 'arena' || mode === 'fh' ? 'arena' : 'quest');
  }

  function enemyPos(e, isBoss) {
    if (isBoss) return { x: 108, y: 175 };
    return { x: 76 + (e.slot % 2) * 58, y: 122 + e.slot * 64 };
  }

  function partyPos(p) {
    const col = p.slot % 2, row = Math.floor(p.slot / 2);
    return { x: 318 + col * 84 - Math.round(p.lunge * 72), y: 104 + row * 72 };
  }

  function syncAutoButtons() {
    if (!battle) return;
    $('btn-battle-auto').textContent = 'AUTO: ' + (battle.auto ? 'ON' : 'OFF');
    const actAuto = $('btn-act-auto');
    if (actAuto) {
      actAuto.classList.toggle('active', !!battle.auto);
      const img = actAuto.querySelector('img');
      if (img) img.src = battle.auto ? 'content/battle_actions/action_auto2.png' : 'content/battle_actions/action_auto1.png';
    }
  }

  function syncRepeatButton() {
    const btn = $('btn-battle-repeat');
    if (!btn) return;
    if (battle && battle.mode !== 'quest') { btn.hidden = true; return; }
    btn.hidden = false;
    btn.textContent = repeatRemaining === -1 ? 'REP: ∞' : repeatRemaining > 0 ? ('REP: ' + repeatRemaining + '×') : 'REP: OFF';
    btn.classList.toggle('gold', repeatRemaining !== 0);
  }

  function syncActionToolbar() {
    if (!battle) return;
    const ready = battle.party.filter(m => m.hp > 0 && !m.acted);
    const hasReady = !battle.busy && !battle.over && ready.length > 0;
    const hasBb = !battle.busy && !battle.over && ready.some(m => m.bb >= 100);
    if ($('btn-act-attack')) $('btn-act-attack').disabled = !hasReady;
    if ($('btn-act-guard')) $('btn-act-guard').disabled = !hasReady;
    if ($('btn-act-bb')) $('btn-act-bb').disabled = !hasBb;
    if ($('btn-act-auto')) $('btn-act-auto').disabled = !!battle.over;
  }

  function startArenaBattle(opp) {
    const ar = E.getArena(state);
    if (ar.orbs < 1) { toast('No Arena Orbs left — tap Recharge Orbs!'); return; }
    repeatRemaining = 0;
    startBattle({
      id: opp.id, region: 'Arena', name: 'Arena: ' + opp.name,
      bg: opp.bg, waves: 1, enemyLv: opp.lv, zel: opp.zel, karma: opp.karma, gems: 0,
      drops: [], enemies: opp.enemies
    }, { mode: 'arena', opp });
  }

  function startFhBattle(stg) {
    repeatRemaining = 0;
    startBattle({
      id: stg.id, region: 'FH', name: stg.name,
      bg: stg.bg, waves: stg.waves, enemyLv: stg.enemyLv, zel: stg.zel, karma: stg.karma, gems: stg.gems,
      drops: [], enemies: stg.enemies
    }, { mode: 'fh', fhStage: stg });
  }

  function startBattle(quest, opts) {
    if (battle || saving || !state) return;
    const mode = (opts && opts.mode) || 'quest';
    const leaderUnit = state.squad[0] ? state.units.find(x => x.id === state.squad[0]) : null;
    const leaderDef = leaderUnit ? C.getUnit(leaderUnit.unitId) : null;
    const baseLs = C.parseLeaderSkill(leaderDef);
    const helperObj = (mode === 'quest' && C.FRIEND_HELPERS)
      ? (C.FRIEND_HELPERS.find(h => h.id === window.__bfHelperId) || C.FRIEND_HELPERS[0])
      : null;
    const helperDef = helperObj ? C.getUnit(helperObj.unitId) : null;
    const hls = helperDef ? C.parseLeaderSkill(helperDef) : { hp: 0, atk: 0, def: 0, rec: 0, spark: 0, crit: 0, bcFill: 0, mitigate: 0 };
    const sw = C.getSummonerWeapon ? C.getSummonerWeapon(state.summonerWeapon) : { hp: 0, atk: 0, def: 0, spark: 0 };
    const ls = {
      name: helperDef ? (baseLs.name + ' + ' + hls.name) : baseLs.name,
      hp: baseLs.hp + hls.hp + (sw.hp || 0),
      atk: baseLs.atk + hls.atk + (sw.atk || 0),
      def: baseLs.def + hls.def + (sw.def || 0),
      rec: baseLs.rec + hls.rec,
      spark: baseLs.spark + hls.spark + (sw.spark || 0),
      crit: baseLs.crit + hls.crit,
      bcFill: baseLs.bcFill + hls.bcFill,
      mitigate: Math.min(0.35, baseLs.mitigate + hls.mitigate)
    };

    const party = state.squad.map((id, slot) => {
      const u = state.units.find(x => x.id === id);
      if (!u) return null;
      const def = C.getUnit(u.unitId);
      const st = E.statsOf(u);
      const sp = st.sphere;
      const role = C.getCombatRole(def);
      const es = C.getExtraSkill(def) || { hp: 0, atk: 0, def: 0, rec: 0, crit: 0, spark: 0, bcTurn: 0, name: null };
      const ubbEffect = C.getUbbEffect(def);
      const ubbUnlocked = !!st.sbbUnlocked && C.hasUbb(def);
      const maxHp = Math.round(st.hp * (1 + ls.hp + es.hp));
      return {
        slot, id: u.id, unitId: u.unitId, name: def.name, element: def.element, bbName: def.bbName,
        maxHp, hp: maxHp,
        atk: Math.round(st.atk * (1 + ls.atk + es.atk)),
        def: Math.round(st.def * (1 + ls.def + es.def)),
        rec: Math.round(st.rec * (1 + ls.rec + es.rec)),
        bb: 75, maxBb: ubbUnlocked ? C.UBB_GAUGE : st.sbbUnlocked ? 200 : 100, sbbUnlocked: st.sbbUnlocked, ubbUnlocked,
        ubbEffect,
        esName: es.name,
        bcTurn: (sp ? sp.bcTurn : 0) + (st.spBcTurn || 0) + Math.round(ls.bcFill * 24) + es.bcTurn,
        sparkBonus: (sp ? sp.spark : 0) + (st.spSpark || 0) + ls.spark + es.spark,
        critBonus: ls.crit + (st.spCrit || 0) + es.crit,
        statusImmune: !!((sp && sp.statusImmune) || st.spStatusImmune || es.statusImmune),
        angelIdol: !!es.angelIdol,
        role,
        ailment: null,
        atlas: C.getAtlasInfo(u.unitId), animMode: 'idle', animFrame: slot % 4, animTick: slot * 2,
        guarding: false, acted: false, lunge: 0
      };
    }).filter(Boolean);
    if (!party.length) { toast('Assign at least 1 unit to your squad'); return; }

    battle = {
      quest,
      mode,
      opp: opts ? opts.opp : null,
      fhStage: opts ? opts.fhStage : null,
      fhScore: 0,
      ls,
      leaderName: leaderDef ? leaderDef.name : 'None',
      wave: 1,
      totalWaves: quest.waves,
      turn: 1,
      trialHp50Done: false,
      auto: !!state.autoBattle,
      speed: state.battleSpeed || 2,
      mitigateTurns: 0,
      aresTurns: 0,
      ubbTurns: 0,
      ubbMiti: 0.75,
      ubbAtk: 1.0,
      ubbSpark: 0,
      ubbCrit: 0,
      ubbLabel: '',
      party,
      enemies: [],
      popups: [],
      particles: [],
      cutIn: null,
      targetSlot: null,
      frameTick: 0,
      lastHitAt: 0,
      busy: false,
      over: false,
      timers: new Set(),
      autoTimers: new Set(),
      bgImg: cachedImg('content/dungeon/' + quest.bg)
    };
    spawnWave();
    $('battle-title').textContent = quest.name;
    const dlg = C.BOSS_DIALOGUES && C.BOSS_DIALOGUES[quest.id];
    if (dlg) {
      $('battle-log').textContent = '💬 ' + dlg.speaker + ': “' + dlg.line + '”';
      toast(dlg.speaker + ': “' + dlg.line + '”');
    }
    syncAutoButtons();
    syncRepeatButton();
    $('btn-battle-speed').textContent = battle.speed + '×';
    $('btn-battle-retreat').textContent = 'Retreat';
    for (const id of ['btn-battle-retreat','btn-battle-auto','btn-battle-repeat','btn-battle-speed']) {
      if ($(id)) $(id).disabled = false;
    }
    setScreen('battle');
    renderBattleStatusBar();
    renderBattleItems();
    renderBattleDeck();
    if (battleAnimId) cancelAnimationFrame(battleAnimId);
    battleAnimId = requestAnimationFrame(drawBattle);
    if (battle.auto) scheduleAutoTurn();
  }

  function renderBattleStatusBar() {
    const bar = $('battle-status-bar');
    if (!bar || !battle) return;
    bar.replaceChildren();
    bar.append(el('span', 'b-pill ls', '★ LS: ' + battle.ls.name));
    if (battle.quest && battle.quest.region === 'Trial') bar.append(el('span', 'b-pill', 'Turn ' + battle.turn));
    if (battle.mode === 'fh') bar.append(el('span', 'b-pill fh', '🏆 FH: ' + num(battle.fhScore)));
    if (battle.mitigateTurns > 0) bar.append(el('span', 'b-pill miti', '🛡️ 50% MITI (' + battle.mitigateTurns + 't)'));
    if (battle.aresTurns > 0) bar.append(el('span', 'b-pill ares', '🎵 ARES BC+ (' + battle.aresTurns + 't)'));
    if (battle.ubbTurns > 0) {
      const pill = el('span', 'b-pill ubb');
      const ico = document.createElement('img');
      ico.src = 'content/battle/buff_ubb_icon.png';
      ico.alt = '';
      ico.onerror = () => ico.remove();
      const mitiPct = Math.round((battle.ubbMiti || 0.75) * 100);
      const atkPct = Math.round((battle.ubbAtk || 1.0) * 100);
      pill.append(ico, document.createTextNode(' UBB: ' + mitiPct + '% MITI · +' + atkPct + '% ATK (' + battle.ubbTurns + 't)'));
      bar.append(pill);
    }
  }

  function renderBattleItems() {
    const bar = $('battle-items');
    if (!bar || !battle || !state) return;
    const inv = E.getItems(state);
    bar.replaceChildren();
    for (const it of C.BATTLE_ITEMS) {
      const cnt = inv[it.id] || 0;
      const btn = el('button', 'b-item-btn');
      btn.type = 'button';
      btn.dataset.itemId = it.id;
      btn.title = it.name + ': ' + it.desc;
      btn.disabled = cnt <= 0 || battle.busy || battle.over || saving;
      const lbl = el('span');
      lbl.style.cssText = 'display:inline-flex;align-items:center;gap:3px;';
      if (it.iconImg) {
        const ic = document.createElement('img');
        ic.src = it.iconImg; ic.alt = '';
        ic.style.cssText = 'width:16px;height:16px;object-fit:contain;vertical-align:middle;';
        ic.onerror = () => { ic.replaceWith(document.createTextNode(it.icon)); };
        lbl.append(ic, document.createTextNode(' ' + it.name.split(' ')[0]));
      } else {
        lbl.textContent = it.icon + ' ' + it.name.split(' ')[0];
      }
      btn.append(lbl, el('b', '', '×' + cnt));
      const owner = battle;
      btn.onclick = () => { if (battle === owner) useBattleItem(it.id); };
      bar.append(btn);
    }
  }

  async function useBattleItem(itemId) {
    if (!battle || battle.busy || battle.over || saving) return;
    const owner = battle;
    let res;
    try { res = E.consumeItem(state, itemId); } catch (err) { toast(err.message); return; }
    try { await persist(res.state); } catch (_) { return; }
    if (battle !== owner || battle.over) return;

    if (itemId === 'high_cure') {
      for (const m of battle.party) {
        if (m.hp > 0) {
          m.hp = Math.min(m.maxHp, m.hp + 1800);
          const pos = partyPos(m);
          battle.popups.push({ x: pos.x - 18, y: pos.y - 26, text: '+1,800', color: '#7dffb3', life: 1 });
        }
      }
      playSfx('heal');
      $('battle-log').textContent = 'Used High Cure — Party healed +1,800 HP!';
    } else if (itemId === 'fujin') {
      const target = battle.party.filter(m => m.hp > 0).sort((a, b) => a.bb - b.bb)[0];
      if (target) {
        target.bb = Math.max(target.bb, 100);
        const pos = partyPos(target);
        battle.popups.push({ x: pos.x - 20, y: pos.y - 26, text: 'BB FULL!', color: '#ffe878', life: 1 });
        $('battle-log').textContent = 'Used Fujin Potion — ' + target.name + ' BB gauge filled!';
      }
      playSfx('spark');
    } else if (itemId === 'revive') {
      const dead = battle.party.find(m => m.hp <= 0);
      if (dead) {
        dead.hp = Math.round(dead.maxHp * 0.6);
        dead.acted = false;
        dead.ailment = null;
        const pos = partyPos(dead);
        battle.popups.push({ x: pos.x - 20, y: pos.y - 26, text: 'REVIVE!', color: '#fff3a1', life: 1 });
        $('battle-log').textContent = 'Used Revive — ' + dead.name + ' returned to battle!';
      } else {
        $('battle-log').textContent = 'Used Revive — All allies are already standing!';
      }
      playSfx('heal');
    } else if (itemId === 'ares_flute') {
      battle.aresTurns = Math.max(battle.aresTurns, 2);
      playSfx('spark');
      $('battle-log').textContent = "Used Ares' Flute — +60% BC Drop Rate for 2 turns!";
    } else if (itemId === 'holy_water') {
      for (const m of battle.party) m.ailment = null;
      playSfx('heal');
      $('battle-log').textContent = 'Used Holy Water — All status ailments cured!';
    }
    renderBattleStatusBar();
    renderBattleItems();
    renderBattleDeck();
  }

  function spawnWave() {
    const q = battle.quest;
    const isArena = battle.mode === 'arena';
    const isBoss = !isArena && battle.wave === battle.totalWaves;
    const count = isArena ? Math.min(5, q.enemies.length) : isBoss ? 1 : 3;
    battle.enemies = [];
    battle.targetSlot = null;
    for (let i = 0; i < count; i++) {
      const uid = isArena ? q.enemies[i % q.enemies.length] : q.enemies[(battle.wave + i) % q.enemies.length];
      const def = C.getUnit(uid) || C.UNITS[0];
      const hp = Math.round((isBoss ? 4800 : isArena ? 2400 : 1900) * (1 + q.enemyLv * 0.14));
      battle.enemies.push({
        slot: i,
        unitId: def.id,
        name: (isBoss ? 'BOSS ' : '') + def.name,
        element: def.element,
        isBoss,
        maxHp: hp,
        hp,
        atk: Math.round(320 + q.enemyLv * 24),
        atlas: C.getAtlasInfo(def.id),
        animMode: 'idle',
        animFrame: i % 4,
        animTick: i * 3,
        flash: 0
      });
    }
    syncBgm(q.region === 'Trial' ? 'trial' : isArena ? 'arena' : (isBoss || battle.mode === 'fh') ? 'boss' : 'battle');
    $('battle-wave').textContent = isArena ? 'ARENA' : ('Wave ' + battle.wave + '/' + battle.totalWaves);
    $('battle-log').textContent = isArena ? (q.name + ' — Battle Start!') : ('Wave ' + battle.wave + ' begins!');
  }

  const AILMENT_ICON = { poison: '☠️', curse: '🚫', paralysis: '⚡' };

  function renderBattleDeck() {
    if (!battle) return;
    const deck = $('battle-deck');
    deck.replaceChildren();
    for (const p of battle.party) {
      const em = C.ELEMENTS[p.element] || C.ELEMENTS.fire;
      const isUbb = p.ubbUnlocked && p.bb >= C.UBB_GAUGE && p.ailment !== 'curse';
      const isSbb = p.sbbUnlocked && p.bb >= 200 && p.ailment !== 'curse';
      const isBb = p.bb >= 100 && p.ailment !== 'curse';
      const ailCls = p.ailment ? (' ' + (p.ailment === 'curse' ? 'cursed' : p.ailment === 'paralysis' ? 'paralyzed' : 'poisoned')) : '';
      const b = el('button', 'b-unit' + ailCls + (p.hp <= 0 ? ' dead' : p.guarding ? ' guarding acted' : p.acted ? ' acted' : isUbb ? ' ubb-ready' : isSbb ? ' sbb-ready' : isBb ? ' bb-ready' : ''));
      b.style.setProperty('--el-col', em.color);
      b.disabled = p.hp <= 0 || p.acted || battle.busy || battle.over;
      const img = document.createElement('img');
      img.src = C.portraitPath(p.unitId);
      img.onerror = () => { img.style.display = 'none'; };
      const info = el('div', 'b-info');
      const ailTag = p.ailment ? (' ' + (AILMENT_ICON[p.ailment] || '')) : '';
      info.append(el('strong', '', p.name + (p.guarding ? ' GUARD' : isUbb ? ' ★UBB' : isSbb ? ' ★SBB' : isBb ? ' ★BB' : '') + ailTag));
      const hpBar = el('div', 'b-bar b-hp'); hpBar.append(Object.assign(el('div'), { style: 'width:' + Math.max(0, Math.round(100 * p.hp / p.maxHp)) + '%' }));
      const tier = p.bb > 200 ? 2 : p.bb > 100 ? 1 : 0;
      const bbPct = Math.min(100, Math.round(p.bb - tier * 100));
      const bbBar = el('div', 'b-bar b-bb' + (tier === 2 ? ' ubb' : tier === 1 ? ' sbb' : ''));
      bbBar.append(Object.assign(el('div'), { style: 'width:' + bbPct + '%' }));
      info.append(hpBar, bbBar);
      b.append(img, info);
      const owner = battle;
      let swX = null, swY = null, swiped = false;
      b.addEventListener('pointerdown', ev => { swX = ev.clientX; swY = ev.clientY; swiped = false; });
      b.addEventListener('pointerup', ev => {
        if (swX === null || battle !== owner) return;
        const dx = ev.clientX - swX, dy = ev.clientY - swY;
        swX = null; swY = null;
        if (Math.hypot(dx, dy) < 26) return;
        swiped = true;
        if (dy > 26 && Math.abs(dy) >= Math.abs(dx)) { playerGuard(p); return; }
        if (dx > 26 && Math.abs(dx) > Math.abs(dy) && (isUbb || isSbb)) { playerAttack(p, 'bb'); return; }
        if (dy < -26 && Math.abs(dy) >= Math.abs(dx) && isBb) { playerAttack(p, 'bb'); return; }
        playerAttack(p);
      });
      b.onclick = () => { if (swiped) { swiped = false; return; } if (battle === owner) playerAttack(p); };
      deck.append(b);
    }
    syncActionToolbar();
    renderBattleStatusBar();
    renderBattleItems();
  }

  function advanceBattleTurnOrWave() {
    if (!battle) return;
    if (battle.enemies.every(e => e.hp <= 0)) {
      const owner = battle;
      battle.busy = true;
      clearBattleTimers(owner, true);
      renderBattleDeck();
      battleLater(owner, () => {
        if (battle.over) return;
        if (battle.wave < battle.totalWaves) {
          battle.wave++;
          for (const m of battle.party) {
            m.acted = false;
            m.guarding = false;
            m.animMode = 'idle';
            if (m.hp > 0) m.bb = Math.min(m.maxBb, m.bb + 28 + m.bcTurn);
          }
          spawnWave();
          battle.busy = false;
          renderBattleDeck();
          if (battle.auto) scheduleAutoTurn();
        } else {
          finishBattle(true);
        }
      }, 650 / battle.speed);
    } else if (battle.party.every(m => m.hp <= 0 || m.acted)) {
      enemyTurn();
    } else {
      renderBattleDeck();
    }
  }

  function spawnParticles(x, y, isBb) {
    if (!battle) return;
    const count = isBb ? 7 : 3;
    for (let i = 0; i < count; i++) {
      battle.particles.push({
        kind: i % 3 === 0 ? 'hc' : 'bc',
        x: x + (Math.random() - 0.5) * 32,
        y: y + (Math.random() - 0.5) * 20,
        vx: 2.2 + Math.random() * 2.5,
        vy: -2.6 - Math.random() * 2.2,
        life: 1
      });
    }
  }

  function playerAttack(p, mode) {
    if (!battle || battle.busy || battle.over || !battle.party.includes(p) || p.hp <= 0 || p.acted) return;
    const living = battle.enemies.filter(e => e.hp > 0);
    if (!living.length) return;
    if (p.ailment === 'paralysis') {
      p.acted = true;
      p.ailment = null;
      const pos = partyPos(p);
      battle.popups.push({ x: pos.x - 28, y: pos.y - 26, text: 'PARALYZED', color: '#ffd54f', life: 1 });
      $('battle-log').textContent = p.name + ' is paralyzed and cannot act this turn!';
      advanceBattleTurnOrWave();
      return;
    }
    p.acted = true;
    p.guarding = false;
    p.lunge = 1;
    p.animMode = 'attack';
    p.animFrame = p.atlas ? p.atlas.idleFrames : 0;
    p.animTick = 0;
    const now = Date.now();
    const isSpark = battle.lastHitAt > 0 && (now - battle.lastHitAt) <= 450;
    battle.lastHitAt = now;
    const allowBb = mode !== 'normal' && p.ailment !== 'curse';
    const useUbb = allowBb && p.ubbUnlocked && p.bb >= C.UBB_GAUGE;
    const useSbb = allowBb && !useUbb && p.sbbUnlocked && p.bb >= 200;
    const useBb = allowBb && (useUbb || useSbb || p.bb >= 100);
    const ubbKit = useUbb ? (p.ubbEffect || C.getUbbEffect(C.getUnit(p.unitId))) : null;
    const atkBuff = battle.ubbTurns > 0 ? (1 + (battle.ubbAtk || 1.0)) : 1.0;
    const ubbSparkBonus = battle.ubbTurns > 0 ? (battle.ubbSpark || 0) : 0;
    const ubbCritBonus = battle.ubbTurns > 0 ? (battle.ubbCrit || 0) : 0;
    const bcMult = battle.aresTurns > 0 ? 1.6 : 1.0;
    if (useBb) {
      p.bb = 0;
      const ubbTitle = ubbKit ? ('UBB: ' + ubbKit.name) : ('UBB: ULTIMATE ' + p.bbName);
      battle.cutIn = { unitId: p.unitId, name: p.name, skill: (useUbb ? ubbTitle : useSbb ? ('SBB: SUPER ' + p.bbName) : ('BB: ' + p.bbName)), isSbb: useSbb || useUbb, isUbb: useUbb, element: p.element, life: 1 };
      battle.screenFlash = { color: useUbb ? '#ff6bf2' : useSbb ? '#ffae42' : '#78d8ff', life: 0.65 };
      playSfx('bb');
    } else {
      p.bb = Math.min(p.maxBb, p.bb + Math.round((38 + (isSpark ? 14 : 0)) * bcMult));
      playSfx(isSpark ? 'spark' : 'slash');
    }
    if (isSpark) {
      battle.sparkCount = (battle.sparkCount || 0) + 1;
      battle.sparkLife = 1.4;
    }
    battle.odGauge = Math.min(100, (battle.odGauge || 0) + (useBb ? 18 : 10) + (isSpark ? 6 : 0));
    const odBtn = $('btn-battle-od');
    if (odBtn) {
      const ready = battle.odGauge >= 100 && battle.party.some(u => u.hp > 0 && u.ubbUnlocked);
      odBtn.disabled = !ready;
      odBtn.textContent = ready ? '⚡ OD READY!' : ('⚡ OD ' + battle.odGauge + '%');
      odBtn.classList.toggle('gold', ready);
    }
    const focused = battle.targetSlot !== null ? living.find(e => e.slot === battle.targetSlot) : null;
    const targets = useBb ? living : [focused || living[0]];
    let killsThisAction = 0;
    for (const t of targets) {
      const wasAlive = t.hp > 0;
      const critChance = Math.min(0.95, (useUbb ? 0.60 : useSbb ? 0.45 : 0.30) + ((p.critBonus || 0) + ubbCritBonus) * 0.25);
      const crit = Math.random() < critChance;
      const elMult = C.elementMultiplier(p.element, t.element);
      const sparkMult = isSpark ? (1.5 + p.sparkBonus + ubbSparkBonus) : 1.0;
      const baseMult = useUbb ? (ubbKit ? ubbKit.mult : 5.0) : useSbb ? 3.2 : useBb ? 2.4 : 1.15;
      const dmg = Math.round(p.atk * atkBuff * baseMult * elMult * sparkMult * (crit ? 1.5 : 1) * (0.92 + Math.random() * 0.16));
      const overkill = wasAlive && dmg > t.hp;
      t.hp = Math.max(0, t.hp - dmg);
      if (wasAlive && t.hp === 0 && t.angelIdol) {
        t.angelIdol = false;
        t.hp = Math.max(1, Math.round(t.maxHp * 0.15));
        const epAi = enemyPos(t, t.isBoss);
        battle.popups.push({ x: epAi.x - 28, y: epAi.y - 44, text: 'ANGEL IDOL!', color: '#ffe878', life: 1.2 });
      }
      if (wasAlive && t.hp === 0) killsThisAction++;
      if (battle.mode === 'fh') {
        battle.fhScore += Math.round(dmg * 0.6)
          + (isSpark ? 1200 : 0)
          + (elMult >= 1.3 ? 800 : 0)
          + (crit ? 600 : 0)
          + (overkill ? 1500 : 0);
      }
      t.flash = 1;
      const ep = enemyPos(t, t.isBoss);
      spawnParticles(ep.x, ep.y, useBb);
      const tags = [];
      if (useUbb) tags.push('UBB');
      else if (useSbb) tags.push('SBB');
      if (isSpark) tags.push('SPARK');
      if (elMult >= 1.3) tags.push('WEAK!');
      else if (elMult <= 0.8) tags.push('RESIST');
      else if (crit) tags.push('CRIT!');
      const col = useUbb ? '#ff6bf2' : useSbb ? '#ffae42' : isSpark ? '#8ef5ff' : elMult >= 1.3 ? '#ffe878' : elMult <= 0.8 ? '#b0bec5' : '#fff';
      battle.popups.push({ x: ep.x - 16, y: ep.y - 26, text: (tags.length ? tags.join(' ') + ' ' : '') + num(dmg), color: col, life: 1 });
    }
    if (battle.mode === 'fh' && killsThisAction >= 2) {
      battle.fhScore += killsThisAction * 2500;
    }
    const extraNotes = [];
    if (useBb && p.role) {
      if (p.role.mitigate) {
        battle.mitigateTurns = Math.max(battle.mitigateTurns, 1);
        extraNotes.push('🛡️ 50% Mitigation');
      }
      if (p.role.heal) {
        for (const m of battle.party) {
          if (m.hp > 0) m.hp = Math.min(m.maxHp, m.hp + Math.round(m.maxHp * 0.28));
        }
        extraNotes.push('💚 Party Heal');
      }
      if (p.role.cleanse) {
        for (const m of battle.party) m.ailment = null;
        extraNotes.push('✨ Cleanse');
      }
    }
    if (useSbb) {
      for (const m of battle.party) { if (m.hp > 0) m.hp = Math.min(m.maxHp, m.hp + Math.round(m.maxHp * 0.18)); }
    }
    if (useUbb) {
      const k = ubbKit || { name: 'Ultimate ' + p.bbName, miti: 0.75, atkBuff: 1.0, sparkBuff: 0, critBuff: 0, healPct: 0.5, turns: 2, angelIdol: false, bcFill: 0 };
      for (const m of battle.party) {
        if (m.hp > 0) {
          m.hp = Math.min(m.maxHp, m.hp + Math.round(m.maxHp * (k.healPct || 0.5)));
          if (k.bcFill > 0) m.bb = Math.min(m.maxBb, m.bb + k.bcFill);
          if (k.angelIdol) m.angelIdol = true;
        }
        m.ailment = null;
      }
      battle.ubbTurns = Math.max(battle.ubbTurns, k.turns || 2);
      battle.ubbMiti = Math.max(battle.ubbMiti || 0, k.miti || 0.75);
      battle.ubbAtk = Math.max(battle.ubbAtk || 0, k.atkBuff || 1.0);
      battle.ubbSpark = Math.max(battle.ubbSpark || 0, k.sparkBuff || 0);
      battle.ubbCrit = Math.max(battle.ubbCrit || 0, k.critBuff || 0);
      battle.ubbLabel = k.name;
      extraNotes.push('🌈 ' + Math.round((k.miti || 0.75) * 100) + '% MITI · +' + Math.round((k.atkBuff || 1.0) * 100) + '% ATK (' + (k.turns || 2) + 't)' + (k.angelIdol ? ' · Angel Idol' : ''));
    }
    $('battle-log').textContent = p.name + (useUbb ? (' unleashes UBB ' + (ubbKit ? ubbKit.name : p.bbName) + '!') : useSbb ? (' unleashes SUPER ' + p.bbName + '!') : useBb ? (' unleashes ' + p.bbName + '!') : ' attacks!') + (isSpark ? ' (SPARK!)' : '') + (extraNotes.length ? ' [' + extraNotes.join(' · ') + ']' : '');
    advanceBattleTurnOrWave();
  }

  function playerGuard(p) {
    if (!battle || battle.busy || battle.over || !battle.party.includes(p) || p.hp <= 0 || p.acted) return;
    p.acted = true;
    p.guarding = true;
    p.bb = Math.min(p.maxBb, p.bb + 25);
    playSfx('guard');
    const pos = partyPos(p);
    battle.popups.push({ x: pos.x - 24, y: pos.y - 28, text: 'GUARD', color: '#78d8ff', life: 1 });
    $('battle-log').textContent = p.name + ' raises Guard (+25 BC, -55% DMG)!';
    advanceBattleTurnOrWave();
  }

  function enemyTurn() {
    const owner = battle;
    battle.busy = true;
    clearBattleTimers(owner, true);
    renderBattleDeck();
    battleLater(owner, () => {
      if (battle.over) return;
      const ubbMitiFactor = battle.ubbTurns > 0 ? Math.max(0, 1 - (battle.ubbMiti || 0.75)) : 1.0;
      const mitiMult = (battle.ubbTurns > 0 ? ubbMitiFactor : battle.mitigateTurns > 0 ? 0.50 : 1.0) * (1 - (battle.ls.mitigate || 0));
      const trialAi = (battle.quest && C.TRIAL_AI) ? C.TRIAL_AI[battle.quest.id] : null;
      const dealEnemyHit = (e, t, mult, skillLabel) => {
        const elMult = C.elementMultiplier(e.element, t.element);
        const guardMult = t.guarding ? 0.45 : 1.0;
        const dmg = mitiMult <= 0.001 ? 1 : Math.max(20, Math.round((e.atk * mult - t.def * 0.22) * elMult * guardMult * mitiMult));
        t.hp = Math.max(0, t.hp - dmg);
        const pos = partyPos(t);
        if (t.hp === 0 && t.angelIdol) {
          t.angelIdol = false;
          t.hp = Math.max(1, Math.round(t.maxHp * 0.35));
          battle.popups.push({ x: pos.x - 26, y: pos.y - 40, text: 'ANGEL IDOL!', color: '#ffe878', life: 1.2 });
        } else {
          const tag = skillLabel ? (skillLabel + ' ') : (battle.mitigateTurns > 0 || battle.ubbTurns > 0) ? 'MITI ' : t.guarding ? 'GUARD ' : '';
          battle.popups.push({ x: pos.x - 16, y: pos.y - 24, text: tag + '-' + num(dmg), color: skillLabel ? '#ff5252' : tag ? '#78d8ff' : '#ff8a80', life: 1 });
        }
        if (t.hp > 0 && battle.quest.ailment && !t.statusImmune && !t.guarding && !t.ailment && Math.random() < (e.isBoss ? 0.28 : 0.14)) {
          t.ailment = battle.quest.ailment;
          battle.popups.push({ x: pos.x - 20, y: pos.y - 40, text: (AILMENT_ICON[t.ailment] || '') + ' ' + t.ailment.toUpperCase(), color: '#e196ff', life: 1 });
        }
      };

      for (const e of battle.enemies) {
        if (e.hp <= 0) continue;
        e.animMode = 'attack';
        e.animFrame = e.atlas ? e.atlas.idleFrames : 0;
        e.animTick = 0;
        const alive = battle.party.filter(m => m.hp > 0);
        if (!alive.length) break;

        // Authentic Trial Boss AI (HP 50% threshold & 4/5-turn patterns)
        if (e.isBoss && trialAi) {
          let special = null;
          if (!battle.trialHp50Done && trialAi.hp50 && e.hp <= e.maxHp * 0.5) {
            battle.trialHp50Done = true;
            special = trialAi.hp50;
          } else if (trialAi.turn4 && battle.turn % 4 === 0) {
            special = trialAi.turn4;
          } else if (trialAi.turn5 && battle.turn % 5 === 0) {
            special = trialAi.turn5;
          }
          if (special) {
            if (special.angelIdol) e.angelIdol = true;
            $('battle-log').textContent = special.desc;
            const tgts = special.aoe ? alive : [alive[Math.floor(Math.random() * alive.length)]];
            for (const t of tgts) dealEnemyHit(e, t, special.mult, special.name.toUpperCase());
            continue;
          }
        }
        const t = alive[Math.floor(Math.random() * alive.length)];
        dealEnemyHit(e, t, 1.0, '');
      }
      // Poison end-of-turn tick
      for (const m of battle.party) {
        if (m.hp > 0 && m.ailment === 'poison') {
          const pDmg = Math.max(40, Math.round(m.maxHp * 0.08));
          m.hp = Math.max(1, m.hp - pDmg);
          const pos = partyPos(m);
          battle.popups.push({ x: pos.x - 16, y: pos.y - 36, text: '☠️ -' + num(pDmg), color: '#7be06b', life: 1 });
        }
      }
      if (battle.mitigateTurns > 0) battle.mitigateTurns--;
      if (battle.aresTurns > 0) battle.aresTurns--;
      if (battle.ubbTurns > 0) {
        battle.ubbTurns--;
        if (battle.ubbTurns === 0) { battle.ubbMiti = 0.75; battle.ubbAtk = 1.0; battle.ubbSpark = 0; battle.ubbCrit = 0; }
      }
      battle.turn++;
      if (battle.party.every(m => m.hp <= 0)) {
        // M22 Multi-Squad Battle Relay: deploy next unused saved squad if available
        let relayed = false;
        if (battle.mode === 'quest' && E.getSquads) {
          const sqInfo = E.getSquads(state);
          if (!battle.usedSquads) battle.usedSquads = new Set([sqInfo.activeIdx]);
          for (let sIdx = 0; sIdx < 3; sIdx++) {
            if (battle.usedSquads.has(sIdx)) continue;
            const ids = (sqInfo.squads[sIdx] || []).filter(Boolean);
            const members = ids.map(id => state.units.find(u => u.id === id)).filter(Boolean);
            if (!members.length) continue;
            battle.usedSquads.add(sIdx);
            battle.party = members.map((u, slot) => {
              const def = C.getUnit(u.unitId);
              const st = E.statsOf(u);
              const ubbOk = C.hasUbb(def) && st.sbbUnlocked;
              return {
                slot, owned: u, unitId: u.unitId, name: def.name, element: def.element,
                maxHp: st.hp, hp: st.hp, atk: st.atk, def: st.def, rec: st.rec,
                bb: 0, maxBb: ubbOk ? C.UBB_GAUGE : st.sbbUnlocked ? 200 : 100,
                bbName: def.bbName, sbbUnlocked: st.sbbUnlocked, ubbUnlocked: ubbOk,
                ubbEffect: ubbOk ? C.getUbbEffect(def) : null,
                role: C.getCombatRole(def), sparkBonus: 0, critBonus: 0, bcTurn: 0,
                acted: false, guarding: false, ailment: null, lunge: 0, hit: 0
              };
            });
            battle.odGauge = 0;
            battle.screenFlash = { color: '#ffe878', life: 0.8 };
            $('battle-log').textContent = '⚔️ SQUAD ' + (sIdx + 1) + ' DEPLOYED TO CONTINUE THE FIGHT!';
            toast('⚔️ Squad ' + (sIdx + 1) + ' deployed!');
            playSfx('bb');
            relayed = true;
            break;
          }
        }
        if (!relayed) {
          finishBattle(false);
          return;
        }
      }
      for (const m of battle.party) {
        m.acted = false;
        m.guarding = false;
        m.animMode = 'idle';
        if (m.hp > 0 && m.bcTurn > 0) m.bb = Math.min(m.maxBb, m.bb + m.bcTurn);
      }
      battle.busy = false;
      renderBattleDeck();
      if (battle.auto) scheduleAutoTurn();
    }, 550 / battle.speed);
  }

  function scheduleAutoTurn() {
    if (!battle || !battle.auto || battle.busy || battle.over) return;
    const owner = battle;
    clearBattleTimers(owner, true);
    const ready = owner.party.filter(m => m.hp > 0 && !m.acted);
    ready.forEach((m, idx) => {
      battleLater(owner, () => {
        if (!m.acted && m.hp > 0) playerAttack(m);
      }, (idx * 140 + 180) / owner.speed, true);
    });
  }

  async function finishBattle(victory) {
    if (!battle || battle.over) return;
    const owner = battle;
    owner.over = true;
    clearBattleTimers(owner);
    renderBattleDeck();
    for (const id of ['btn-battle-retreat','btn-battle-auto','btn-battle-repeat','btn-battle-speed','btn-act-attack','btn-act-bb','btn-act-guard','btn-act-auto']) {
      if ($(id)) $(id).disabled = true;
    }
    const q = owner.quest;
    if (owner.mode === 'arena' && owner.opp) {
      try {
        const res = E.applyArenaResult(state, owner.opp.id, victory);
        await persist(res.state);
        if (battle !== owner) return;
        $('battle-log').textContent = (victory ? 'ARENA VICTORY! ' : 'ARENA DEFEAT · ')
          + '+' + num(res.abpGain) + ' ABP'
          + (res.rankedUp ? (' · RANK UP: ' + res.rank.name + ' (+' + res.gemBonus + ' Gems!)') : '');
        toast(victory ? ('Arena Win! +' + num(res.abpGain) + ' ABP') : 'Arena Defeat (+25 ABP)');
      } catch (err) { $('battle-log').textContent = 'Arena save failed: ' + err.message; }
      battleLater(owner, () => closeBattle(owner, false), 1500);
      return;
    }
    if (owner.mode === 'fh' && owner.fhStage) {
      if (victory) {
        try {
          const res = E.applyFhRun(state, owner.fhStage.id, owner.fhScore);
          await persist(res.state);
          if (battle !== owner) return;
          $('battle-log').textContent = 'FH CLEAR! Score: ' + num(res.score)
            + ' · +' + num(res.zelGain) + ' Zel · +' + res.gemGain + ' Gem(s)'
            + (res.hrUp ? (' · HR UP: HR ' + res.fh.hr + '!') : '');
          toast('Frontier Hunter cleared! Score: ' + num(res.score));
        } catch (err) { $('battle-log').textContent = 'FH save failed: ' + err.message; }
      } else {
        $('battle-log').textContent = 'FH DEFEAT — Score: ' + num(owner.fhScore);
      }
      battleLater(owner, () => closeBattle(owner, false), 1500);
      return;
    }
    if (victory) {
      owner.rewardBase = state;
      owner.reward = E.applyQuestVictory(state, q.id);
      await settleBattle(owner);
    } else {
      repeatRemaining = 0;
      $('battle-log').textContent = 'DEFEAT — upgrade your squad in Unit Box!';
      battleLater(owner, () => closeBattle(owner, false), 1500);
    }
  }

  async function settleBattle(owner) {
    if (battle !== owner || saving || !owner.reward || owner.rewardCommitted) return;
    saving = true;
    const retry = $('btn-battle-retreat');
    retry.disabled = true;
    $('battle-log').textContent = 'Saving quest rewards…';
    try {
      state = await Store.settleVictory(owner.rewardBase, owner.reward.state);
    } catch (err) {
      // The same immutable reward candidate is retained; no new RNG roll,
      // repeat reward, or false success on either staging or commit failure.
      $('battle-log').textContent = 'Reward save failed. Tap Retry Save. If you restart, staged rewards will recover.';
      retry.textContent = 'Retry Save';
      retry.disabled = false;
      toast('Save failed: ' + err.message);
      return;
    } finally { saving = false; }
    if (battle !== owner) return;
    owner.rewardCommitted = true;
    renderAll();
    const q = owner.quest;
    $('battle-log').textContent = 'VICTORY! +' + num(q.zel) + ' Zel · +' + q.gems + ' Gem(s) · Dropped: ' + owner.reward.dropped.map(d => d.name).join(', ');
    toast('Quest cleared! Drops added to Unit Box.');
    battleLater(owner, () => closeBattle(owner, true), 1500);
  }

  function advanceEntityAnim(ent) {
    if (!ent.atlas) return;
    ent.animTick++;
    if (ent.animMode === 'attack') {
      if (ent.animTick % 2 === 0) {
        ent.animFrame++;
        if (ent.animFrame >= ent.atlas.totalFrames) {
          ent.animMode = 'idle';
          ent.animFrame = 0;
        }
      }
    } else {
      if (ent.animTick % 8 === 0) {
        ent.animFrame = (ent.animFrame + 1) % ent.atlas.idleFrames;
      }
    }
  }

  function drawBattleSprite(ctx, ent, cx, cy, flip, scale) {
    advanceEntityAnim(ent);
    const em = C.ELEMENTS[ent.element] || C.ELEMENTS.fire;
    // Soft ground shadow
    ctx.save();
    ctx.fillStyle = 'rgba(0,0,0,0.45)';
    ctx.beginPath();
    ctx.ellipse(cx, cy + 26 * scale, 24 * scale, 7 * scale, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    const atlas = ent.atlas;
    const atlasImg = atlas ? cachedImg(C.atlasPath(atlas.atlasId)) : null;
    if (atlas && atlasImg && atlasImg.complete && atlasImg.naturalWidth > 0) {
      const f = Math.min(atlas.totalFrames - 1, Math.max(0, ent.animFrame));
      const col = f % atlas.cols;
      const row = Math.floor(f / atlas.cols);
      const sx = col * atlas.frameW + 75;
      const sy = row * atlas.frameH + 30;
      const sw = 300, sh = 205;
      const dw = 195 * scale, dh = 133 * scale;
      ctx.save();
      ctx.translate(cx, cy);
      if (flip) ctx.scale(-1, 1);
      ctx.drawImage(atlasImg, sx, sy, sw, sh, -dw / 2, -dh * 0.62, dw, dh);
      ctx.restore();
      return;
    }

    // M12/M15: Dynamic full-body & portrait unit animation (attack lunge, slash tilt, hit recoil shake, breathing scale)
    const phase = (battle.frameTick + ent.slot * 12) * 0.1;
    const bob = Math.sin(phase) * 2.8;
    const breath = 1 + Math.sin(phase) * 0.028;
    const isAtk = ent.animMode === 'attack';
    const isHit = (ent.flash || 0) > 0;
    const recoilX = isHit ? Math.sin(battle.frameTick * 1.8) * 7 : 0;
    const lungeDir = flip ? 1 : -1;
    const lungeX = isAtk ? lungeDir * (24 + Math.sin(battle.frameTick * 0.6) * 14) : 0;
    const tilt = isAtk ? lungeDir * 0.15 : isHit ? -lungeDir * 0.12 : Math.sin(phase * 0.5) * 0.025;
    const fullIm = C.fullArtPath ? cachedImg(C.fullArtPath(ent.unitId)) : null;
    if (fullIm && fullIm.complete && fullIm.naturalWidth > 0) {
      const fsz = Math.round((ent.isBoss ? 128 : 96) * scale * (isAtk ? 1.09 : 1));
      ctx.save();
      ctx.translate(cx + lungeX + recoilX, cy + bob);
      ctx.rotate(tilt);
      ctx.scale((flip ? -1 : 1) * breath, breath);
      if (isHit || isAtk || ent.bb >= 100) {
        ctx.shadowColor = isHit ? '#ff4444' : isAtk ? '#ffffff' : (ent.bb >= 300 ? '#ff6bf2' : '#ffe066');
        ctx.shadowBlur = isHit ? 20 : isAtk ? 18 : 12;
      }
      ctx.drawImage(fullIm, -fsz / 2, -fsz * 0.66, fsz, fsz);
      ctx.restore();
      // M19: Live Buff/Debuff status icon badges
      const badges = [];
      if (!flip && (battle.mitigateTurns > 0 || battle.ubbTurns > 0)) badges.push('🛡️');
      if (!flip && battle.ubbTurns > 0) badges.push('⚡');
      if (ent.angelIdol) badges.push('👼');
      if (ent.ailment) badges.push(AILMENT_ICON[ent.ailment] || '☠️');
      if (badges.length) {
        ctx.save();
        ctx.font = '700 12px system-ui';
        ctx.textAlign = 'center';
        ctx.fillText(badges.join(' '), cx, cy - fsz * 0.62);
        ctx.restore();
      }
      return;
    }

    const im = cachedImg(C.portraitPath(ent.unitId));
    const sz = Math.round((ent.isBoss ? 68 : 54) * scale * (isAtk ? 1.08 : 1));
    ctx.save();
    ctx.translate(cx + lungeX + recoilX, cy + bob);
    ctx.rotate(tilt);
    if (im.complete && im.naturalWidth > 0) {
      ctx.drawImage(im, -sz / 2, -sz / 2, sz, sz);
    } else {
      ctx.fillStyle = em.color;
      ctx.fillRect(-sz / 2, -sz / 2, sz, sz);
    }
    ctx.strokeStyle = isHit ? '#ff5252' : ent.bb >= 100 ? '#ffe066' : em.color;
    ctx.lineWidth = 2;
    ctx.strokeRect(-sz / 2, -sz / 2, sz, sz);
    ctx.restore();
  }

  function drawBattle() {
    if (!battle) return;
    battle.frameTick++;
    const cv = $('battle-canvas');
    const ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, cv.width, cv.height);
    if (battle.bgImg && battle.bgImg.complete && battle.bgImg.naturalWidth > 0) {
      ctx.drawImage(battle.bgImg, 0, 0, cv.width, cv.height);
      ctx.fillStyle = 'rgba(6,10,18,0.22)';
      ctx.fillRect(0, 0, cv.width, cv.height);
    } else {
      ctx.fillStyle = '#121d2d';
      ctx.fillRect(0, 0, cv.width, cv.height);
    }

    const livingEnemies = battle.enemies.filter(e => e.hp > 0);
    const activeTarget = (battle.targetSlot !== null && livingEnemies.find(e => e.slot === battle.targetSlot)) || livingEnemies[0] || null;
    const tgtMark = cachedImg('content/battle/battle_target_mark.png');

    // Draw enemies on left (flipped right toward squad)
    for (const e of battle.enemies) {
      if (e.hp <= 0) continue;
      const pos = enemyPos(e, e.isBoss);
      ctx.save();
      if (e.flash > 0) { ctx.globalAlpha = 0.55; e.flash = Math.max(0, e.flash - 0.08); }
      drawBattleSprite(ctx, e, pos.x, pos.y, true, e.isBoss ? 1.15 : 0.96);
      ctx.restore();
      if (activeTarget && activeTarget.slot === e.slot && tgtMark.complete && tgtMark.naturalWidth > 0) {
        ctx.save();
        ctx.translate(pos.x, pos.y - 4);
        ctx.rotate(battle.frameTick * 0.05);
        ctx.drawImage(tgtMark, -22, -22, 44, 44);
        ctx.restore();
      }
      ctx.fillStyle = '#090e15cc'; ctx.fillRect(pos.x - 32, pos.y - 42, 64, 6);
      ctx.fillStyle = '#f25c54'; ctx.fillRect(pos.x - 32, pos.y - 42, Math.round(64 * e.hp / e.maxHp), 6);
    }

    // Draw player squad on right (facing left toward enemies)
    for (const p of battle.party) {
      if (p.hp <= 0) continue;
      const pos = partyPos(p);
      if (p.lunge > 0) p.lunge = Math.max(0, p.lunge - 0.09);
      drawBattleSprite(ctx, p, pos.x, pos.y, false, 0.95);
      if (p.guarding) {
        ctx.save();
        ctx.strokeStyle = '#78e3ff';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.arc(pos.x, pos.y, 26, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
    }

    // BC & HC Crystal Particles
    const bcImg = cachedImg('content/battle/battle_crystal_icon.png');
    const hcImg = cachedImg('content/battle/battle_heart_icon.png');
    for (const pt of battle.particles) {
      pt.x += pt.vx;
      pt.y += pt.vy;
      pt.vy += 0.14;
      pt.life -= 0.03;
      const pImg = pt.kind === 'hc' ? hcImg : bcImg;
      ctx.save();
      ctx.globalAlpha = Math.max(0, pt.life);
      if (pImg.complete && pImg.naturalWidth > 0) ctx.drawImage(pImg, pt.x - 8, pt.y - 8, 16, 16);
      else { ctx.fillStyle = pt.kind === 'hc' ? '#ff78b4' : '#7ff6ff'; ctx.fillRect(pt.x - 4, pt.y - 4, 8, 8); }
      ctx.restore();
    }
    battle.particles = battle.particles.filter(pt => pt.life > 0);

    // Damage / Guard / Spark popups
    for (const pop of battle.popups) {
      ctx.save();
      ctx.globalAlpha = pop.life;
      ctx.font = '900 14px system-ui';
      ctx.fillStyle = '#000';
      ctx.fillText(pop.text, pop.x + 1, pop.y + 1);
      ctx.fillStyle = pop.color;
      ctx.fillText(pop.text, pop.x, pop.y);
      ctx.restore();
      pop.y -= 0.9;
      pop.life -= 0.025;
    }
    battle.popups = battle.popups.filter(p => p.life > 0);

    // Brave Burst / SBB Cut-In Ribbon Banner
    if (battle.cutIn) {
      const ci = battle.cutIn;
      const em = C.ELEMENTS[ci.element] || C.ELEMENTS.fire;
      ctx.save();
      ctx.globalAlpha = Math.min(1, ci.life * 2.2);
      const grad = ctx.createLinearGradient(0, 12, cv.width, 64);
      grad.addColorStop(0, '#070b14eb');
      grad.addColorStop(0.5, em.color + 'dd');
      grad.addColorStop(1, '#070b14eb');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 16, cv.width, 46);
      ctx.strokeStyle = ci.isUbb ? '#ff6bf2' : ci.isSbb ? '#ffae42' : '#ffe878';
      ctx.lineWidth = 2;
      ctx.strokeRect(0, 16, cv.width, 46);
      const ciFull = C.fullArtPath ? cachedImg(C.fullArtPath(ci.unitId)) : null;
      const ciImg = (ciFull && ciFull.complete && ciFull.naturalWidth > 0) ? ciFull : cachedImg(C.portraitPath(ci.unitId));
      if (ciImg.complete && ciImg.naturalWidth > 0) ctx.drawImage(ciImg, 8, 6, 56, 56);
      ctx.fillStyle = '#fff9d6';
      ctx.font = '900 15px Georgia,serif';
      ctx.fillText(ci.skill, 68, 40);
      ctx.fillStyle = '#dceaff';
      ctx.font = '700 11px system-ui';
      ctx.fillText(ci.name, 68, 55);
      ctx.restore();
      ci.life -= 0.024;
      if (ci.life <= 0) battle.cutIn = null;
    }

    // M20 BB/SBB/UBB Screen Flash
    if (battle.screenFlash) {
      ctx.save();
      ctx.globalAlpha = battle.screenFlash.life * 0.35;
      ctx.fillStyle = battle.screenFlash.color;
      ctx.fillRect(0, 0, cv.width, cv.height);
      ctx.restore();
      battle.screenFlash.life -= 0.05;
      if (battle.screenFlash.life <= 0) battle.screenFlash = null;
    }

    // M20 Live Spark Counter Banner
    if (battle.sparkLife > 0 && battle.sparkCount > 0) {
      ctx.save();
      ctx.globalAlpha = Math.min(1, battle.sparkLife);
      const txt = '⚡ SPARK ×' + battle.sparkCount + '!';
      ctx.font = '900 18px Georgia,serif';
      const tw = ctx.measureText(txt).width;
      const bx = Math.max(12, cv.width - tw - 18);
      ctx.fillStyle = '#000';
      ctx.fillText(txt, bx + 2, 84);
      ctx.fillStyle = '#8ef5ff';
      ctx.fillText(txt, bx, 82);
      ctx.restore();
      battle.sparkLife -= 0.018;
      if (battle.sparkLife <= 0) battle.sparkCount = 0;
    }

    battleAnimId = requestAnimationFrame(drawBattle);
  }

  // Event wiring: reject competing button actions while a snapshot commits.
  document.addEventListener('click', ev => {
    if (saving || (!state && !(recovering && ev.target.closest('#dlg-confirm')))) {
      ev.preventDefault();
      ev.stopImmediatePropagation();
    }
  }, true);
  document.addEventListener('click', ev => {
    const nav = ev.target.closest('[data-nav]');
    if (nav) setScreen(nav.dataset.nav);
    const cls = ev.target.closest('[data-close]');
    if (cls) $(cls.dataset.close).close();
  });
  $('btn-home-login').onclick = openLoginCampaign;
  $('btn-login-claim').onclick = claimLoginReward;
  $('gate-prev').onclick = () => { gateIndex = (gateIndex - 1 + HOME_GATES.length) % HOME_GATES.length; renderGateCarousel(); };
  $('gate-next').onclick = () => { gateIndex = (gateIndex + 1) % HOME_GATES.length; renderGateCarousel(); };
  let swipeX = null;
  $('home-carousel').addEventListener('touchstart', e => { swipeX = e.touches[0].clientX; }, { passive: true });
  $('home-carousel').addEventListener('touchend', e => {
    if (swipeX === null) return;
    const dx = e.changedTouches[0].clientX - swipeX;
    swipeX = null;
    if (Math.abs(dx) > 36) {
      gateIndex = (gateIndex + (dx < 0 ? 1 : -1) + HOME_GATES.length) % HOME_GATES.length;
      renderGateCarousel();
    }
  }, { passive: true });
  $('box-search').addEventListener('input', () => { boxPage = 0; renderUnitBox(); });
  $('box-sort').addEventListener('change', () => { boxPage = 0; renderUnitBox(); });
  $('box-prev').onclick = () => { boxPage--; renderUnitBox(); };
  $('box-next').onclick = () => { boxPage++; renderUnitBox(); };
  $('btn-individual').onclick = () => { individualMode = !individualMode; boxPage = 0; renderUnitBox(); };
  $('btn-restack').onclick = async () => {
    individualMode = false;
    boxPage = 0;
    saving = true;
    try {
      state = await Store.load();
      renderAll();
      toast('Unit Box restacked (read-only)');
    } catch (err) { toast('Restack failed: ' + err.message); }
    finally { saving = false; }
  };
  $('dlg-confirm-ok').onclick = async () => {
    if (!pendingConfirm) return;
    try {
      const fn = pendingConfirm; pendingConfirm = null;
      $('dlg-confirm').close();
      await fn();
    } catch (err) { $('dlg-confirm-err').textContent = err.message; toast(err.message); }
  };
  async function doSummon(count) {
    try {
      const res = E.summon(state, count);
      await persist(res.state, 'Summoned ' + count + ' hero(es)!');
      const box = $('summon-results');
      box.replaceChildren();
      const maxR = Math.max(...res.pulled.map(u => (C.getUnit((u.owned || u).unitId) || { rarity: 5 }).rarity));
      const gate = maxR >= 8 ? { label: '✦ BLACK OMNI GATE BREAK! (★8)', border: '#d966ff', bg: 'linear-gradient(135deg,#190629,#4b1366)' }
                 : maxR >= 7 ? { label: '✦ RAINBOW GATE BREAK! (★7)', border: '#66e0ff', bg: 'linear-gradient(135deg,#082038,#1b4f72)' }
                 : { label: '✦ RED / GOLD GATE! (★6)', border: '#ffd166', bg: 'linear-gradient(135deg,#2e1a05,#6e3b09)' };
      const banner = el('div', 'summon-gate-banner', gate.label);
      banner.style.cssText = 'grid-column:1/-1;text-align:center;font-weight:900;font-size:13px;padding:10px 8px;border-radius:10px;color:#fff9d6;text-shadow:0 2px 6px #000;border:2px solid ' + gate.border + ';background:' + (C.SUMMON_GATE_BG ? "url('" + C.SUMMON_GATE_BG + "') center/cover," : '') + gate.bg + ';';
      box.append(banner);
      for (const p of res.pulled) {
        const card = makeUnitCard(p.owned, 1, () => openUnitDetail(p.owned.id));
        card.classList.add('door-' + p.door);
        box.append(card);
      }
    } catch (err) { toast(err.message); }
  }
  $('btn-summon-1').onclick = () => doSummon(1);
  $('btn-summon-10').onclick = () => doSummon(10);
  $('opt-auto').onclick = async () => {
    try { await persist({ ...state, autoBattle: !state.autoBattle }, 'Auto Battle on Start: ' + (!state.autoBattle ? 'ON' : 'OFF')); } catch (_) {}
  };
  $('opt-speed').onclick = async () => {
    const nextSpd = state.battleSpeed === 1 ? 2 : state.battleSpeed === 2 ? 3 : 1;
    try { await persist({ ...state, battleSpeed: nextSpd }, 'Battle Speed: ' + nextSpd + '×'); } catch (_) {}
  };
  if ($('opt-bgm')) $('opt-bgm').onclick = async () => {
    const nextBgm = !isBgmOn();
    try {
      await persist({ ...state, bgmEnabled: nextBgm }, 'Background Music: ' + (nextBgm ? 'ON' : 'OFF'));
      syncBgm();
    } catch (_) {}
  };
  if ($('opt-sfx')) $('opt-sfx').onclick = async () => {
    const nextSfx = !isSfxOn();
    try { await persist({ ...state, sfxEnabled: nextSfx }, 'Battle SFX: ' + (nextSfx ? 'ON' : 'OFF')); } catch (_) {}
  };
  if ($('town-tabs')) $('town-tabs').addEventListener('click', ev => {
    const t = ev.target.closest('[data-town-tab]');
    if (!t) return;
    townTab = t.dataset.townTab;
    renderTown();
  });
  $('btn-save-name').onclick = async () => {
    try {
      const next = E.setSummonerName(state, $('opt-name').value);
      await persist(next, 'Summoner name updated to ' + next.summonerName);
    } catch (err) { toast(err.message); }
  };
  $('btn-export-save').onclick = async () => {
    try {
      const txt = E.exportSave(state);
      $('save-json-box').value = txt;
      $('save-backup-msg').textContent = 'Exported ' + num(state.units.length) + ' units (' + num(txt.length) + ' bytes).';
      if (navigator.clipboard && navigator.clipboard.writeText) {
        try { await navigator.clipboard.writeText(txt); toast('Save JSON exported & copied to clipboard'); return; } catch {}
      }
      toast('Save JSON exported to box below');
    } catch (err) { $('save-backup-msg').textContent = err.message; }
  };
  $('btn-export-recovery').onclick = async () => {
    try {
      const report = await Store.inspectRecovery();
      $('dlg-confirm-title').textContent = 'Save recovery diagnostics';
      $('dlg-confirm-err').textContent = report.diagnosis;
      const body = $('dlg-confirm-body');
      body.replaceChildren();
      addRecoveryExport(body, report);
      pendingConfirm = null;
      $('dlg-confirm-ok').hidden = true;
      $('dlg-confirm').showModal();
    } catch (err) { toast('Recovery export failed: ' + err.message); }
  };
  $('dlg-confirm').addEventListener('close', () => {
    $('dlg-confirm-ok').hidden = false;
    $('dlg-confirm-ok').textContent = 'Confirm';
  });
  $('btn-import-save').onclick = () => {
    $('save-backup-msg').textContent = '';
    try {
      const candidate = E.importSave($('save-json-box').value);
      $('dlg-confirm-title').textContent = 'Confirm Save Restore';
      $('dlg-confirm-err').textContent = '';
      $('dlg-confirm-body').replaceChildren(
        el('p', '', 'Restore save for ' + (candidate.summonerName || 'Summoner') + ' (Lv.' + candidate.summonerLv + ', ' + num(candidate.units.length) + ' units, ' + num(candidate.gems) + ' Gems, ' + num(candidate.zel) + ' Zel)?'),
        el('p', 'muted', 'Your current save will be kept in memory so you can click Undo Last Import if needed.')
      );
      pendingConfirm = async () => {
        const previous = E.exportSave(state);
        await persist(candidate, 'Restored backup (' + num(candidate.units.length) + ' units)');
        rollbackSnapshot = previous;
        renderMenu();
        $('save-backup-msg').textContent = 'Backup restored. Click Undo Last Import to revert.';
      };
      $('dlg-confirm').showModal();
    } catch (err) { $('save-backup-msg').textContent = 'Import rejected: ' + err.message; }
  };
  $('btn-rollback-save').onclick = async () => {
    if (!rollbackSnapshot) return;
    try {
      const prev = E.importSave(rollbackSnapshot);
      await persist(prev, 'Reverted to previous save');
      rollbackSnapshot = null;
      renderMenu();
      $('save-backup-msg').textContent = 'Reverted to previous save.';
    } catch (err) { $('save-backup-msg').textContent = err.message; }
  };
  function toggleAutoBattle() {
    if (!battle || battle.over) return;
    clearBattleTimers(battle, true);
    battle.auto = !battle.auto;
    syncAutoButtons();
    if (battle.auto) scheduleAutoTurn();
  }
  $('btn-battle-auto').onclick = toggleAutoBattle;
  if ($('btn-act-auto')) $('btn-act-auto').onclick = toggleAutoBattle;
  if ($('btn-act-attack')) $('btn-act-attack').onclick = () => {
    if (!battle || battle.over || battle.busy) return;
    const ready = battle.party.find(m => m.hp > 0 && !m.acted);
    if (ready) playerAttack(ready, 'normal');
  };
  if ($('btn-act-bb')) $('btn-act-bb').onclick = () => {
    if (!battle || battle.over || battle.busy) return;
    const ready = battle.party.find(m => m.hp > 0 && !m.acted && m.bb >= 100);
    if (ready) playerAttack(ready, 'bb');
    else toast('No unit has BB ready yet');
  };
  if ($('btn-act-guard')) $('btn-act-guard').onclick = () => {
    if (!battle || battle.over || battle.busy) return;
    const ready = battle.party.find(m => m.hp > 0 && !m.acted);
    if (ready) playerGuard(ready);
  };
  if ($('battle-canvas')) $('battle-canvas').addEventListener('click', ev => {
    if (!battle || battle.over) return;
    const cv = $('battle-canvas');
    const r = cv.getBoundingClientRect();
    const cx = (ev.clientX - r.left) * (cv.width / Math.max(1, r.width));
    const cy = (ev.clientY - r.top) * (cv.height / Math.max(1, r.height));
    let best = null, bestDist = 48;
    for (const e of battle.enemies) {
      if (e.hp <= 0) continue;
      const pos = enemyPos(e, e.isBoss);
      const d = Math.hypot(cx - pos.x, cy - pos.y);
      if (d < bestDist) { best = e; bestDist = d; }
    }
    if (best) {
      battle.targetSlot = best.slot;
      $('battle-log').textContent = 'Target locked: ' + best.name;
    }
  });
  $('btn-battle-speed').onclick = () => {
    if (!battle || battle.over) return;
    battle.speed = battle.speed === 1 ? 2 : battle.speed === 2 ? 3 : 1;
    $('btn-battle-speed').textContent = battle.speed + '×';
  };
  if ($('btn-battle-od')) {
    $('btn-battle-od').onclick = () => {
      if (!battle || battle.over || (battle.odGauge || 0) < 100) return;
      const target = battle.party.find(u => u.hp > 0 && u.ubbUnlocked);
      if (!target) { toast('Need a 7★/Omni unit with SBB unlocked for Overdrive'); return; }
      battle.odGauge = 0;
      target.overdriveTurns = 3;
      target.bb = C.UBB_GAUGE;
      battle.screenFlash = { color: '#ffd54f', life: 0.75 };
      const pos = partyPos(target);
      battle.popups.push({ x: pos.x - 32, y: pos.y - 36, text: '⚡ OVERDRIVE!', color: '#ffe878', life: 1.3 });
      playSfx('bb');
      const odBtn = $('btn-battle-od');
      odBtn.disabled = true;
      odBtn.textContent = '⚡ OD 0%';
      odBtn.classList.remove('gold');
      renderBattleControls();
      toast(target.name + ' entered OVERDRIVE! UBB ready!');
    };
  }
  if ($('quest-repeat-bar')) $('quest-repeat-bar').addEventListener('click', ev => {
    const chip = ev.target.closest('[data-rep]');
    if (!chip) return;
    questRepeatCount = Number(chip.dataset.rep);
    for (const b of $('quest-repeat-bar').querySelectorAll('[data-rep]')) {
      b.classList.toggle('active', Number(b.dataset.rep) === questRepeatCount);
    }
    toast(questRepeatCount === -1 ? 'Pre-battle Auto-Repeat: ∞' : questRepeatCount > 0 ? ('Pre-battle Auto-Repeat: ' + questRepeatCount + ' runs') : 'Pre-battle Auto-Repeat: OFF');
  });
  if ($('btn-battle-repeat')) $('btn-battle-repeat').onclick = () => {
    if (!battle || battle.over || battle.mode !== 'quest') return;
    if (repeatRemaining !== 0) {
      repeatRemaining = 0;
    } else {
      repeatRemaining = questRepeatCount === -1 ? -1 : questRepeatCount > 1 ? (questRepeatCount - 1) : 3;
    }
    syncRepeatButton();
    toast(repeatRemaining === -1 ? 'Auto-Repeat: ∞ (Infinite)' : repeatRemaining > 0 ? ('Auto-Repeat: ' + repeatRemaining + ' more run(s)') : 'Auto-Repeat: OFF');
  };
  if ($('arena-tabs')) $('arena-tabs').addEventListener('click', ev => {
    const t = ev.target.closest('[data-arena-tab]');
    if (!t) return;
    arenaTab = t.dataset.arenaTab;
    renderArena();
  });
  if ($('box-filters')) $('box-filters').addEventListener('click', ev => {
    const chip = ev.target.closest('.f-chip');
    if (!chip) return;
    if (chip.dataset.el) {
      boxFilter.element = chip.dataset.el;
      for (const b of $('box-filters').querySelectorAll('[data-el]')) {
        b.classList.toggle('active', b.dataset.el === boxFilter.element);
      }
    } else if (chip.dataset.rar) {
      const r = Number(chip.dataset.rar);
      boxFilter.rarity = boxFilter.rarity === r ? 0 : r;
      chip.classList.toggle('active', boxFilter.rarity === r);
    } else if (chip.dataset.fav) {
      boxFilter.favOnly = !boxFilter.favOnly;
      chip.classList.toggle('active', boxFilter.favOnly);
    }
    boxPage = 0;
    renderUnitBox();
  });
  $('btn-battle-retreat').onclick = () => {
    if (!battle) return;
    if (battle.over) {
      if (!battle.rewardCommitted && battle.reward) settleBattle(battle);
      return;
    }
    closeBattle(battle);
  };

  window.bfRebornHandleBack = () => {
    for (const id of ['dlg-confirm', 'dlg-unit']) { const d = $(id); if (d && d.open) { d.close(); return true; } }
    if (battle) { if (!battle.over) $('btn-battle-retreat').click(); return true; }
    if (activeScreen === 'unit' && $('box-search').value) { $('box-search').value = ''; renderUnitBox(); return true; }
    if (activeScreen !== 'home') { setScreen('home'); return true; }
    return false;
  };

  async function finishRecovery(action) {
    saving = true;
    try {
      state = await action();
      recovering = false;
      renderAll();
      toast('Save recovered. Damaged record retained.');
    } catch (failure) {
      $('toast').textContent = 'Recovery failed; no replacement committed. Restart to retry. ' + failure.message;
    } finally { saving = false; }
  }

  (async () => {
    try {
      state = await Store.load();
      renderAll();
    } catch (err) {
      // Never initialize a fresh save over an unreadable existing one.
      $('toast').textContent = 'Save could not be opened. Restart the app to retry. ' + err.message;
      try {
        const report = await Store.inspectRecovery();
        let candidate = null;
        try { candidate = await Store.recoveryCandidate(); } catch (_) {}
        recovering = true;
        const body = $('dlg-confirm-body');
        const ok = $('dlg-confirm-ok');
        $('dlg-confirm-err').textContent = report.diagnosis + ': ' + err.message;
        body.replaceChildren();
        pendingConfirm = null;
        if (candidate) {
          $('dlg-confirm-title').textContent = 'Recover damaged save?';
          body.append(
            el('p', '', 'A valid local fallback was found for ' + (candidate.summonerName || 'Summoner') + ' (Lv.' + candidate.summonerLv + ', ' + num(candidate.units.length) + ' units).'),
            el('p', '', 'The fallback may be older. Confirm only if you want to restore it. The damaged record will be retained; Cancel leaves everything unchanged.')
          );
          pendingConfirm = async () => finishRecovery(() => Store.restoreCorrupt(candidate));
        } else if (report.canKeepCurrent) {
          $('dlg-confirm-title').textContent = 'Interrupted quest recovery';
          body.append(el('p', '', 'Your committed save is valid, but the pending reward cannot be safely applied. Export the diagnostics first. Confirm only to retain the committed save and quarantine the pending reward. Uncommitted rewards may be lost; Cancel makes no change.'));
          ok.textContent = 'Keep committed save';
          pendingConfirm = async () => finishRecovery(() => Store.quarantinePending(report));
        } else {
          $('dlg-confirm-title').textContent = 'Save recovery diagnostics';
          body.append(el('p', '', 'The save cannot be safely repaired automatically. You can export the available diagnostics. Restart to retry; no save has been overwritten.'));
          ok.hidden = true;
        }
        addRecoveryExport(body, report);
        $('dlg-confirm').showModal();
      } catch (_) { /* A blocked database or invalid mirror must remain untouched. */ }
    }
  })();
})();
