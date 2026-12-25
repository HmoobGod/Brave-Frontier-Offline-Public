/* Brave Frontier Unbound — Polished Summon Gate, Town, Shop, and Arena Screens (Fresh M7) */
(function (global) {
  "use strict";

  const WIDTH = 640;
  const HEIGHT = 1136;

  const UNIT_IDS = ["10011", "20011", "30011", "40011", "50011"];
  const UNIT_TYPES = ["Lord", "Anima", "Breaker", "Guardian", "Oracle"];
  const ARENA_RANKS = [
    { name: "Novice",    minAbp: 0,    nextAbp: 500 },
    { name: "Brawler",   minAbp: 500,  nextAbp: 1500 },
    { name: "Fighter",   minAbp: 1500, nextAbp: 3000 },
    { name: "Warrior",   minAbp: 3000, nextAbp: 5000 },
    { name: "Gladiator", minAbp: 5000, nextAbp: 10000 },
  ];

  function drawTitleBar(ctx, state, title) {
    if (state.images.headerTitleBase) ctx.drawImage(state.images.headerTitleBase, 0, 186, 415, 76);
    if (state.images.headerTitleBtn1) ctx.drawImage(state.images.headerTitleBtn1, 4, 190, 92, 68);
    ctx.save();
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 4;
    ctx.textBaseline = "middle";
    ctx.textAlign = "left";
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 22px sans-serif";
    ctx.strokeText(title, 108, 224);
    ctx.fillText(title, 108, 224);
    ctx.restore();
  }

  /* ======================== 1. SUMMON GATE (DOOR-BREAK) ======================== */
  function drawSummon(ctx, state) {
    if (state.images.gachaBg) ctx.drawImage(state.images.gachaBg, 0, 148, WIDTH, HEIGHT - 262);
    else if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);

    drawTitleBar(ctx, state, "Summon Gate");

    const sm = state.modes.summon;

    // Animated Door-Break flash phase
    if (sm.phase === "breaking") {
      sm.breakTick = (sm.breakTick || 0) + 1;
      const shakeX = Math.sin(sm.breakTick * 1.4) * 10;
      if (state.images.gachaDoor) {
        ctx.drawImage(state.images.gachaDoor, (WIDTH - 360) / 2 + shakeX, 274, 360, 400);
      }
      const alpha = Math.min(1, sm.breakTick / 24);
      ctx.save();
      ctx.fillStyle = "rgba(255, 245, 200, " + alpha.toFixed(2) + ")";
      ctx.fillRect(0, 148, WIDTH, HEIGHT - 262);
      ctx.restore();
      if (sm.breakTick >= 26) {
        sm.phase = "reveal";
        sm.breakTick = 0;
      }
      return;
    }

    // Unit Reveal phase
    if (sm.phase === "reveal" && sm.result) {
      const u = state.unitAssets[sm.result.uid];
      ctx.save();
      ctx.fillStyle = "rgba(8, 12, 24, 0.9)";
      ctx.fillRect(0, 266, WIDTH, 710);

      if (u && u.full) {
        const sc = Math.min(500 / u.full.naturalWidth, 380 / u.full.naturalHeight, 1);
        const w = u.full.naturalWidth * sc;
        const h = u.full.naturalHeight * sc;
        ctx.drawImage(u.full, (WIDTH - w) / 2, 286 + (380 - h) / 2, w, h);
      }

      if (u && state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, u.attrIdx * 26, 0, 26, 26, WIDTH / 2 - 155, 692, 28, 28);
      }

      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.strokeStyle = "#000000";
      ctx.lineWidth = 4;
      ctx.fillStyle = "#ffd466";
      ctx.font = "bold 26px sans-serif";
      ctx.strokeText((u ? u.name : "Unit") + "  ★★", WIDTH / 2 + 12, 706);
      ctx.fillText((u ? u.name : "Unit") + "  ★★", WIDTH / 2 + 12, 706);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 18px sans-serif";
      ctx.fillText("Type: " + sm.result.type + "   •   " + sm.result.gate, WIDTH / 2, 746);

      if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, WIDTH / 2 - 130, 804, 260, 74);
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 22px sans-serif";
      ctx.fillText("CONTINUE", WIDTH / 2, 841);
      ctx.restore();
      return;
    }

    // Idle Gate
    if (state.images.gachaDoor) {
      const pulse = Math.sin(state.tick * 0.06) * 4;
      ctx.drawImage(state.images.gachaDoor, (WIDTH - 340) / 2, 280 + pulse, 340, 380);
    }

    if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, 40, 704, WIDTH - 80, 96);
    if (state.images.redBtn1)  ctx.drawImage(state.images.redBtn1,  40, 820, WIDTH - 80, 96);

    ctx.save();
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 4;
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 24px sans-serif";
    ctx.strokeText("Rare Summon  (5 Gems)", WIDTH / 2, 752);
    ctx.fillText("Rare Summon  (5 Gems)", WIDTH / 2, 752);

    ctx.fillStyle = "#ffffff";
    ctx.strokeText("Honor Summon  (Free)", WIDTH / 2, 868);
    ctx.fillText("Honor Summon  (Free)", WIDTH / 2, 868);
    ctx.restore();
  }

  /* ======================== 2. TOWN / VILLAGE ======================== */
  const TOWN_NODES = [
    { id: "mountain", name: "Mountain",        x: 42,  y: 300, w: 266, h: 112, reward: "karma", amount: 500 },
    { id: "river",    name: "River",           x: 332, y: 300, w: 266, h: 112, reward: "zel",   amount: 1000 },
    { id: "forest",   name: "Forest",          x: 42,  y: 432, w: 266, h: 112, reward: "karma", amount: 500 },
    { id: "field",    name: "Field",           x: 332, y: 432, w: 266, h: 112, reward: "zel",   amount: 1000 },
    { id: "synth",    name: "Synthesis House", x: 42,  y: 590, w: 266, h: 120, upgrade: true },
    { id: "sphere",   name: "Sphere House",    x: 332, y: 590, w: 266, h: 120, upgrade: true },
  ];

  function drawTown(ctx, state) {
    if (state.images.townBg) ctx.drawImage(state.images.townBg, 0, 148, WIDTH, HEIGHT - 262);
    else if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);

    drawTitleBar(ctx, state, "Town");

    const townLv = state.save.townLv || { synth: 1, sphere: 1 };
    ctx.save();
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;

    for (const n of TOWN_NODES) {
      if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, n.x, n.y, n.w, n.h);
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 20px sans-serif";
      ctx.strokeText(n.name, n.x + n.w / 2, n.y + 38);
      ctx.fillText(n.name, n.x + n.w / 2, n.y + 38);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 15px sans-serif";
      const sub = n.upgrade
        ? "Lv." + (townLv[n.id] || 1) + "  •  Upgrade (1,000 Karma)"
        : "Harvest +" + n.amount + " " + (n.reward === "zel" ? "Zel" : "Karma");
      ctx.strokeText(sub, n.x + n.w / 2, n.y + 76);
      ctx.fillText(sub, n.x + n.w / 2, n.y + 76);
    }

    // Floating harvest popups
    const floats = state.modes.townFloats || [];
    for (let i = floats.length - 1; i >= 0; i--) {
      const f = floats[i];
      f.y -= 1.2;
      f.life -= 1;
      ctx.font = "bold 20px sans-serif";
      ctx.fillStyle = f.color;
      ctx.strokeText(f.text, f.x, f.y);
      ctx.fillText(f.text, f.x, f.y);
      if (f.life <= 0) floats.splice(i, 1);
    }
    ctx.restore();
  }

  /* ======================== 3. SHOP (REAL DRIVE BUTTONS) ======================== */
  const SHOP_ITEMS = [
    { id: "unit_cap",   name: "Expand Unit Capacity (+5)",    cost: 1,    type: "gems",  img: "shopFriend" },
    { id: "item_cap",   name: "Expand Item Capacity (+5)",    cost: 1,    type: "gems",  img: "shopBundle" },
    { id: "refill_orb", name: "Restore Arena Orbs (3/3)",     cost: 1,    type: "gems",  img: "shopHel" },
    { id: "zel_pack",   name: "Exchange Karma -> +10,000 Zel", cost: 2000, type: "karma", img: "shopCoin" },
  ];

  function drawShop(ctx, state) {
    if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);
    drawTitleBar(ctx, state, "Shop");

    const unitCap = state.save.unitCap || 50;
    const itemCap = state.save.itemCap || 50;

    ctx.save();
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;

    SHOP_ITEMS.forEach((item, idx) => {
      const sy = 292 + idx * 130;
      if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, 36, sy, WIDTH - 72, 112);
      const icon = state.images[item.img];
      if (icon) ctx.drawImage(icon, 52, sy + 14, 84, 84);

      ctx.textAlign = "left";
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 19px sans-serif";
      ctx.strokeText(item.name, 152, sy + 38);
      ctx.fillText(item.name, 152, sy + 38);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 15px sans-serif";
      let extra = "";
      if (item.id === "unit_cap") extra = "   (Current: " + unitCap + ")";
      else if (item.id === "item_cap") extra = "   (Current: " + itemCap + ")";
      const costText = "Cost: " + item.cost.toLocaleString() + " " + (item.type === "gems" ? "Gem" : "Karma") + extra;
      ctx.strokeText(costText, 152, sy + 74);
      ctx.fillText(costText, 152, sy + 74);
    });
    ctx.restore();
  }

  /* ======================== 4. ARENA (ABP BAR + 5v5 CLASH) ======================== */
  function getArenaRankInfo(abp) {
    let cur = ARENA_RANKS[0];
    for (const r of ARENA_RANKS) if (abp >= r.minAbp) cur = r;
    return cur;
  }

  function drawArena(ctx, state) {
    if (state.images.arenaBg) ctx.drawImage(state.images.arenaBg, 0, 148, WIDTH, HEIGHT - 262);
    else if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);

    drawTitleBar(ctx, state, "Arena");

    const abp = state.save.abp || 0;
    const wins = state.save.arenaWins || 0;
    const rankInfo = getArenaRankInfo(abp);
    const pct = Math.max(0, Math.min(1, (abp - rankInfo.minAbp) / Math.max(1, rankInfo.nextAbp - rankInfo.minAbp)));

    ctx.save();
    if (state.images.skillFrameBg) ctx.drawImage(state.images.skillFrameBg, 36, 282, WIDTH - 72, 236);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;

    ctx.fillStyle = "#ffd466";
    ctx.font = "bold 28px sans-serif";
    ctx.strokeText("Rank: " + rankInfo.name, WIDTH / 2, 326);
    ctx.fillText("Rank: " + rankInfo.name, WIDTH / 2, 326);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 19px sans-serif";
    ctx.strokeText("ABP: " + abp.toLocaleString() + " / " + rankInfo.nextAbp.toLocaleString() + "   •   Wins: " + wins, WIDTH / 2, 370);
    ctx.fillText("ABP: " + abp.toLocaleString() + " / " + rankInfo.nextAbp.toLocaleString() + "   •   Wins: " + wins, WIDTH / 2, 370);

    // Authentic Drive ABP Progress Bar (arena_bar_frame.png + arena_bar.png)
    const barX = 110, barY = 404, barW = 420, barH = 26;
    if (state.images.arenaBar && pct > 0) {
      ctx.drawImage(state.images.arenaBar, barX + 4, barY + 4, Math.round((barW - 8) * pct), barH - 8);
    }
    if (state.images.arenaBarFrame) {
      ctx.drawImage(state.images.arenaBarFrame, barX, barY, barW, barH);
    }

    ctx.fillStyle = "#8ce8ff";
    ctx.font = "bold 17px sans-serif";
    ctx.fillText("Arena Orbs: " + state.save.arenaOrbs + " / 3", WIDTH / 2, 468);

    // Authentic Ranking & Record Drive buttons
    if (state.images.arenaBtnRank) ctx.drawImage(state.images.arenaBtnRank, 64, 540, 240, 74);
    if (state.images.arenaBtnRec)  ctx.drawImage(state.images.arenaBtnRec, 336, 540, 240, 74);

    // Battle Opponent button
    if (state.images.redBtn1) ctx.drawImage(state.images.redBtn1, 60, 644, WIDTH - 120, 106);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 26px sans-serif";
    ctx.strokeText("BATTLE OPPONENT", WIDTH / 2, 697);
    ctx.fillText("BATTLE OPPONENT", WIDTH / 2, 697);

    if (state.modes.arenaMsg) {
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 20px sans-serif";
      ctx.strokeText(state.modes.arenaMsg, WIDTH / 2, 796);
      ctx.fillText(state.modes.arenaMsg, WIDTH / 2, 796);
    }
    ctx.restore();
  }

  function render(ctx, state) {
    if (state.activeTab === "Summon") drawSummon(ctx, state);
    else if (state.activeTab === "Town") drawTown(ctx, state);
    else if (state.activeTab === "Shop") drawShop(ctx, state);
    else if (state.activeTab === "Arena") drawArena(ctx, state);
  }

  function handleTap(x, y, state, helpers) {
    if (x >= 4 && x <= 98 && y >= 186 && y <= 262) {
      state.modes.summon.phase = "idle";
      state.modes.summon.result = null;
      state.activeTab = "Home";
      helpers.setTicker("Home Screen — Brave Frontier Unbound");
      return true;
    }

    if (state.activeTab === "Summon") {
      const sm = state.modes.summon;
      if (sm.phase === "breaking") return true;
      if (sm.phase === "reveal") {
        if (y >= 780 && y <= 900) {
          sm.phase = "idle";
          sm.result = null;
        }
        return true;
      }
      if (x >= 40 && x <= WIDTH - 40 && y >= 704 && y <= 800) {
        if (state.save.gems >= 5) {
          state.save.gems -= 5;
          const uid = UNIT_IDS[Math.floor(Math.random() * UNIT_IDS.length)];
          const type = UNIT_TYPES[Math.floor(Math.random() * UNIT_TYPES.length)];
          sm.result = { uid, type, gate: "Rare Summon" };
          sm.phase = "breaking";
          sm.breakTick = 0;
          helpers.persistSave();
          helpers.setTicker("Rare Summon Gate Opening...");
        } else {
          helpers.setTicker("Not enough Gems (need 5 Gems)");
        }
        return true;
      }
      if (x >= 40 && x <= WIDTH - 40 && y >= 820 && y <= 916) {
        const uid = UNIT_IDS[Math.floor(Math.random() * UNIT_IDS.length)];
        const type = UNIT_TYPES[Math.floor(Math.random() * UNIT_TYPES.length)];
        sm.result = { uid, type, gate: "Honor Summon" };
        sm.phase = "breaking";
        sm.breakTick = 0;
        helpers.setTicker("Honor Summon Gate Opening...");
        return true;
      }
      return false;
    }

    if (state.activeTab === "Town") {
      if (!state.save.townLv) state.save.townLv = { synth: 1, sphere: 1 };
      if (!state.modes.townFloats) state.modes.townFloats = [];
      for (const n of TOWN_NODES) {
        if (x >= n.x && x <= n.x + n.w && y >= n.y && y <= n.y + n.h) {
          if (n.upgrade) {
            if (state.save.karma >= 1000) {
              state.save.karma -= 1000;
              state.save.townLv[n.id] = (state.save.townLv[n.id] || 1) + 1;
              helpers.persistSave();
              state.modes.townFloats.push({ text: "LV UP!", x: n.x + n.w / 2, y: n.y + 20, color: "#ffd466", life: 45 });
              helpers.setTicker(n.name + " upgraded to Lv." + state.save.townLv[n.id] + "!");
            } else {
              helpers.setTicker("Need 1,000 Karma to upgrade " + n.name);
            }
          } else {
            state.save[n.reward] += n.amount;
            helpers.persistSave();
            const label = "+" + n.amount + " " + (n.reward === "zel" ? "Zel" : "Karma");
            state.modes.townFloats.push({ text: label, x: n.x + n.w / 2, y: n.y + 20, color: n.reward === "zel" ? "#ffe680" : "#8ce8ff", life: 45 });
            helpers.setTicker("Harvested " + n.name + ": " + label);
          }
          return true;
        }
      }
      return false;
    }

    if (state.activeTab === "Shop") {
      for (let idx = 0; idx < SHOP_ITEMS.length; idx++) {
        const item = SHOP_ITEMS[idx];
        const sy = 292 + idx * 130;
        if (x >= 36 && x <= WIDTH - 36 && y >= sy && y <= sy + 112) {
          if (state.save[item.type] >= item.cost) {
            state.save[item.type] -= item.cost;
            if (item.id === "unit_cap") state.save.unitCap = (state.save.unitCap || 50) + 5;
            else if (item.id === "item_cap") state.save.itemCap = (state.save.itemCap || 50) + 5;
            else if (item.id === "refill_orb") state.save.arenaOrbs = 3;
            else if (item.id === "zel_pack") state.save.zel += 10000;
            helpers.persistSave();
            helpers.setTicker("Purchased: " + item.name);
          } else {
            helpers.setTicker("Not enough " + (item.type === "gems" ? "Gems" : "Karma"));
          }
          return true;
        }
      }
      return false;
    }

    if (state.activeTab === "Arena") {
      if (x >= 60 && x <= WIDTH - 60 && y >= 644 && y <= 750) {
        if (state.save.arenaOrbs > 0) {
          state.save.arenaOrbs -= 1;
          const gain = 150 + Math.floor(Math.random() * 100);
          state.save.abp = (state.save.abp || 0) + gain;
          state.save.arenaWins = (state.save.arenaWins || 0) + 1;
          state.save.arenaRank = getArenaRankInfo(state.save.abp).name;
          state.save.zel += 1500;
          helpers.persistSave();
          state.modes.arenaMsg = "VICTORY! +" + gain + " ABP  •  +1,500 Zel";
          helpers.setTicker("Arena Victory! +" + gain + " ABP");
        } else {
          state.modes.arenaMsg = "No Arena Orbs left (Restore in Shop)";
          helpers.setTicker("No Arena Orbs remaining");
        }
        return true;
      }
      return false;
    }

    return false;
  }

  global.BFModesScreen = Object.freeze({ render, handleTap });
})(typeof window !== "undefined" ? window : globalThis);
