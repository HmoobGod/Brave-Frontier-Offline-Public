/* Brave Frontier Unbound — Authentic Summon Gate, Town, Shop, and Arena Screens */
(function (global) {
  "use strict";

  const WIDTH = 640;
  const HEIGHT = 1136;

  const UNIT_IDS = ["10011", "20011", "30011", "40011", "50011"];
  const UNIT_TYPES = ["Lord", "Anima", "Breaker", "Guardian", "Oracle"];
  const ARENA_RANKS = [
    { name: "Novice", minAbp: 0 },
    { name: "Brawler", minAbp: 500 },
    { name: "Fighter", minAbp: 1500 },
    { name: "Warrior", minAbp: 3000 },
    { name: "Gladiator", minAbp: 5000 },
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

  /* ======================== 1. SUMMON GATE ======================== */
  function drawSummon(ctx, state) {
    if (state.images.gachaBg) ctx.drawImage(state.images.gachaBg, 0, 148, WIDTH, HEIGHT - 262);
    else if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);

    drawTitleBar(ctx, state, "Summon Gate");

    const sm = state.modes.summon;
    if (sm.result) {
      const u = state.unitAssets[sm.result.uid];
      ctx.save();
      ctx.fillStyle = "rgba(8, 12, 24, 0.88)";
      ctx.fillRect(0, 266, WIDTH, 710);

      if (u && u.full) {
        const sc = Math.min(500 / u.full.naturalWidth, 380 / u.full.naturalHeight, 1);
        const w = u.full.naturalWidth * sc;
        const h = u.full.naturalHeight * sc;
        ctx.drawImage(u.full, (WIDTH - w) / 2, 286 + (380 - h) / 2, w, h);
      }

      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.strokeStyle = "#000000";
      ctx.lineWidth = 4;
      ctx.fillStyle = "#ffd466";
      ctx.font = "bold 26px sans-serif";
      ctx.strokeText(u ? u.name : "Unit", WIDTH / 2, 706);
      ctx.fillText(u ? u.name : "Unit", WIDTH / 2, 706);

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

    // Gate door visual
    if (state.images.gachaDoor) {
      ctx.drawImage(state.images.gachaDoor, (WIDTH - 340) / 2, 284, 340, 380);
    }

    // Rare Summon & Honor Summon buttons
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
    { id: "mountain", name: "Mountain",  x: 42,  y: 300, w: 266, h: 112, reward: "karma", amount: 500 },
    { id: "river",    name: "River",     x: 332, y: 300, w: 266, h: 112, reward: "zel",   amount: 1000 },
    { id: "forest",   name: "Forest",    x: 42,  y: 432, w: 266, h: 112, reward: "karma", amount: 500 },
    { id: "field",    name: "Field",     x: 332, y: 432, w: 266, h: 112, reward: "zel",   amount: 1000 },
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
    ctx.restore();
  }

  /* ======================== 3. SHOP ======================== */
  const SHOP_ITEMS = [
    { id: "unit_cap",  name: "Expand Unit Capacity (+5)", cost: 1, type: "gems" },
    { id: "item_cap",  name: "Expand Item Capacity (+5)", cost: 1, type: "gems" },
    { id: "refill_orb", name: "Restore Arena Orbs (3/3)", cost: 1, type: "gems" },
    { id: "zel_pack",  name: "Exchange Karma -> +10,000 Zel", cost: 2000, type: "karma" },
  ];

  function drawShop(ctx, state) {
    if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);
    drawTitleBar(ctx, state, "Shop");

    ctx.save();
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;

    SHOP_ITEMS.forEach((item, idx) => {
      const sy = 296 + idx * 124;
      if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, 36, sy, WIDTH - 72, 106);
      ctx.textAlign = "left";
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 20px sans-serif";
      ctx.strokeText(item.name, 64, sy + 36);
      ctx.fillText(item.name, 64, sy + 36);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 16px sans-serif";
      const costText = "Cost: " + item.cost.toLocaleString() + " " + (item.type === "gems" ? "Gem" : "Karma");
      ctx.strokeText(costText, 64, sy + 72);
      ctx.fillText(costText, 64, sy + 72);
    });
    ctx.restore();
  }

  /* ======================== 4. ARENA ======================== */
  function getArenaRankName(abp) {
    let rank = ARENA_RANKS[0].name;
    for (const r of ARENA_RANKS) if (abp >= r.minAbp) rank = r.name;
    return rank;
  }

  function drawArena(ctx, state) {
    if (state.images.arenaBg) ctx.drawImage(state.images.arenaBg, 0, 148, WIDTH, HEIGHT - 262);
    else if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);

    drawTitleBar(ctx, state, "Arena");

    const abp = state.save.abp || 0;
    const wins = state.save.arenaWins || 0;

    ctx.save();
    if (state.images.skillFrameBg) ctx.drawImage(state.images.skillFrameBg, 36, 290, WIDTH - 72, 240);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;

    ctx.fillStyle = "#ffd466";
    ctx.font = "bold 28px sans-serif";
    ctx.strokeText("Rank: " + getArenaRankName(abp), WIDTH / 2, 344);
    ctx.fillText("Rank: " + getArenaRankName(abp), WIDTH / 2, 344);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 20px sans-serif";
    ctx.strokeText("ABP: " + abp.toLocaleString() + "   •   Wins: " + wins, WIDTH / 2, 404);
    ctx.fillText("ABP: " + abp.toLocaleString() + "   •   Wins: " + wins, WIDTH / 2, 404);

    ctx.fillStyle = "#8ce8ff";
    ctx.font = "bold 18px sans-serif";
    ctx.fillText("Arena Orbs: " + state.save.arenaOrbs + " / 3", WIDTH / 2, 456);

    if (state.images.redBtn1) ctx.drawImage(state.images.redBtn1, 60, 580, WIDTH - 120, 110);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 26px sans-serif";
    ctx.strokeText("BATTLE OPPONENT", WIDTH / 2, 635);
    ctx.fillText("BATTLE OPPONENT", WIDTH / 2, 635);

    if (state.modes.arenaMsg) {
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 20px sans-serif";
      ctx.strokeText(state.modes.arenaMsg, WIDTH / 2, 740);
      ctx.fillText(state.modes.arenaMsg, WIDTH / 2, 740);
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
    // Back button (4..98, 186..262) -> Home
    if (x >= 4 && x <= 98 && y >= 186 && y <= 262) {
      state.modes.summon.result = null;
      state.activeTab = "Home";
      helpers.setTicker("Home Screen — Brave Frontier Unbound");
      return true;
    }

    if (state.activeTab === "Summon") {
      const sm = state.modes.summon;
      if (sm.result) {
        if (y >= 780 && y <= 900) sm.result = null;
        return true;
      }
      if (x >= 40 && x <= WIDTH - 40 && y >= 704 && y <= 800) {
        if (state.save.gems >= 5) {
          state.save.gems -= 5;
          const uid = UNIT_IDS[Math.floor(Math.random() * UNIT_IDS.length)];
          const type = UNIT_TYPES[Math.floor(Math.random() * UNIT_TYPES.length)];
          sm.result = { uid, type, gate: "Rare Summon" };
          helpers.persistSave();
          helpers.setTicker("Rare Summon: " + state.unitAssets[uid].name + " (" + type + ")!");
        } else {
          helpers.setTicker("Not enough Gems (need 5 Gems)");
        }
        return true;
      }
      if (x >= 40 && x <= WIDTH - 40 && y >= 820 && y <= 916) {
        const uid = UNIT_IDS[Math.floor(Math.random() * UNIT_IDS.length)];
        const type = UNIT_TYPES[Math.floor(Math.random() * UNIT_TYPES.length)];
        sm.result = { uid, type, gate: "Honor Summon" };
        helpers.setTicker("Honor Summon: " + state.unitAssets[uid].name + " (" + type + ")!");
        return true;
      }
      return false;
    }

    if (state.activeTab === "Town") {
      if (!state.save.townLv) state.save.townLv = { synth: 1, sphere: 1 };
      for (const n of TOWN_NODES) {
        if (x >= n.x && x <= n.x + n.w && y >= n.y && y <= n.y + n.h) {
          if (n.upgrade) {
            if (state.save.karma >= 1000) {
              state.save.karma -= 1000;
              state.save.townLv[n.id] = (state.save.townLv[n.id] || 1) + 1;
              helpers.persistSave();
              helpers.setTicker(n.name + " upgraded to Lv." + state.save.townLv[n.id] + "!");
            } else {
              helpers.setTicker("Need 1,000 Karma to upgrade " + n.name);
            }
          } else {
            state.save[n.reward] += n.amount;
            helpers.persistSave();
            helpers.setTicker("Harvested " + n.name + ": +" + n.amount + " " + (n.reward === "zel" ? "Zel" : "Karma"));
          }
          return true;
        }
      }
      return false;
    }

    if (state.activeTab === "Shop") {
      for (let idx = 0; idx < SHOP_ITEMS.length; idx++) {
        const item = SHOP_ITEMS[idx];
        const sy = 296 + idx * 124;
        if (x >= 36 && x <= WIDTH - 36 && y >= sy && y <= sy + 106) {
          if (state.save[item.type] >= item.cost) {
            state.save[item.type] -= item.cost;
            if (item.id === "refill_orb") state.save.arenaOrbs = 3;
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
      if (x >= 60 && x <= WIDTH - 60 && y >= 580 && y <= 690) {
        if (state.save.arenaOrbs > 0) {
          state.save.arenaOrbs -= 1;
          const gain = 150 + Math.floor(Math.random() * 100);
          state.save.abp = (state.save.abp || 0) + gain;
          state.save.arenaWins = (state.save.arenaWins || 0) + 1;
          state.save.arenaRank = getArenaRankName(state.save.abp);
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
