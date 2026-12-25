/* Brave Frontier Authentic .cgg / .cgs Skeletal Animation Parser & Canvas Renderer */
(function (global) {
  'use strict';

  function parseCgg(csvText) {
    const frames = [];
    const lines = String(csvText || '').split(/\r?\n/);
    for (const raw of lines) {
      const line = raw.trim();
      if (!line) continue;
      const nums = line.split(',').filter(s => s !== '').map(Number);
      if (nums.length < 2) continue;
      const anchorFlag = nums[0];
      const partCount = nums[1];
      const parts = [];
      for (let i = 0; i < partCount; i++) {
        const base = 2 + i * 11;
        if (base + 10 >= nums.length) break;
        parts.push({
          destX:   nums[base],
          destY:   nums[base + 1],
          flip:    nums[base + 2],
          blend:   nums[base + 3],
          opacity: nums[base + 4],
          rot:     nums[base + 5],
          srcX:    nums[base + 6],
          srcY:    nums[base + 7],
          srcW:    nums[base + 8],
          srcH:    nums[base + 9],
          page:    nums[base + 10]
        });
      }
      frames.push({ anchorFlag, parts });
    }
    return frames;
  }

  function parseCgs(csvText) {
    const timeline = [];
    const lines = String(csvText || '').split(/\r?\n/);
    for (const raw of lines) {
      const line = raw.trim();
      if (!line) continue;
      const nums = line.split(',').filter(s => s !== '').map(Number);
      if (nums.length < 4) continue;
      timeline.push({
        frameIdx: nums[0],
        offsetX:  nums[1],
        offsetY:  nums[2],
        ticks:    Math.max(1, nums[3])
      });
    }
    return timeline;
  }

  function drawCggFrame(ctx, img, frame, cx, cy, scale) {
    if (!frame || !img || !img.complete || !img.naturalWidth) return;
    const sc = scale || 1;
    // Brave Frontier CGG parts are listed front-to-back; draw back-to-front
    for (let i = frame.parts.length - 1; i >= 0; i--) {
      const p = frame.parts[i];
      if (p.srcW <= 0 || p.srcH <= 0 || p.opacity <= 0) continue;
      ctx.save();
      ctx.globalAlpha = Math.max(0, Math.min(1, p.opacity / 100));
      if (p.blend === 1) ctx.globalCompositeOperation = 'lighter';
      const dx = cx + p.destX * sc;
      const dy = cy + p.destY * sc;
      const dw = p.srcW * sc;
      const dh = p.srcH * sc;
      const flipH = (p.flip === 1 || p.flip === 3) ? -1 : 1;
      const flipV = (p.flip === 2 || p.flip === 3) ? -1 : 1;
      ctx.translate(dx + dw / 2, dy + dh / 2);
      if (p.rot) ctx.rotate((p.rot * Math.PI) / 180);
      ctx.scale(flipH, flipV);
      ctx.drawImage(img, p.srcX, p.srcY, p.srcW, p.srcH, -dw / 2, -dh / 2, dw, dh);
      ctx.restore();
    }
  }

  const api = Object.freeze({ parseCgg, parseCgs, drawCggFrame });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else global.BFCgsEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
