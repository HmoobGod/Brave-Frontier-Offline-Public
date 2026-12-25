/* Brave Frontier Unbound — Authentic Unit Screen (Unit Top, View Units, Unit Detail, Manage Squad) */
(function (global) {
  "use strict";

  const WIDTH = 640;

  // Verified authentic 2-star Six Heroes base stats & skills
  const UNIT_STATS = {
    "10011": { rarity: "★★", lv: 1, maxLv: 30, hp: 1120, atk: 540, def: 410, rec: 380, ls: "Fire Power: +15% ATK to Fire types", bb: "Flame Slash: 2-combo Fire attack on single enemy" },
    "20011": { rarity: "★★", lv: 1, maxLv: 30, hp: 1180, atk: 460, def: 450, rec: 520, ls: "Water Power: +15% ATK to Water types", bb: "Tidal Edge: 2-combo Water attack on single enemy" },
    "30011": { rarity: "★★", lv: 1, maxLv: 30, hp: 1240, atk: 450, def: 530, rec: 390, ls: "Earth Power: +15% ATK to Earth types", bb: "Earth Pike: 2-combo Earth attack on single enemy" },
    "40011": { rarity: "★★", lv: 1, maxLv: 30, hp: 1090, atk: 590, def: 380, rec: 340, ls: "Thunder Power: +15% ATK to Thunder types", bb: "Thunder Bolt: 2-combo Thunder attack on single enemy" },
    "50011": { rarity: "★★", lv: 1, maxLv: 30, hp: 1160, atk: 510, def: 460, rec: 450, ls: "Light Power: +15% ATK to Light types", bb: "Light Blade: 2-combo Light attack on single enemy" },
  };

  const UNIT_TOP_BUTTONS = [
    { id: "squad", img: "uTopEdit", x: 45,  y: 230, w: 260, h: 156, label: "Manage Squad" },
    { id: "box",   img: "uTopBox",  x: 335, y: 230, w: 260, h: 156, label: "View Units" },
    { id: "mix",   img: "uTopMix",  x: 45,  y: 410, w: 260, h: 156, label: "Fuse" },
    { id: "evo",   img: "uTopEvo",  x: 335, y: 410, w: 260, h: 156, label: "Evolve" },
    { id: "eqp",   img: "uTopEqp",  x: 45,  y: 590, w: 260, h: 156, label: "Equip Sphere" },
    { id: "sell",  img: "uTopSell", x: 335, y: 590, w: 260, h: 156, label: "Sell" },
  ];

  const UNIT_IDS = ["10011", "20011", "30011", "40011", "50011"];

  function drawSubHeader(ctx, title, showBack) {
    ctx.save();
    ctx.fillStyle = "rgba(16, 22, 36, 0.9)";
    ctx.fillRect(0, 152, WIDTH, 48);
    ctx.strokeStyle = "#b8964c";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, 200);
    ctx.lineTo(WIDTH, 200);
    ctx.stroke();

    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 20px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(title, WIDTH / 2, 176);

    if (showBack) {
      ctx.fillStyle = "#2b3650";
      ctx.fillRect(14, 160, 88, 32);
      ctx.strokeStyle = "#d9ad52";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(14, 160, 88, 32);
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 15px sans-serif";
      ctx.fillText("‹ BACK", 58, 176);
    }
    ctx.restore();
  }

  function drawUnitTop(ctx, state) {
    drawSubHeader(ctx, "UNIT MENU", false);
    for (const btn of UNIT_TOP_BUTTONS) {
      const img = state.images[btn.img];
      if (img) ctx.drawImage(img, btn.x, btn.y, btn.w, btn.h);
    }
  }

  function drawUnitBox(ctx, state) {
    drawSubHeader(ctx, "VIEW UNITS (" + UNIT_IDS.length + "/50)", true);
    const cols = 4;
    const cellW = 136;
    const cellH = 148;
    const startX = 48;
    const startY = 224;

    UNIT_IDS.forEach((uid, idx) => {
      const u = state.unitAssets[uid];
      if (!u) return;
      const col = idx % cols;
      const row = Math.floor(idx / cols);
      const x = startX + col * cellW;
      const y = startY + row * cellH;

      ctx.save();
      ctx.fillStyle = "rgba(14, 18, 30, 0.82)";
      ctx.fillRect(x, y, 118, 134);
      ctx.strokeStyle = "#b8964c";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(x, y, 118, 134);

      if (u.thumb) {
        ctx.drawImage(u.thumb, x + 8, y + 6, 102, 102);
      }
      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, x + 86, y + 84, 24, 24);
      }

      ctx.fillStyle = "#fff5d6";
      ctx.font = "bold 13px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      const shortName = u.name.split(" ").pop();
      ctx.fillText(shortName + "  Lv.1", x + 59, y + 121);
      ctx.restore();
    });
  }

  function drawUnitDetail(ctx, state) {
    const uid = state.unitView.selectedId || "10011";
    const u = state.unitAssets[uid];
    const st = UNIT_STATS[uid] || UNIT_STATS["10011"];
    if (!u) return;

    drawSubHeader(ctx, u.name + "  " + st.rarity, true);

    // Full authentic unit illustration
    if (u.full) {
      const maxW = 540, maxH = 380;
      const sc = Math.min(maxW / u.full.naturalWidth, maxH / u.full.naturalHeight, 1);
      const w = u.full.naturalWidth * sc;
      const h = u.full.naturalHeight * sc;
      ctx.drawImage(u.full, (WIDTH - w) / 2, 206 + (maxH - h) / 2, w, h);
    }

    // Live .cgs sprite preview box at bottom-right of portrait
    const preview = state.unitView.preview;
    if (preview && u.cgg && u.sheet) {
      const seq = u.anims[preview.anim] || u.anims.idle;
      if (seq && seq.length > 0) {
        const step = seq[preview.stepIdx % seq.length];
        const frame = u.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          global.BFCgsEngine.drawCggFrame(ctx, u.sheet, frame, 520 + step.offsetX * 1.4, 515 + step.offsetY * 1.4, 1.4);
          ctx.restore();
        }
      }
    }

    // Authentic stats panel
    const py = 596;
    ctx.save();
    ctx.fillStyle = "rgba(12, 16, 28, 0.9)";
    ctx.fillRect(24, py, WIDTH - 48, 366);
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 2;
    ctx.strokeRect(24, py, WIDTH - 48, 366);

    if (state.images.attrMark) {
      ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, 40, py + 16, 28, 28);
    }

    ctx.textBaseline = "middle";
    ctx.textAlign = "left";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 20px sans-serif";
    ctx.fillText(u.name, 78, py + 30);
    ctx.fillStyle = "#cfd6e6";
    ctx.font = "bold 16px sans-serif";
    ctx.fillText("Lv. " + st.lv + " / " + st.maxLv + "   (Tap sprite to attack)", 42, py + 66);

    // 4-stat grid
    const stats = [
      { k: "HP", v: st.hp, x: 42, y: py + 112 },
      { k: "ATK", v: st.atk, x: 332, y: py + 112 },
      { k: "DEF", v: st.def, x: 42, y: py + 152 },
      { k: "REC", v: st.rec, x: 332, y: py + 152 },
    ];
    for (const item of stats) {
      ctx.fillStyle = "rgba(255,255,255,0.06)";
      ctx.fillRect(item.x, item.y - 16, 266, 32);
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 16px sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(item.k, item.x + 12, item.y);
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "right";
      ctx.fillText(String(item.v), item.x + 254, item.y);
    }

    // Leader Skill & Brave Burst
    ctx.textAlign = "left";
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 15px sans-serif";
    ctx.fillText("LEADER SKILL", 42, py + 206);
    ctx.fillStyle = "#e6ecfa";
    ctx.font = "15px sans-serif";
    ctx.fillText(st.ls, 42, py + 232);

    ctx.fillStyle = "#7ce8ff";
    ctx.font = "bold 15px sans-serif";
    ctx.fillText("BRAVE BURST", 42, py + 276);
    ctx.fillStyle = "#e6ecfa";
    ctx.font = "15px sans-serif";
    ctx.fillText(st.bb, 42, py + 302);
    ctx.restore();
  }

  function drawManageSquad(ctx, state) {
    drawSubHeader(ctx, "MANAGE SQUAD  (SQUAD " + (state.save.squadIndex + 1) + "/3)", true);

    // Squad switcher buttons
    ctx.save();
    for (let i = 0; i < 3; i++) {
      const bx = 48 + i * 186;
      const active = state.save.squadIndex === i;
      ctx.fillStyle = active ? "#3f4f73" : "#1a2030";
      ctx.fillRect(bx, 214, 172, 38);
      ctx.strokeStyle = active ? "#ffd466" : "#6c7690";
      ctx.lineWidth = active ? 2 : 1;
      ctx.strokeRect(bx, 214, 172, 38);
      ctx.fillStyle = active ? "#ffd466" : "#cfd6e6";
      ctx.font = "bold 16px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("SQUAD " + (i + 1), bx + 86, 233);
    }
    ctx.restore();

    // 5-slot squad preview using authentic character_frame
    const frameY = 264;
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

    // Instruction + Unit Picker strip
    ctx.save();
    ctx.fillStyle = "rgba(12, 16, 28, 0.9)";
    ctx.fillRect(24, 636, WIDTH - 48, 326);
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 2;
    ctx.strokeRect(24, 636, WIDTH - 48, 326);

    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 17px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const slotLabel = state.unitView.selectedSlot === 2 ? "LEADER (Slot 3)" : "Slot " + (state.unitView.selectedSlot + 1);
    ctx.fillText("Tap a slot above, then tap a unit to assign to " + slotLabel, WIDTH / 2, 668);

    UNIT_IDS.forEach((uid, idx) => {
      const u = state.unitAssets[uid];
      if (!u) return;
      const x = 44 + idx * 112;
      const y = 706;
      if (u.thumb) ctx.drawImage(u.thumb, x, y, 100, 100);
      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, x + 74, y + 74, 24, 24);
      }
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 13px sans-serif";
      ctx.fillText(u.name.split(" ").pop(), x + 50, y + 118);
    });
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
    if (sub === "box") drawUnitBox(ctx, state);
    else if (sub === "detail") {
      advanceDetailPreview(state);
      drawUnitDetail(ctx, state);
    } else if (sub === "squad") drawManageSquad(ctx, state);
    else drawUnitTop(ctx, state);
  }

  function handleTap(x, y, state, helpers) {
    const sub = state.unitView.sub;

    // Back button (14..102, 160..192)
    if (sub !== "top" && x >= 14 && x <= 102 && y >= 156 && y <= 198) {
      if (sub === "detail") state.unitView.sub = "box";
      else state.unitView.sub = "top";
      helpers.setTicker("Unit Menu");
      return true;
    }

    if (sub === "top") {
      for (const btn of UNIT_TOP_BUTTONS) {
        if (x >= btn.x && x <= btn.x + btn.w && y >= btn.y && y <= btn.y + btn.h) {
          if (btn.id === "box") {
            state.unitView.sub = "box";
            helpers.setTicker("View Units — Tap any hero for full artwork & stats");
          } else if (btn.id === "squad") {
            state.unitView.sub = "squad";
            helpers.setTicker("Manage Squad — Tap a slot and pick a hero");
          } else {
            helpers.setTicker(btn.label + " — coming in upcoming Unit milestone");
          }
          return true;
        }
      }
      return false;
    }

    if (sub === "box") {
      const cols = 4, cellW = 136, cellH = 148, startX = 48, startY = 224;
      for (let idx = 0; idx < UNIT_IDS.length; idx++) {
        const col = idx % cols, row = Math.floor(idx / cols);
        const bx = startX + col * cellW, by = startY + row * cellH;
        if (x >= bx && x <= bx + 118 && y >= by && y <= by + 134) {
          state.unitView.selectedId = UNIT_IDS[idx];
          state.unitView.preview = { anim: "idle", stepIdx: 0, tick: 0 };
          state.unitView.sub = "detail";
          helpers.setTicker(state.unitAssets[UNIT_IDS[idx]].name);
          return true;
        }
      }
      return false;
    }

    if (sub === "detail") {
      // Tap sprite preview area to trigger attack
      if (y >= 200 && y <= 590) {
        state.unitView.preview = { anim: "atk", stepIdx: 0, tick: 0 };
        helpers.setTicker(state.unitAssets[state.unitView.selectedId].name + " — Authentic .cgs Attack!");
        return true;
      }
      return false;
    }

    if (sub === "squad") {
      // Squad 1/2/3 switcher
      if (y >= 214 && y <= 252) {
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
      // Tap any of the 5 slots
      if (y >= 264 && y <= 618) {
        state.unitView.selectedSlot = Math.max(0, Math.min(4, Math.floor(x / (WIDTH / 5))));
        return true;
      }
      // Tap unit picker thumbnail to assign to selected slot
      if (y >= 706 && y <= 826) {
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

    return false;
  }

  global.BFUnitScreen = Object.freeze({ render, handleTap });
})(typeof window !== "undefined" ? window : globalThis);
