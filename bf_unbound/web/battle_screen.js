/* Brave Frontier Unbound — Authentic Mistral Quest Map & 640x1136 Turn-Based Battle Engine */
(function (global) {
  "use strict";

  const WIDTH = 640;
  const HEIGHT = 1136;

  const MISTRAL_QUESTS = [
    {
      id: "mistral_1",
      name: "Start of Adventure",
      area: "Adventurer's Prairie",
      zel: 2500,
      karma: 1200,
      exp: 35,
      waves: [
        [{ uid: "30011", name: "Earth Lance", hp: 900, atk: 140 }],
        [{ uid: "20011", name: "Ice Selena", hp: 1050, atk: 155 }, { uid: "30011", name: "Earth Lance", hp: 950, atk: 145 }],
        [{ uid: "10011", name: "Fire Knight Vargas", hp: 1850, atk: 210, isBoss: true }],
      ],
    },
    {
      id: "mistral_2",
      name: "Forest of Beasts",
      area: "Adventurer's Prairie",
      zel: 4000,
      karma: 2000,
      exp: 50,
      waves: [
        [{ uid: "40011", name: "Thunder Eze", hp: 1100, atk: 180 }, { uid: "20011", name: "Ice Selena", hp: 1100, atk: 165 }],
        [{ uid: "50011", name: "Light Atro", hp: 1250, atk: 185 }, { uid: "30011", name: "Earth Lance", hp: 1250, atk: 175 }],
        [{ uid: "30011", name: "Earth Lance", hp: 2400, atk: 240, isBoss: true }],
      ],
    },
    {
      id: "mistral_3",
      name: "The Wielder of the Fire",
      area: "Adventurer's Prairie",
      zel: 6500,
      karma: 3200,
      exp: 75,
      waves: [
        [{ uid: "10011", name: "Fire Knight Vargas", hp: 1400, atk: 210 }, { uid: "40011", name: "Thunder Eze", hp: 1350, atk: 220 }],
        [{ uid: "20011", name: "Ice Selena", hp: 1500, atk: 205 }, { uid: "50011", name: "Light Atro", hp: 1500, atk: 215 }],
        [{ uid: "10011", name: "Fire Knight Vargas", hp: 2200, atk: 260, isBoss: true }, { uid: "50011", name: "Light Atro", hp: 2000, atk: 240, isBoss: true }],
      ],
    },
  ];

  // Player 5-unit formation on right side (facing left)
  const PLAYER_POS = [
    { x: 470, y: 370 },
    { x: 560, y: 410 },
    { x: 455, y: 475 },
    { x: 555, y: 525 },
    { x: 475, y: 585 },
  ];

  // Enemy formation on left side (mirrored facing right)
  const ENEMY_POS = [
    { x: 175, y: 470 },
    { x: 115, y: 385 },
    { x: 125, y: 560 },
  ];

  // 2x3 bottom command tiles (y = 656..1016)
  const CMD_TILES = [
    { x: 16,  y: 660, w: 300, h: 112 },
    { x: 324, y: 660, w: 300, h: 112 },
    { x: 16,  y: 780, w: 300, h: 112 },
    { x: 324, y: 780, w: 300, h: 112 },
    { x: 16,  y: 900, w: 300, h: 112 },
  ];

  function createBattleState(state, quest) {
    const progMap = state.save.unitProgress || {};
    const heroes = state.squad.map((u, idx) => {
      const p = progMap[u.id] || { lv: 1, rarity: 2, sphere: "none" };
      const mult = (1 + (p.lv - 1) * 0.025 + (p.rarity - 2) * 0.25);
      const maxHp = Math.round(1150 * mult);
      const atk = Math.round(520 * mult);
      return {
        uid: u.id,
        name: u.name,
        attrIdx: u.attrIdx,
        sheet: u.sheet,
        thumb: state.unitAssets[u.id].thumb,
        cgg: u.cgg,
        anims: u.anims,
        maxHp,
        hp: maxHp,
        atk,
        bb: 50,
        acted: false,
        anim: "idle",
        stepIdx: 0,
        tick: 0,
        pos: PLAYER_POS[idx],
      };
    });

    const b = {
      quest,
      waveIdx: 0,
      phase: "player", // player | enemy | victory | defeat
      heroes,
      enemies: [],
      targetIdx: 0,
      lastHitTime: 0,
      sparkCount: 0,
      floats: [],
      bbBanner: null,
      autoBattle: false,
      autoTick: 0,
      enemyTurnTick: 0,
      rewardsGranted: false,
    };
    spawnWave(b, state, 0);
    return b;
  }

  function spawnWave(b, state, waveIdx) {
    b.waveIdx = waveIdx;
    b.phase = "player";
    b.targetIdx = 0;
    const waveDef = b.quest.waves[waveIdx];
    b.enemies = waveDef.map((e, idx) => {
      const asset = state.unitAssets[e.uid] || state.unitAssets["10011"];
      return {
        uid: e.uid,
        name: e.name,
        isBoss: Boolean(e.isBoss),
        attrIdx: asset.attrIdx,
        sheet: asset.sheet,
        cgg: asset.cgg,
        anims: asset.anims,
        maxHp: e.hp,
        hp: e.hp,
        atk: e.atk,
        anim: "idle",
        stepIdx: 0,
        tick: 0,
        pos: ENEMY_POS[idx % ENEMY_POS.length],
      };
    });
    for (const h of b.heroes) h.acted = false;
  }

  function addFloat(b, text, x, y, color) {
    b.floats.push({ text, x, y, color: color || "#ffffff", life: 45 });
  }

  function triggerHeroAction(b, heroIdx, isBB) {
    if (b.phase !== "player") return;
    const h = b.heroes[heroIdx];
    if (!h || h.hp <= 0 || h.acted) return;

    const livingEnemies = b.enemies.filter((e) => e.hp > 0);
    if (livingEnemies.length === 0) return;

    h.acted = true;
    h.anim = "atk";
    h.stepIdx = 0;
    h.tick = 0;

    const now = Date.now();
    const isSpark = (now - b.lastHitTime) < 260;
    b.lastHitTime = now;
    if (isSpark) b.sparkCount += 1;

    const useBB = isBB && h.bb >= 100;
    if (useBB) {
      h.bb = 0;
      b.bbBanner = { text: h.name + " — BRAVE BURST!", life: 60 };
    } else {
      h.bb = Math.min(100, h.bb + 35);
    }

    const targets = useBB ? livingEnemies : [b.enemies[b.targetIdx] && b.enemies[b.targetIdx].hp > 0 ? b.enemies[b.targetIdx] : livingEnemies[0]];
    for (const t of targets) {
      const dmg = Math.round(h.atk * (useBB ? 2.1 : 1.0) * (isSpark ? 1.5 : 1.0) * (0.9 + Math.random() * 0.2));
      t.hp = Math.max(0, t.hp - dmg);
      addFloat(b, String(dmg), t.pos.x + (Math.random() * 30 - 15), t.pos.y - 40, isSpark ? "#ffd466" : "#ffffff");
      if (isSpark) addFloat(b, "SPARK!", t.pos.x, t.pos.y - 72, "#ffeb3b");
    }

    // Check if wave cleared
    if (b.enemies.every((e) => e.hp <= 0)) {
      if (b.waveIdx + 1 < b.quest.waves.length) {
        b.phase = "wave_clear";
        b.enemyTurnTick = 36;
      } else {
        b.phase = "victory";
      }
      return;
    }

    // Check if all living heroes acted -> start enemy turn
    if (b.heroes.every((u) => u.hp <= 0 || u.acted)) {
      b.phase = "enemy";
      b.enemyTurnTick = 28;
    }
  }

  function advanceBattle(b, state, helpers) {
    // Advance hero & enemy .cgs animations
    for (const list of [b.heroes, b.enemies]) {
      for (const u of list) {
        const seq = u.anims[u.anim] || u.anims.idle;
        if (!seq || seq.length === 0) continue;
        const step = seq[u.stepIdx % seq.length];
        u.tick += 1;
        if (u.tick >= Math.max(1, step.ticks || 4)) {
          u.tick = 0;
          u.stepIdx += 1;
          if (u.stepIdx >= seq.length) {
            if (u.anim === "atk") u.anim = "idle";
            u.stepIdx = 0;
          }
        }
      }
    }

    for (let i = b.floats.length - 1; i >= 0; i--) {
      b.floats[i].y -= 1.2;
      b.floats[i].life -= 1;
      if (b.floats[i].life <= 0) b.floats.splice(i, 1);
    }
    if (b.bbBanner) {
      b.bbBanner.life -= 1;
      if (b.bbBanner.life <= 0) b.bbBanner = null;
    }

    if (b.phase === "player" && b.autoBattle) {
      b.autoTick += 1;
      if (b.autoTick >= 12) {
        b.autoTick = 0;
        const nextIdx = b.heroes.findIndex((h) => h.hp > 0 && !h.acted);
        if (nextIdx !== -1) triggerHeroAction(b, nextIdx, b.heroes[nextIdx].bb >= 100);
      }
    } else if (b.phase === "wave_clear") {
      b.enemyTurnTick -= 1;
      if (b.enemyTurnTick <= 0) spawnWave(b, state, b.waveIdx + 1);
    } else if (b.phase === "enemy") {
      b.enemyTurnTick -= 1;
      if (b.enemyTurnTick <= 0) {
        const livingHeroes = b.heroes.filter((h) => h.hp > 0);
        for (const e of b.enemies) {
          if (e.hp <= 0 || livingHeroes.length === 0) continue;
          e.anim = "atk";
          e.stepIdx = 0;
          e.tick = 0;
          const target = livingHeroes[Math.floor(Math.random() * livingHeroes.length)];
          const dmg = Math.round(e.atk * (0.85 + Math.random() * 0.3));
          target.hp = Math.max(0, target.hp - dmg);
          addFloat(b, "-" + dmg, target.pos.x, target.pos.y - 36, "#ff7070");
        }
        if (b.heroes.every((h) => h.hp <= 0)) {
          b.phase = "defeat";
        } else {
          for (const h of b.heroes) h.acted = false;
          b.phase = "player";
        }
      }
    } else if (b.phase === "victory" && !b.rewardsGranted) {
      b.rewardsGranted = true;
      state.save.zel += b.quest.zel;
      state.save.karma += b.quest.karma;
      state.save.exp += b.quest.exp;
      if (state.save.exp >= state.save.maxExp) {
        state.save.exp -= state.save.maxExp;
        state.save.lv += 1;
      }
      helpers.persistSave();
    }
  }

  function drawQuestMap(ctx, state) {
    if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);

    // Authentic left-aligned Back + Mistral title bar
    if (state.images.headerTitleBase) ctx.drawImage(state.images.headerTitleBase, 0, 186, 415, 76);
    if (state.images.headerTitleBtn1) ctx.drawImage(state.images.headerTitleBtn1, 4, 190, 92, 68);
    ctx.save();
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 4;
    ctx.textBaseline = "middle";
    ctx.textAlign = "left";
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 22px sans-serif";
    ctx.strokeText("Mistral — Adventurer's Prairie", 108, 224);
    ctx.fillText("Mistral — Adventurer's Prairie", 108, 224);

    // 3 Authentic Mistral Quest Stages
    MISTRAL_QUESTS.forEach((q, idx) => {
      const qy = 296 + idx * 144;
      if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, 36, qy, WIDTH - 72, 124);
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 22px sans-serif";
      ctx.strokeText(q.name, 68, qy + 38);
      ctx.fillText(q.name, 68, qy + 38);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 16px sans-serif";
      ctx.strokeText("Battles: 3   •   Energy: 0 (∞)   •   Zel +" + q.zel, 68, qy + 78);
      ctx.fillText("Battles: 3   •   Energy: 0 (∞)   •   Zel +" + q.zel, 68, qy + 78);
    });
    ctx.restore();
  }

  function drawBattle(ctx, state, helpers) {
    const b = state.battle;
    advanceBattle(b, state, helpers);

    // Upper Battle Arena (y = 0..640)
    if (state.images.battleBg) {
      ctx.drawImage(state.images.battleBg, 0, 0, WIDTH, 640);
    }

    // Wave indicator bar at top
    ctx.save();
    ctx.fillStyle = "rgba(10, 14, 24, 0.78)";
    ctx.fillRect(0, 0, WIDTH, 48);
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 20px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const waveLabel = "BATTLE " + (b.waveIdx + 1) + " / " + b.quest.waves.length + (b.waveIdx === b.quest.waves.length - 1 ? "  —  BOSS" : "");
    ctx.fillText(waveLabel, WIDTH / 2, 24);
    ctx.restore();

    // Draw Enemies (mirrored facing right)
    b.enemies.forEach((e, idx) => {
      if (e.hp <= 0) return;
      const seq = e.anims[e.anim] || e.anims.idle;
      if (seq && seq.length > 0 && e.cgg && e.sheet) {
        const step = seq[e.stepIdx % seq.length];
        const frame = e.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          ctx.translate(e.pos.x, e.pos.y);
          ctx.scale(-1, 1);
          const sc = e.isBoss ? 1.85 : 1.5;
          global.BFCgsEngine.drawCggFrame(ctx, e.sheet, frame, step.offsetX * sc, step.offsetY * sc, sc);
          ctx.restore();
        }
      }
      // Enemy HP bar
      const bw = 110, bh = 10, bx = e.pos.x - bw / 2, by = e.pos.y + 36;
      ctx.fillStyle = "#111";
      ctx.fillRect(bx, by, bw, bh);
      ctx.fillStyle = "#e53935";
      ctx.fillRect(bx + 1, by + 1, Math.round((bw - 2) * (e.hp / e.maxHp)), bh - 2);
      if (idx === b.targetIdx) {
        ctx.strokeStyle = "#ffd466";
        ctx.lineWidth = 2;
        ctx.strokeRect(bx - 2, by - 2, bw + 4, bh + 4);
      }
    });

    // Draw Player 5-Unit Squad (facing left)
    b.heroes.forEach((h) => {
      if (h.hp <= 0) return;
      const seq = h.anims[h.anim] || h.anims.idle;
      if (seq && seq.length > 0 && h.cgg && h.sheet) {
        const step = seq[h.stepIdx % seq.length];
        const frame = h.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          global.BFCgsEngine.drawCggFrame(ctx, h.sheet, frame, h.pos.x + step.offsetX * 1.45, h.pos.y + step.offsetY * 1.45, 1.45);
          ctx.restore();
        }
      }
    });

    // Floating Damage & SPARK text
    ctx.save();
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 4;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (const f of b.floats) {
      ctx.font = f.text === "SPARK!" ? "bold 24px sans-serif" : "bold 22px sans-serif";
      ctx.fillStyle = f.color;
      ctx.strokeText(f.text, f.x, f.y);
      ctx.fillText(f.text, f.x, f.y);
    }
    if (b.bbBanner) {
      ctx.fillStyle = "rgba(10, 20, 60, 0.85)";
      ctx.fillRect(0, 250, WIDTH, 60);
      ctx.strokeStyle = "#ffd466";
      ctx.lineWidth = 2;
      ctx.strokeRect(0, 250, WIDTH, 60);
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 24px sans-serif";
      ctx.fillText(b.bbBanner.text, WIDTH / 2, 280);
    }
    ctx.restore();

    // Lower Battle Command Panel (y = 640..1136)
    ctx.fillStyle = "#111520";
    ctx.fillRect(0, 640, WIDTH, HEIGHT - 640);
    if (state.images.battleFooter) {
      ctx.drawImage(state.images.battleFooter, 0, HEIGHT - 197, WIDTH, 197);
    }

    b.heroes.forEach((h, idx) => {
      const t = CMD_TILES[idx];
      ctx.save();
      ctx.fillStyle = h.hp <= 0 ? "#1a1111" : (h.acted ? "#1a1f2b" : "#222b3e");
      ctx.fillRect(t.x, t.y, t.w, t.h);
      ctx.strokeStyle = h.bb >= 100 && !h.acted ? "#ffd466" : "#8c7a52";
      ctx.lineWidth = h.bb >= 100 && !h.acted ? 3 : 1.5;
      ctx.strokeRect(t.x, t.y, t.w, t.h);

      if (h.thumb) {
        ctx.globalAlpha = h.hp <= 0 || h.acted ? 0.45 : 1;
        ctx.drawImage(h.thumb, t.x + 6, t.y + 6, 98, 98);
        ctx.globalAlpha = 1;
      }
      if (state.images.attrMark) {
        ctx.drawImage(state.images.attrMark, h.attrIdx * 26, 0, 26, 26, t.x + 82, t.y + 4, 24, 24);
      }

      ctx.textBaseline = "middle";
      ctx.textAlign = "left";
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 15px sans-serif";
      ctx.fillText(h.name.split(" ").pop(), t.x + 114, t.y + 22);

      // HP Bar
      ctx.fillStyle = "#111";
      ctx.fillRect(t.x + 114, t.y + 40, 174, 16);
      ctx.fillStyle = "#2ecc40";
      ctx.fillRect(t.x + 115, t.y + 41, Math.round(172 * (h.hp / h.maxHp)), 14);
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 12px sans-serif";
      ctx.fillText("HP " + h.hp + "/" + h.maxHp, t.x + 118, t.y + 48);

      // BB Gauge
      ctx.fillStyle = "#111";
      ctx.fillRect(t.x + 114, t.y + 68, 174, 16);
      ctx.fillStyle = h.bb >= 100 ? "#ffd466" : "#29b6f6";
      ctx.fillRect(t.x + 115, t.y + 69, Math.round(172 * (h.bb / 100)), 14);
      ctx.fillStyle = "#000000";
      ctx.font = "bold 12px sans-serif";
      ctx.fillText(h.bb >= 100 ? "SWIPE UP: BB!" : "BB " + h.bb + "%", t.x + 120, t.y + 76);
      ctx.restore();
    });

    // Bottom AUTO & RETREAT buttons
    if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, 324, 900, 146, 112);
    if (state.images.redBtn1)  ctx.drawImage(state.images.redBtn1,  478, 900, 146, 112);
    ctx.save();
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;
    ctx.fillStyle = b.autoBattle ? "#ffd466" : "#ffffff";
    ctx.font = "bold 20px sans-serif";
    ctx.strokeText(b.autoBattle ? "AUTO ON" : "AUTO", 397, 956);
    ctx.fillText(b.autoBattle ? "AUTO ON" : "AUTO", 397, 956);
    ctx.fillStyle = "#ffffff";
    ctx.strokeText("RETREAT", 551, 956);
    ctx.fillText("RETREAT", 551, 956);
    ctx.restore();

    // Victory / Defeat overlay
    if (b.phase === "victory" || b.phase === "defeat") {
      ctx.save();
      ctx.fillStyle = "rgba(0, 0, 0, 0.78)";
      ctx.fillRect(0, 0, WIDTH, HEIGHT);
      ctx.fillStyle = "#182032";
      ctx.fillRect(60, 320, WIDTH - 120, 360);
      ctx.strokeStyle = "#d9ad52";
      ctx.lineWidth = 3;
      ctx.strokeRect(60, 320, WIDTH - 120, 360);

      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillStyle = b.phase === "victory" ? "#ffd466" : "#ff7070";
      ctx.font = "bold 32px sans-serif";
      ctx.fillText(b.phase === "victory" ? "QUEST CLEAR!" : "DEFEAT", WIDTH / 2, 384);

      if (b.phase === "victory") {
        ctx.fillStyle = "#ffffff";
        ctx.font = "bold 20px sans-serif";
        ctx.fillText("Zel +" + b.quest.zel + "   •   Karma +" + b.quest.karma, WIDTH / 2, 456);
        ctx.fillText("EXP +" + b.quest.exp + "   •   Sparks: " + b.sparkCount, WIDTH / 2, 496);
      }

      if (state.images.blueBtn1) ctx.drawImage(state.images.blueBtn1, WIDTH / 2 - 120, 560, 240, 74);
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 22px sans-serif";
      ctx.fillText("CONTINUE", WIDTH / 2, 597);
      ctx.restore();
    }
  }

  function render(ctx, state, helpers) {
    if (state.battle) drawBattle(ctx, state, helpers);
    else drawQuestMap(ctx, state);
  }

  function handleTap(x, y, dy, state, helpers) {
    // Quest Map
    if (!state.battle) {
      if (x >= 4 && x <= 98 && y >= 186 && y <= 262) {
        state.activeTab = "Home";
        helpers.setTicker("Home Screen — Brave Frontier Unbound");
        return true;
      }
      for (let idx = 0; idx < MISTRAL_QUESTS.length; idx++) {
        const qy = 296 + idx * 144;
        if (x >= 36 && x <= WIDTH - 36 && y >= qy && y <= qy + 124) {
          state.battle = createBattleState(state, MISTRAL_QUESTS[idx]);
          helpers.switchBgm("battle");
          return true;
        }
      }
      return false;
    }

    // Active Battle
    const b = state.battle;
    if (b.phase === "victory" || b.phase === "defeat") {
      if (y >= 540 && y <= 660) {
        state.battle = null;
        helpers.switchBgm("home");
        return true;
      }
      return true;
    }

    // AUTO button
    if (x >= 324 && x <= 470 && y >= 900 && y <= 1012) {
      b.autoBattle = !b.autoBattle;
      return true;
    }
    // RETREAT button
    if (x >= 478 && x <= 624 && y >= 900 && y <= 1012) {
      state.battle = null;
      helpers.switchBgm("home");
      return true;
    }

    // Tap enemy to switch target
    if (y < 640) {
      b.enemies.forEach((e, idx) => {
        if (e.hp > 0 && Math.abs(x - e.pos.x) < 70 && Math.abs(y - e.pos.y) < 70) {
          b.targetIdx = idx;
        }
      });
      return true;
    }

    // Tap or Swipe-Up on hero command tile
    for (let idx = 0; idx < CMD_TILES.length; idx++) {
      const t = CMD_TILES[idx];
      if (x >= t.x && x <= t.x + t.w && y >= t.y && y <= t.y + t.h) {
        const swipeUp = dy < -35;
        triggerHeroAction(b, idx, swipeUp);
        return true;
      }
    }
    return false;
  }

  global.BFBattleScreen = Object.freeze({ render, handleTap });
})(typeof window !== "undefined" ? window : globalThis);
