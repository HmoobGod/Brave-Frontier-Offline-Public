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

  const HOME_GATES = [
    { id: 'vortex', label: 'Vortex Gate', img: 'content/home/home_win_gate.png', nav: 'quest' },
    { id: 'quest', label: 'Quest', img: 'content/home/home_win_quest.png', nav: 'quest' },
    { id: 'arena', label: 'Arena', img: 'content/home/home_win_arena.png', nav: 'quest' },
    { id: 'raid', label: 'Raid Battle', img: 'content/home/home_win_raid_open.png', nav: 'quest' },
    { id: 'randall', label: 'Imperial Capital Randall', img: 'content/home/home_win_randall.png', nav: 'summon' },
    { id: 'akras', label: 'Akras Summoners Hall', img: 'content/home/home_win_akras_smn_hall.png', nav: 'squad' },
  ];
  const TICKER_TEXT = {
    home: 'Select a Menu.',
    unit: 'Unit Box — Tap any unit to fuse or enhance.',
    squad: 'Manage Squad — Tap a slot then choose a hero.',
    quest: 'Select a Quest or Vortex Dungeon.',
    summon: 'Rare Summon Gate — Summon 6★ & 7★ Heroes.',
    menu: 'Settings & Offline Save Status.',
    battle: 'Battle in progress — Auto Battle active.',
  };
  let gateIndex = 0;

  function setScreen(name) {
    if (battle && name !== 'battle') return; // stay in battle until finished or retreated
    activeScreen = name;
    for (const s of document.querySelectorAll('.screen')) s.classList.toggle('active', s.id === 'screen-' + name);
    for (const b of document.querySelectorAll('.nav-btn')) b.classList.toggle('active', b.dataset.nav === name);
    const tk = $('bf-ticker');
    if (tk) tk.textContent = TICKER_TEXT[name] || 'Select a Menu.';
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
        if (pos === 'center') setScreen(g.nav);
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
  }

  function renderUnitBox() {
    const query = $('box-search').value;
    const sort = $('box-sort').value;
    const cards = E.buildCards(state, query, sort, individualMode);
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

    const header = el('div', 'formrow');
    const port = makePortrait(u.unitId, def.element);
    port.style.width = '64px'; port.style.height = '64px'; port.style.borderRadius = '8px';
    const info = el('div');
    info.append(
      el('strong', '', u.typing + ' · Copy #' + u.id + (E.protectionLabel(state, u) ? ' · ' + E.protectionLabel(state, u) : '')),
      el('div', 'muted', 'BB: ' + def.bbName + ' (Lv.' + st.bb + '/' + E.MAX_BB + ')'),
      el('div', 'muted', 'LS: ' + def.ls + (st.sbbUnlocked ? ' · ★ SBB UNLOCKED' : ''))
    );
    header.append(port, info);
    body.append(header);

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
    favBtn.onclick = async () => { try { await persist(E.toggleFlag(state, u.id, 'favorite'), 'Updated favorite'); openUnitDetail(u.id); } catch (_) {} };
    const lockBtn = el('button', 'bf-btn sm', u.locked ? 'Unlock' : 'Lock');
    lockBtn.onclick = async () => { try { await persist(E.toggleFlag(state, u.id, 'locked'), 'Updated lock'); openUnitDetail(u.id); } catch (_) {} };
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
      for (const sp of C.SPHERES) {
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
                openUnitDetail(u.id);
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
              openUnitDetail(u.id);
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
                openUnitDetail(u.id);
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

  function renderQuests() {
    const list = $('quest-list');
    list.replaceChildren();
    for (const q of C.QUESTS) {
      const card = el('div', 'quest-card');
      card.style.backgroundImage = "url('content/dungeon/" + q.bg + "')";
      const info = el('div', 'quest-info');
      const head = el('strong');
      head.append(el('span', 'q-badge', q.region), document.createTextNode(q.name));
      info.append(head, el('small', '', q.waves + ' Waves · Lv.' + q.enemyLv + ' · +' + num(q.zel) + ' Zel · +' + q.gems + ' Gem(s) · Energy: ∞'));
      const go = el('button', 'bf-btn gold sm', 'PLAY');
      go.onclick = () => startBattle(q);
      card.append(info, go);
      list.append(card);
    }
  }

  let rollbackSnapshot = null;

  function renderMenu() {
    if ($('opt-name')) $('opt-name').value = state.summonerName || 'Summoner';
    $('opt-auto').textContent = state.autoBattle ? 'ON' : 'OFF';
    $('opt-speed').textContent = state.battleSpeed + '×';
    $('menu-clears').textContent = num(state.clears);
    $('menu-units').textContent = num(state.units.length);
    if ($('btn-rollback-save')) $('btn-rollback-save').disabled = !rollbackSnapshot;
  }

  function renderScreen() {
    if (!state) return;
    renderHud();
    if (activeScreen === 'home') renderHome();
    else if (activeScreen === 'unit') renderUnitBox();
    else if (activeScreen === 'squad') renderSquad();
    else if (activeScreen === 'quest') renderQuests();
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

  function closeBattle(owner) {
    if (!owner || owner !== battle) return;
    clearBattleTimers(owner);
    battle = null;
    if (battleAnimId !== null) {
      cancelAnimationFrame(battleAnimId);
      battleAnimId = null;
    }
    setScreen('quest');
  }

  function startBattle(quest) {
    if (battle || saving || !state) return;
    const party = state.squad.map((id, slot) => {
      const u = state.units.find(x => x.id === id);
      if (!u) return null;
      const def = C.getUnit(u.unitId);
      const st = E.statsOf(u);
      const sp = st.sphere;
      return {
        slot, id: u.id, unitId: u.unitId, name: def.name, element: def.element, bbName: def.bbName,
        maxHp: st.hp, hp: st.hp, atk: st.atk, def: st.def, rec: st.rec,
        bb: 75, maxBb: st.sbbUnlocked ? 200 : 100, sbbUnlocked: st.sbbUnlocked,
        bcTurn: sp ? sp.bcTurn : 0, sparkBonus: sp ? sp.spark : 0,
        acted: false, lunge: 0
      };
    }).filter(Boolean);
    if (!party.length) { toast('Assign at least 1 unit to your squad'); return; }

    battle = {
      quest,
      wave: 1,
      totalWaves: quest.waves,
      auto: !!state.autoBattle,
      speed: state.battleSpeed || 2,
      party,
      enemies: [],
      popups: [],
      lastHitAt: 0,
      busy: false,
      over: false,
      timers: new Set(),
      autoTimers: new Set(),
      bgImg: cachedImg('content/dungeon/' + quest.bg)
    };
    spawnWave();
    $('battle-title').textContent = quest.name;
    $('btn-battle-auto').textContent = 'AUTO: ' + (battle.auto ? 'ON' : 'OFF');
    $('btn-battle-speed').textContent = battle.speed + '×';
    $('btn-battle-retreat').textContent = 'Retreat';
    for (const id of ['btn-battle-retreat','btn-battle-auto','btn-battle-speed']) $(id).disabled = false;
    setScreen('battle');
    renderBattleDeck();
    if (battleAnimId) cancelAnimationFrame(battleAnimId);
    battleAnimId = requestAnimationFrame(drawBattle);
    if (battle.auto) scheduleAutoTurn();
  }

  function spawnWave() {
    const q = battle.quest;
    const isBoss = battle.wave === battle.totalWaves;
    const count = isBoss ? 1 : 3;
    battle.enemies = [];
    for (let i = 0; i < count; i++) {
      const uid = q.enemies[(battle.wave + i) % q.enemies.length];
      const def = C.getUnit(uid) || C.UNITS[0];
      const hp = Math.round((isBoss ? 4800 : 1900) * (1 + q.enemyLv * 0.14));
      battle.enemies.push({
        slot: i,
        unitId: def.id,
        name: (isBoss ? 'BOSS ' : '') + def.name,
        element: def.element,
        maxHp: hp,
        hp,
        atk: Math.round(320 + q.enemyLv * 24),
        flash: 0
      });
    }
    $('battle-wave').textContent = 'Wave ' + battle.wave + '/' + battle.totalWaves;
    $('battle-log').textContent = 'Wave ' + battle.wave + ' begins!';
  }

  function renderBattleDeck() {
    if (!battle) return;
    const deck = $('battle-deck');
    deck.replaceChildren();
    for (const p of battle.party) {
      const em = C.ELEMENTS[p.element] || C.ELEMENTS.fire;
      const isSbb = p.sbbUnlocked && p.bb >= 200;
      const isBb = p.bb >= 100;
      const b = el('button', 'b-unit' + (p.hp <= 0 ? ' dead' : p.acted ? ' acted' : isSbb ? ' sbb-ready' : isBb ? ' bb-ready' : ''));
      b.style.setProperty('--el-col', em.color);
      b.disabled = p.hp <= 0 || p.acted || battle.busy || battle.over;
      const img = document.createElement('img');
      img.src = C.portraitPath(p.unitId);
      img.onerror = () => { img.style.display = 'none'; };
      const info = el('div', 'b-info');
      info.append(el('strong', '', p.name + (isSbb ? ' ★SBB' : isBb ? ' ★BB' : '')));
      const hpBar = el('div', 'b-bar b-hp'); hpBar.append(Object.assign(el('div'), { style: 'width:' + Math.max(0, Math.round(100 * p.hp / p.maxHp)) + '%' }));
      const bbPct = p.bb > 100 ? Math.min(100, Math.round(p.bb - 100)) : Math.min(100, Math.round(p.bb));
      const bbBar = el('div', 'b-bar b-bb' + (p.bb > 100 ? ' sbb' : ''));
      bbBar.append(Object.assign(el('div'), { style: 'width:' + bbPct + '%' }));
      info.append(hpBar, bbBar);
      b.append(img, info);
      const owner = battle;
      b.onclick = () => { if (battle === owner) playerAttack(p); };
      deck.append(b);
    }
  }

  function playerAttack(p) {
    if (!battle || battle.busy || battle.over || !battle.party.includes(p) || p.hp <= 0 || p.acted) return;
    const living = battle.enemies.filter(e => e.hp > 0);
    if (!living.length) return;
    p.acted = true;
    p.lunge = 1;
    const now = Date.now();
    const isSpark = battle.lastHitAt > 0 && (now - battle.lastHitAt) <= 450;
    battle.lastHitAt = now;
    const useSbb = p.sbbUnlocked && p.bb >= 200;
    const useBb = useSbb || p.bb >= 100;
    if (useBb) p.bb = 0; else p.bb = Math.min(p.maxBb, p.bb + 38 + (isSpark ? 14 : 0));
    const targets = useBb ? living : [living[0]];
    for (const t of targets) {
      const crit = Math.random() < (useSbb ? 0.5 : 0.35);
      const elMult = C.elementMultiplier(p.element, t.element);
      const sparkMult = isSpark ? (1.5 + p.sparkBonus) : 1.0;
      const baseMult = useSbb ? 3.2 : useBb ? 2.4 : 1.15;
      const dmg = Math.round(p.atk * baseMult * elMult * sparkMult * (crit ? 1.5 : 1) * (0.92 + Math.random() * 0.16));
      t.hp = Math.max(0, t.hp - dmg);
      t.flash = 1;
      const tags = [];
      if (useSbb) tags.push('SBB');
      if (isSpark) tags.push('SPARK');
      if (elMult >= 1.3) tags.push('WEAK');
      else if (crit) tags.push('CRIT');
      const col = useSbb ? '#ffae42' : isSpark ? '#8ef5ff' : elMult >= 1.3 ? '#ffe878' : '#fff';
      battle.popups.push({ x: 85 + t.slot * 75, y: 118 + (t.slot % 2) * 35, text: (tags.length ? tags.join(' ') + ' ' : '') + num(dmg), color: col, life: 1 });
    }
    if (useSbb) {
      for (const m of battle.party) { if (m.hp > 0) m.hp = Math.min(m.maxHp, m.hp + Math.round(m.maxHp * 0.18)); }
    }
    $('battle-log').textContent = p.name + (useSbb ? (' unleashes SUPER ' + p.bbName + '!') : useBb ? (' unleashes ' + p.bbName + '!') : ' attacks!') + (isSpark ? ' (SPARK!)' : '');
    if (battle.enemies.every(e => e.hp <= 0)) {
      const owner = battle;
      battle.busy = true;
      clearBattleTimers(owner, true);
      renderBattleDeck();
      battleLater(owner, () => {
        if (battle.over) return;
        if (battle.wave < battle.totalWaves) {
          battle.wave++;
          for (const m of battle.party) { m.acted = false; if (m.hp > 0) m.bb = Math.min(m.maxBb, m.bb + 28 + m.bcTurn); }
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

  function enemyTurn() {
    const owner = battle;
    battle.busy = true;
    clearBattleTimers(owner, true);
    renderBattleDeck();
    battleLater(owner, () => {
      if (battle.over) return;
      for (const e of battle.enemies) {
        if (e.hp <= 0) continue;
        const alive = battle.party.filter(m => m.hp > 0);
        if (!alive.length) break;
        const t = alive[Math.floor(Math.random() * alive.length)];
        const elMult = C.elementMultiplier(e.element, t.element);
        const dmg = Math.max(40, Math.round((e.atk - t.def * 0.22) * elMult));
        t.hp = Math.max(0, t.hp - dmg);
        battle.popups.push({ x: 350, y: 120 + t.slot * 26, text: '-' + num(dmg), color: '#ff8a80', life: 1 });
      }
      if (battle.party.every(m => m.hp <= 0)) {
        finishBattle(false);
        return;
      }
      for (const m of battle.party) {
        m.acted = false;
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
    for (const id of ['btn-battle-retreat','btn-battle-auto','btn-battle-speed']) $(id).disabled = true;
    const q = owner.quest;
    if (victory) {
      owner.rewardBase = state;
      owner.reward = E.applyQuestVictory(state, q.id);
      await settleBattle(owner);
    } else {
      $('battle-log').textContent = 'DEFEAT — upgrade your squad in Unit Box!';
      battleLater(owner, () => closeBattle(owner), 1500);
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
    battleLater(owner, () => closeBattle(owner), 1500);
  }

  function drawBattle() {
    if (!battle) return;
    const cv = $('battle-canvas');
    const ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, cv.width, cv.height);
    if (battle.bgImg && battle.bgImg.complete && battle.bgImg.naturalWidth > 0) {
      ctx.drawImage(battle.bgImg, 0, 0, cv.width, cv.height);
      ctx.fillStyle = 'rgba(6,10,18,0.28)';
      ctx.fillRect(0, 0, cv.width, cv.height);
    } else {
      ctx.fillStyle = '#121d2d';
      ctx.fillRect(0, 0, cv.width, cv.height);
    }

    // Draw enemies on left
    for (const e of battle.enemies) {
      if (e.hp <= 0) continue;
      const x = 56 + e.slot * 56, y = 115 + (e.slot % 2) * 52;
      const im = cachedImg(C.portraitPath(e.unitId));
      ctx.save();
      if (e.flash > 0) { ctx.globalAlpha = 0.55; e.flash = Math.max(0, e.flash - 0.08); }
      if (im.complete && im.naturalWidth > 0) ctx.drawImage(im, x, y, 68, 68);
      else { ctx.fillStyle = '#9c322c'; ctx.fillRect(x, y, 68, 68); }
      ctx.restore();
      ctx.fillStyle = '#090e15'; ctx.fillRect(x, y - 10, 68, 6);
      ctx.fillStyle = '#f25c54'; ctx.fillRect(x, y - 10, Math.round(68 * e.hp / e.maxHp), 6);
    }

    // Draw player squad on right
    for (const p of battle.party) {
      if (p.hp <= 0) continue;
      const col = p.slot % 2, row = Math.floor(p.slot / 2);
      const x = 315 + col * 72 - Math.round(p.lunge * 48);
      const y = 78 + row * 74;
      if (p.lunge > 0) p.lunge = Math.max(0, p.lunge - 0.1);
      const im = cachedImg(C.portraitPath(p.unitId));
      if (im.complete && im.naturalWidth > 0) ctx.drawImage(im, x, y, 56, 56);
      else { ctx.fillStyle = '#3b6ea5'; ctx.fillRect(x, y, 56, 56); }
      ctx.strokeStyle = p.bb >= 100 ? '#ffe066' : '#8aa5bf';
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, 56, 56);
    }

    // Damage popups
    for (const pop of battle.popups) {
      ctx.save();
      ctx.globalAlpha = pop.life;
      ctx.font = '900 15px system-ui';
      ctx.fillStyle = '#000';
      ctx.fillText(pop.text, pop.x + 1, pop.y + 1);
      ctx.fillStyle = pop.color;
      ctx.fillText(pop.text, pop.x, pop.y);
      ctx.restore();
      pop.y -= 0.9;
      pop.life -= 0.025;
    }
    battle.popups = battle.popups.filter(p => p.life > 0);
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
  $('btn-battle-auto').onclick = () => {
    if (!battle || battle.over) return;
    clearBattleTimers(battle, true);
    battle.auto = !battle.auto;
    $('btn-battle-auto').textContent = 'AUTO: ' + (battle.auto ? 'ON' : 'OFF');
    if (battle.auto) scheduleAutoTurn();
  };
  $('btn-battle-speed').onclick = () => {
    if (!battle || battle.over) return;
    battle.speed = battle.speed === 1 ? 2 : battle.speed === 2 ? 3 : 1;
    $('btn-battle-speed').textContent = battle.speed + '×';
  };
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
