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

  const UNIT_TYPES = { "10011": "Breaker", "20011": "Anima", "30011": "Guardian", "40011": "Breaker", "50011": "Lord" };
  const ELEM_COLORS = ["#e53935", "#1e88e5", "#43a047", "#fdd835", "#e0e0e0", "#8e24aa"];

  function drawSubHeader(ctx, state, title, opts) {
    const o = opts || {};
    ctx.save();
    if (state.images.headerTitleBase) {
      ctx.drawImage(state.images.headerTitleBase, 0, 186, 415, 76);
    }

    const btnImg = state.unitView.pressedBack ? state.images.headerTitleBtn2 : state.images.headerTitleBtn1;
    if (btnImg) ctx.drawImage(btnImg, 4, 190, 92, 68);

    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 4;
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.font = "bold 22px sans-serif";
    ctx.strokeText(title, 108, o.sortText ? 213 : 224);
    ctx.fillText(title, 108, o.sortText ? 213 : 224);

    if (o.sortText) {
      ctx.font = "bold 14px sans-serif";
      ctx.fillStyle = "#ffe08a";
      ctx.strokeText(o.sortText, 108, 240);
      ctx.fillText(o.sortText, 108, 240);
    }

    if (o.showFilter) {
      if (state.images.redBtn1) ctx.drawImage(state.images.redBtn1, 424, 192, 104, 66);
      ctx.textAlign = "center";
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 17px sans-serif";
      ctx.strokeText("Filter", 476, 225);
      ctx.fillText("Filter", 476, 225);

      ctx.textAlign = "right";
      ctx.font = "bold 16px sans-serif";
      ctx.fillStyle = "#ffffff";
      ctx.strokeText(UNIT_IDS.length + "/50", 628, 212);
      ctx.fillText(UNIT_IDS.length + "/50", 628, 212);
    }
    ctx.restore();
  }

  function drawBlueMarbleButton(ctx, state, x, y, w, h, pressed) {
    const img = pressed ? state.images.blueBtn2 : state.images.blueBtn1;
    if (img) ctx.drawImage(img, x, y, w, h);
  }

  function drawUnitTop(ctx, state) {
    drawSubHeader(ctx, state, "Unit");
    for (const btn of UNIT_TOP_BUTTONS) {
      const pressed = state.unitView.pressedTopId === btn.id;
      drawBlueMarbleButton(ctx, state, btn.x, btn.y, btn.w, btn.h, pressed);
      if (btn.id === "eqp") {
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
    drawSubHeader(ctx, state, title, { sortText: "Sort Level", showFilter: true });
    const inParty = new Set(state.save.squads[state.save.squadIndex] || []);
    const cols = 5, cellW = 122, cellH = 126, startX = 18, startY = 278;
    UNIT_IDS.forEach((uid, idx) => {
      const u = state.unitAssets[uid];
      if (!u) return;
      const st = computeStats(state, uid);
      const col = idx % cols, row = Math.floor(idx / cols);
      const x = startX + col * cellW, y = startY + row * cellH;

      ctx.save();
      if (u.thumb) ctx.drawImage(u.thumb, x + 4, y + 4, 104, 104);
      ctx.strokeStyle = selectedId === uid ? "#ffffff" : (ELEM_COLORS[u.attrIdx] || "#d9ad52");
      ctx.lineWidth = selectedId === uid ? 4 : 3;
      ctx.strokeRect(x + 4, y + 4, 104, 104);

      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, x + 2, y + 2, 24, 24);
      }

      ctx.strokeStyle = "#000000";
      ctx.lineWidth = 3;
      ctx.textBaseline = "middle";

      if (inParty.has(uid)) {
        ctx.fillStyle = "#ffd466";
        ctx.font = "bold 16px sans-serif";
        ctx.textAlign = "center";
        ctx.strokeText("PARTY", x + 56, y + 14);
        ctx.fillText("PARTY", x + 56, y + 14);
      }

      if (badgeFn) {
        const b = badgeFn(uid, st);
        if (b) {
          ctx.fillStyle = "rgba(0,0,0,0.65)";
          ctx.fillRect(x + 4, y + 40, 104, 26);
          ctx.fillStyle = "#ffe08a";
          ctx.font = "bold 14px sans-serif";
          ctx.textAlign = "center";
          ctx.fillText(b, x + 56, y + 53);
        }
      }

      // Unit Type (bottom-left) & Lv (bottom-center) matching Reborn
      ctx.textAlign = "left";
      ctx.font = "bold 12px sans-serif";
      ctx.fillStyle = "#ffffff";
      ctx.strokeText(UNIT_TYPES[uid] || "Lord", x + 8, y + 84);
      ctx.fillText(UNIT_TYPES[uid] || "Lord", x + 8, y + 84);

      ctx.textAlign = "center";
      ctx.font = "bold 15px sans-serif";
      ctx.fillStyle = st.lv >= st.maxLv ? "#ffd466" : "#ffffff";
      const lvText = st.lv >= st.maxLv ? "Lv.MAX" : "Lv." + st.lv;
      ctx.strokeText(lvText, x + 56, y + 100);
      ctx.fillText(lvText, x + 56, y + 100);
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

  // 2-1-2 Diamond formation matching Reborn Manage Squad (Back-L, Back-R, Center Leader, Front-L, Front-R)
  const SQUAD_POSITIONS = [
    { x: 165, y: 404 },
    { x: 475, y: 404 },
    { x: 320, y: 556 },
    { x: 165, y: 708 },
    { x: 475, y: 708 },
  ];

  function drawManageSquad(ctx, state) {
    drawSubHeader(ctx, state, "Manage Squad");

    // Top-right Change Leader & Change Position buttons
    drawBlueMarbleButton(ctx, state, 424, 192, 100, 66, false);
    drawBlueMarbleButton(ctx, state, 530, 192, 100, 66, false);
    ctx.save();
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.font = "bold 14px sans-serif";
    ctx.strokeText("Change", 474, 215); ctx.fillText("Change", 474, 215);
    ctx.strokeText("Leader", 474, 235); ctx.fillText("Leader", 474, 235);
    ctx.strokeText("Swap", 580, 215);   ctx.fillText("Swap", 580, 215);
    ctx.strokeText("Slot", 580, 235);   ctx.fillText("Slot", 580, 235);

    // Authentic COST plate (plate_total_cost.png)
    if (state.images.costPlate) {
      ctx.drawImage(state.images.costPlate, 222, 268, 196, 44);
    }
    ctx.font = "bold 18px sans-serif";
    ctx.fillStyle = "#ffe08a";
    ctx.strokeText("25 / 50", 354, 290);
    ctx.fillText("25 / 50", 354, 290);
    ctx.restore();

    // Draw 5 units on authentic circular magic pedestals (unit_table.png)
    state.squad.forEach((u, idx) => {
      const pos = SQUAD_POSITIONS[idx];
      const st = computeStats(state, u.id);

      if (state.images.unitTable) {
        ctx.drawImage(state.images.unitTable, pos.x - 97, pos.y - 34, 194, 104);
      }

      // Live .cgs sprite standing on pedestal
      const seq = u.anims[u.currentAnim];
      if (seq && seq.length > 0 && u.cgg && u.sheet) {
        const step = seq[u.stepIdx];
        const frame = u.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          global.BFCgsEngine.drawCggFrame(ctx, u.sheet, frame, pos.x + step.offsetX * 1.4, pos.y + 12 + step.offsetY * 1.4, 1.4);
          ctx.restore();
        }
      }

      if (u.isLeader && state.images.leaderIcon) {
        ctx.drawImage(state.images.leaderIcon, pos.x - 48, pos.y + 18, 96, 16);
      }

      // Dark stat bar directly under pedestal matching Reborn
      const bx = pos.x - 134, by = pos.y + 38, bw = 268, bh = 52;
      ctx.save();
      ctx.fillStyle = "rgba(16, 18, 26, 0.88)";
      ctx.fillRect(bx, by, bw, bh);
      ctx.strokeStyle = state.unitView.selectedSlot === idx ? "#ffd466" : "#8c7a52";
      ctx.lineWidth = state.unitView.selectedSlot === idx ? 3 : 1.5;
      ctx.strokeRect(bx, by, bw, bh);

      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, bx - 12, by - 10, 26, 26);
      }

      ctx.textBaseline = "middle";
      ctx.font = "bold 14px sans-serif";
      ctx.fillStyle = "#ffe08a";
      ctx.textAlign = "left";
      ctx.fillText("Lv." + st.lv, bx + 20, by + 15);
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "right";
      ctx.fillText("HP " + st.hp, bx + bw - 12, by + 15);

      ctx.font = "bold 12px sans-serif";
      ctx.fillStyle = "#dde3f0";
      ctx.textAlign = "center";
      ctx.fillText("ATK " + st.atk + "   DEF " + st.def + "   REC " + st.rec, bx + bw / 2, by + 37);
      ctx.restore();
    });

    // Left / right arrows to switch Squads 1-3
    if (state.images.arrowL) ctx.drawImage(state.images.arrowL, 8, 520, 38, 76);
    if (state.images.arrowR) ctx.drawImage(state.images.arrowR, WIDTH - 46, 520, 38, 76);

    // Squad dots + Squad pill
    ctx.save();
    for (let i = 0; i < 3; i++) {
      ctx.beginPath();
      ctx.arc(WIDTH / 2 + (i - 1) * 26, 822, i === state.save.squadIndex ? 6 : 4, 0, Math.PI * 2);
      ctx.fillStyle = i === state.save.squadIndex ? "#ffffff" : "rgba(255,255,255,0.35)";
      ctx.fill();
    }
    ctx.fillStyle = "rgba(18, 22, 34, 0.9)";
    ctx.fillRect(WIDTH - 134, 804, 122, 36);
    ctx.strokeStyle = "#b8964c";
    ctx.strokeRect(WIDTH - 134, 804, 122, 36);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 16px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("Squad " + (state.save.squadIndex + 1), WIDTH - 73, 822);

    // Authentic Leader Skill bar above ticker
    const leader = state.squad[2];
    const lsSt = leader ? computeStats(state, leader.id) : computeStats(state, "10011");
    ctx.fillStyle = "rgba(10, 12, 18, 0.92)";
    ctx.fillRect(0, 846, WIDTH, 118);
    ctx.strokeStyle = "#8c7a52";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, 846); ctx.lineTo(WIDTH, 846); ctx.stroke();

    ctx.fillStyle = "#c62828";
    ctx.fillRect(10, 854, 146, 28);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 16px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("Leader Skill", 83, 868);

    ctx.textAlign = "left";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 17px sans-serif";
    const parts = lsSt.ls.split(":");
    ctx.fillText(parts[0] || "Leader Skill", 170, 868);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 16px sans-serif";
    ctx.fillText((parts[1] || lsSt.ls).trim(), 16, 906);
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
    const cols = 5, cellW = 122, cellH = 126, startX = 18, startY = 278;
    for (let idx = 0; idx < UNIT_IDS.length; idx++) {
      const col = idx % cols, row = Math.floor(idx / cols);
      const bx = startX + col * cellW, by = startY + row * cellH;
      if (x >= bx && x <= bx + 112 && y >= by && y <= by + 112) return UNIT_IDS[idx];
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
      // Left / right arrows switch Squads 1-3
      if (y >= 500 && y <= 620 && (x <= 60 || x >= WIDTH - 60)) {
        state.save.squadIndex = (state.save.squadIndex + (x <= 60 ? 2 : 1)) % 3;
        helpers.persistSave();
        helpers.rebuildSquad();
        helpers.setTicker("Squad " + (state.save.squadIndex + 1));
        return true;
      }
      // Change Leader button -> select center slot (2)
      if (x >= 424 && x <= 524 && y >= 192 && y <= 258) {
        state.unitView.selectedSlot = 2;
        helpers.setTicker("Tap any pedestal to set as LEADER");
        return true;
      }
      // Tap any of the 5 pedestals -> swap with selectedSlot
      for (let i = 0; i < SQUAD_POSITIONS.length; i++) {
        const p = SQUAD_POSITIONS[i];
        if (Math.abs(x - p.x) <= 120 && Math.abs(y - (p.y + 20)) <= 70) {
          if (state.unitView.selectedSlot !== i) {
            const targetUid = state.squad[i].id;
            helpers.assignSquadSlot(state.unitView.selectedSlot, targetUid);
          }
          state.unitView.selectedSlot = i;
          return true;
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
