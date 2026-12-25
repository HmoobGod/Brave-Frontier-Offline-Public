const assert = require('assert');
const CGS = require('../web/cgs_engine.js');

const sampleCgg = [
  '0,2,-13,-47,0,0,100,0,1,3,32,47,0,-20,-11,0,0,100,0,33,238,40,17,0,',
  '0,1,-10,-40,1,1,80,15,10,20,30,40,0,'
].join('\n');

const frames = CGS.parseCgg(sampleCgg);
assert.strictEqual(frames.length, 2);
assert.strictEqual(frames[0].parts.length, 2);
assert.strictEqual(frames[0].parts[0].destX, -13);
assert.strictEqual(frames[0].parts[0].srcW, 32);
assert.strictEqual(frames[1].parts[0].flip, 1);
assert.strictEqual(frames[1].parts[0].blend, 1);
assert.strictEqual(frames[1].parts[0].opacity, 80);
assert.strictEqual(frames[1].parts[0].rot, 15);

const sampleCgs = '13,0,0,4,\n14,2,-3,10,\n';
const tl = CGS.parseCgs(sampleCgs);
assert.strictEqual(tl.length, 2);
assert.strictEqual(tl[0].frameIdx, 13);
assert.strictEqual(tl[0].ticks, 4);
assert.strictEqual(tl[1].offsetX, 2);
assert.strictEqual(tl[1].offsetY, -3);

console.log('PASS: Authentic Brave Frontier .cgg/.cgs parser tests verified');
