/* Brave Frontier Unbound — Complete Authentic Unit Screen (Manage Squad, View Units, Detail, Fuse, Evolve, Equip Sphere, Sell) */
(function (global) {
  "use strict";

  const WIDTH = 640;

  // Authentic 2-star Six Heroes base stats & skills
  const UNIT_BASE = {
    "10011": { rarity: 2, maxLv: 30, hp: 1120, atk: 540, def: 410, rec: 380, evoName: "Fire King Vargas",    ls: "Fire Power: +15% ATK to Fire types",    bb: "Flame Slash: 2-combo Fire attack on single enemy" },
    "20011": { rarity: 2, maxLv: 30, hp: 1180, atk: 460, def: 450, rec: 520, evoName: "Ice Queen Selena",    ls: "Water Power: +15% ATK to Water types",  bb: "Tidal Edge: 2-combo Water attack on single enemy" },
    "30011": { rarity: 2, maxLv: 30, hp: 1240, atk: 450, def: 530, rec: 390, evoName: "Earth Pikeman Lance", ls: "Earth Power: +15% ATK to Earth types",  bb: "Earth Pike: 2-combo Earth attack on single enemy" },
    "40011": { rarity: 2, maxLv: 30, hp: 1090, atk: 590, def: 380, rec: 340, evoName: "Thunder King Eze",    ls: "Thunder Power: +15% ATK to Thunder",    bb: "Thunder Bolt: 2-combo Thunder attack on single enemy" },
    "50011": { rarity: 2, maxLv: 30, hp: 1160, atk: 510, def: 460, rec: 450, evoName: "Light Knight Atro",   ls: "Light Power: +15% ATK to Light types",  bb: "Light Blade: 2-combo Light attack on single enemy" },
  };

  // Authentic Brave Frontier starter spheres
  const SPHERES = [
    { id: "none",        name: "Unequip Sphere",    desc: "No stat bonus",                     pct: 0 },
    { id: "burny_stone", name: "Burny's Soul Stone", desc: "+5% HP, ATK, DEF, REC",            pct: 0.05 },
    { id: "sacred_jewel", name: "Sacred Jewel",     desc: "+15% HP, ATK, DEF, REC",            pct: 0.15 },
    { id: "medulla_gem", name: "Medulla Gem",       desc: "+20% HP, ATK, DEF, REC",            pct: 0.20 },
  ];

  const UNIT_TOP_BUTTONS = [
    { id: "box",   img: "uTopBox",  imgDown: "uTopBox2",  x: 42,  y: 326, w: 260, h: 144, label: "View Units" },
    { id: "squad", img: "uTopEdit", imgDown: "uTopEdit2", x: 338, y: 326, w: 260, h: 144, label: "Manage Squad" },
    { id: "mix",   img: "uTopMix",  imgDown: "uTopMix2",  x: 42,  y: 480, w: 260, h: 144, label: "Fusion" },
    { id: "evo",   img: "uTopEvo",  imgDown: "uTopEvo2",  x: 338, y: 480, w: 260, h: 144, label: "Evolve Unit" },
    { id: "eqp",   img: "uTopEqp",  imgDown: "uTopEqp2",  x: 42,  y: 634, w: 260, h: 144, label: "Equip Sphere" },
    { id: "sell",  img: "uTopSell", imgDown: "uTopSell2", x: 338, y: 634, w: 260, h: 144, label: "Sell Unit" },
  ];

  const UNIT_IDS = ["10011", "20011", "30011", "40011", "50011"];

  function getUnitProgress(state, uid) {
    if (!state.save.unitProgress) state.save.unitProgress = {};
    if (!state.save.unitProgress[uid]) {
      state.save.unitProgress[uid] = { lv: 1, rarity: 2, sphere: "none" };
    }
    return state.save.unitProgress[uid];
  }

  function computeStats(state, uid) {
    const base = UNIT_BASE[uid] || UNIT_BASE["10011"];
    const prog = getUnitProgress(state, uid);
    const maxLv = prog.rarity >= 3 ? 40 : base.maxLv;
    const lvScale = 1 + (prog.lv - 1) * 0.025 + (prog.rarity - 2) * 0.25;
    const sp = SPHERES.find((s) => s.id === prog.sphere) || SPHERES[0];
    const mult = lvScale * (1 + sp.pct);
    return {
      lv: prog.lv,
      maxLv,
      rarity: prog.rarity,
      stars: "★".repeat(prog.rarity),
      sphere: sp,
      hp: Math.round(base.hp * mult),
      atk: Math.round(base.atk * mult),
      def: Math.round(base.def * mult),
      rec: Math.round(base.rec * mult),
      ls: base.ls,
      bb: base.bb,
      evoName: base.evoName,
    };
  }

  function drawSubHeader(ctx, state, title) {
    ctx.save();
    if (state.images.headerTitleBase) {
      ctx.drawImage(state.images.headerTitleBase, 0, 186, 415, 76);
    }

    // header_title_btn1/2.png already contains the authentic "Back" text
    const btnImg = state.unitView.pressedBack ? state.images.headerTitleBtn2 : state.images.headerTitleBtn1;
    if (btnImg) {
      ctx.drawImage(btnImg, 4, 190, 92, 68);
    }

    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 4;
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.font = "bold 22px sans-serif";
    ctx.strokeText(title, 108, 224);
    ctx.fillText(title, 108, 224);
    ctx.restore();
  }

  function drawBlueMarbleButton(ctx, x, y, w, h, pressed) {
    ctx.save();
    const r = 22;
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();

    const grad = ctx.createLinearGradient(0, y, 0, y + h);
    if (pressed) {
      grad.addColorStop(0, "#0a1c66");
      grad.addColorStop(0.5, "#061144");
      grad.addColorStop(1, "#0d247a");
    } else {
      grad.addColorStop(0, "#1c4fd6");
      grad.addColorStop(0.45, "#0b248f");
      grad.addColorStop(1, "#07165c");
    }
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.lineWidth = 5;
    ctx.strokeStyle = "#c8a862";
    ctx.stroke();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#2b2110";
    ctx.stroke();
    ctx.restore();
  }

  function drawUnitTop(ctx, state) {
    drawSubHeader(ctx, state, "Unit");
    for (const btn of UNIT_TOP_BUTTONS) {
      const pressed = state.unitView.pressedTopId === btn.id;
      drawBlueMarbleButton(ctx, btn.x, btn.y, btn.w, btn.h, pressed);
      if (btn.id === "eqp") {
        // unit_top_eqp_btn1.png in Drive is a red JP placeholder; render matching EN label
        ctx.save();
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.font = "bold 28px sans-serif";
        ctx.lineWidth = 5;
        ctx.strokeStyle = "#000000";
        ctx.fillStyle = "#ffffff";
        ctx.strokeText("Equip Sphere", btn.x + btn.w / 2, btn.y + btn.h / 2);
        ctx.fillText("Equip Sphere", btn.x + btn.w / 2, btn.y + btn.h / 2);
        ctx.restore();
      } else {
        const key = pressed ? btn.imgDown : btn.img;
        const img = state.images[key] || state.images[btn.img];
        if (img) ctx.drawImage(img, btn.x, btn.y, btn.w, btn.h);
      }
    }
  }

  function drawUnitGrid(ctx, state, title, selectedId, badgeFn) {
    drawSubHeader(ctx, state, title);
    const cols = 4, cellW = 136, cellH = 144, startX = 48, startY = 278;
    UNIT_IDS.forEach((uid, idx) => {
      const u = state.unitAssets[uid];
      if (!u) return;
      const st = computeStats(state, uid);
      const col = idx % cols, row = Math.floor(idx / cols);
      const x = startX + col * cellW, y = startY + row * cellH;

      ctx.save();
      if (state.images.itemFrameBg) {
        ctx.drawImage(state.images.itemFrameBg, x, y, 118, 134);
      } else {
        ctx.fillStyle = "rgba(14, 18, 30, 0.85)";
        ctx.fillRect(x, y, 118, 134);
      }
      if (selectedId === uid) {
        ctx.strokeStyle = "#ffd466";
        ctx.lineWidth = 3;
        ctx.strokeRect(x, y, 118, 134);
      }

      if (u.thumb) ctx.drawImage(u.thumb, x + 8, y + 6, 102, 102);
      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, x + 86, y + 84, 24, 24);
      }

      if (badgeFn) {
        const b = badgeFn(uid, st);
        if (b) {
          ctx.fillStyle = "rgba(180, 40, 40, 0.9)";
          ctx.fillRect(x + 8, y + 6, 102, 22);
          ctx.fillStyle = "#ffffff";
          ctx.font = "bold 12px sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillText(b, x + 59, y + 17);
        }
      }

      ctx.fillStyle = "#fff5d6";
      ctx.font = "bold 13px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const shortName = u.name.split(" ").pop();
      ctx.fillText(shortName + " Lv." + st.lv, x + 59, y + 121);
      ctx.restore();
    });
  }

  function drawPanelBg(ctx, state, x, y, w, h) {
    if (state.images.skillFrameBg) {
      ctx.drawImage(state.images.skillFrameBg, x, y, w, h);
    } else {
      ctx.fillStyle = "rgba(12, 16, 28, 0.92)";
      ctx.fillRect(x, y, w, h);
      ctx.strokeStyle = "#d9ad52";
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, w, h);
    }
  }

  function drawUnitDetail(ctx, state) {
    const uid = state.unitView.selectedId || "10011";
    const u = state.unitAssets[uid];
    const st = computeStats(state, uid);
    if (!u) return;

    drawSubHeader(ctx, state, "Unit Details");

    if (u.full) {
      const maxW = 500, maxH = 326;
      const sc = Math.min(maxW / u.full.naturalWidth, maxH / u.full.naturalHeight, 1);
      const w = u.full.naturalWidth * sc;
      const h = u.full.naturalHeight * sc;
      ctx.drawImage(u.full, (WIDTH - w) / 2, 268 + (maxH - h) / 2, w, h);
    }

    if (state.images.arrowL) ctx.drawImage(state.images.arrowL, 12, 396, 36, 72);
    if (state.images.arrowR) ctx.drawImage(state.images.arrowR, WIDTH - 48, 396, 36, 72);

    const preview = state.unitView.preview;
    if (preview && u.cgg && u.sheet) {
      const seq = u.anims[preview.anim] || u.anims.idle;
      if (seq && seq.length > 0) {
        const step = seq[preview.stepIdx % seq.length];
        const frame = u.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          global.BFCgsEngine.drawCggFrame(ctx, u.sheet, frame, 520 + step.offsetX * 1.35, 530 + step.offsetY * 1.35, 1.35);
          ctx.restore();
        }
      }
    }

    const py = 604;
    ctx.save();
    drawPanelBg(ctx, state, 24, py, WIDTH - 48, 358);

    if (state.images.attrMark) {
      ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, 40, py + 16, 28, 28);
    }

    ctx.textBaseline = "middle";
    ctx.textAlign = "left";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 20px sans-serif";
    ctx.fillText(u.name + " " + st.stars, 78, py + 30);
    ctx.fillStyle = "#cfd6e6";
    ctx.font = "bold 15px sans-serif";
    const spLabel = st.sphere.id === "none" ? "None" : st.sphere.name;
    ctx.fillText("Lv. " + st.lv + "/" + st.maxLv + "   •   Sphere: " + spLabel, 42, py + 64);

    const stats = [
      { k: "HP", v: st.hp, x: 42, y: py + 106 },
      { k: "ATK", v: st.atk, x: 332, y: py + 106 },
      { k: "DEF", v: st.def, x: 42, y: py + 144 },
      { k: "REC", v: st.rec, x: 332, y: py + 144 },
    ];
    for (const item of stats) {
      ctx.fillStyle = "rgba(0,0,0,0.38)";
      ctx.fillRect(item.x, item.y - 16, 266, 32);
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 16px sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(item.k, item.x + 12, item.y);
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "right";
      ctx.fillText(String(item.v), item.x + 254, item.y);
    }

    ctx.textAlign = "left";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 15px sans-serif";
    ctx.fillText("LEADER SKILL", 42, py + 194);
    ctx.fillStyle = "#e6ecfa";
    ctx.font = "15px sans-serif";
    ctx.fillText(st.ls, 42, py + 220);

    ctx.fillStyle = "#7ce8ff";
    ctx.font = "bold 15px sans-serif";
    ctx.fillText("BRAVE BURST", 42, py + 262);
    ctx.fillStyle = "#e6ecfa";
    ctx.font = "15px sans-serif";
    ctx.fillText(st.bb, 42, py + 288);
    ctx.restore();
  }

  function drawManageSquad(ctx, state) {
    drawSubHeader(ctx, state, "Manage Squad");

    ctx.save();
    for (let i = 0; i < 3; i++) {
      const bx = 48 + i * 186;
      const active = state.save.squadIndex === i;
      if (state.images.unitSelectorBg) {
        ctx.globalAlpha = active ? 1 : 0.65;
        ctx.drawImage(state.images.unitSelectorBg, bx, 268, 172, 44);
        ctx.globalAlpha = 1;
      } else {
        ctx.fillStyle = active ? "#3f4f73" : "#1a2030";
        ctx.fillRect(bx, 272, 172, 36);
      }
      ctx.fillStyle = active ? "#ffd466" : "#cfd6e6";
      ctx.font = "bold 16px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("SQUAD " + (i + 1), bx + 86, 290);
    }
    ctx.restore();

    const frameY = 318;
    if (state.images.charFrameBg) ctx.drawImage(state.images.charFrameBg, -2, frameY, 644, 354);
    if (state.images.charFrame) ctx.drawImage(state.images.charFrame, -2, frameY, 644, 354);

    state.squad.forEach((u, idx) => {
      const seq = u.anims[u.currentAnim];
      if (seq && seq.length > 0 && u.cgg && u.sheet) {
        const step = seq[u.stepIdx];
        const frame = u.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          global.BFCgsEngine.drawCggFrame(ctx, u.sheet, frame, u.slotX + step.offsetX * 1.5, frameY + 225 + step.offsetY * 1.5, 1.5);
          ctx.restore();
        }
      }
      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, u.orbX - 15, frameY + 306, 30, 30);
      }
      if (u.isLeader && state.images.leaderIcon) {
        ctx.drawImage(state.images.leaderIcon, u.slotX - 42, frameY + 26, 84, 14);
      }
      if (state.unitView.selectedSlot === idx) {
        ctx.save();
        ctx.strokeStyle = "#ffd466";
        ctx.lineWidth = 4;
        ctx.strokeRect(idx * 128 + 6, frameY + 10, 116, 334);
        ctx.restore();
      }
    });

    ctx.save();
    drawPanelBg(ctx, state, 24, 682, WIDTH - 48, 282);

    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 16px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const slotLabel = state.unitView.selectedSlot === 2 ? "LEADER (Slot 3)" : "Slot " + (state.unitView.selectedSlot + 1);
    ctx.fillText("Tap a slot above, then tap a unit for " + slotLabel, WIDTH / 2, 712);

    UNIT_IDS.forEach((uid, idx) => {
      const u = state.unitAssets[uid];
      if (!u) return;
      const st = computeStats(state, uid);
      const x = 44 + idx * 112, y = 744;
      if (u.thumb) ctx.drawImage(u.thumb, x, y, 100, 100);
      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, x + 74, y + 74, 24, 24);
      }
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 13px sans-serif";
      ctx.fillText(u.name.split(" ").pop() + " Lv." + st.lv, x + 50, y + 118);
    });
    ctx.restore();
  }

  function drawFuse(ctx, state) {
    const uid = state.unitView.selectedId || "10011";
    const u = state.unitAssets[uid];
    const st = computeStats(state, uid);
    drawUnitGrid(ctx, state, "FUSE UNIT", uid, null);

    const py = 544;
    ctx.save();
    drawPanelBg(ctx, state, 24, py, WIDTH - 48, 418);

    if (u && u.thumb) ctx.drawImage(u.thumb, 46, py + 24, 102, 102);
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 20px sans-serif";
    ctx.fillText(u.name + " " + st.stars, 166, py + 44);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 16px sans-serif";
    ctx.fillText("Lv. " + st.lv + " / " + st.maxLv, 166, py + 76);
    ctx.fillStyle = "#cfd6e6";
    ctx.font = "15px sans-serif";
    ctx.fillText("HP " + st.hp + "  ATK " + st.atk + "  DEF " + st.def + "  REC " + st.rec, 166, py + 108);

    const canFuse = st.lv < st.maxLv && state.save.zel >= 1000;
    ctx.fillStyle = canFuse ? "#2e7d32" : "#3a3f4b";
    ctx.fillRect(60, py + 164, WIDTH - 120, 62);
    ctx.strokeStyle = canFuse ? "#a5d6a7" : "#6c7690";
    ctx.lineWidth = 2;
    ctx.strokeRect(60, py + 164, WIDTH - 120, 62);
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 19px sans-serif";
    ctx.fillText(st.lv >= st.maxLv ? "MAX LEVEL REACHED" : "FUSE (+5 Lv)  —  Cost: 1,000 Zel", WIDTH / 2, py + 195);
    ctx.restore();
  }

  function drawEvolve(ctx, state) {
    const uid = state.unitView.selectedId || "10011";
    const u = state.unitAssets[uid];
    const st = computeStats(state, uid);
    drawUnitGrid(ctx, state, "EVOLVE UNIT", uid, null);

    const py = 544;
    ctx.save();
    drawPanelBg(ctx, state, 24, py, WIDTH - 48, 418);

    if (u && u.thumb) ctx.drawImage(u.thumb, 46, py + 24, 102, 102);
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 20px sans-serif";
    ctx.fillText(u.name + " " + st.stars, 166, py + 44);
    ctx.fillStyle = "#7ce8ff";
    ctx.font = "bold 16px sans-serif";
    ctx.fillText("Next Form: " + st.evoName + " (★★★)", 166, py + 76);
    ctx.fillStyle = "#cfd6e6";
    ctx.font = "15px sans-serif";
    ctx.fillText("Requirement: Lv. 30 + 5,000 Zel  (Current: Lv. " + st.lv + ")", 166, py + 108);

    const ready = st.rarity < 3 && st.lv >= 30 && state.save.zel >= 5000;
    ctx.fillStyle = ready ? "#b87300" : "#3a3f4b";
    ctx.fillRect(60, py + 164, WIDTH - 120, 62);
    ctx.strokeStyle = ready ? "#ffd466" : "#6c7690";
    ctx.lineWidth = 2;
    ctx.strokeRect(60, py + 164, WIDTH - 120, 62);
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 19px sans-serif";
    const label = st.rarity >= 3 ? "EVOLVED TO ★★★" : (st.lv < 30 ? "REACH Lv. 30 VIA FUSE FIRST" : "EVOLVE TO ★★★  —  5,000 Zel");
    ctx.fillText(label, WIDTH / 2, py + 195);
    ctx.restore();
  }

  function drawEquipSphere(ctx, state) {
    const uid = state.unitView.selectedId || "10011";
    const u = state.unitAssets[uid];
    const st = computeStats(state, uid);
    drawUnitGrid(ctx, state, "EQUIP SPHERE", uid, null);

    const py = 544;
    ctx.save();
    drawPanelBg(ctx, state, 24, py, WIDTH - 48, 418);

    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 18px sans-serif";
    ctx.fillText(u.name + " — Select Sphere:", 44, py + 32);

    SPHERES.forEach((sp, idx) => {
      const sy = py + 62 + idx * 82;
      const active = st.sphere.id === sp.id;
      ctx.fillStyle = active ? "rgba(255, 212, 102, 0.18)" : "rgba(255, 255, 255, 0.05)";
      ctx.fillRect(42, sy, WIDTH - 84, 68);
      ctx.strokeStyle = active ? "#ffd466" : "rgba(217, 173, 82, 0.45)";
      ctx.lineWidth = active ? 2 : 1;
      ctx.strokeRect(42, sy, WIDTH - 84, 68);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 17px sans-serif";
      ctx.fillText(sp.name + (active ? "  [EQUIPPED]" : ""), 60, sy + 24);
      ctx.fillStyle = "#cfd6e6";
      ctx.font = "14px sans-serif";
      ctx.fillText(sp.desc, 60, sy + 48);
    });
    ctx.restore();
  }

  function drawSell(ctx, state) {
    const inSquadSet = new Set();
    for (const sq of state.save.squads) for (const id of sq) inSquadSet.add(id);
    drawUnitGrid(ctx, state, "SELL UNITS", null, (uid) => (inSquadSet.has(uid) ? "IN SQUAD" : null));

    ctx.save();
    ctx.fillStyle = "rgba(12, 16, 28, 0.9)";
    ctx.fillRect(24, 580, WIDTH - 48, 96);
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(24, 580, WIDTH - 48, 96);
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 16px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("Units assigned to a Squad are protected from sale.", WIDTH / 2, 628);
    ctx.restore();
  }

  function advanceDetailPreview(state) {
    const pv = state.unitView.preview;
    if (!pv) return;
    const u = state.unitAssets[state.unitView.selectedId || "10011"];
    if (!u) return;
    const seq = u.anims[pv.anim] || u.anims.idle;
    if (!seq || seq.length === 0) return;
    const step = seq[pv.stepIdx % seq.length];
    pv.tick += 1;
    if (pv.tick >= Math.max(1, step.ticks || 4)) {
      pv.tick = 0;
      pv.stepIdx += 1;
      if (pv.stepIdx >= seq.length) {
        if (pv.anim === "atk") pv.anim = "idle";
        pv.stepIdx = 0;
      }
    }
  }

  function render(ctx, state) {
    const sub = state.unitView.sub;
    if (sub === "box") drawUnitGrid(ctx, state, "VIEW UNITS (" + UNIT_IDS.length + "/50)", null, null);
    else if (sub === "detail") {
      advanceDetailPreview(state);
      drawUnitDetail(ctx, state);
    } else if (sub === "squad") drawManageSquad(ctx, state);
    else if (sub === "mix") drawFuse(ctx, state);
    else if (sub === "evo") drawEvolve(ctx, state);
    else if (sub === "eqp") drawEquipSphere(ctx, state);
    else if (sub === "sell") drawSell(ctx, state);
    else drawUnitTop(ctx, state);
  }

  function hitGridUnit(x, y) {
    const cols = 4, cellW = 136, cellH = 144, startX = 48, startY = 278;
    for (let idx = 0; idx < UNIT_IDS.length; idx++) {
      const col = idx % cols, row = Math.floor(idx / cols);
      const bx = startX + col * cellW, by = startY + row * cellH;
      if (x >= bx && x <= bx + 118 && y >= by && y <= by + 134) return UNIT_IDS[idx];
    }
    return null;
  }

  function handlePointerDown(x, y, state) {
    state.unitView.pressedTopId = null;
    state.unitView.pressedBack = x >= 4 && x <= 98 && y >= 186 && y <= 262;
    if (state.unitView.sub === "top") {
      for (const btn of UNIT_TOP_BUTTONS) {
        if (x >= btn.x && x <= btn.x + btn.w && y >= btn.y && y <= btn.y + btn.h) {
          state.unitView.pressedTopId = btn.id;
          break;
        }
      }
    }
  }

  function handleTap(x, y, state, helpers) {
    state.unitView.pressedTopId = null;
    state.unitView.pressedBack = false;
    const sub = state.unitView.sub;

    if (x >= 4 && x <= 98 && y >= 186 && y <= 262) {
      if (sub === "top") {
        state.activeTab = "Home";
        helpers.setTicker("Home Screen — Brave Frontier Unbound");
      } else {
        state.unitView.sub = sub === "detail" ? "box" : "top";
        helpers.setTicker("Unit");
      }
      return true;
    }

    if (sub === "top") {
      for (const btn of UNIT_TOP_BUTTONS) {
        if (x >= btn.x && x <= btn.x + btn.w && y >= btn.y && y <= btn.y + btn.h) {
          state.unitView.sub = btn.id;
          helpers.setTicker(btn.label);
          return true;
        }
      }
      return false;
    }

    if (sub === "box") {
      const hit = hitGridUnit(x, y);
      if (hit) {
        state.unitView.selectedId = hit;
        state.unitView.preview = { anim: "idle", stepIdx: 0, tick: 0 };
        state.unitView.sub = "detail";
        helpers.setTicker(state.unitAssets[hit].name);
        return true;
      }
      return false;
    }

    if (sub === "detail") {
      if (y >= 360 && y <= 490 && (x <= 72 || x >= WIDTH - 72)) {
        const curIdx = Math.max(0, UNIT_IDS.indexOf(state.unitView.selectedId || "10011"));
        const nextIdx = (curIdx + (x <= 72 ? UNIT_IDS.length - 1 : 1)) % UNIT_IDS.length;
        state.unitView.selectedId = UNIT_IDS[nextIdx];
        state.unitView.preview = { anim: "idle", stepIdx: 0, tick: 0 };
        helpers.setTicker(state.unitAssets[UNIT_IDS[nextIdx]].name);
        return true;
      }
      if (y >= 265 && y <= 600) {
        state.unitView.preview = { anim: "atk", stepIdx: 0, tick: 0 };
        helpers.setTicker(state.unitAssets[state.unitView.selectedId].name + " — Authentic .cgs Attack!");
        return true;
      }
      return false;
    }

    if (sub === "squad") {
      if (y >= 272 && y <= 310) {
        for (let i = 0; i < 3; i++) {
          const bx = 48 + i * 186;
          if (x >= bx && x <= bx + 172) {
            state.save.squadIndex = i;
            helpers.persistSave();
            helpers.rebuildSquad();
            helpers.setTicker("Editing Squad " + (i + 1));
            return true;
          }
        }
      }
      if (y >= 318 && y <= 672) {
        state.unitView.selectedSlot = Math.max(0, Math.min(4, Math.floor(x / (WIDTH / 5))));
        return true;
      }
      if (y >= 744 && y <= 864) {
        for (let idx = 0; idx < UNIT_IDS.length; idx++) {
          const ux = 44 + idx * 112;
          if (x >= ux && x <= ux + 100) {
            helpers.assignSquadSlot(state.unitView.selectedSlot, UNIT_IDS[idx]);
            return true;
          }
        }
      }
      return false;
    }

    if (sub === "mix") {
      const hit = hitGridUnit(x, y);
      if (hit) { state.unitView.selectedId = hit; return true; }
      if (x >= 60 && x <= WIDTH - 60 && y >= 708 && y <= 770) {
        const uid = state.unitView.selectedId || "10011";
        const prog = getUnitProgress(state, uid);
        const st = computeStats(state, uid);
        if (prog.lv < st.maxLv && state.save.zel >= 1000) {
          state.save.zel -= 1000;
          prog.lv = Math.min(st.maxLv, prog.lv + 5);
          helpers.persistSave();
          helpers.setTicker(state.unitAssets[uid].name + " leveled up to Lv. " + prog.lv + "!");
        }
        return true;
      }
      return false;
    }

    if (sub === "evo") {
      const hit = hitGridUnit(x, y);
      if (hit) { state.unitView.selectedId = hit; return true; }
      if (x >= 60 && x <= WIDTH - 60 && y >= 708 && y <= 770) {
        const uid = state.unitView.selectedId || "10011";
        const prog = getUnitProgress(state, uid);
        if (prog.rarity < 3 && prog.lv >= 30 && state.save.zel >= 5000) {
          state.save.zel -= 5000;
          prog.rarity = 3;
          prog.lv = 1;
          helpers.persistSave();
          helpers.setTicker(state.unitAssets[uid].name + " evolved to ★★★!");
        }
        return true;
      }
      return false;
    }

    if (sub === "eqp") {
      const hit = hitGridUnit(x, y);
      if (hit) { state.unitView.selectedId = hit; return true; }
      const uid = state.unitView.selectedId || "10011";
      const prog = getUnitProgress(state, uid);
      for (let idx = 0; idx < SPHERES.length; idx++) {
        const sy = 544 + 62 + idx * 82;
        if (x >= 42 && x <= WIDTH - 42 && y >= sy && y <= sy + 68) {
          prog.sphere = SPHERES[idx].id;
          helpers.persistSave();
          helpers.setTicker(state.unitAssets[uid].name + ": " + SPHERES[idx].name);
          return true;
        }
      }
      return false;
    }

    if (sub === "sell") {
      const hit = hitGridUnit(x, y);
      if (hit) {
        helpers.setTicker(state.unitAssets[hit].name + " is in a Squad and cannot be sold.");
        return true;
      }
      return false;
    }

    return false;
  }

  global.BFUnitScreen = Object.freeze({ render, handleTap, handlePointerDown });
})(typeof window !== "undefined" ? window : globalThis);
