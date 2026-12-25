(function () {
  "use strict";

  const WIDTH = 640;
  const HEIGHT = 1136;
  const SAVE_KEY = "bf_unbound_fresh_save_v1";

  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d");

  // attrIdx matches attribute_mark.png (156x26): 0=Fire, 1=Water, 2=Earth, 3=Thunder, 4=Light, 5=Dark
  const UNIT_POOL = {
    "10011": { id: "10011", name: "Fire Knight Vargas", attrIdx: 0 },
    "20011": { id: "20011", name: "Ice Selena",         attrIdx: 1 },
    "30011": { id: "30011", name: "Earth Lance",        attrIdx: 2 },
    "40011": { id: "40011", name: "Thunder Eze",        attrIdx: 3 },
    "50011": { id: "50011", name: "Light Atro",         attrIdx: 4 },
  };

  const SQUAD_PRESETS = [
    ["20011", "30011", "10011", "40011", "50011"], // Squad 1 — Vargas Leader
    ["10011", "30011", "20011", "40011", "50011"], // Squad 2 — Selena Leader
    ["10011", "20011", "50011", "30011", "40011"], // Squad 3 — Atro Leader
  ];

  const SLOT_XS = [66, 193, 320, 447, 574];
  const ORB_XS = [100, 227, 354, 481, 608];

  const MODE_BANNERS = [
    { id: "quest",   img: "winQuest",   label: "Quest — Grand Gaia" },
    { id: "vortex",  img: "winGate",    label: "Vortex Gate" },
    { id: "arena",   img: "winArena",   label: "Arena" },
    { id: "raid",    img: "winRaid",    label: "Raid Battle" },
    { id: "lab",     img: "winLab",     label: "Summoner's Research Lab" },
    { id: "randall", img: "winRandall", label: "Imperial Capital Randall" },
  ];

  const STARTER_GIFTS = [
    { id: "gift_gems_1",  title: "Summoner's Welcome Gift", rewardText: "5 Gems",      type: "gems",  amount: 5 },
    { id: "gift_zel_1",   title: "Grand Gaia Treasury",     rewardText: "50,000 Zel",  type: "zel",   amount: 50000 },
    { id: "gift_karma_1", title: "Akras Hall Supply",       rewardText: "25,000 Karma", type: "karma", amount: 25000 },
  ];

  const NOTICES = [
    { title: "Welcome to Brave Frontier Unbound", body: "Authentic offline Grand Gaia rebuild using original .cgg/.cgs animations and assets." },
    { title: "Home Screen Controls", body: "Tap any hero to attack • Swipe the Squad Frame to switch Squads 1-3 • Swipe banners to browse modes." },
    { title: "Present Box Gifts Available", body: "Open your Present Box to claim your starter Gems, Zel, and Karma." },
  ];

  // Exact Cocos2d plist coordinates from footer_base.plist & footer_btn.plist
  const FOOTER_BASE_FRAME = { x: 2, y: 2, w: 640, h: 114, rotated: true };
  const TICKER_BASE_FRAME = { x: 118, y: 2, w: 640, h: 38, rotated: true };
  const FOOTER_TABS = [
    { id: "Home",   off: { x: 111, y: 2,   w: 107, h: 104, rot: false }, on: { x: 2,   y: 2,   w: 107, h: 104, rot: false } },
    { id: "Unit",   off: { x: 108, y: 108, w: 106, h: 104, rot: false }, on: { x: 2,   y: 324, w: 106, h: 104, rot: true  } },
    { id: "Town",   off: { x: 2,   y: 216, w: 106, h: 104, rot: true  }, on: { x: 2,   y: 108, w: 106, h: 104, rot: true  } },
    { id: "Shop",   off: { x: 324, y: 108, w: 106, h: 104, rot: false }, on: { x: 216, y: 108, w: 106, h: 104, rot: false } },
    { id: "Summon", off: { x: 108, y: 322, w: 106, h: 104, rot: true  }, on: { x: 108, y: 214, w: 106, h: 104, rot: true  } },
    { id: "Social", off: { x: 329, y: 2,   w: 107, h: 104, rot: false }, on: { x: 220, y: 2,   w: 107, h: 104, rot: false } },
  ];

  const HOME_BUTTONS = [
    { id: "menu", img: "btnMenu", imgDown: "btnMenu2", x: 16,  y: 508, w: 177, h: 75, label: "Menu" },
    { id: "mail", img: "btnMail", imgDown: "btnMail2", x: 234, y: 516, w: 173, h: 58, label: "News / Mail" },
    { id: "box",  img: "btnBox",  imgDown: "btnBox2",  x: 447, y: 508, w: 177, h: 75, label: "Present Box" },
  ];

  function defaultSave() {
    return {
      name: "Summoner",
      id: "0001-2026",
      arenaRank: "Novice",
      lv: 1,
      rc: 1,
      exp: 60,
      maxExp: 100,
      energy: 12,
      maxEnergy: 12,
      gems: 5,
      zel: 10000,
      karma: 5000,
      arenaOrbs: 3,
      squadIndex: 0,
      squads: SQUAD_PRESETS.map((p) => p.slice()),
      claimedGiftIds: [],
      bgmMuted: false,
    };
  }

  function loadSave() {
    try {
      const raw = typeof localStorage !== "undefined" ? localStorage.getItem(SAVE_KEY) : null;
      if (!raw) return defaultSave();
      const merged = Object.assign(defaultSave(), JSON.parse(raw));
      if (!Array.isArray(merged.squads) || merged.squads.length < 3) {
        merged.squads = SQUAD_PRESETS.map((p) => p.slice());
      }
      return merged;
    } catch (_) {
      return defaultSave();
    }
  }

  function persistSave() {
    try {
      if (typeof localStorage !== "undefined") {
        localStorage.setItem(SAVE_KEY, JSON.stringify(state.save));
      }
    } catch (_) {}
  }

  const state = {
    ready: false,
    error: null,
    save: loadSave(),
    images: {},
    unitAssets: {},
    squad: [],
    modeIndex: 0,
    carouselOffset: 0,
    activeTab: "Home",
    activeModal: null, // null | "box" | "mail" | "menu"
    unitView: { sub: "top", selectedId: "10011", selectedSlot: 2, preview: { anim: "idle", stepIdx: 0, tick: 0 } },
    battle: null,
    modes: { summon: { result: null }, arenaMsg: "" },
    pressedBtnId: null,
    bgm: null,
    bgmBattle: null,
    bgmStarted: false,
    tickerText: "Welcome to Grand Gaia — Tap any hero to attack • Swipe Squads or Banners",
    tickerX: WIDTH,
    tick: 0,
    pointerStartX: null,
    pointerStartY: null,
    draggingCarousel: false,
  };

  function getUnclaimedGifts() {
    return STARTER_GIFTS.filter((g) => !state.save.claimedGiftIds.includes(g.id));
  }

  function buildSquadFromPreset(idx) {
    const preset = state.save.squads[idx % state.save.squads.length] || SQUAD_PRESETS[0];
    state.squad = preset.map((uid, i) => {
      const asset = state.unitAssets[uid];
      return {
        id: uid,
        name: asset.name,
        attrIdx: asset.attrIdx,
        slotX: SLOT_XS[i],
        orbX: ORB_XS[i],
        isLeader: i === 2,
        sheet: asset.sheet,
        cgg: asset.cgg,
        anims: asset.anims,
        currentAnim: "idle",
        stepIdx: 0,
        tickInStep: 0,
      };
    });
  }

  function loadImage(src) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => resolve(img);
      img.onerror = () => reject(new Error("Failed to load image: " + src));
      img.src = src;
    });
  }

  function loadText(src) {
    return fetch(src).then((res) => {
      if (!res.ok) throw new Error("Failed to load text: " + src);
      return res.text();
    });
  }

  function setTicker(msg) {
    state.tickerText = msg;
    state.tickerX = WIDTH;
  }

  function startBgmIfNeeded() {
    if (state.bgmStarted || !state.bgm) return;
    state.bgmStarted = true;
    state.bgm.loop = true;
    state.bgm.volume = 0.45;
    state.bgm.muted = Boolean(state.save.bgmMuted);
    state.bgm.play().catch(() => {
      state.bgmStarted = false;
    });
  }

  function switchBgm(mode) {
    if (!state.bgm || !state.bgmBattle) return;
    try {
      if (mode === "battle") {
        state.bgm.pause();
        state.bgmBattle.loop = true;
        state.bgmBattle.volume = 0.45;
        state.bgmBattle.muted = Boolean(state.save.bgmMuted);
        state.bgmBattle.currentTime = 0;
        state.bgmBattle.play().catch(() => {});
      } else {
        state.bgmBattle.pause();
        state.bgm.muted = Boolean(state.save.bgmMuted);
        state.bgm.play().catch(() => {});
      }
    } catch (_) {}
  }

  function drawPlistSprite(img, f, dx, dy, dw, dh) {
    if (!img) return;
    ctx.save();
    if (f.rot || f.rotated) {
      ctx.translate(dx + dw / 2, dy + dh / 2);
      ctx.rotate(-Math.PI / 2);
      ctx.drawImage(img, f.x, f.y, f.h, f.w, -dh / 2, -dw / 2, dh, dw);
    } else {
      ctx.drawImage(img, f.x, f.y, f.w, f.h, dx, dy, dw, dh);
    }
    ctx.restore();
  }

  function advanceSquadAnims() {
    for (const u of state.squad) {
      const seq = u.anims[u.currentAnim];
      if (!seq || seq.length === 0) continue;
      const step = seq[u.stepIdx];
      const duration = Math.max(1, step.ticks || 4);
      u.tickInStep += 1;
      if (u.tickInStep >= duration) {
        u.tickInStep = 0;
        u.stepIdx += 1;
        if (u.stepIdx >= seq.length) {
          if (u.currentAnim === "atk") u.currentAnim = "idle";
          u.stepIdx = 0;
        }
      }
    }
  }

  function drawHeader() {
    const s = state.save;
    if (state.images.header) {
      // Draw EXP & Energy fill bars BEHIND header_ui.png so they sit flush inside the transparent cutouts
      const expPct = Math.max(0, Math.min(1, s.exp / Math.max(1, s.maxExp)));
      const enPct = Math.max(0, Math.min(1, s.energy / Math.max(1, s.maxEnergy)));

      // Dark backing behind transparent pill tracks
      ctx.fillStyle = "#161920";
      ctx.fillRect(46, 76, 138, 19);
      ctx.fillRect(46, 106, 138, 20);

      // Orange EXP bar (y=76..95)
      if (expPct > 0) {
        const expGrad = ctx.createLinearGradient(0, 76, 0, 95);
        expGrad.addColorStop(0, "#ffb84d");
        expGrad.addColorStop(0.5, "#ff7b00");
        expGrad.addColorStop(1, "#cc4400");
        ctx.fillStyle = expGrad;
        ctx.fillRect(46, 76, Math.round(138 * expPct), 19);
      }
      // Green Energy bar (y=106..126)
      if (enPct > 0) {
        const enGrad = ctx.createLinearGradient(0, 106, 0, 126);
        enGrad.addColorStop(0, "#8cff66");
        enGrad.addColorStop(0.5, "#2ecc40");
        enGrad.addColorStop(1, "#147a22");
        ctx.fillStyle = enGrad;
        ctx.fillRect(46, 106, Math.round(138 * enPct), 20);
      }

      // Top 156px metallic header frame + crest tips over the bars
      ctx.drawImage(state.images.header, 0, 0, 644, 156, -2, 0, 644, 156);
    }

    // 3 Authentic lit Arena Orbs centered inside ARENA orb circles (y=127..149)
    if (state.images.arenaOrb) {
      const orbXs = [548, 574, 600];
      for (let i = 0; i < Math.min(3, s.arenaOrbs); i++) {
        ctx.drawImage(state.images.arenaOrb, orbXs[i], 128, 22, 22);
      }
    }

    ctx.save();
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;

    // Top-left Summoner Name & Top-right Arena Rank
    ctx.font = "bold 16px sans-serif";
    ctx.fillStyle = "#eef2ff";
    ctx.textAlign = "left";
    ctx.strokeText(s.name, 16, 20);
    ctx.fillText(s.name, 16, 20);

    ctx.textAlign = "right";
    ctx.fillStyle = "#ffe08a";
    ctx.strokeText(s.arenaRank, 624, 20);
    ctx.fillText(s.arenaRank, 624, 20);

    // Lv & RC dead-center inside their dark pills (y = 55)
    ctx.font = "bold 18px sans-serif";
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.strokeText(String(s.lv), 50, 55);
    ctx.fillText(String(s.lv), 50, 55);
    ctx.strokeText(String(s.rc), 146, 55);
    ctx.fillText(String(s.rc), 146, 55);

    // Energy infinite symbol inside Energy track (y = 116)
    ctx.font = "bold 20px sans-serif";
    ctx.textAlign = "center";
    ctx.strokeText("∞", 115, 116);
    ctx.fillText("∞", 115, 116);

    // Gems, Zel, Karma dead-center inside their 3 right-hand dark pills (y = 55, 85, 115)
    ctx.textAlign = "right";
    ctx.font = "bold 18px sans-serif";
    ctx.fillStyle = "#ffe6ff";
    ctx.strokeText(s.gems.toLocaleString(), 622, 55);
    ctx.fillText(s.gems.toLocaleString(), 622, 55);

    ctx.fillStyle = "#ffe680";
    ctx.strokeText(s.zel.toLocaleString(), 622, 85);
    ctx.fillText(s.zel.toLocaleString(), 622, 85);

    ctx.fillStyle = "#8ce8ff";
    ctx.strokeText(s.karma.toLocaleString(), 622, 115);
    ctx.fillText(s.karma.toLocaleString(), 622, 115);
    ctx.restore();
  }

  function drawHomeButtons() {
    const unclaimed = getUnclaimedGifts().length;
    for (const btn of HOME_BUTTONS) {
      const key = state.pressedBtnId === btn.id ? btn.imgDown : btn.img;
      const img = state.images[key] || state.images[btn.img];
      if (img) ctx.drawImage(img, btn.x, btn.y, btn.w, btn.h);

      // Authentic red notification badge on Present Box when gifts are unclaimed
      if (btn.id === "box" && unclaimed > 0 && state.images.badge01) {
        ctx.drawImage(state.images.badge01, btn.x + btn.w - 36, btn.y - 4, 34, 34);
        ctx.save();
        ctx.textBaseline = "middle";
        ctx.textAlign = "center";
        ctx.font = "bold 17px sans-serif";
        ctx.fillStyle = "#ffffff";
        ctx.fillText(String(unclaimed), btn.x + btn.w - 19, btn.y + 13);
        ctx.restore();
      }
    }
  }

  function drawSquadStage() {
    const frameY = 148;
    if (state.images.charFrameBg) {
      ctx.drawImage(state.images.charFrameBg, -2, frameY, 644, 354);
    }
    if (state.images.charFrame) {
      ctx.drawImage(state.images.charFrame, -2, frameY, 644, 354);
    }

    for (const u of state.squad) {
      const seq = u.anims[u.currentAnim];
      if (seq && seq.length > 0 && u.cgg && u.sheet) {
        const step = seq[u.stepIdx];
        const frame = u.cgg[step.frameIdx];
        if (frame) {
          ctx.save();
          ctx.imageSmoothingEnabled = false;
          window.BFCgsEngine.drawCggFrame(
            ctx,
            u.sheet,
            frame,
            u.slotX + step.offsetX * 1.5,
            frameY + 225 + step.offsetY * 1.5,
            1.5
          );
          ctx.restore();
        }
      }

      if (state.images.attrMark) {
        ctx.drawImage(
          state.images.attrMark,
          u.attrIdx * 26, 0, 26, 26,
          u.orbX - 15, frameY + 306, 30, 30
        );
      }

      if (u.isLeader && state.images.leaderIcon) {
        ctx.drawImage(state.images.leaderIcon, u.slotX - 42, frameY + 26, 84, 14);
      }
    }
  }

  function drawModeCarousel() {
    const y = 626;
    const maxW = 460;
    const maxH = 310;

    // Smoothly ease carouselOffset back to 0 when not dragging
    if (!state.draggingCarousel) {
      state.carouselOffset *= 0.78;
      if (Math.abs(state.carouselOffset) < 0.5) state.carouselOffset = 0;
    }

    // Draw prev, current, next banners with smooth horizontal slide
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, y - 10, WIDTH, maxH + 20);
    ctx.clip();

    for (const rel of [-1, 0, 1]) {
      const idx = (state.modeIndex + rel + MODE_BANNERS.length) % MODE_BANNERS.length;
      const mode = MODE_BANNERS[idx];
      const img = state.images[mode.img];
      if (!img) continue;
      const scale = Math.min(maxW / img.naturalWidth, maxH / img.naturalHeight, 1) * (rel === 0 ? 1 : 0.82);
      const w = img.naturalWidth * scale;
      const h = img.naturalHeight * scale;
      const cx = WIDTH / 2 + rel * 480 + state.carouselOffset;
      ctx.globalAlpha = rel === 0 ? 1 : 0.45;
      ctx.drawImage(img, cx - w / 2, y + (maxH - h) / 2, w, h);
    }
    ctx.restore();

    const pulse = Math.sin(state.tick * 0.08) * 3;
    if (state.images.arrowL) {
      ctx.drawImage(state.images.arrowL, 18 - pulse, y + 115, 40, 80);
    }
    if (state.images.arrowR) {
      ctx.drawImage(state.images.arrowR, WIDTH - 58 + pulse, y + 115, 40, 80);
    }

    ctx.save();
    const startX = WIDTH / 2 - ((MODE_BANNERS.length - 1) * 20) / 2;
    MODE_BANNERS.forEach((_, idx) => {
      ctx.beginPath();
      ctx.arc(startX + idx * 20, y + 324, idx === state.modeIndex ? 5.5 : 3.5, 0, Math.PI * 2);
      ctx.fillStyle = idx === state.modeIndex ? "#ffd466" : "rgba(255,255,255,0.35)";
      ctx.fill();
    });
    ctx.restore();
  }

  function drawTickerAndFooter() {
    const barY = HEIGHT - 114;
    const tickerY = barY - 38;

    if (state.images.footerBase) {
      drawPlistSprite(state.images.footerBase, TICKER_BASE_FRAME, 0, tickerY, 640, 38);
      drawPlistSprite(state.images.footerBase, FOOTER_BASE_FRAME, 0, barY, 640, 114);
    }

    ctx.save();
    ctx.beginPath();
    ctx.rect(14, tickerY + 2, WIDTH - 28, 34);
    ctx.clip();
    ctx.fillStyle = "#fff5d6";
    ctx.font = "bold 16px sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    const textW = ctx.measureText ? ctx.measureText(state.tickerText).width : state.tickerText.length * 9;
    state.tickerX -= 1.3;
    if (state.tickerX < -textW - 20) state.tickerX = WIDTH;
    ctx.fillText(state.tickerText, state.tickerX, tickerY + 19);
    ctx.restore();

    if (state.images.footerBtn) {
      const tabW = WIDTH / FOOTER_TABS.length;
      FOOTER_TABS.forEach((tab, idx) => {
        const isActive = state.activeTab === tab.id;
        const frame = isActive ? tab.on : tab.off;
        drawPlistSprite(state.images.footerBtn, frame, idx * tabW, barY + 6, tabW, 104);
      });
    }
  }

  function drawModal() {
    if (!state.activeModal) return;
    ctx.save();
    ctx.fillStyle = "rgba(0, 0, 0, 0.72)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    const mx = 44, my = 210, mw = WIDTH - 88, mh = 620;
    const grad = ctx.createLinearGradient(0, my, 0, my + mh);
    grad.addColorStop(0, "#1d2436");
    grad.addColorStop(1, "#0f131d");
    ctx.fillStyle = grad;
    ctx.fillRect(mx, my, mw, mh);
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 3;
    ctx.strokeRect(mx, my, mw, mh);

    // Header bar
    ctx.fillStyle = "#2b344d";
    ctx.fillRect(mx + 2, my + 2, mw - 4, 54);
    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 22px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const titles = { box: "PRESENT BOX", mail: "NEWS & NOTICES", menu: "MENU" };
    ctx.fillText(titles[state.activeModal], WIDTH / 2, my + 29);

    if (state.activeModal === "box") {
      const gifts = getUnclaimedGifts();
      if (gifts.length === 0) {
        ctx.fillStyle = "#cfd6e6";
        ctx.font = "18px sans-serif";
        ctx.fillText("All gifts have been claimed!", WIDTH / 2, my + 240);
      } else {
        gifts.forEach((g, idx) => {
          const gy = my + 78 + idx * 104;
          ctx.fillStyle = "rgba(255,255,255,0.06)";
          ctx.fillRect(mx + 20, gy, mw - 40, 88);
          ctx.strokeStyle = "rgba(217,173,82,0.5)";
          ctx.lineWidth = 1.5;
          ctx.strokeRect(mx + 20, gy, mw - 40, 88);

          ctx.textAlign = "left";
          ctx.fillStyle = "#ffffff";
          ctx.font = "bold 18px sans-serif";
          ctx.fillText(g.title, mx + 36, gy + 30);
          ctx.fillStyle = "#ffe08a";
          ctx.font = "bold 16px sans-serif";
          ctx.fillText(g.rewardText, mx + 36, gy + 60);

          // Claim button
          ctx.fillStyle = "#2e7d32";
          ctx.fillRect(mx + mw - 140, gy + 22, 106, 44);
          ctx.strokeStyle = "#a5d6a7";
          ctx.strokeRect(mx + mw - 140, gy + 22, 106, 44);
          ctx.textAlign = "center";
          ctx.fillStyle = "#ffffff";
          ctx.font = "bold 16px sans-serif";
          ctx.fillText("CLAIM", mx + mw - 87, gy + 44);
        });
      }
    } else if (state.activeModal === "mail") {
      NOTICES.forEach((n, idx) => {
        const ny = my + 78 + idx * 136;
        ctx.fillStyle = "rgba(255,255,255,0.06)";
        ctx.fillRect(mx + 20, ny, mw - 40, 120);
        ctx.strokeStyle = "rgba(217,173,82,0.45)";
        ctx.lineWidth = 1.5;
        ctx.strokeRect(mx + 20, ny, mw - 40, 120);

        ctx.textAlign = "left";
        ctx.fillStyle = "#ffe08a";
        ctx.font = "bold 17px sans-serif";
        ctx.fillText(n.title, mx + 34, ny + 28);
        ctx.fillStyle = "#dde3f0";
        ctx.font = "15px sans-serif";
        ctx.fillText(n.body.slice(0, 52), mx + 34, ny + 62);
        if (n.body.length > 52) ctx.fillText(n.body.slice(52), mx + 34, ny + 86);
      });
    } else if (state.activeModal === "menu") {
      const s = state.save;
      ctx.textAlign = "left";
      ctx.fillStyle = "#ffe08a";
      ctx.font = "bold 18px sans-serif";
      ctx.fillText("PLAYER INFO", mx + 30, my + 90);
      ctx.fillStyle = "#e6ecfa";
      ctx.font = "16px sans-serif";
      ctx.fillText("Summoner: " + s.name + "   ID: " + s.id, mx + 30, my + 124);
      ctx.fillText("Lv. " + s.lv + "  |  RC " + s.rc + "  |  Arena: " + s.arenaRank, mx + 30, my + 154);

      // BGM Toggle button
      ctx.fillStyle = s.bgmMuted ? "#5a2a2a" : "#25523b";
      ctx.fillRect(mx + 30, my + 200, mw - 60, 56);
      ctx.strokeStyle = "#d9ad52";
      ctx.strokeRect(mx + 30, my + 200, mw - 60, 56);
      ctx.textAlign = "center";
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 18px sans-serif";
      ctx.fillText("Home BGM: " + (s.bgmMuted ? "OFF" : "ON"), WIDTH / 2, my + 228);

      // Reset Save button
      ctx.fillStyle = "#6b2222";
      ctx.fillRect(mx + 30, my + 280, mw - 60, 56);
      ctx.strokeStyle = "#ff9999";
      ctx.strokeRect(mx + 30, my + 280, mw - 60, 56);
      ctx.fillStyle = "#ffffff";
      ctx.fillText("Reset Local Save", WIDTH / 2, my + 308);
    }

    // Close button
    ctx.fillStyle = "#3a4563";
    ctx.fillRect(WIDTH / 2 - 90, my + mh - 74, 180, 50);
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 2;
    ctx.strokeRect(WIDTH / 2 - 90, my + mh - 74, 180, 50);
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 18px sans-serif";
    ctx.fillText("CLOSE", WIDTH / 2, my + mh - 49);
    ctx.restore();
  }

  function render() {
    state.tick += 1;
    ctx.clearRect(0, 0, WIDTH, HEIGHT);

    if (state.error) {
      ctx.fillStyle = "#140b0b";
      ctx.fillRect(0, 0, WIDTH, HEIGHT);
      ctx.fillStyle = "#ff8a8a";
      ctx.font = "bold 20px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Asset Load Error", WIDTH / 2, HEIGHT / 2 - 20);
      ctx.font = "16px sans-serif";
      ctx.fillText(state.error, WIDTH / 2, HEIGHT / 2 + 16);
      return;
    }

    if (!state.ready) {
      ctx.fillStyle = "#0b0d14";
      ctx.fillRect(0, 0, WIDTH, HEIGHT);
      ctx.fillStyle = "#ffd466";
      ctx.font = "bold 24px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Loading Authentic Assets...", WIDTH / 2, HEIGHT / 2);
      requestAnimationFrame(render);
      return;
    }

    if (state.activeTab === "Quest" && window.BFBattleScreen) {
      window.BFBattleScreen.render(ctx, state, { persistSave, setTicker, switchBgm });
      if (!state.battle) {
        drawHeader();
        drawTickerAndFooter();
      }
      requestAnimationFrame(render);
      return;
    }

    if ((state.activeTab === "Summon" || state.activeTab === "Town" || state.activeTab === "Shop" || state.activeTab === "Arena") && window.BFModesScreen) {
      window.BFModesScreen.render(ctx, state);
      drawHeader();
    } else if (state.activeTab === "Unit" && window.BFUnitScreen) {
      if (state.images.menuBg) ctx.drawImage(state.images.menuBg, 0, 0, WIDTH, HEIGHT);
      window.BFUnitScreen.render(ctx, state);
      drawHeader();
    } else {
      if (state.images.bg) ctx.drawImage(state.images.bg, 0, 0, WIDTH, HEIGHT);
      drawSquadStage();
      drawHeader();
      drawHomeButtons();
      drawModeCarousel();
    }
    drawTickerAndFooter();
    drawModal();

    advanceSquadAnims();
    requestAnimationFrame(render);
  }

  function toCanvasCoords(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    return {
      x: ((clientX - rect.left) / rect.width) * WIDTH,
      y: ((clientY - rect.top) / rect.height) * HEIGHT,
    };
  }

  function handleModalTap(x, y) {
    const mx = 44, my = 210, mw = WIDTH - 88, mh = 620;
    // Close button or outside modal
    if (
      (x >= WIDTH / 2 - 90 && x <= WIDTH / 2 + 90 && y >= my + mh - 74 && y <= my + mh - 24) ||
      x < mx || x > mx + mw || y < my || y > my + mh
    ) {
      state.activeModal = null;
      return;
    }

    if (state.activeModal === "box") {
      const gifts = getUnclaimedGifts();
      gifts.forEach((g, idx) => {
        const gy = my + 78 + idx * 104;
        if (x >= mx + mw - 140 && x <= mx + mw - 34 && y >= gy + 22 && y <= gy + 66) {
          state.save.claimedGiftIds.push(g.id);
          state.save[g.type] += g.amount;
          persistSave();
          setTicker("Claimed " + g.rewardText + "!");
        }
      });
    } else if (state.activeModal === "menu") {
      if (x >= mx + 30 && x <= mx + mw - 30 && y >= my + 200 && y <= my + 256) {
        state.save.bgmMuted = !state.save.bgmMuted;
        if (state.bgm) state.bgm.muted = state.save.bgmMuted;
        persistSave();
        setTicker(state.save.bgmMuted ? "Home BGM Muted" : "Home BGM Enabled");
      } else if (x >= mx + 30 && x <= mx + mw - 30 && y >= my + 280 && y <= my + 336) {
        state.save = defaultSave();
        persistSave();
        buildSquadFromPreset(0);
        setTicker("Local save reset to default");
      }
    }
  }

  function handleTap(x, y, dy) {
    startBgmIfNeeded();
    if (state.activeModal) {
      handleModalTap(x, y);
      return;
    }

    if (state.activeTab === "Quest" && window.BFBattleScreen) {
      if (state.battle) {
        window.BFBattleScreen.handleTap(x, y, dy || 0, state, { setTicker, switchBgm, persistSave });
        return;
      }
      if (y < HEIGHT - 114) {
        window.BFBattleScreen.handleTap(x, y, dy || 0, state, { setTicker, switchBgm, persistSave });
        return;
      }
    }

    if (y >= HEIGHT - 114) {
      const idx = Math.floor(x / (WIDTH / FOOTER_TABS.length));
      const tab = FOOTER_TABS[Math.max(0, Math.min(FOOTER_TABS.length - 1, idx))];
      state.activeTab = tab.id;
      if (tab.id === "Unit") {
        state.unitView.sub = "top";
        setTicker("Unit Menu — Manage Squad or View Units");
      } else {
        setTicker(tab.id === "Home" ? "Home Screen — Brave Frontier Unbound" : tab.id + " tab selected");
      }
      return;
    }

    if ((state.activeTab === "Summon" || state.activeTab === "Town" || state.activeTab === "Shop" || state.activeTab === "Arena") && window.BFModesScreen) {
      window.BFModesScreen.handleTap(x, y, state, { setTicker, persistSave });
      return;
    }

    if (state.activeTab === "Unit" && window.BFUnitScreen) {
      window.BFUnitScreen.handleTap(x, y, state, {
        setTicker,
        persistSave,
        rebuildSquad: () => buildSquadFromPreset(state.save.squadIndex),
        assignSquadSlot: (slotIdx, uid) => {
          const sq = state.save.squads[state.save.squadIndex];
          const existingIdx = sq.indexOf(uid);
          if (existingIdx !== -1 && existingIdx !== slotIdx) {
            sq[existingIdx] = sq[slotIdx];
          }
          sq[slotIdx] = uid;
          persistSave();
          buildSquadFromPreset(state.save.squadIndex);
          setTicker("Assigned " + state.unitAssets[uid].name + " to " + (slotIdx === 2 ? "LEADER" : "Slot " + (slotIdx + 1)));
        },
      });
      return;
    }

    if (y >= 148 && y <= 502) {
      const slotIdx = Math.max(0, Math.min(state.squad.length - 1, Math.floor(x / (WIDTH / 5))));
      const hero = state.squad[slotIdx];
      if (hero) {
        hero.currentAnim = "atk";
        hero.stepIdx = 0;
        hero.tickInStep = 0;
        setTicker(hero.name + " — Authentic .cgs Attack!");
      }
      return;
    }

    if (y >= 626 && y <= 965) {
      if (x < 96) {
        state.modeIndex = (state.modeIndex + MODE_BANNERS.length - 1) % MODE_BANNERS.length;
        state.carouselOffset = -220;
        setTicker(MODE_BANNERS[state.modeIndex].label);
      } else if (x > WIDTH - 96) {
        state.modeIndex = (state.modeIndex + 1) % MODE_BANNERS.length;
        state.carouselOffset = 220;
        setTicker(MODE_BANNERS[state.modeIndex].label);
      } else if (MODE_BANNERS[state.modeIndex].id === "quest") {
        state.activeTab = "Quest";
        state.battle = null;
        setTicker("Mistral — Adventurer's Prairie");
      } else if (MODE_BANNERS[state.modeIndex].id === "arena") {
        state.activeTab = "Arena";
        setTicker("Arena — Battle Opponents");
      } else {
        setTicker(MODE_BANNERS[state.modeIndex].label);
      }
      return;
    }

    for (const btn of HOME_BUTTONS) {
      if (x >= btn.x && x <= btn.x + btn.w && y >= btn.y && y <= btn.y + btn.h) {
        state.activeModal = btn.id;
        return;
      }
    }
  }

  canvas.addEventListener("pointerdown", (e) => {
    if (canvas.setPointerCapture && e.pointerId !== undefined) {
      try { canvas.setPointerCapture(e.pointerId); } catch (_) {}
    }
    const pt = toCanvasCoords(e.clientX, e.clientY);
    state.pointerStartX = pt.x;
    state.pointerStartY = pt.y;
    state.draggingCarousel = !state.activeModal && state.activeTab === "Home" && pt.y >= 590 && pt.y <= 980;
    state.pressedBtnId = null;
    if (!state.activeModal && state.activeTab === "Unit" && window.BFUnitScreen && window.BFUnitScreen.handlePointerDown) {
      window.BFUnitScreen.handlePointerDown(pt.x, pt.y, state);
    }
    if (!state.activeModal && state.activeTab === "Home") {
      for (const btn of HOME_BUTTONS) {
        if (pt.x >= btn.x && pt.x <= btn.x + btn.w && pt.y >= btn.y && pt.y <= btn.y + btn.h) {
          state.pressedBtnId = btn.id;
          break;
        }
      }
    }
  });

  canvas.addEventListener("pointermove", (e) => {
    if (!state.draggingCarousel || state.pointerStartX === null) return;
    const pt = toCanvasCoords(e.clientX, e.clientY);
    state.carouselOffset = pt.x - state.pointerStartX;
  });

  function finishPointer(e) {
    if (state.pointerStartX === null) return;
    const pt = toCanvasCoords(e.clientX, e.clientY);
    state.pressedBtnId = null;
    const dx = pt.x - state.pointerStartX;
    const dy = pt.y - state.pointerStartY;
    const wasDragging = state.draggingCarousel;
    state.draggingCarousel = false;

    if (!state.activeModal && state.activeTab === "Home" && wasDragging && Math.abs(dx) > 40) {
      if (dx < 0) {
        state.modeIndex = (state.modeIndex + 1) % MODE_BANNERS.length;
        state.carouselOffset = dx + 480;
      } else {
        state.modeIndex = (state.modeIndex + MODE_BANNERS.length - 1) % MODE_BANNERS.length;
        state.carouselOffset = dx - 480;
      }
      setTicker(MODE_BANNERS[state.modeIndex].label);
    } else if (!state.activeModal && state.activeTab === "Home" && state.pointerStartY >= 148 && state.pointerStartY <= 502 && Math.abs(dx) > 50) {
      state.save.squadIndex = (state.save.squadIndex + (dx < 0 ? 1 : SQUAD_PRESETS.length - 1)) % SQUAD_PRESETS.length;
      persistSave();
      buildSquadFromPreset(state.save.squadIndex);
      setTicker("Switched to Squad " + (state.save.squadIndex + 1));
    } else {
      handleTap(pt.x, pt.y, dy);
    }
    state.pointerStartX = null;
    state.pointerStartY = null;
  }

  canvas.addEventListener("pointerup", finishPointer);
  canvas.addEventListener("pointercancel", finishPointer);

  async function loadUnitAsset(def) {
    const [sheet, thumb, full, cggText, idleText, atkText] = await Promise.all([
      loadImage("./assets/unit/unit_anime_" + def.id + ".png"),
      loadImage("./assets/unit/unit_ills_thum_" + def.id + ".png"),
      loadImage("./assets/unit/unit_ills_full_" + def.id + ".png"),
      loadText("./assets/unit/unit_cgg_" + def.id + ".csv"),
      loadText("./assets/unit/unit_idle_cgs_" + def.id + ".csv"),
      loadText("./assets/unit/unit_atk_cgs_" + def.id + ".csv"),
    ]);
    return {
      id: def.id,
      name: def.name,
      attrIdx: def.attrIdx,
      sheet,
      thumb,
      full,
      cgg: window.BFCgsEngine.parseCgg(cggText),
      anims: {
        idle: window.BFCgsEngine.parseCgs(idleText),
        atk: window.BFCgsEngine.parseCgs(atkText),
      },
    };
  }

  async function loadMonsterAsset(mid, attrIdx) {
    const [sheet, cggText, idleText, atkText] = await Promise.all([
      loadImage("./assets/monster/monster_anime_" + mid + ".png"),
      loadText("./assets/monster/monster_cgg_" + mid + ".csv"),
      loadText("./assets/monster/monster_idle_cgs_" + mid + ".csv"),
      loadText("./assets/monster/monster_atk_cgs_" + mid + ".csv"),
    ]);
    return {
      id: "m" + mid,
      attrIdx,
      sheet,
      cgg: window.BFCgsEngine.parseCgg(cggText),
      anims: {
        idle: window.BFCgsEngine.parseCgs(idleText),
        atk: window.BFCgsEngine.parseCgs(atkText),
      },
    };
  }

  async function init() {
    try {
      const [
        bg,
        menuBg,
        header,
        headerTitleBase,
        headerTitleBtn1,
        headerTitleBtn2,
        arenaOrb,
        badge01,
        charFrameBg,
        charFrame,
        btnBox,
        btnBox2,
        btnMail,
        btnMail2,
        btnMenu,
        btnMenu2,
        winQuest,
        winGate,
        winArena,
        winRaid,
        winLab,
        winRandall,
        attrMark,
        leaderIcon,
        arrowL,
        arrowR,
        itemFrameBg,
        skillFrameBg,
        unitSelectorBg,
        blueBtn1,
        blueBtn2,
        redBtn1,
        unitTable,
        costPlate,
        mistralMap,
        battleBg,
        battleFooter,
        gachaBg,
        gachaDoor,
        townBg,
        arenaBg,
        arenaBarFrame,
        arenaBar,
        arenaBtnRank,
        arenaBtnRec,
        shopBundle,
        shopCoin,
        shopFriend,
        shopHel,
        footerBase,
        footerBtn,
        uTopEdit,
        uTopEdit2,
        uTopBox,
        uTopBox2,
        uTopMix,
        uTopMix2,
        uTopEvo,
        uTopEvo2,
        uTopEqp,
        uTopEqp2,
        uTopSell,
        uTopSell2,
        loadedUnits,
        loadedMonsters,
      ] = await Promise.all([
        loadImage("./assets/home/home_bg.jpg"),
        loadImage("./assets/common/base.jpg"),
        loadImage("./assets/header/header_ui.png"),
        loadImage("./assets/header/header_title_base.png"),
        loadImage("./assets/header/header_title_btn1.png"),
        loadImage("./assets/header/header_title_btn2.png"),
        loadImage("./assets/header/header_arena_light_01.png"),
        loadImage("./assets/home/home_badge_01.png"),
        loadImage("./assets/home/home_character_frame_bg.png"),
        loadImage("./assets/home/character_frame.png"),
        loadImage("./assets/home/home_btn_box1.png"),
        loadImage("./assets/home/home_btn_box2.png"),
        loadImage("./assets/home/home_btn_mail1.png"),
        loadImage("./assets/home/home_btn_mail2.png"),
        loadImage("./assets/home/home_btn_menu1.png"),
        loadImage("./assets/home/home_btn_menu2.png"),
        loadImage("./assets/home/home_win_quest.png"),
        loadImage("./assets/home/home_win_gate.png"),
        loadImage("./assets/home/home_win_arena.png"),
        loadImage("./assets/home/home_win_raid.png"),
        loadImage("./assets/home/home_win_smn_lab.png"),
        loadImage("./assets/home/en_home_win_randall.png"),
        loadImage("./assets/common/attribute_mark.png"),
        loadImage("./assets/common/leader_skill_icon.png"),
        loadImage("./assets/common/page_feed_arrow_l.png"),
        loadImage("./assets/common/page_feed_arrow_r.png"),
        loadImage("./assets/common/item_frame_bg.png"),
        loadImage("./assets/common/skill_frame_bg.png"),
        loadImage("./assets/common/unit_selector_label_bg.png"),
        loadImage("./assets/common/sub_ss_btn1.png"),
        loadImage("./assets/common/sub_ss_btn2.png"),
        loadImage("./assets/common/sub_ss_r_btn1.png"),
        loadImage("./assets/party_edit/unit_table.png"),
        loadImage("./assets/party_edit/plate_total_cost.png"),
        loadImage("./assets/battle/area_0001_iph5.jpg"),
        loadImage("./assets/battle/dungeon_battle_100100.jpg"),
        loadImage("./assets/battle/battle_footer_base_ip5.png"),
        loadImage("./assets/modes/gacha_rare_bg_img.png"),
        loadImage("./assets/modes/gacha_normal_door.png"),
        loadImage("./assets/modes/mytown_base.jpg"),
        loadImage("./assets/modes/arena_base.jpg"),
        loadImage("./assets/modes/arena_bar_frame.png"),
        loadImage("./assets/modes/arena_bar.png"),
        loadImage("./assets/modes/arena_btn_ranking1.png"),
        loadImage("./assets/modes/arena_btn_record1.png"),
        loadImage("./assets/modes/buy_bundle1.png"),
        loadImage("./assets/modes/buy_coin1.png"),
        loadImage("./assets/modes/friend_box_ext1.png"),
        loadImage("./assets/modes/hel_action1.png"),
        loadImage("./assets/footer/footer_base.png"),
        loadImage("./assets/footer/footer_btn.png"),
        loadImage("./assets/unit_top/unit_top_edit_btn1.png"),
        loadImage("./assets/unit_top/unit_top_edit_btn2.png"),
        loadImage("./assets/unit_top/unit_top_box_btn1.png"),
        loadImage("./assets/unit_top/unit_top_box_btn2.png"),
        loadImage("./assets/unit_top/unit_top_mix_btn1.png"),
        loadImage("./assets/unit_top/unit_top_mix_btn2.png"),
        loadImage("./assets/unit_top/unit_top_evo_btn1.png"),
        loadImage("./assets/unit_top/unit_top_evo_btn2.png"),
        loadImage("./assets/unit_top/unit_top_eqp_btn1.png"),
        loadImage("./assets/unit_top/unit_top_eqp_btn2.png"),
        loadImage("./assets/unit_top/unit_top_sell_btn1.png"),
        loadImage("./assets/unit_top/unit_top_sell_btn2.png"),
        Promise.all(Object.values(UNIT_POOL).map(loadUnitAsset)),
        Promise.all([loadMonsterAsset("0002", 1), loadMonsterAsset("0003", 2)]),
      ]);

      state.images = {
        bg, menuBg, header, headerTitleBase, headerTitleBtn1, headerTitleBtn2,
        arenaOrb, badge01, charFrameBg, charFrame,
        btnBox, btnBox2, btnMail, btnMail2, btnMenu, btnMenu2,
        winQuest, winGate, winArena, winRaid, winLab, winRandall,
        attrMark, leaderIcon, arrowL, arrowR,
        itemFrameBg, skillFrameBg, unitSelectorBg, blueBtn1, blueBtn2, redBtn1, unitTable, costPlate, mistralMap, battleBg, battleFooter, gachaBg, gachaDoor, townBg, arenaBg,
        arenaBarFrame, arenaBar, arenaBtnRank, arenaBtnRec, shopBundle, shopCoin, shopFriend, shopHel,
        footerBase, footerBtn,
        uTopEdit, uTopEdit2, uTopBox, uTopBox2, uTopMix, uTopMix2,
        uTopEvo, uTopEvo2, uTopEqp, uTopEqp2, uTopSell, uTopSell2,
      };
      for (const u of loadedUnits) state.unitAssets[u.id] = u;
      state.monsterAssets = {};
      for (const m of loadedMonsters) state.monsterAssets[m.id] = m;
      buildSquadFromPreset(state.save.squadIndex);

      state.bgm = new Audio("./assets/bgm/bgm_home_mypage.mp3");
      state.bgmBattle = new Audio("./assets/bgm/bgm_battle.mp3");
      state.ready = true;
    } catch (err) {
      state.error = err && err.message ? err.message : String(err);
    }
  }

  requestAnimationFrame(render);
  init();
})();
