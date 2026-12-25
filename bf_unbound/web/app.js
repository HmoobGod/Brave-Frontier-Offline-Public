(function () {
  "use strict";

  const WIDTH = 640;
  const HEIGHT = 1136;

  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d");

  const SQUAD_DEFS = [
    { id: "20011", name: "Ice Selena", slotX: 66 },
    { id: "30011", name: "Earth Lance", slotX: 193 },
    { id: "10011", name: "Fire Knight Vargas", slotX: 320 },
    { id: "40011", name: "Thunder Eze", slotX: 447 },
    { id: "50011", name: "Light Atro", slotX: 574 },
  ];

  const MODE_BANNERS = [
    { id: "quest", img: "winQuest", label: "Quest — Grand Gaia" },
    { id: "vortex", img: "winGate", label: "Vortex Gate" },
    { id: "arena", img: "winArena", label: "Arena" },
    { id: "randall", img: "winRandall", label: "Imperial Capital Randall" },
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
    { id: "box",  img: "btnBox",  imgDown: "btnBox2",  x: 16,  y: 164, w: 177, h: 75, label: "Present Box" },
    { id: "mail", img: "btnMail", imgDown: "btnMail2", x: 234, y: 172, w: 173, h: 58, label: "News / Mail" },
    { id: "menu", img: "btnMenu", imgDown: "btnMenu2", x: 447, y: 164, w: 177, h: 75, label: "Menu" },
  ];

  const state = {
    ready: false,
    error: null,
    images: {},
    squad: [],
    modeIndex: 0,
    activeTab: "Home",
    pressedBtnId: null,
    bgm: null,
    bgmMuted: false,
    bgmStarted: false,
    tickerText: "Welcome to Grand Gaia — Tap any hero to attack, swipe banners to switch modes",
    pointerStartX: null,
    pointerStartY: null,
  };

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
  }

  function startBgmIfNeeded() {
    if (state.bgmStarted || !state.bgm) return;
    state.bgmStarted = true;
    state.bgm.loop = true;
    state.bgm.volume = 0.45;
    state.bgm.play().catch(() => {
      state.bgmStarted = false;
    });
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
    if (state.images.header) {
      // Top 150px of header_ui.png is the authentic metallic header frame
      ctx.drawImage(state.images.header, 0, 0, 644, 150, -2, 0, 644, 150);
      // Orange EXP bar fill aligned inside EXP track
      ctx.drawImage(state.images.header, 0, 156, 110, 20, 48, 73, 102, 15);
      // Green Energy bar fill aligned inside Energy track
      ctx.drawImage(state.images.header, 146, 156, 130, 20, 48, 104, 130, 15);
    }

    // 3 Authentic lit Arena Orbs inside the ARENA orb circles
    if (state.images.arenaOrb) {
      const orbXs = [548, 574, 600];
      for (const ox of orbXs) {
        ctx.drawImage(state.images.arenaOrb, ox, 125, 22, 22);
      }
    }

    ctx.save();
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;
    ctx.font = "bold 18px sans-serif";
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.strokeText("1", 48, 56);
    ctx.fillText("1", 48, 56);
    ctx.strokeText("1", 145, 56);
    ctx.fillText("1", 145, 56);

    // Gems, Zel, Karma centered vertically inside their dark metallic slots
    ctx.textAlign = "right";
    ctx.font = "bold 18px sans-serif";
    ctx.fillStyle = "#ffe6ff";
    ctx.strokeText("5", 622, 54);
    ctx.fillText("5", 622, 54);

    ctx.fillStyle = "#ffe680";
    ctx.strokeText("10,000", 622, 84);
    ctx.fillText("10,000", 622, 84);

    ctx.fillStyle = "#8ce8ff";
    ctx.strokeText("5,000", 622, 114);
    ctx.fillText("5,000", 622, 114);
    ctx.restore();
  }

  function drawSquadStage() {
    const frameY = 252;
    if (state.images.charFrameBg) {
      ctx.drawImage(state.images.charFrameBg, -2, frameY, 644, 354);
    }
    if (state.images.charFrame) {
      ctx.drawImage(state.images.charFrame, -2, frameY, 644, 354);
    }

    for (const u of state.squad) {
      const seq = u.anims[u.currentAnim];
      if (!seq || seq.length === 0 || !u.cgg || !u.sheet) continue;
      const step = seq[u.stepIdx];
      const frame = u.cgg[step.frameIdx];
      if (!frame) continue;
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

  function drawHomeButtons() {
    for (const btn of HOME_BUTTONS) {
      const key = state.pressedBtnId === btn.id ? btn.imgDown : btn.img;
      const img = state.images[key] || state.images[btn.img];
      if (img) ctx.drawImage(img, btn.x, btn.y, btn.w, btn.h);
    }
  }

  function drawModeCarousel() {
    const mode = MODE_BANNERS[state.modeIndex];
    const img = state.images[mode.img];
    const y = 626;
    if (img) {
      const maxW = 460;
      const maxH = 310;
      const scale = Math.min(maxW / img.naturalWidth, maxH / img.naturalHeight, 1);
      const w = img.naturalWidth * scale;
      const h = img.naturalHeight * scale;
      ctx.drawImage(img, (WIDTH - w) / 2, y + (maxH - h) / 2, w, h);
    }

    ctx.save();
    ctx.fillStyle = "rgba(15, 20, 32, 0.72)";
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(46, y + 155, 28, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(WIDTH - 46, y + 155, 28, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#ffe08a";
    ctx.font = "bold 28px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("‹", 46, y + 165);
    ctx.fillText("›", WIDTH - 46, y + 165);

    MODE_BANNERS.forEach((_, idx) => {
      ctx.beginPath();
      ctx.arc(WIDTH / 2 + (idx - 1.5) * 22, y + 324, idx === state.modeIndex ? 6 : 4, 0, Math.PI * 2);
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
    ctx.fillStyle = "#fff5d6";
    ctx.font = "bold 16px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(state.tickerText, WIDTH / 2, tickerY + 25);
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

  function render() {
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

    if (state.images.bg) ctx.drawImage(state.images.bg, 0, 0, WIDTH, HEIGHT);
    drawHeader();
    drawHomeButtons();
    drawSquadStage();
    drawModeCarousel();
    drawTickerAndFooter();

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

  function handleTap(x, y) {
    startBgmIfNeeded();

    if (y >= HEIGHT - 114) {
      const idx = Math.floor(x / (WIDTH / FOOTER_TABS.length));
      const tab = FOOTER_TABS[Math.max(0, Math.min(FOOTER_TABS.length - 1, idx))];
      state.activeTab = tab.id;
      setTicker(tab.id === "Home" ? "Home Screen — Brave Frontier Unbound" : tab.id + " tab selected");
      return;
    }

    if (y >= 252 && y <= 606) {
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
        setTicker(MODE_BANNERS[state.modeIndex].label);
      } else if (x > WIDTH - 96) {
        state.modeIndex = (state.modeIndex + 1) % MODE_BANNERS.length;
        setTicker(MODE_BANNERS[state.modeIndex].label);
      } else {
        setTicker(MODE_BANNERS[state.modeIndex].label);
      }
      return;
    }

    for (const btn of HOME_BUTTONS) {
      if (x >= btn.x && x <= btn.x + btn.w && y >= btn.y && y <= btn.y + btn.h) {
        if (btn.id === "menu" && state.bgm) {
          state.bgmMuted = !state.bgmMuted;
          state.bgm.muted = state.bgmMuted;
          setTicker(state.bgmMuted ? "BGM Muted" : "BGM Playing — bgm_home_mypage");
        } else {
          setTicker(btn.label);
        }
        return;
      }
    }
  }

  canvas.addEventListener("pointerdown", (e) => {
    const pt = toCanvasCoords(e.clientX, e.clientY);
    state.pointerStartX = pt.x;
    state.pointerStartY = pt.y;
    state.pressedBtnId = null;
    for (const btn of HOME_BUTTONS) {
      if (pt.x >= btn.x && pt.x <= btn.x + btn.w && pt.y >= btn.y && pt.y <= btn.y + btn.h) {
        state.pressedBtnId = btn.id;
        break;
      }
    }
  });

  canvas.addEventListener("pointerup", (e) => {
    const pt = toCanvasCoords(e.clientX, e.clientY);
    state.pressedBtnId = null;
    if (state.pointerStartX !== null && Math.abs(pt.x - state.pointerStartX) > 48 && state.pointerStartY >= 620 && state.pointerStartY <= 970) {
      if (pt.x < state.pointerStartX) {
        state.modeIndex = (state.modeIndex + 1) % MODE_BANNERS.length;
      } else {
        state.modeIndex = (state.modeIndex + MODE_BANNERS.length - 1) % MODE_BANNERS.length;
      }
      setTicker(MODE_BANNERS[state.modeIndex].label);
    } else {
      handleTap(pt.x, pt.y);
    }
    state.pointerStartX = null;
    state.pointerStartY = null;
  });

  async function loadHero(def) {
    const [sheet, cggText, idleText, atkText] = await Promise.all([
      loadImage("./assets/unit/unit_anime_" + def.id + ".png"),
      loadText("./assets/unit/unit_cgg_" + def.id + ".csv"),
      loadText("./assets/unit/unit_idle_cgs_" + def.id + ".csv"),
      loadText("./assets/unit/unit_atk_cgs_" + def.id + ".csv"),
    ]);
    return {
      id: def.id,
      name: def.name,
      slotX: def.slotX,
      sheet,
      cgg: window.BFCgsEngine.parseCgg(cggText),
      anims: {
        idle: window.BFCgsEngine.parseCgs(idleText),
        atk: window.BFCgsEngine.parseCgs(atkText),
      },
      currentAnim: "idle",
      stepIdx: 0,
      tickInStep: 0,
    };
  }

  async function init() {
    try {
      const [
        bg,
        header,
        arenaOrb,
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
        winRandall,
        footerBase,
        footerBtn,
        squad,
      ] = await Promise.all([
        loadImage("./assets/home/home_bg.jpg"),
        loadImage("./assets/header/header_ui.png"),
        loadImage("./assets/header/header_arena_light_01.png"),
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
        loadImage("./assets/home/en_home_win_randall.png"),
        loadImage("./assets/footer/footer_base.png"),
        loadImage("./assets/footer/footer_btn.png"),
        Promise.all(SQUAD_DEFS.map(loadHero)),
      ]);

      state.images = {
        bg, header, arenaOrb, charFrameBg, charFrame,
        btnBox, btnBox2, btnMail, btnMail2, btnMenu, btnMenu2,
        winQuest, winGate, winArena, winRandall,
        footerBase, footerBtn,
      };
      state.squad = squad;
      state.bgm = new Audio("./assets/bgm/bgm_home_mypage.mp3");
      state.ready = true;
    } catch (err) {
      state.error = err && err.message ? err.message : String(err);
    }
  }

  requestAnimationFrame(render);
  init();
})();
