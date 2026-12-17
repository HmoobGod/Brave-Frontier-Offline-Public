/* BF_GLOBAL_QOL_INVENTORY_FUSION_V10600
 * In-game Brave Frontier Offline QoL module:
 *  1) Infinity (∞) Energy HUD indicator (numeric energy untouched)
 *  2) Untouched duplicate stacking, manual read-only Restack, 5-column compact grid & unit-name search
 *  3) Unlimited-material duplicate fusion (no 5-slot cap) & Auto EXP / Imp / BB enhancement
 */
(() => {
 'use strict';
 if (window.BFGlobalQoLInventoryV10600 || typeof P === 'undefined' || P.version !== 7 || !Array.isArray(P.roster)) return;

 const ENH_KEY = 'bf_global_offline_qol_enhance_v106';
 const MAX_LV = 99;
 const MAX_IMP = 100;
 const MAX_BB = 10;
 const DUP_EXP = 25;
 const DUP_ZEL = 150;

 function loadEnh() {
  try {
   const o = JSON.parse(localStorage.getItem(ENH_KEY) || 'null');
   if (o && o.version === 1 && o.units && typeof o.units === 'object') return o;
  } catch (_) {}
  return { version: 1, units: {} };
 }
 let enhStore = loadEnh();
 function saveEnh() {
  try { localStorage.setItem(ENH_KEY, JSON.stringify(enhStore)); return true; } catch (_) { return false; }
 }
 function getEnh(id) {
  const e = enhStore.units[String(id)];
  return e ? { imp: Math.min(MAX_IMP, Math.max(0, Number(e.imp) || 0)), bb: Math.min(MAX_BB, Math.max(1, Number(e.bb) || 1)) } : { imp: 0, bb: 1 };
 }
 function setEnh(id, imp, bb) {
  enhStore.units[String(id)] = { imp: Math.min(MAX_IMP, Math.max(0, imp)), bb: Math.min(MAX_BB, Math.max(1, bb)) };
  saveEnh();
 }

 function baseIdOf(id) {
  if (typeof OWNED_COPY_META !== 'undefined' && P[OWNED_COPY_META] && typeof ownedCopyBase === 'function') {
   return ownedCopyBase(id, P[OWNED_COPY_META]);
  }
  return id;
 }
 function formKeyOf(id) {
  const u = typeof effectiveUnit === 'function' ? effectiveUnit(id) : null;
  return u ? (baseIdOf(id) + ':' + u.id) : String(baseIdOf(id));
 }
 function isFlagged(id) {
  const f = window.BFGlobalQoLUnitFlagsV10200;
  if (!f || typeof f.state !== 'function') return { favorite: false, locked: false };
  const s = f.state(id);
  return { favorite: !!s.favorite, locked: !!s.locked };
 }
 function isInSquad(id) { return Array.isArray(P.squad) && P.squad.includes(id); }
 function unitExpOf(id) { return Number(P.unitExp?.[id] || 0); }
 function unitLvlOf(id) { return typeof demoLevel === 'function' ? demoLevel(unitExpOf(id)) : 1; }
 function isProtected(id) {
  const fl = isFlagged(id);
  return fl.favorite || fl.locked || isInSquad(id);
 }
 function isInvested(id) {
  const e = getEnh(id);
  return unitExpOf(id) > 0 || unitLvlOf(id) > 1 || e.imp > 0 || e.bb > 1;
 }
 function isUntouched(id) { return !isProtected(id) && !isInvested(id); }
 function protectionReason(id) {
  const fl = isFlagged(id), out = [];
  if (isInSquad(id)) out.push('Squad');
  if (fl.favorite) out.push('Favorite');
  if (fl.locked) out.push('Locked');
  if (isInvested(id)) out.push('Invested');
  return out.join(' · ');
 }

 // 1. Inject Infinity (∞) Energy pill into the in-game top HUD bar
 const style = document.createElement('style');
 style.id = 'bf10600-qol-style';
 style.textContent = [
  '.bf10600-energy-pill{display:inline-flex;align-items:center;gap:5px;padding:3px 9px;margin-left:6px;border:1px solid #78bda1;border-radius:999px;background:#132820;color:#b4e6ca;font:700 12px/1.2 system-ui,sans-serif;vertical-align:middle}',
  '.bf10600-energy-pill b{font-size:17px;line-height:1}',
  '.bf10600-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:8px 0;padding:8px;border:1px solid #52687e;border-radius:8px;background:#182433}',
  '.bf10600-bar button{min-height:40px;padding:6px 10px;border:1px solid #8ea6bd;border-radius:6px;background:#273b4f;color:#f3f7fb;font:700 12px system-ui,sans-serif;cursor:pointer}',
  '.bf10600-bar button[aria-pressed="true"]{background:#1e4738;border-color:#78bda1;color:#d6f7e6}',
  '.bf10600-bar .bf10600-status{margin-left:auto;font-size:12px;color:#b4e6ca}',
  '#bf-box-results.bf10600-compact{display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:5px!important}',
  '@media(min-width:720px){#bf-box-results.bf10600-compact{grid-template-columns:repeat(7,minmax(0,1fr))!important}}',
  '#bf-box-results.bf10600-compact .bf-box-card{padding:4px!important;min-width:0!important;display:flex!important;flex-direction:column!important;align-items:center!important;text-align:center!important;position:relative!important}',
  '#bf-box-results.bf10600-compact .bf-box-card img{width:46px!important;height:46px!important;object-fit:contain!important}',
  '#bf-box-results.bf10600-compact .bf-box-card strong{font-size:10px!important;line-height:1.15!important;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
  '#bf-box-results.bf10600-compact .bf-box-card small{font-size:9px!important;line-height:1.15!important}',
  '.bf10600-stack-badge{position:absolute;top:2px;right:2px;padding:1px 5px;border-radius:5px;background:#0d141ee6;border:1px solid #f0cb75;color:#ffe29a;font:800 10px/1.2 system-ui,sans-serif}',
  '.bf10600-stack-wrap{grid-column:1/-1;border:1px solid #4d6780;border-radius:8px;background:#152230;padding:6px}',
  '.bf10600-stack-wrap summary{cursor:pointer;min-height:40px;display:flex;align-items:center;justify-content:space-between;font:700 13px system-ui,sans-serif;color:#ffe29a;padding:2px 4px}',
  '#bf10600-panel{margin:10px 0;padding:11px;border:1px solid #78bda1;border-radius:8px;background:#162331;color:#f1f6fa;font:13px/1.45 system-ui,sans-serif}',
  '#bf10600-panel h4{margin:0 0 6px;font-size:14px;color:#b4e6ca}',
  '#bf10600-panel p{margin:4px 0;color:#c8d6e5;font-size:12px}',
  '#bf10600-panel .bf10600-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}',
  '#bf10600-panel input[type=number]{width:74px;min-height:40px;padding:6px 8px;border:1px solid #6b849c;border-radius:6px;background:#0f1822;color:#fff;font:inherit}',
  '#bf10600-panel button{min-height:40px;padding:7px 10px;border:1px solid #8ea6bd;border-radius:6px;background:#273b4f;color:#fff;font:700 12px system-ui,sans-serif;cursor:pointer}',
  '#bf10600-panel button.primary{background:#b4e6ca;color:#11261e;border-color:transparent}',
  '#bf10600-panel button:disabled{opacity:.42;cursor:not-allowed}',
  '#bf10600-preview{margin-top:8px;padding:9px;border:1px solid #78bda1;border-radius:7px;background:#11241d;color:#e7faf0;font-size:12px}',
  '#bf10600-preview:empty{display:none}'
 ].join('');
 document.head.append(style);

 function mountEnergyHud() {
  if (document.getElementById('bf10600-energy-hud')) return;
  const anchor = document.getElementById('pzel')?.closest('div,section,header,p,span') || document.getElementById('plevel')?.parentElement;
  if (!anchor) return;
  const pill = document.createElement('span');
  pill.id = 'bf10600-energy-hud';
  pill.className = 'bf10600-energy-pill';
  pill.setAttribute('aria-label', 'Energy Infinite');
  pill.innerHTML = '<span>ENERGY</span><b id="bf10600-energy-val">∞</b>';
  anchor.append(pill);
 }
 mountEnergyHud();

 // 2. Unit Box Stacking, Restack, 5-column Compact Grid & Fusion/Auto-Enhance Panel
 const box = document.getElementById('bf-owned-box');
 const results = document.getElementById('bf-box-results');
 const detail = document.getElementById('bf-box-detail');
 if (!box || !results || !detail) return;

 let stackEnabled = true;
 let compactEnabled = true;
 let selectedUnitId = null;

 const bar = document.createElement('div');
 bar.id = 'bf10600-box-bar';
 bar.className = 'bf10600-bar';

 const restackBtn = document.createElement('button');
 restackBtn.id = 'bf10600-restack';
 restackBtn.type = 'button';
 restackBtn.textContent = 'RESTACK';

 const stackBtn = document.createElement('button');
 stackBtn.id = 'bf10600-stack-toggle';
 stackBtn.type = 'button';
 stackBtn.setAttribute('aria-pressed', 'true');
 stackBtn.textContent = 'STACK UNTOUCHED: ON';

 const compactBtn = document.createElement('button');
 compactBtn.id = 'bf10600-compact-toggle';
 compactBtn.type = 'button';
 compactBtn.setAttribute('aria-pressed', 'true');
 compactBtn.textContent = '5-COL GRID: ON';

 const barStatus = document.createElement('span');
 barStatus.id = 'bf10600-bar-status';
 barStatus.className = 'bf10600-status';
 barStatus.setAttribute('role', 'status');

 bar.append(restackBtn, stackBtn, compactBtn);

 if (window.BFAndroid && typeof window.BFAndroid.importOriginalAssets === 'function') {
  const importAssetsBtn = document.createElement('button');
  importAssetsBtn.id = 'bf10600-import-assets';
  importAssetsBtn.type = 'button';
  const refreshAssetLabel = () => {
   try {
    const st = JSON.parse(window.BFAndroid.getOriginalAssetsStatus() || '{}');
    importAssetsBtn.textContent = st.imported ? ('ORIGINAL ART: ' + Number(st.count).toLocaleString() + ' FILES') : 'IMPORT ORIGINAL ASSETS (CV104/ZIP)';
    importAssetsBtn.setAttribute('aria-pressed', String(!!st.imported));
   } catch (_) {
    importAssetsBtn.textContent = 'IMPORT ORIGINAL ASSETS (CV104/ZIP)';
   }
  };
  refreshAssetLabel();
  importAssetsBtn.addEventListener('click', () => {
   barStatus.textContent = 'Select CV104_full_signed.apk or original BF asset ZIP…';
   window.BFAndroid.importOriginalAssets();
  });
  bar.append(importAssetsBtn);
 }

 bar.append(barStatus);
 results.before(bar);

 // 3. Fusion & Auto-Enhance Panel right below #bf-box-detail
 const panel = document.createElement('section');
 panel.id = 'bf10600-panel';
 panel.setAttribute('aria-label', 'Duplicate Fusion and Auto Enhancement');
 detail.after(panel);

 function currentSelectedId() {
  const pressed = results.querySelector('.bf-box-card[aria-pressed="true"]');
  if (pressed) {
   const id = Number(pressed.dataset.bfUnitId);
   if (Number.isSafeInteger(id) && P.roster.includes(id)) return id;
  }
  if (selectedUnitId !== null && P.roster.includes(selectedUnitId)) return selectedUnitId;
  return P.roster.length ? P.roster[0] : null;
 }

 function eligibleDuplicates(targetId) {
  const targetKey = formKeyOf(targetId);
  return P.roster
   .filter(id => id !== targetId && formKeyOf(id) === targetKey && isUntouched(id))
   .sort((a, b) => unitLvlOf(a) - unitLvlOf(b) || a - b);
 }

 function applyStackingToDom() {
  results.classList.toggle('bf10600-compact', compactEnabled);
  stackBtn.setAttribute('aria-pressed', String(stackEnabled));
  stackBtn.textContent = 'STACK UNTOUCHED: ' + (stackEnabled ? 'ON' : 'OFF');
  compactBtn.setAttribute('aria-pressed', String(compactEnabled));
  compactBtn.textContent = '5-COL GRID: ' + (compactEnabled ? 'ON' : 'OFF');

  // Unwrap any previous stack wrappers cleanly before re-evaluating
  for (const wrap of [...results.querySelectorAll('.bf10600-stack-wrap')]) {
   const cards = [...wrap.querySelectorAll('.bf-box-card')];
   for (const c of cards) results.insertBefore(c, wrap);
   wrap.remove();
  }
  for (const badge of [...results.querySelectorAll('.bf10600-stack-badge')]) badge.remove();

  if (!stackEnabled) return;

  const cards = [...results.querySelectorAll('.bf-box-card')].filter(c => !c.hidden && c.style.display !== 'none');
  const groups = new Map();
  for (const card of cards) {
   const id = Number(card.dataset.bfUnitId);
   if (!Number.isSafeInteger(id) || !P.roster.includes(id)) continue;
   if (!isUntouched(id)) continue;
   const key = formKeyOf(id);
   if (!groups.has(key)) groups.set(key, []);
   groups.get(key).push({ id, card });
  }

  for (const list of groups.values()) {
   if (list.length <= 1) continue;
   const first = list[0];
   const u = typeof effectiveUnit === 'function' ? effectiveUnit(first.id) : null;
   const wrap = document.createElement('details');
   wrap.className = 'bf10600-stack-wrap';
   const sum = document.createElement('summary');
   sum.textContent = (u ? u.name : ('Unit #' + first.id)) + ' · ×' + list.length + ' untouched copies';
   const inner = document.createElement('div');
   inner.className = 'bf-box-results' + (compactEnabled ? ' bf10600-compact' : '');
   wrap.append(sum, inner);
   wrap.open = list.some(x => x.id === selectedUnitId);
   results.insertBefore(wrap, first.card);
   for (const item of list) {
    const b = document.createElement('span');
    b.className = 'bf10600-stack-badge';
    b.textContent = '#' + item.id;
    item.card.append(b);
    inner.append(item.card);
   }
  }
 }

 function commitDuplicateFusion(targetId, qty, expectedIds) {
  if (typeof S !== 'undefined' && S?.busy) throw new Error('Finish the active battle turn first.');
  const elig = eligibleDuplicates(targetId);
  if (qty <= 0 || qty > elig.length) throw new Error('Requested duplicate count is no longer available.');
  const ids = elig.slice(0, qty);
  if (ids.length !== expectedIds.length || ids.some((id, i) => id !== expectedIds[i])) {
   throw new Error('Eligible copy IDs changed; please re-review before confirming.');
  }
  const cost = qty * DUP_ZEL;
  if ((P.zel || 0) < cost) throw new Error('Insufficient Zel (' + cost.toLocaleString() + ' required).');

  const removeSet = new Set(ids);
  P.roster = P.roster.filter(id => !removeSet.has(id));
  if (typeof OWNED_COPY_META !== 'undefined' && P[OWNED_COPY_META]) {
   for (const id of ids) delete P[OWNED_COPY_META][String(id)];
  }
  for (const id of ids) {
   delete P.unitExp[id];
   delete enhStore.units[String(id)];
  }
  P.unitExp[targetId] = Math.min(1000000000, unitExpOf(targetId) + qty * DUP_EXP);
  P.zel = Math.max(0, (P.zel || 0) - cost);
  const e = getEnh(targetId);
  setEnh(targetId, e.imp, Math.min(MAX_BB, e.bb + qty));

  if (typeof saveProgress === 'function') saveProgress();
  if (typeof renderProgress === 'function') renderProgress();
  if (window.BFUnitBox && typeof window.BFUnitBox.refresh === 'function') window.BFUnitBox.refresh();
  applyStackingToDom();
  renderFusionPanel();
  barStatus.textContent = 'Fused ' + qty + ' duplicates into #' + targetId + ' (saved)';
 }

 function previewAutoEnhance(targetId, mode) {
  const lv = unitLvlOf(targetId);
  const e = getEnh(targetId);
  let shards = Number(P.trainingShards || 0);
  let zel = Number(P.zel || 0);
  let expShards = 0, impShards = 0, bbShards = 0;
  let afterExp = unitExpOf(targetId), afterImp = e.imp, afterBb = e.bb;

  if ((mode === 'exp' || mode === 'all') && lv < MAX_LV) {
   const maxLvExp = 5 * (MAX_LV - 1) * MAX_LV / 2;
   const needed = Math.max(0, Math.ceil((maxLvExp - afterExp) / 10));
   expShards = Math.min(needed, shards, Math.floor(zel / 150));
   shards -= expShards; zel -= expShards * 150; afterExp += expShards * 10;
  }
  if ((mode === 'imp' || mode === 'all') && afterImp < MAX_IMP) {
   const needed = MAX_IMP - afterImp;
   impShards = Math.min(needed, shards, Math.floor(zel / 150));
   shards -= impShards; zel -= impShards * 150; afterImp += impShards;
  }
  if ((mode === 'bb' || mode === 'all') && afterBb < MAX_BB) {
   const needed = MAX_BB - afterBb;
   bbShards = Math.min(needed, shards, Math.floor(zel / 150));
   shards -= bbShards; zel -= bbShards * 150; afterBb += bbShards;
  }
  const totalShards = expShards + impShards + bbShards;
  if (totalShards <= 0) throw new Error('No useful affordable enhancement (check Training Shards, Zel, or unit already maxed).');
  const afterLv = typeof demoLevel === 'function' ? demoLevel(afterExp) : lv;
  return { targetId, mode, expShards, impShards, bbShards, totalShards, cost: totalShards * 150, beforeLv: lv, afterLv, beforeImp: e.imp, afterImp, beforeBb: e.bb, afterBb, afterExp };
 }

 function commitAutoEnhance(plan) {
  if (typeof S !== 'undefined' && S?.busy) throw new Error('Finish the active battle turn first.');
  const recheck = previewAutoEnhance(plan.targetId, plan.mode);
  P.trainingShards = Math.max(0, (P.trainingShards || 0) - recheck.totalShards);
  P.trainingSpent = Math.min(100000, (P.trainingSpent || 0) + recheck.totalShards);
  P.zel = Math.max(0, (P.zel || 0) - recheck.cost);
  P.unitExp[recheck.targetId] = Math.min(1000000000, recheck.afterExp);
  setEnh(recheck.targetId, recheck.afterImp, recheck.afterBb);
  if (typeof saveProgress === 'function') saveProgress();
  if (typeof renderProgress === 'function') renderProgress();
  if (window.BFUnitBox && typeof window.BFUnitBox.refresh === 'function') window.BFUnitBox.refresh();
  applyStackingToDom();
  renderFusionPanel();
  barStatus.textContent = 'Enhanced #' + recheck.targetId + ' (Lv.' + recheck.afterLv + ' · Imp ' + recheck.afterImp + ' · BB ' + recheck.afterBb + ')';
 }

 function renderFusionPanel() {
  const id = currentSelectedId();
  panel.replaceChildren();
  const title = document.createElement('h4');
  title.textContent = 'QoL · DUPLICATE FUSION (NO 5-SLOT CAP) & AUTO ENHANCE';
  panel.append(title);
  if (id === null) {
   const empty = document.createElement('p');
   empty.textContent = 'Select an owned unit above to fuse duplicates or auto-enhance.';
   panel.append(empty);
   return;
  }
  selectedUnitId = id;
  const u = typeof effectiveUnit === 'function' ? effectiveUnit(id) : null;
  const lv = unitLvlOf(id);
  const e = getEnh(id);
  const elig = eligibleDuplicates(id);
  const protDups = P.roster.filter(x => x !== id && formKeyOf(x) === formKeyOf(id) && !isUntouched(x));
  const maxQty = Math.min(elig.length, Math.floor((P.zel || 0) / DUP_ZEL));

  const summary = document.createElement('p');
  summary.textContent = (u ? u.name : ('Unit #' + id)) + ' (#' + id + ') · Lv.' + lv + ' · Imp ' + e.imp + '/' + MAX_IMP + ' · BB ' + e.bb + '/' + MAX_BB +
   (protectionReason(id) ? ' · ' + protectionReason(id) : '');
  const counts = document.createElement('p');
  counts.textContent = elig.length + ' eligible untouched duplicates · ' + protDups.length + ' protected/invested excluded · Shards: ' + (P.trainingShards || 0).toLocaleString() + ' · Zel: ' + (P.zel || 0).toLocaleString();
  panel.append(summary, counts);

  const previewBox = document.createElement('div');
  previewBox.id = 'bf10600-preview';

  // Duplicate Fusion controls
  const fRow = document.createElement('div');
  fRow.className = 'bf10600-row';
  const qtyInput = document.createElement('input');
  qtyInput.id = 'bf10600-fuse-qty';
  qtyInput.type = 'number'; qtyInput.min = '1'; qtyInput.max = String(maxQty);
  qtyInput.value = String(maxQty ? 1 : 0); qtyInput.disabled = maxQty === 0;

  const mkBtn = (label, fn, cls = '', disabled = false) => {
   const b = document.createElement('button');
   b.type = 'button'; b.textContent = label;
   if (cls) b.className = cls;
   b.disabled = disabled;
   b.addEventListener('click', fn);
   return b;
  };
  const step = d => { qtyInput.value = String(Math.min(maxQty, Math.max(0, (Number(qtyInput.value) || 0) + d))); };
  const reviewFuse = mkBtn('Review Fusion', () => {
   const q = Number(qtyInput.value) || 0;
   previewBox.replaceChildren();
   if (q < 1 || q > maxQty) { previewBox.textContent = 'Enter quantity between 1 and ' + maxQty + '.'; return; }
   const ids = elig.slice(0, q);
   const afterExp = unitExpOf(id) + q * DUP_EXP;
   const afterLv = typeof demoLevel === 'function' ? demoLevel(afterExp) : lv;
   const afterBb = Math.min(MAX_BB, e.bb + q);
   const p = document.createElement('p');
   p.textContent = 'Fuse ' + q + ' untouched duplicates (IDs: ' + ids.slice(0, 12).join(', ') + (ids.length > 12 ? '…' : '') + ') · Lv.' + lv + ' → Lv.' + afterLv + ' · BB ' + e.bb + ' → ' + afterBb + ' · Cost ' + (q * DUP_ZEL).toLocaleString() + ' Zel';
   const confirm = mkBtn('Confirm Fusion', () => {
    try { commitDuplicateFusion(id, q, ids); } catch (err) { previewBox.textContent = err.message; }
   }, 'primary');
   const cancel = mkBtn('Cancel', () => previewBox.replaceChildren());
   previewBox.append(p, confirm, document.createTextNode(' '), cancel);
  }, 'primary', maxQty === 0);

  fRow.append(
   qtyInput,
   mkBtn('+1', () => step(1), '', maxQty === 0),
   mkBtn('+10', () => step(10), '', maxQty < 10),
   mkBtn('Max', () => { qtyInput.value = String(maxQty); }, '', maxQty === 0),
   mkBtn('Clear', () => { qtyInput.value = '0'; previewBox.replaceChildren(); }, '', maxQty === 0),
   reviewFuse
  );
  panel.append(fRow);

  // Auto Enhance controls
  const eRow = document.createElement('div');
  eRow.className = 'bf10600-row';
  for (const [mode, label] of [['exp', 'Auto EXP'], ['imp', 'Auto Imps'], ['bb', 'Auto BB'], ['all', 'Auto All']]) {
   eRow.append(mkBtn(label, () => {
    previewBox.replaceChildren();
    try {
     const plan = previewAutoEnhance(id, mode);
     const p = document.createElement('p');
     p.textContent = 'Auto Enhance (' + label + '): ' + plan.totalShards + ' Shards · ' + plan.cost.toLocaleString() + ' Zel · Lv.' + plan.beforeLv + '→' + plan.afterLv + ' · Imp ' + plan.beforeImp + '→' + plan.afterImp + ' · BB ' + plan.beforeBb + '→' + plan.afterBb;
     const confirm = mkBtn('Confirm Enhance', () => {
      try { commitAutoEnhance(plan); } catch (err) { previewBox.textContent = err.message; }
     }, 'primary');
     const cancel = mkBtn('Cancel', () => previewBox.replaceChildren());
     previewBox.append(p, confirm, document.createTextNode(' '), cancel);
    } catch (err) {
     previewBox.textContent = err.message;
    }
   }));
  }
  panel.append(eRow, previewBox);
 }

 restackBtn.addEventListener('click', () => {
  stackEnabled = true;
  if (window.BFUnitBox && typeof window.BFUnitBox.refresh === 'function') window.BFUnitBox.refresh();
  applyStackingToDom();
  renderFusionPanel();
  barStatus.textContent = 'Unit Box restacked (read-only)';
 });
 stackBtn.addEventListener('click', () => {
  stackEnabled = !stackEnabled;
  applyStackingToDom();
 });
 compactBtn.addEventListener('click', () => {
  compactEnabled = !compactEnabled;
  applyStackingToDom();
 });

 results.addEventListener('click', ev => {
  const card = ev.target && ev.target.closest ? ev.target.closest('.bf-box-card') : null;
  if (card) {
   const id = Number(card.dataset.bfUnitId);
   if (Number.isSafeInteger(id)) selectedUnitId = id;
   setTimeout(renderFusionPanel, 0);
  }
 });

 // Observe Unit Box refreshes (search, sort, filter, squad edits) and re-apply stacking cleanly
 let applying = false;
 const observer = new MutationObserver(() => {
  if (applying) return;
  applying = true;
  try { applyStackingToDom(); renderFusionPanel(); } finally { applying = false; }
 });
 observer.observe(results, { childList: true });

 applyStackingToDom();
 renderFusionPanel();

 window.BFGlobalQoLInventoryV10600 = Object.freeze({
  version: '106.01',
  refresh: () => { applyStackingToDom(); renderFusionPanel(); },
  onAssetsImported: (ok, detail) => {
   barStatus.textContent = ok ? ('Imported ' + Number(detail).toLocaleString() + ' original game assets — reloading…') : ('Asset import failed: ' + detail);
  },
  eligibleDuplicates,
  previewAutoEnhance,
  isUntouched,
  getEnh
 });
})();
