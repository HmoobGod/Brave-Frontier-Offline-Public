(function () {
  "use strict";

  const WIDTH = 640;
  const HEIGHT = 1136;

  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d");

  const state = {
    ready: false,
    error: null,
    images: {},
    unit: {
      id: "10011",
      name: "Fire Knight Vargas",
      cgg: null,
      anims: { idle: [], atk: [], move: [] },
      currentAnim: "idle",
      stepIdx: 0,
      tickInStep: 0,
    },
    bgm: null,
    bgmMuted: false,
    bgmStarted: false,
    toast: "Tap Vargas to play authentic .cgs Attack animation",
    toastTimer: 300,
    activeTab: "Home",
  };

  const TABS = ["Home", "Unit", "Town", "Shop", "Summon", "Social"];

  const BUTTONS = [
    { id: "box", img: "btnBox", x: 16, y: 206, w: 177, h: 75, label: "Present Box" },
    { id: "mail", img: "btnMail", x: 234, y: 214, w: 173, h: 58, label: "News / Mail" },
    { id: "menu", img: "btnMenu", x: 447, y: 206, w: 177, h: 75, label: "Menu" },
    { id: "randall", img: "randall", x: 95, y: 658, w: 450, h: 316, label: "Imperial Capital Randall" },
  ];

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

  function showToast(msg) {
    state.toast = msg;
    state.toastTimer = 180;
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

  function triggerAnim(animName) {
    if (!state.unit.anims[animName] || state.unit.anims[animName].length === 0) return;
    state.unit.currentAnim = animName;
    state.unit.stepIdx = 0;
    state.unit.tickInStep = 0;
  }

  function advanceUnitAnim() {
    const seq = state.unit.anims[state.unit.currentAnim];
    if (!seq || seq.length === 0) return;

    const step = seq[state.unit.stepIdx];
    const duration = Math.max(1, step.ticks || 4);
    state.unit.tickInStep += 1;

    if (state.unit.tickInStep >= duration) {
      state.unit.tickInStep = 0;
      state.unit.stepIdx += 1;
      if (state.unit.stepIdx >= seq.length) {
        if (state.unit.currentAnim === "atk") {
          state.unit.currentAnim = "idle";
        }
        state.unit.stepIdx = 0;
      }
    }
  }

  function drawHeader() {
    if (state.images.header) {
      ctx.drawImage(state.images.header, -2, 0, 644, 206);
    }

    ctx.save();
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "#000000";
    ctx.lineWidth = 3;
    ctx.font = "bold 20px sans-serif";
    ctx.textAlign = "left";
    ctx.strokeText("Lv. 1", 28, 42);
    ctx.fillText("Lv. 1", 28, 42);

    ctx.font = "bold 22px sans-serif";
    ctx.strokeText("Summoner", 118, 42);
    ctx.fillText("Summoner", 118, 42);

    ctx.font = "bold 18px sans-serif";
    ctx.fillStyle = "#ffe066";
    ctx.strokeText("Zel 10,000", 28, 174);
    ctx.fillText("Zel 10,000", 28, 174);

    ctx.fillStyle = "#7ce8ff";
    ctx.strokeText("Karma 5,000", 224, 174);
    ctx.fillText("Karma 5,000", 224, 174);

    ctx.fillStyle = "#ff99cc";
    ctx.strokeText("Gems 5", 460, 174);
    ctx.fillText("Gems 5", 460, 174);
    ctx.restore();
  }

  function drawSquadStage() {
    if (state.images.charFrame) {
      ctx.drawImage(state.images.charFrame, -2, 286, 644, 354);
    }

    const seq = state.unit.anims[state.unit.currentAnim];
    if (seq && seq.length > 0 && state.unit.cgg && state.images.unitSheet) {
      const step = seq[state.unit.stepIdx];
      const frame = state.unit.cgg[step.frameIdx];
      if (frame) {
        ctx.save();
        ctx.imageSmoothingEnabled = false;
        window.BFCgsEngine.drawCggFrame(
          ctx,
          state.images.unitSheet,
          frame,
          320 + step.offsetX * 2,
          500 + step.offsetY * 2,
          2.0
        );
        ctx.restore();
      }
    }

    // Authentic unit nameplate
    ctx.save();
    ctx.fillStyle = "rgba(0, 0, 0, 0.58)";
    ctx.fillRect(170, 586, 300, 34);
    ctx.strokeStyle = "rgba(255, 210, 110, 0.7)";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(170, 586, 300, 34);
    ctx.fillStyle = "#fff5d6";
    ctx.font = "bold 18px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(
      state.unit.name + " [" + state.unit.currentAnim.toUpperCase() + "]",
      320,
      609
    );
    ctx.restore();
  }

  function drawButtons() {
    for (const btn of BUTTONS) {
      const img = state.images[btn.img];
      if (img) {
        ctx.drawImage(img, btn.x, btn.y, btn.w, btn.h);
      }
    }
  }

  function drawFooter() {
    const barY = HEIGHT - 104;
    const grad = ctx.createLinearGradient(0, barY, 0, HEIGHT);
    grad.addColorStop(0, "#242834");
    grad.addColorStop(1, "#0f1118");
    ctx.fillStyle = grad;
    ctx.fillRect(0, barY, WIDTH, 104);

    ctx.strokeStyle = "#b8964c";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, barY);
    ctx.lineTo(WIDTH, barY);
    ctx.stroke();

    const tabW = WIDTH / TABS.length;
    TABS.forEach((tab, idx) => {
      const x = idx * tabW;
      const isActive = state.activeTab === tab;
      if (isActive) {
        ctx.fillStyle = "rgba(255, 196, 70, 0.2)";
        ctx.fillRect(x + 2, barY + 2, tabW - 4, 100);
      }
      ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
      ctx.lineWidth = 1;
      ctx.strokeRect(x, barY, tabW, 104);

      ctx.fillStyle = isActive ? "#ffd466" : "#d8dce8";
      ctx.font = "bold 18px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(tab, x + tabW / 2, barY + 60);
    });
  }

  function drawToast() {
    if (state.toastTimer <= 0 || !state.toast) return;
    state.toastTimer -= 1;
    const alpha = Math.min(1, state.toastTimer / 30);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = "rgba(10, 14, 24, 0.85)";
    ctx.fillRect(40, HEIGHT - 162, WIDTH - 80, 44);
    ctx.strokeStyle = "#d9ad52";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(40, HEIGHT - 162, WIDTH - 80, 44);
    ctx.fillStyle = "#ffffff";
    ctx.font = "17px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(state.toast, WIDTH / 2, HEIGHT - 134);
    ctx.restore();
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

    if (state.images.bg) {
      ctx.drawImage(state.images.bg, 0, 0, WIDTH, HEIGHT);
    }

    drawHeader();
    drawSquadStage();
    drawButtons();
    drawFooter();
    drawToast();

    advanceUnitAnim();
    requestAnimationFrame(render);
  }

  function handlePointer(clientX, clientY) {
    startBgmIfNeeded();
    const rect = canvas.getBoundingClientRect();
    const x = ((clientX - rect.left) / rect.width) * WIDTH;
    const y = ((clientY - rect.top) / rect.height) * HEIGHT;

    // Footer tabs
    if (y >= HEIGHT - 104) {
      const idx = Math.floor(x / (WIDTH / TABS.length));
      const tab = TABS[Math.max(0, Math.min(TABS.length - 1, idx))];
      state.activeTab = tab;
      showToast(tab === "Home" ? "Home Screen (Authentic Fresh M1)" : tab + " screen queued for upcoming milestone");
      return;
    }

    // Squad stage tap -> trigger authentic Vargas attack animation
    if (y >= 286 && y <= 640) {
      triggerAnim("atk");
      showToast("Fire Knight Vargas — Authentic .cgs Attack!");
      return;
    }

    // Home UI buttons
    for (const btn of BUTTONS) {
      if (x >= btn.x && x <= btn.x + btn.w && y >= btn.y && y <= btn.y + btn.h) {
        if (btn.id === "menu" && state.bgm) {
          state.bgmMuted = !state.bgmMuted;
          state.bgm.muted = state.bgmMuted;
          showToast(state.bgmMuted ? "BGM Muted" : "BGM Playing (bgm_home_mypage)");
        } else {
          showToast(btn.label + " (Authentic Drive UI)");
        }
        return;
      }
    }
  }

  canvas.addEventListener("pointerdown", (e) => {
    handlePointer(e.clientX, e.clientY);
  });

  async function init() {
    try {
      const [
        bg,
        header,
        charFrame,
        btnBox,
        btnMail,
        btnMenu,
        randall,
        unitSheet,
        cggText,
        idleText,
        atkText,
        moveText,
      ] = await Promise.all([
        loadImage("./assets/home/home_bg.jpg"),
        loadImage("./assets/header/header_ui.png"),
        loadImage("./assets/home/character_frame.png"),
        loadImage("./assets/home/home_btn_box1.png"),
        loadImage("./assets/home/home_btn_mail1.png"),
        loadImage("./assets/home/home_btn_menu1.png"),
        loadImage("./assets/home/en_home_win_randall.png"),
        loadImage("./assets/unit/unit_anime_10011.png"),
        loadText("./assets/unit/unit_cgg_10011.csv"),
        loadText("./assets/unit/unit_idle_cgs_10011.csv"),
        loadText("./assets/unit/unit_atk_cgs_10011.csv"),
        loadText("./assets/unit/unit_move_cgs_10011.csv"),
      ]);

      state.images = { bg, header, charFrame, btnBox, btnMail, btnMenu, randall, unitSheet };
      state.unit.cgg = window.BFCgsEngine.parseCgg(cggText);
      state.unit.anims.idle = window.BFCgsEngine.parseCgs(idleText);
      state.unit.anims.atk = window.BFCgsEngine.parseCgs(atkText);
      state.unit.anims.move = window.BFCgsEngine.parseCgs(moveText);

      state.bgm = new Audio("./assets/bgm/bgm_home_mypage.mp3");
      state.ready = true;
    } catch (err) {
      state.error = err && err.message ? err.message : String(err);
    }
  }

  requestAnimationFrame(render);
  init();
})();
