'use strict';

/* ============================================================
   IRON RIVALS — 像素机甲对战
   1) 基础配置 / 工具 / 输入 / 音效 / 场景
   ============================================================ */

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

const W = 640;
const H = 360;
const FLOOR = 298;
const ARENA_LEFT = 36;
const ARENA_RIGHT = 604;
const PIXEL = 3;
const GRAVITY = 980;
const MOVE_SPEED = 98;
const JUMP_SPEED = 310;
const ROUND_TIME = 60;
const MAX_HP = 100;

const clamp = (v, min, max) => Math.max(min, Math.min(max, v));
const lerp = (a, b, t) => a + (b - a) * t;
const approach = (value, target, step) => {
  if (value < target) return Math.min(value + step, target);
  return Math.max(value - step, target);
};
const rand = (min, max) => min + Math.random() * (max - min);
const pick = (arr) => arr[(Math.random() * arr.length) | 0];

function mulberry32(seed) {
  return function () {
    seed |= 0;
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const game = {
  mode: 'cpu',
  state: 'menu',
  paused: false,
  time: 0,
  timeLeft: ROUND_TIME,
  countdown: 0,
  winner: null,
  loser: null,
  endReason: '',
  koTimer: 0,
  hitPause: 0,
  shake: 0,
  callout: '',
  calloutTimer: 0,
  displayHp: [MAX_HP, MAX_HP],
  hits: [0, 0],
  p1: null,
  p2: null,
  reduceMotion: window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
};

/* ---------------- 输入 ---------------- */

const keys = new Set();
const pressed = new Set();
const BLOCKED_KEYS = new Set([
  'KeyA', 'KeyD', 'KeyW', 'KeyF', 'KeyG',
  'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown',
  'KeyK', 'KeyL', 'KeyR', 'Escape', 'Space'
]);

const down = (code) => keys.has(code);
const hit = (code) => pressed.has(code);

window.addEventListener('keydown', (event) => {
  const code = event.code;
  if (BLOCKED_KEYS.has(code)) event.preventDefault();
  if (event.repeat) return;
  keys.add(code);
  pressed.add(code);
  handleGlobalKey(code);
  if (typeof AudioEngine !== 'undefined') AudioEngine.ensure();
});

window.addEventListener('keyup', (event) => {
  keys.delete(event.code);
});

window.addEventListener('blur', () => {
  keys.clear();
  pressed.clear();
  if (game.state === 'fight' || game.state === 'countdown') pauseGame();
});

/* ---------------- 合成音效（无外部音频素材） ---------------- */

const AudioEngine = (() => {
  let ac = null;
  let master = null;
  let noiseBuffer = null;
  let enabled = true;

  try {
    enabled = localStorage.getItem('iron-rivals-sound') !== 'off';
  } catch (error) {
    enabled = true;
  }

  function ensure() {
    if (!enabled) return null;
    if (!ac) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return null;
      ac = new AudioCtx();
      master = ac.createGain();
      master.gain.value = 0.16;
      master.connect(ac.destination);
      noiseBuffer = ac.createBuffer(1, ac.sampleRate * 0.5, ac.sampleRate);
      const data = noiseBuffer.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    }
    if (ac.state === 'suspended') ac.resume();
    return ac;
  }

  function tone(freq, endFreq, duration, type, volume, delay = 0) {
    const audio = ensure();
    if (!audio) return;
    const start = audio.currentTime + delay;
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, start);
    if (endFreq && endFreq !== freq) osc.frequency.exponentialRampToValueAtTime(Math.max(20, endFreq), start + duration);
    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(volume, start + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);
    osc.connect(gain);
    gain.connect(master);
    osc.start(start);
    osc.stop(start + duration + 0.02);
  }

  function noise(duration, volume, delay = 0, cutoff = 1800) {
    const audio = ensure();
    if (!audio) return;
    const start = audio.currentTime + delay;
    const source = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    const gain = audio.createGain();
    source.buffer = noiseBuffer;
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(cutoff, start);
    filter.frequency.exponentialRampToValueAtTime(300, start + duration);
    gain.gain.setValueAtTime(volume, start);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);
    source.connect(filter);
    filter.connect(gain);
    gain.connect(master);
    source.start(start);
    source.stop(start + duration + 0.02);
  }

  function play(name) {
    if (!enabled) return;
    switch (name) {
      case 'swing':
        tone(240, 70, 0.1, 'sawtooth', 0.1);
        noise(0.06, 0.035, 0, 900);
        break;
      case 'hit':
        tone(110, 42, 0.14, 'square', 0.18);
        noise(0.13, 0.16, 0, 1600);
        break;
      case 'guard':
        tone(1280, 720, 0.07, 'triangle', 0.12);
        noise(0.05, 0.07, 0, 3000);
        break;
      case 'jump':
        tone(150, 330, 0.12, 'square', 0.055);
        break;
      case 'land':
        noise(0.08, 0.06, 0, 500);
        break;
      case 'ko':
        tone(210, 32, 0.85, 'sawtooth', 0.2);
        noise(0.5, 0.12, 0.02, 1200);
        break;
      case 'count':
        tone(490, 490, 0.06, 'square', 0.07);
        break;
      case 'fight':
        tone(520, 780, 0.1, 'square', 0.08);
        tone(780, 1040, 0.12, 'square', 0.07, 0.1);
        break;
      case 'select':
        tone(560, 880, 0.08, 'square', 0.07);
        break;
      case 'win':
        tone(523, 523, 0.1, 'square', 0.07);
        tone(659, 659, 0.1, 'square', 0.07, 0.11);
        tone(784, 784, 0.12, 'square', 0.07, 0.22);
        tone(1046, 1046, 0.24, 'square', 0.08, 0.34);
        break;
      case 'pause':
        tone(340, 220, 0.08, 'square', 0.05);
        break;
      case 'timeup':
        tone(420, 420, 0.1, 'square', 0.07);
        tone(330, 330, 0.1, 'square', 0.07, 0.14);
        tone(220, 110, 0.42, 'sawtooth', 0.12, 0.28);
        break;
    }
  }

  function setEnabled(value) {
    enabled = value;
    try {
      localStorage.setItem('iron-rivals-sound', value ? 'on' : 'off');
    } catch (error) { /* storage may be unavailable */ }
    if (enabled) {
      ensure();
      play('select');
    }
  }

  return { ensure, play, setEnabled, get enabled() { return enabled; } };
})();

/* ---------------- 场景资源（全部程序化绘制） ---------------- */

const scene = {
  stars: [],
  farBuildings: [],
  midBuildings: [],
  clouds: [],
  embers: []
};

function buildScene() {
  const rng = mulberry32(20261206);
  for (let i = 0; i < 74; i++) {
    scene.stars.push({
      x: Math.floor(rng() * W),
      y: Math.floor(rng() * 165) + 10,
      size: rng() > 0.82 ? 2 : 1,
      phase: rng() * Math.PI * 2,
      speed: 0.7 + rng() * 1.8
    });
  }

  for (let i = 0; i < 25; i++) {
    const w = 16 + Math.floor(rng() * 38);
    const h = 30 + Math.floor(rng() * 96);
    scene.farBuildings.push({
      x: -8 + Math.floor(rng() * (W + 16)),
      y: 294 - h,
      w,
      h,
      color: rng() > 0.45 ? '#17182c' : '#1b1b31',
      windows: makeWindows(rng, w, h, 0.48, '#ffb36b', 0.3)
    });
  }

  for (let i = 0; i < 14; i++) {
    const w = 34 + Math.floor(rng() * 62);
    const h = 54 + Math.floor(rng() * 118);
    scene.midBuildings.push({
      x: -14 + Math.floor(rng() * (W + 28)),
      y: 301 - h,
      w,
      h,
      color: rng() > 0.5 ? '#0f1322' : '#111525',
      windows: makeWindows(rng, w, h, 0.35, rng() > 0.5 ? '#7fe8ff' : '#ffb36b', 0.45),
      antenna: rng() > 0.62 ? 8 + Math.floor(rng() * 20) : 0,
      roofLight: rng() > 0.55 ? (rng() > 0.5 ? '#6ee7ff' : '#ff6577') : null
    });
  }

  for (let i = 0; i < 7; i++) {
    scene.clouds.push({
      x: rng() * W,
      y: 36 + rng() * 112,
      w: 38 + rng() * 72,
      speed: 1.5 + rng() * 4.5,
      alpha: 0.035 + rng() * 0.055
    });
  }

  for (let i = 0; i < 44; i++) {
    scene.embers.push({
      x: rng() * W,
      y: 80 + rng() * 210,
      size: rng() > 0.8 ? 2 : 1,
      speed: 2 + rng() * 8,
      phase: rng() * Math.PI * 2,
      color: rng() > 0.7 ? '#6ee7ff' : '#ffb36b'
    });
  }
}

function makeWindows(rng, width, height, litChance, color, alpha) {
  const windows = [];
  for (let y = 7; y < height - 5; y += 7) {
    for (let x = 4; x < width - 4; x += 6) {
      if (rng() < litChance) {
        windows.push({
          x,
          y,
          size: rng() > 0.75 ? 2 : 1,
          color,
          alpha: alpha * (0.5 + rng() * 0.5),
          phase: rng() * Math.PI * 2
        });
      }
    }
  }
  return windows;
}
buildScene();

function drawSky(time) {
  const bands = 20;
  const colors = ['#070a18', '#0b1024', '#11132c', '#191733', '#241a3b', '#341d43',
    '#482147', '#5f2848', '#7b3048', '#963b48', '#b04947', '#c75b4d', '#dd7055',
    '#eb865c', '#f39a62', '#f6ad6d', '#f5bd78', '#f0c985', '#e9d190', '#e2d69a'];
  const bandH = 286 / bands;
  for (let i = 0; i < bands; i++) {
    ctx.fillStyle = colors[i];
    ctx.fillRect(0, Math.floor(i * bandH), W, Math.ceil(bandH) + 1);
  }

  // 故障感横向扫描带
  ctx.globalAlpha = 0.055;
  ctx.fillStyle = '#f8d7a3';
  ctx.fillRect(0, 138, W, 2);
  ctx.fillRect(0, 204, W, 1);
  ctx.globalAlpha = 1;

  for (const star of scene.stars) {
    const twinkle = 0.35 + 0.65 * Math.abs(Math.sin(time * star.speed + star.phase));
    ctx.globalAlpha = twinkle * 0.75;
    ctx.fillStyle = star.size === 2 ? '#fff7dc' : '#ccecff';
    ctx.fillRect(star.x, star.y, star.size, star.size);
  }
  ctx.globalAlpha = 1;
}

function drawPixelSun(x, y, radius) {
  ctx.globalAlpha = 0.12;
  ctx.fillStyle = '#ffd08a';
  for (let r = radius + 18; r > radius; r -= 6) {
    const rows = Math.ceil(r * 2 / 6);
    for (let i = 0; i < rows; i++) {
      const yy = -r + i * 6;
      const half = Math.sqrt(Math.max(0, r * r - yy * yy));
      ctx.fillRect(Math.round(x - half), Math.round(y + yy), Math.round(half * 2), 4);
    }
  }
  ctx.globalAlpha = 1;

  for (let yy = -radius; yy <= radius; yy += 2) {
    const half = Math.sqrt(Math.max(0, radius * radius - yy * yy));
    ctx.fillStyle = yy < 0 ? '#ffd58d' : '#ffb271';
    ctx.fillRect(Math.round(x - half), Math.round(y + yy), Math.round(half * 2), 2);
  }

  ctx.fillStyle = 'rgba(68, 31, 70, 0.38)';
  for (let yy = -8; yy < radius; yy += 12) {
    const half = Math.sqrt(Math.max(0, radius * radius - yy * yy));
    ctx.fillRect(Math.round(x - half), Math.round(y + yy), Math.round(half * 2), 5);
  }
}

function drawClouds(time, color) {
  for (const cloud of scene.clouds) {
    const x = ((cloud.x + time * cloud.speed) % (W + cloud.w + 40)) - cloud.w - 20;
    ctx.globalAlpha = cloud.alpha;
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(cloud.y + 5), Math.round(cloud.w), 5);
    ctx.fillRect(Math.round(x + cloud.w * 0.14), Math.round(cloud.y), Math.round(cloud.w * 0.56), 5);
    ctx.fillRect(Math.round(x + cloud.w * 0.48), Math.round(cloud.y + 2), Math.round(cloud.w * 0.34), 4);
    ctx.fillRect(Math.round(x + cloud.w * 0.06), Math.round(cloud.y + 9), Math.round(cloud.w * 0.76), 3);
  }
  ctx.globalAlpha = 1;
}

function drawSearchlights(time) {
  const beams = [
    { x: 106, angle: -1.22 + Math.sin(time * 0.23) * 0.24 },
    { x: 552, angle: -1.96 + Math.sin(time * 0.19 + 2) * 0.2 }
  ];
  ctx.save();
  ctx.globalAlpha = 0.055;
  for (const beam of beams) {
    const length = 330;
    ctx.fillStyle = '#bdefff';
    ctx.beginPath();
    ctx.moveTo(beam.x, 296);
    ctx.lineTo(beam.x + Math.cos(beam.angle - 0.055) * length, 296 + Math.sin(beam.angle - 0.055) * length);
    ctx.lineTo(beam.x + Math.cos(beam.angle + 0.055) * length, 296 + Math.sin(beam.angle + 0.055) * length);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
}

function drawCityLayer(buildings, time, offsetY = 0) {
  for (const building of buildings) {
    ctx.fillStyle = building.color;
    ctx.fillRect(building.x, Math.round(building.y + offsetY), building.w, building.h);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.035)';
    ctx.fillRect(building.x, Math.round(building.y + offsetY), 1, building.h);
    ctx.fillStyle = '#090c15';
    ctx.fillRect(building.x, Math.round(building.y + offsetY), building.w, 2);

    for (const win of building.windows) {
      const flicker = win.phase > 4.2
        ? (Math.sin(time * 2.4 + win.phase) > 0.1 ? 1 : 0.2)
        : 1;
      ctx.globalAlpha = win.alpha * flicker;
      ctx.fillStyle = win.color;
      ctx.fillRect(building.x + win.x, Math.round(building.y + offsetY + win.y), win.size, win.size);
    }
    ctx.globalAlpha = 1;

    if (building.antenna) {
      ctx.fillStyle = building.color;
      ctx.fillRect(building.x + Math.floor(building.w * 0.68), Math.round(building.y + offsetY - building.antenna), 1, building.antenna);
      ctx.fillStyle = Math.sin(time * 2 + building.x) > 0.5 ? '#ff6577' : '#5c2634';
      ctx.fillRect(building.x + Math.floor(building.w * 0.68), Math.round(building.y + offsetY - building.antenna - 2), 2, 2);
    }
    if (building.roofLight) {
      ctx.globalAlpha = 0.65 + Math.sin(time * 3 + building.x) * 0.2;
      ctx.fillStyle = building.roofLight;
      ctx.fillRect(building.x + 3, Math.round(building.y + offsetY + building.h - 3), Math.max(6, building.w - 6), 1);
      ctx.globalAlpha = 1;
    }
  }
}

function drawArenaBackdrop(time) {
  // 屋顶设备与护栏
  const vents = [
    { x: 8, y: 246, w: 54, h: 42 },
    { x: 574, y: 236, w: 60, h: 52 }
  ];
  for (const vent of vents) {
    ctx.fillStyle = '#0a0e16';
    ctx.fillRect(vent.x - 2, vent.y - 2, vent.w + 4, vent.h + 4);
    ctx.fillStyle = '#1a2633';
    ctx.fillRect(vent.x, vent.y, vent.w, vent.h);
    ctx.fillStyle = '#273b4c';
    ctx.fillRect(vent.x, vent.y, vent.w, 3);
    ctx.fillStyle = '#0a1119';
    for (let i = 0; i < 5; i++) {
      ctx.fillRect(vent.x + 7, vent.y + 10 + i * 5, vent.w - 14, 2);
    }
    ctx.fillStyle = time % 2 < 1 ? '#ff6577' : '#5a2731';
    ctx.fillRect(vent.x + vent.w - 7, vent.y + 5, 2, 2);
  }

  // 悬挂电缆
  ctx.strokeStyle = 'rgba(4, 8, 13, 0.9)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(0, 66);
  ctx.quadraticCurveTo(186, 94, 338, 68);
  ctx.quadraticCurveTo(490, 43, 640, 86);
  ctx.stroke();

  // 左侧霓虹告示牌
  ctx.fillStyle = '#080d15';
  ctx.fillRect(44, 112, 55, 30);
  ctx.strokeStyle = '#284252';
  ctx.strokeRect(44.5, 112.5, 54, 29);
  ctx.fillStyle = '#6ee7ff';
  ctx.font = 'bold 8px "Courier New", monospace';
  ctx.textAlign = 'center';
  ctx.fillText('SECTOR', 71, 123);
  ctx.fillStyle = '#ff6577';
  ctx.font = 'bold 12px "Courier New", monospace';
  ctx.fillText('07', 71, 136);
  ctx.textAlign = 'left';
  ctx.globalAlpha = 0.18 + Math.sin(time * 1.8) * 0.05;
  ctx.fillStyle = '#6ee7ff';
  ctx.fillRect(48, 138, 47, 1);
  ctx.globalAlpha = 1;
}

function drawRooftop(time) {
  // 楼顶立面
  ctx.fillStyle = '#101722';
  ctx.fillRect(0, FLOOR, W, H - FLOOR);
  ctx.fillStyle = '#233746';
  ctx.fillRect(0, FLOOR, W, 3);
  ctx.fillStyle = '#385065';
  ctx.fillRect(0, FLOOR, W, 1);

  // 左右阵营的霓虹边缘
  ctx.fillStyle = '#6ee7ff';
  ctx.globalAlpha = 0.8;
  ctx.fillRect(0, FLOOR - 1, W / 2, 1);
  ctx.fillStyle = '#ff6577';
  ctx.fillRect(W / 2, FLOOR - 1, W / 2, 1);
  ctx.globalAlpha = 1;

  // 地砖线
  ctx.fillStyle = '#0a1018';
  for (let x = 0; x <= W; x += 40) {
    ctx.fillRect(x, FLOOR + 4, 1, H - FLOOR);
  }
  ctx.fillStyle = 'rgba(110, 231, 255, 0.06)';
  for (let x = 20; x < W; x += 80) {
    ctx.fillRect(x, FLOOR + 4, 1, H - FLOOR);
  }
  ctx.fillStyle = '#1a2937';
  ctx.fillRect(0, FLOOR + 30, W, 1);
  ctx.fillRect(0, FLOOR + 48, W, 1);

  // 中央地面编号
  ctx.globalAlpha = 0.09;
  ctx.fillStyle = '#b9dbe4';
  ctx.font = 'bold 24px "Courier New", monospace';
  ctx.textAlign = 'center';
  ctx.fillText('R-07', W / 2, FLOOR + 47);
  ctx.textAlign = 'left';
  ctx.globalAlpha = 1;

  // 警示条
  ctx.globalAlpha = 0.22;
  ctx.fillStyle = '#ffd166';
  for (let x = 14; x < W; x += 18) {
    ctx.fillRect(x, FLOOR + 17, 8, 2);
  }
  ctx.globalAlpha = 1;

  // 底部氛围管
  ctx.fillStyle = '#060910';
  ctx.fillRect(0, H - 9, W, 9);
  ctx.fillStyle = 'rgba(110, 231, 255, 0.35)';
  ctx.fillRect(0, H - 10, W, 1);
  ctx.globalAlpha = 0.12 + Math.sin(time * 2) * 0.03;
  ctx.fillStyle = '#6ee7ff';
  ctx.fillRect(0, H - 7, W, 1);
  ctx.globalAlpha = 1;
}

function drawAmbientEmbers(time) {
  for (const ember of scene.embers) {
    const drift = (ember.y - time * ember.speed + 260) % 260 + 50;
    const x = ember.x + Math.sin(time * 0.8 + ember.phase) * 5;
    const alpha = 0.18 + 0.22 * Math.abs(Math.sin(time * 1.3 + ember.phase));
    ctx.globalAlpha = alpha;
    ctx.fillStyle = ember.color;
    ctx.fillRect(Math.round(x), Math.round(drift), ember.size, ember.size);
  }
  ctx.globalAlpha = 1;
}

function drawBackground(time) {
  drawSky(time);
  drawPixelSun(486, 128, 38);
  drawClouds(time, '#f3c19b');
  drawSearchlights(time);
  drawCityLayer(scene.farBuildings, time);
  drawClouds(time + 40, '#d7a1b0');
  drawCityLayer(scene.midBuildings, time + 1.7);
  drawArenaBackdrop(time);
  drawAmbientEmbers(time);
  drawRooftop(time);
}

/* ============================================================
   2) 机甲实体 / 像素骨架动画 / 战斗判定
   ============================================================ */

const PALETTES = {
  p1: {
    outline: '#050b12',
    dark: '#15384c',
    main: '#2f718c',
    light: '#8bdde9',
    accent: '#ffd166',
    eye: '#eaffb0',
    glow: '#7df5ff',
    beam: '#d9ffff'
  },
  p2: {
    outline: '#12060c',
    dark: '#4d1b2b',
    main: '#9d3446',
    light: '#ff989b',
    accent: '#ffd166',
    eye: '#ffeab0',
    glow: '#ff6d88',
    beam: '#ffe4e8'
  }
};

const ATTACK_DURATION = 0.34;
const ATTACK_ACTIVE_START = 0.1;
const ATTACK_ACTIVE_END = 0.24;

class Mech {
  constructor(index, name, palette, isCPU = false) {
    this.index = index;
    this.name = name;
    this.palette = palette;
    this.isCPU = isCPU;
    this.spawnX = index === 0 ? 196 : 444;
    this.spawnFacing = index === 0 ? 1 : -1;
    this.reset();
  }

  reset() {
    this.x = this.spawnX;
    this.y = FLOOR;
    this.vx = 0;
    this.vy = 0;
    this.facing = this.spawnFacing;
    this.hp = MAX_HP;
    this.onGround = true;
    this.attackElapsed = -1;
    this.attackCooldown = 0;
    this.attackHit = false;
    this.guarding = false;
    this.hurtTimer = 0;
    this.animTime = 0;
    this.walkPhase = 0;
    this.footstepTimer = 0;
    this.isKO = false;
    this.koTimer = 0;
    this.victory = false;
    this.aiTimer = 0.4;
    this.aiGuardTimer = 0;
    this.aiGuardCooldown = 0;
    this.aiJumpTimer = 2;
  }

  get attackBox() {
    const reach = 62;
    return {
      x: this.facing > 0 ? this.x + 12 : this.x - 12 - reach,
      y: this.y - 78,
      w: reach,
      h: 46
    };
  }

  get hurtBox() {
    return {
      x: this.x - 23,
      y: this.y - 92,
      w: 46,
      h: 86
    };
  }

  startAttack() {
    this.attackElapsed = 0;
    this.attackHit = false;
    this.guarding = false;
    this.vx += this.facing * 22;
    AudioEngine.play('swing');
  }

  takeHit(attacker) {
    if (this.isKO) return;

    const guarded = this.guarding && this.onGround;
    const dir = attacker.x <= this.x ? 1 : -1;
    const damage = guarded ? 3 : 10;
    this.hp = Math.max(0, this.hp - damage);
    this.hurtTimer = guarded ? 0.08 : 0.24;
    this.attackElapsed = -1;
    this.attackCooldown = 0.18;
    this.guarding = false;

    const hitX = this.x + dir * (guarded ? 23 : 13);
    const hitY = this.y - (guarded ? 50 : 58);

    if (guarded) {
      this.vx = dir * 46;
      this.vy = 0;
      game.hitPause = Math.max(game.hitPause, 0.035);
      game.shake = Math.max(game.shake, 3);
      spawnSparks(hitX, hitY, dir, this.palette.glow, 9, 'guard');
      addFloatText(hitX, hitY - 16, 'GUARD', this.palette.glow, 0.65);
      AudioEngine.play('guard');
      attacker.vx -= attacker.facing * 38;
    } else {
      this.vx = dir * 148;
      this.vy = -86;
      game.hitPause = Math.max(game.hitPause, 0.075);
      game.shake = Math.max(game.shake, 7);
      spawnSparks(hitX, hitY, dir, '#ffd166', 16, 'hit');
      addFloatText(hitX, hitY - 18, '-' + damage, '#fff1c2', 0.65);
      AudioEngine.play('hit');
      attacker.vx -= attacker.facing * 28;
    }

    game.hits[attacker.index] += 1;

    if (this.hp <= 0) {
      this.isKO = true;
      this.koTimer = 0;
      this.vy = -150;
      this.vx = dir * 165;
      game.state = 'ko';
      game.winner = attacker;
      game.loser = this;
      game.endReason = 'ko';
      game.koTimer = 0;
      game.shake = Math.max(game.shake, 12);
      spawnExplosion(this.x, this.y - 48, this.palette);
      attacker.victory = true;
      AudioEngine.play('ko');
    }
  }

  applyPhysics(dt) {
    this.vy += GRAVITY * dt;
    this.x += this.vx * dt;
    this.y += this.vy * dt;

    if (this.x < ARENA_LEFT + 15) {
      this.x = ARENA_LEFT + 15;
      this.vx = Math.max(0, this.vx);
    } else if (this.x > ARENA_RIGHT - 15) {
      this.x = ARENA_RIGHT - 15;
      this.vx = Math.min(0, this.vx);
    }

    if (this.y >= FLOOR) {
      if (!this.onGround && this.vy > 210) {
        spawnDust(this.x, FLOOR - 2, this.facing, 7);
        if (!this.isCPU) AudioEngine.play('land');
      }
      this.y = FLOOR;
      this.vy = 0;
      this.onGround = true;
    } else {
      this.onGround = false;
    }
  }

  update(dt, foe, control) {
    this.animTime += dt;
    this.attackCooldown = Math.max(0, this.attackCooldown - dt);
    this.hurtTimer = Math.max(0, this.hurtTimer - dt);
    this.aiTimer = Math.max(0, this.aiTimer - dt);
    this.aiGuardCooldown = Math.max(0, this.aiGuardCooldown - dt);

    if (this.isKO) {
      this.koTimer += dt;
      this.guarding = false;
      this.vx = approach(this.vx, 0, 300 * dt);
      this.applyPhysics(dt);
      return;
    }

    if (game.state !== 'fight') {
      this.guarding = false;
      this.vx = approach(this.vx, 0, 680 * dt);
      this.applyPhysics(dt);
      this.walkPhase = 0;
      return;
    }

    if (this.hurtTimer <= 0 && this.attackElapsed < 0) {
      this.facing = foe.x >= this.x ? 1 : -1;
    }

    const canAct = this.hurtTimer <= 0;
    this.guarding = !!(canAct && control.guard && this.onGround && this.attackElapsed < 0);

    if (canAct && control.attack && this.attackElapsed < 0 && this.attackCooldown <= 0 && !this.guarding) {
      this.startAttack();
    }

    let move = 0;
    if (canAct && this.attackElapsed < 0) {
      if (control.left) move -= 1;
      if (control.right) move += 1;
    }
    if (this.guarding) move *= 0.26;

    if (canAct && control.jump && this.onGround && this.attackElapsed < 0 && !this.guarding) {
      this.vy = -JUMP_SPEED;
      this.onGround = false;
      spawnDust(this.x, FLOOR - 2, this.facing, 6);
      if (!this.isCPU) AudioEngine.play('jump');
    }

    if (this.hurtTimer > 0) {
      this.vx = approach(this.vx, 0, 110 * dt);
    } else {
      const targetSpeed = move * MOVE_SPEED * (this.guarding ? 0.7 : 1);
      this.vx = approach(this.vx, targetSpeed, (this.onGround ? 940 : 410) * dt);
    }

    this.applyPhysics(dt);

    if (this.onGround && Math.abs(this.vx) > 20 && this.attackElapsed < 0) {
      this.walkPhase += Math.abs(this.vx) * dt * 0.13;
      this.footstepTimer -= dt;
      if (this.footstepTimer <= 0) {
        this.footstepTimer = 0.17;
        spawnDust(this.x - this.facing * 9, FLOOR - 2, -this.facing, 1);
      }
    }

    if (this.attackElapsed >= 0) {
      this.attackElapsed += dt;
      if (
        !this.attackHit &&
        this.attackElapsed >= ATTACK_ACTIVE_START &&
        this.attackElapsed <= ATTACK_ACTIVE_END &&
        rectsOverlap(this.attackBox, foe.hurtBox)
      ) {
        this.attackHit = true;
        foe.takeHit(this);
      }
      if (this.attackElapsed >= ATTACK_DURATION) {
        this.attackElapsed = -1;
        this.attackCooldown = 0.13;
      }
    }
  }

  drawShadow() {
    const altitude = Math.max(0, FLOOR - this.y);
    const factor = clamp(1 - altitude / 320, 0.4, 1);
    const w = Math.round((36 + 18 * factor) / 2) * 2;
    const x = Math.round(this.x - w / 2);
    const y = FLOOR + 1;
    ctx.globalAlpha = 0.34 * factor;
    ctx.fillStyle = '#03060a';
    ctx.fillRect(x + 8, y, w - 16, 4);
    ctx.fillRect(x + 3, y + 1, w - 6, 2);
    ctx.fillRect(x + 14, y - 1, w - 28, 6);
    ctx.globalAlpha = 1;
  }

  draw(time) {
    this.drawShadow();

    const palette = this.palette;
    const flash = this.hurtTimer > 0 && Math.floor(time * 52) % 2 === 0;
    const C = flash
      ? {
          outline: palette.outline,
          dark: '#a9c5cc',
          main: '#f4ffff',
          light: '#ffffff',
          accent: '#fff9d9',
          eye: '#ffffff',
          glow: '#ffffff',
          beam: '#ffffff'
        }
      : palette;

    const walking = this.onGround && Math.abs(this.vx) > 16 && this.attackElapsed < 0 && !this.guarding;
    const airborne = !this.onGround;
    const stride = walking ? Math.sin(this.walkPhase) : 0;
    const legSwing = Math.round(stride * 2);
    const liftBack = walking ? Math.max(0, -Math.round(stride * 1.4)) : 0;
    const liftFront = walking ? Math.max(0, Math.round(stride * 1.4)) : 0;
    const idleBob = !walking && this.onGround ? Math.round((Math.sin(time * 2.4 + this.index * 1.7) + 1) * 0.5) : 0;
    const sink = this.isKO ? Math.min(6, this.koTimer * 34) : 0;
    const lean = this.hurtTimer > 0 ? -2 : (this.attackElapsed >= 0 ? 1 : 0);

    ctx.save();
    ctx.translate(
      Math.round(this.x + lean),
      Math.round(this.y + sink + idleBob)
    );
    ctx.scale(this.facing * PIXEL, PIXEL);

    const px = (x, y, w, h, color) => {
      ctx.fillStyle = color;
      ctx.fillRect(x, y, w, h);
    };
    const box = (x, y, w, h, color) => {
      px(x - 1, y - 1, w + 2, h + 2, C.outline);
      px(x, y, w, h, color);
    };

    const legOffsetY = airborne ? -1 : 0;

    // 后侧腿
    box(-10 + legSwing, -15 + legOffsetY, 6, 11, C.dark);
    box(-12 + legSwing, -4 - liftBack + legOffsetY, 9, 4, C.dark);
    px(-10 + legSwing, -2 - liftBack + legOffsetY, 5, 1, C.outline);
    // 前侧腿
    box(2 - legSwing, -15 + legOffsetY, 6, 11, C.main);
    box(1 - legSwing, -4 - liftFront + legOffsetY, 10, 4, C.light);
    px(3 - legSwing, -2 - liftFront + legOffsetY, 6, 1, C.outline);

    // 背包与散热口
    box(-13, -25, 5, 10, C.dark);
    px(-12, -23, 2, 1, C.light);
    px(-12, -20, 2, 1, C.light);
    px(-12, -17, 2, 1, C.accent);

    // 后侧手臂
    box(-12, -22, 3, 8, C.dark);
    px(-13, -15, 4, 3, C.dark);

    // 腿部连接 / 髋甲
    px(-7, -17, 14, 3, C.outline);
    px(-6, -16, 12, 2, C.dark);
    px(-4, -15, 8, 1, C.main);

    // 躯干
    box(-8, -26, 16, 11, C.main);
    px(-7, -25, 14, 2, C.light);
    px(-8, -19, 16, 3, C.dark);
    px(1, -24, 5, 6, C.light);
    px(2, -23, 3, 4, C.main);
    px(-1, -23, 3, 3, C.accent);
    px(0, -22, 1, 1, '#fff7d2');

    // 肩甲
    box(-11, -27, 6, 7, C.dark);
    px(-10, -26, 4, 1, C.light);
    box(5, -27, 8, 7, C.main);
    px(6, -26, 6, 1, C.light);
    px(10, -23, 2, 2, C.accent);

    // 头部
    px(-2, -28, 4, 2, C.outline);
    box(-5, -36, 10, 9, C.main);
    px(-4, -35, 8, 2, C.light);
    px(0, -33, 4, 2, this.isKO ? C.dark : C.eye);
    px(2, -33, 2, 1, this.isKO ? C.main : '#ffffff');
    px(-4, -30, 2, 2, C.dark);
    px(-4, -38, 1, 2, C.accent);
    if (!this.isKO) {
      ctx.globalAlpha = 0.65 + Math.sin(time * 5) * 0.2;
      px(1, -33, 1, 1, C.glow);
      ctx.globalAlpha = 1;
    }

    // 前侧手臂 / 武器 / 防御
    if (this.guarding) {
      box(5, -24, 9, 3, C.main);
      px(6, -23, 7, 1, C.light);

      box(10, -32, 7, 28, C.dark);
      px(11, -30, 5, 24, C.dark);
      ctx.globalAlpha = 0.8 + Math.sin(time * 18) * 0.1;
      px(12, -29, 3, 22, C.glow);
      px(13, -27, 1, 18, '#ffffff');
      px(11, -32, 5, 2, C.light);
      px(11, -5, 5, 2, C.light);
      ctx.globalAlpha = 1;
    } else if (this.attackElapsed >= 0) {
      const p = this.attackElapsed;
      const thrust = p < 0.06 ? 5 : (p < 0.26 ? 9 : 6);
      box(8, -24, thrust, 4, C.main);
      px(8, -23, thrust - 1, 1, C.light);
      box(8 + thrust, -24, 4, 4, C.dark);
      px(9 + thrust, -23, 2, 2, C.accent);

      if (p > 0.045 && p < 0.3) {
        const bladeX = 13 + thrust;
        px(bladeX, -25, 2, 6, C.outline);
        px(bladeX + 1, -24, 11, 4, C.outline);
        px(bladeX + 2, -23, 9, 2, C.glow);
        px(bladeX + 3, -23, 7, 1, C.beam);

        ctx.globalAlpha = clamp((0.3 - p) / 0.1, 0, 1) * 0.85;
        for (let i = 0; i < 11; i++) {
          const angle = -1.15 + (i / 10) * 1.42;
          const radius = 25;
          const sx = Math.round(8 + Math.cos(angle) * radius);
          const sy = Math.round(-24 + Math.sin(angle) * radius);
          px(sx, sy, 2, 2, C.glow);
          if (i % 2 === 0) px(sx + 1, sy + 1, 1, 1, C.beam);
        }
        ctx.globalAlpha = 1;
      }
    } else if (this.victory) {
      box(7, -36, 5, 12, C.main);
      px(8, -36, 3, 2, C.light);
      box(7, -39, 6, 4, C.dark);
      px(9, -38, 2, 2, C.accent);
      ctx.globalAlpha = 0.8;
      px(14 + Math.round(Math.sin(time * 6) * 2), -35, 1, 1, C.glow);
      px(2, -41 + Math.round(Math.cos(time * 5) * 2), 1, 1, C.glow);
      ctx.globalAlpha = 1;
    } else {
      box(8, -22, 4, 9, C.main);
      px(9, -21, 2, 1, C.light);
      box(8, -15, 4, 3, C.dark);
      px(10, -18, 3, 2, C.accent);
    }

    // 跳跃推进火焰
    if (!this.onGround && !this.isKO) {
      ctx.globalAlpha = 0.85;
      px(-12, -16, 3, 3, C.glow);
      px(-11, -13, 2, 3, C.accent);
      px(-10, -10, 1, 2, C.glow);
      ctx.globalAlpha = 1;
    }

    // 倒地时冒出的短路电火花
    if (this.isKO && Math.floor(time * 10) % 3 === 0) {
      px(3, -20, 1, 3, C.glow);
      px(2, -22, 3, 1, C.beam);
    }

    ctx.restore();
  }
}

function rectsOverlap(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

/* ============================================================
   3) 粒子 / 飘字 / 冲击环 / HUD
   ============================================================ */

const particles = [];
const floatTexts = [];
const rings = [];

function spawnSparks(x, y, dir, color, count, kind) {
  for (let i = 0; i < count; i++) {
    const angle = rand(-Math.PI, Math.PI);
    const speed = kind === 'guard' ? rand(35, 105) : rand(55, 190);
    particles.push({
      x,
      y,
      vx: Math.cos(angle) * speed + dir * rand(10, 60),
      vy: Math.sin(angle) * speed - rand(10, 60),
      life: rand(0.18, 0.46),
      maxLife: 0.46,
      size: Math.random() > 0.72 ? 2 : 1,
      color: Math.random() > 0.3 ? color : '#ffffff',
      gravity: 360,
      drag: 0.015,
      additive: true
    });
  }
  spawnRing(x, y, color, kind === 'guard' ? 18 : 26, 0.22);
}

function spawnDust(x, y, dir, count) {
  for (let i = 0; i < count; i++) {
    particles.push({
      x: x + rand(-5, 5),
      y: y + rand(-2, 1),
      vx: rand(-18, 18) + dir * rand(4, 22),
      vy: rand(-24, -7),
      life: rand(0.28, 0.55),
      maxLife: 0.55,
      size: Math.random() > 0.55 ? 2 : 1,
      color: Math.random() > 0.5 ? '#7e8e91' : '#b7c4c1',
      gravity: -12,
      drag: 0.04,
      additive: false
    });
  }
}

function spawnExplosion(x, y, palette) {
  for (let i = 0; i < 34; i++) {
    const angle = rand(-Math.PI, Math.PI);
    const speed = rand(45, 265);
    particles.push({
      x: x + rand(-8, 8),
      y: y + rand(-12, 12),
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed - rand(15, 85),
      life: rand(0.35, 0.95),
      maxLife: 0.95,
      size: Math.random() > 0.65 ? 3 : (Math.random() > 0.4 ? 2 : 1),
      color: Math.random() > 0.5 ? palette.glow : (Math.random() > 0.45 ? palette.accent : '#ffffff'),
      gravity: 250,
      drag: 0.012,
      additive: true
    });
  }
  for (let i = 0; i < 12; i++) {
    particles.push({
      x: x + rand(-12, 12),
      y: y + rand(-12, 12),
      vx: rand(-28, 28),
      vy: rand(-45, -8),
      life: rand(0.7, 1.4),
      maxLife: 1.4,
      size: rand(2, 4) | 0,
      color: Math.random() > 0.5 ? '#4a4648' : '#77706e',
      gravity: -18,
      drag: 0.03,
      additive: false
    });
  }
  spawnRing(x, y, '#ffe1a6', 70, 0.55);
  spawnRing(x, y, palette.glow, 46, 0.4);
}

function addFloatText(x, y, text, color, life) {
  floatTexts.push({ x, y, text, color, life, maxLife: life });
}

function spawnRing(x, y, color, maxRadius, life) {
  rings.push({ x, y, color, maxRadius, life, maxLife: life });
}

function updateEffects(dt) {
  for (let i = particles.length - 1; i >= 0; i--) {
    const p = particles[i];
    p.life -= dt;
    if (p.life <= 0) {
      particles.splice(i, 1);
      continue;
    }
    p.vx *= 1 - p.drag;
    p.vy += p.gravity * dt;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
  }

  for (let i = floatTexts.length - 1; i >= 0; i--) {
    const f = floatTexts[i];
    f.life -= dt;
    f.y -= 22 * dt;
    if (f.life <= 0) floatTexts.splice(i, 1);
  }

  for (let i = rings.length - 1; i >= 0; i--) {
    const r = rings[i];
    r.life -= dt;
    if (r.life <= 0) rings.splice(i, 1);
  }

  game.displayHp[0] = approach(game.displayHp[0], game.p1.hp, 62 * dt);
  game.displayHp[1] = approach(game.displayHp[1], game.p2.hp, 62 * dt);
  game.shake = Math.max(0, game.shake - dt * 34);
  game.calloutTimer = Math.max(0, game.calloutTimer - dt);
}

function drawEffects() {
  for (const p of particles) {
    ctx.globalAlpha = clamp(p.life / p.maxLife, 0, 1);
    ctx.fillStyle = p.color;
    ctx.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
  }

  for (const r of rings) {
    const progress = 1 - r.life / r.maxLife;
    const radius = 6 + r.maxRadius * (1 - Math.pow(1 - progress, 2));
    ctx.globalAlpha = (1 - progress) * 0.9;
    ctx.fillStyle = r.color;
    for (let i = 0; i < 18; i++) {
      const angle = (i / 18) * Math.PI * 2;
      const x = r.x + Math.cos(angle) * radius;
      const y = r.y + Math.sin(angle) * radius * 0.62;
      ctx.fillRect(Math.round(x), Math.round(y), 2, 2);
    }
  }

  for (const f of floatTexts) {
    const alpha = clamp(f.life / f.maxLife, 0, 1);
    ctx.globalAlpha = alpha;
    ctx.font = 'bold 10px "Courier New", monospace';
    ctx.textAlign = 'center';
    ctx.fillStyle = '#03070b';
    ctx.fillText(f.text, Math.round(f.x) + 1, Math.round(f.y) + 1);
    ctx.fillStyle = f.color;
    ctx.fillText(f.text, Math.round(f.x), Math.round(f.y));
  }

  ctx.globalAlpha = 1;
  ctx.textAlign = 'left';
}

function healthColor(fraction, side, time) {
  if (fraction <= 0.3) {
    return Math.sin(time * 12) > 0 ? '#ff5b66' : '#ffd166';
  }
  if (fraction <= 0.6) return side === 0 ? '#8ee7d8' : '#ffb26b';
  return side === 0 ? '#6ee7ff' : '#ff6577';
}

function drawBarShape(x, y, w, h) {
  ctx.beginPath();
  ctx.moveTo(x + 4, y);
  ctx.lineTo(x + w - 4, y);
  ctx.lineTo(x + w, y + 4);
  ctx.lineTo(x + w, y + h - 4);
  ctx.lineTo(x + w - 4, y + h);
  ctx.lineTo(x + 4, y + h);
  ctx.lineTo(x, y + h - 4);
  ctx.lineTo(x, y + 4);
  ctx.closePath();
}

function drawHealthBar(side, time) {
  const x = side === 0 ? 24 : 366;
  const y = 25;
  const w = 250;
  const h = 12;
  const mech = side === 0 ? game.p1 : game.p2;
  const display = game.displayHp[side];
  const ratio = clamp(mech.hp / MAX_HP, 0, 1);
  const displayRatio = clamp(display / MAX_HP, 0, 1);
  const color = healthColor(ratio, side, time);

  ctx.save();
  drawBarShape(x - 3, y - 3, w + 6, h + 6);
  ctx.fillStyle = '#03070c';
  ctx.fill();

  drawBarShape(x, y, w, h);
  ctx.fillStyle = '#0b141e';
  ctx.fill();
  ctx.strokeStyle = side === 0 ? 'rgba(110,231,255,.34)' : 'rgba(255,101,119,.34)';
  ctx.lineWidth = 1;
  ctx.stroke();

  const innerW = w - 4;
  const innerX = x + 2;

  ctx.save();
  drawBarShape(x + 1, y + 1, w - 2, h - 2);
  ctx.clip();

  if (side === 0) {
    ctx.fillStyle = 'rgba(255, 223, 150, 0.5)';
    ctx.fillRect(innerX, y + 2, innerW * displayRatio, h - 4);
    ctx.fillStyle = color;
    ctx.fillRect(innerX, y + 2, innerW * ratio, h - 4);
    ctx.fillStyle = 'rgba(255,255,255,.5)';
    ctx.fillRect(innerX, y + 2, innerW * ratio, 1);
  } else {
    ctx.fillStyle = 'rgba(255, 223, 150, 0.5)';
    ctx.fillRect(innerX + innerW * (1 - displayRatio), y + 2, innerW * displayRatio, h - 4);
    ctx.fillStyle = color;
    ctx.fillRect(innerX + innerW * (1 - ratio), y + 2, innerW * ratio, h - 4);
    ctx.fillStyle = 'rgba(255,255,255,.45)';
    ctx.fillRect(innerX + innerW * (1 - ratio), y + 2, innerW * ratio, 1);
  }

  for (let i = 1; i < 25; i++) {
    ctx.fillStyle = 'rgba(3, 7, 12, 0.55)';
    ctx.fillRect(x + 2 + (innerW / 25) * i, y + 2, 1, h - 4);
  }

  ctx.restore();

  // 端部高光
  if (side === 0) {
    ctx.fillStyle = ratio > 0 ? color : '#20303c';
    ctx.fillRect(x - 1, y - 1, 3, h + 2);
  } else {
    ctx.fillStyle = ratio > 0 ? color : '#20303c';
    ctx.fillRect(x + w - 2, y - 1, 3, h + 2);
  }

  ctx.restore();
}

function drawHUD(time) {
  if (game.state === 'menu') return;

  const grad = ctx.createLinearGradient(0, 0, 0, 50);
  grad.addColorStop(0, 'rgba(3, 7, 12, 0.96)');
  grad.addColorStop(0.76, 'rgba(3, 7, 12, 0.78)');
  grad.addColorStop(1, 'rgba(3, 7, 12, 0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, 52);

  ctx.fillStyle = 'rgba(110, 231, 255, 0.18)';
  ctx.fillRect(0, 50, W / 2, 1);
  ctx.fillStyle = 'rgba(255, 101, 119, 0.18)';
  ctx.fillRect(W / 2, 50, W / 2, 1);

  const p2Label = game.mode === 'cpu' ? 'CPU // RAVAGER' : 'P2 // RAVAGER';
  ctx.font = 'bold 8px "Courier New", monospace';
  ctx.fillStyle = '#6ee7ff';
  ctx.textAlign = 'left';
  ctx.fillText('P1 // VANGUARD', 24, 15);
  ctx.fillStyle = '#ff6577';
  ctx.textAlign = 'right';
  ctx.fillText(p2Label, 616, 15);

  drawHealthBar(0, time);
  drawHealthBar(1, time);

  ctx.font = 'bold 7px "Courier New", monospace';
  ctx.textAlign = 'left';
  ctx.fillStyle = '#7f98a4';
  ctx.fillText('ARMOR ' + Math.ceil(game.p1.hp).toString().padStart(3, '0'), 24, 45);
  ctx.textAlign = 'right';
  ctx.fillStyle = '#7f98a4';
  ctx.fillText('ARMOR ' + Math.ceil(game.p2.hp).toString().padStart(3, '0'), 616, 45);

  // 中央计时器
  ctx.fillStyle = 'rgba(5, 10, 16, 0.92)';
  ctx.fillRect(292, 7, 56, 42);
  ctx.strokeStyle = '#2c4657';
  ctx.strokeRect(292.5, 7.5, 55, 41);
  ctx.fillStyle = '#6ee7ff';
  ctx.fillRect(292, 7, 8, 1);
  ctx.fillStyle = '#ff6577';
  ctx.fillRect(340, 48, 8, 1);

  ctx.textAlign = 'center';
  ctx.font = 'bold 7px "Courier New", monospace';
  ctx.fillStyle = '#6e8792';
  ctx.fillText('ROUND 01', 320, 17);

  const clock = Math.max(0, Math.ceil(game.timeLeft));
  const mm = Math.floor(clock / 60).toString().padStart(2, '0');
  const ss = (clock % 60).toString().padStart(2, '0');
  const lowTime = game.state === 'fight' && clock <= 10;
  ctx.font = 'bold 17px "Courier New", monospace';
  ctx.fillStyle = lowTime && Math.sin(time * 12) > 0 ? '#ff5b66' : '#e9fbff';
  ctx.fillText(`${mm}:${ss}`, 320, 36);
  ctx.font = 'bold 6px "Courier New", monospace';
  ctx.fillStyle = '#5d7580';
  ctx.fillText('TIME', 320, 44);

  // 状态提示
  const statusY = 45;
  ctx.font = 'bold 6px "Courier New", monospace';
  if (game.p1.guarding) {
    ctx.fillStyle = '#6ee7ff';
    ctx.textAlign = 'left';
    ctx.fillText('GUARD', 93, statusY);
  } else if (game.p1.isKO) {
    ctx.fillStyle = '#ff6577';
    ctx.textAlign = 'left';
    ctx.fillText('SYSTEM DOWN', 93, statusY);
  }
  if (game.p2.guarding) {
    ctx.fillStyle = '#ff6577';
    ctx.textAlign = 'right';
    ctx.fillText('GUARD', 547, statusY);
  } else if (game.p2.isKO) {
    ctx.fillStyle = '#ff6577';
    ctx.textAlign = 'right';
    ctx.fillText('SYSTEM DOWN', 547, statusY);
  }
  ctx.textAlign = 'left';
}

function drawCallout(time) {
  let text = '';
  let color = '#e9fbff';
  let alpha = 1;
  let scale = 1;

  if (game.state === 'countdown') {
    text = 'READY';
    color = '#9cefff';
    alpha = clamp(game.countdown * 3, 0, 1);
  } else if (game.state === 'fight' && game.calloutTimer > 0) {
    text = 'FIGHT!';
    color = '#ffd166';
    alpha = clamp(game.calloutTimer * 2.4, 0, 1);
    scale = 1 + (0.75 - game.calloutTimer) * 0.32;
  } else if (game.state === 'ko') {
    if (game.endReason === 'timeout') {
      text = 'TIME UP';
      color = '#ffd166';
    } else {
      text = 'K.O.';
      color = '#ff6577';
    }
    alpha = clamp(game.koTimer * 2.4, 0, 1);
    scale = 1 + Math.max(0, 0.55 - game.koTimer) * 0.5;
  }

  if (!text) return;

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(W / 2, 172);
  ctx.scale(scale, scale);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  ctx.fillStyle = 'rgba(4, 8, 13, 0.42)';
  ctx.fillRect(-95, -24, 190, 48);

  ctx.fillStyle = 'rgba(3, 7, 12, 0.95)';
  ctx.font = '900 34px "Courier New", monospace';
  ctx.fillText(text, 2, 2);
  ctx.fillStyle = color;
  ctx.fillText(text, 0, 0);

  ctx.fillStyle = color;
  ctx.fillRect(-84, -19, 20, 1);
  ctx.fillRect(64, -19, 20, 1);
  ctx.fillRect(-84, 19, 20, 1);
  ctx.fillRect(64, 19, 20, 1);

  ctx.fillStyle = 'rgba(210, 245, 255, 0.55)';
  ctx.font = 'bold 7px "Courier New", monospace';
  const sub = game.state === 'countdown' ? 'COMBAT LINK ESTABLISHED' : (game.state === 'ko' ? 'ROUND COMPLETE' : 'ENGAGE');
  ctx.fillText(sub, 0, 34);

  ctx.restore();
  ctx.textBaseline = 'alphabetic';
}

/* ---------------- CPU 行为 ---------------- */

function neutralControl() {
  return { left: false, right: false, jump: false, attack: false, guard: false };
}

function humanControl(scheme) {
  if (scheme === 0) {
    return {
      left: down('KeyA'),
      right: down('KeyD'),
      jump: hit('KeyW'),
      attack: hit('KeyF'),
      guard: down('KeyG')
    };
  }
  return {
    left: down('ArrowLeft'),
    right: down('ArrowRight'),
    jump: hit('ArrowUp'),
    attack: hit('KeyK'),
    guard: down('KeyL')
  };
}

function cpuControl(cpu, foe, dt) {
  const control = neutralControl();
  const dist = Math.abs(foe.x - cpu.x);
  const direction = foe.x >= cpu.x ? 1 : -1;

  cpu.aiJumpTimer = Math.max(0, cpu.aiJumpTimer - dt);

  if (cpu.isKO || cpu.hurtTimer > 0) return control;

  const threat = foe.attackElapsed >= 0 && foe.attackElapsed < ATTACK_ACTIVE_END && dist < 92;
  if (threat && cpu.aiGuardCooldown <= 0 && cpu.onGround) {
    cpu.aiGuardCooldown = 0.85;
    if (Math.random() < 0.58) {
      cpu.aiGuardTimer = rand(0.26, 0.46);
    }
  }

  if (cpu.aiGuardTimer > 0) {
    cpu.aiGuardTimer -= dt;
    control.guard = true;
    return control;
  }

  if (cpu.aiTimer <= 0) {
    if (dist > 82) {
      if (direction > 0) control.right = true;
      else control.left = true;
    } else if (dist < 34) {
      if (direction > 0) control.left = true;
      else control.right = true;
    } else {
      if (dist > 58) {
        if (direction > 0) control.right = true;
        else control.left = true;
      } else if (Math.random() < 0.28) {
        if (direction > 0) control.left = true;
        else control.right = true;
      }
    }

    if (dist < 74 && cpu.attackCooldown <= 0 && Math.random() < 0.72) {
      control.attack = true;
      cpu.aiTimer = rand(0.55, 0.95);
      if (dist < 42 && Math.random() < 0.2) {
        if (direction > 0) control.left = true;
        else control.right = true;
      }
    }

    if (dist > 130 && cpu.aiJumpTimer <= 0 && Math.random() < 0.015) {
      control.jump = true;
      cpu.aiJumpTimer = rand(2.2, 4.2);
    }
  }

  if (!foe.guarding && dist < 64 && cpu.attackCooldown <= 0 && Math.random() < 0.035) {
    control.attack = true;
  }

  return control;
}

/* ============================================================
   4) 对局流程 / 界面控制 / 渲染循环
   ============================================================ */

const p1 = new Mech(0, 'VANGUARD', PALETTES.p1, false);
const p2 = new Mech(1, 'RAVAGER', PALETTES.p2, true);
game.p1 = p1;
game.p2 = p2;

const menuOverlay = document.getElementById('menuOverlay');
const pauseOverlay = document.getElementById('pauseOverlay');
const resultOverlay = document.getElementById('resultOverlay');
const resultTag = document.getElementById('resultTag');
const resultTitle = document.getElementById('resultTitle');
const resultSub = document.getElementById('resultSub');
const statTime = document.getElementById('statTime');
const statHp = document.getElementById('statHp');
const statHits = document.getElementById('statHits');
const soundBtn = document.getElementById('soundBtn');

function setOverlay(element, visible) {
  element.classList.toggle('hidden', !visible);
}

function clearEffects() {
  particles.length = 0;
  floatTexts.length = 0;
  rings.length = 0;
}

function resetRound() {
  p1.reset();
  p2.reset();
  clearEffects();
  game.timeLeft = ROUND_TIME;
  game.countdown = 1.15;
  game.winner = null;
  game.loser = null;
  game.endReason = '';
  game.koTimer = 0;
  game.hitPause = 0;
  game.shake = 0;
  game.callout = '';
  game.calloutTimer = 0;
  game.displayHp = [MAX_HP, MAX_HP];
  game.hits = [0, 0];
  game.state = 'countdown';
  game.paused = false;
}

function startGame(mode) {
  AudioEngine.ensure();
  game.mode = mode === '2p' ? '2p' : 'cpu';
  p2.isCPU = game.mode === 'cpu';
  resetRound();
  setOverlay(menuOverlay, false);
  setOverlay(pauseOverlay, false);
  setOverlay(resultOverlay, false);
  AudioEngine.play('select');
}

function showMenu(fromButton = false) {
  setOverlay(menuOverlay, true);
  setOverlay(pauseOverlay, false);
  setOverlay(resultOverlay, false);
  p1.reset();
  p2.reset();
  p1.x = 174;
  p2.x = 505;
  p1.facing = 1;
  p2.facing = -1;
  clearEffects();
  game.state = 'menu';
  game.paused = false;
  game.winner = null;
  game.loser = null;
  game.timeLeft = ROUND_TIME;
  game.displayHp = [MAX_HP, MAX_HP];
  game.hits = [0, 0];
  game.callout = '';
  game.calloutTimer = 0;
  if (fromButton) AudioEngine.play('select');
}

function pauseGame() {
  if (game.paused || (game.state !== 'fight' && game.state !== 'countdown')) return;
  game.paused = true;
  keys.clear();
  pressed.clear();
  setOverlay(pauseOverlay, true);
  AudioEngine.play('pause');
}

function resumeGame() {
  if (!game.paused) return;
  game.paused = false;
  setOverlay(pauseOverlay, false);
  AudioEngine.play('select');
}

function resolvePush() {
  if (p1.isKO || p2.isKO) return;
  const dx = p2.x - p1.x;
  const minDistance = 46;
  if (Math.abs(dx) < minDistance && Math.abs(p1.y - p2.y) < 52) {
    const direction = dx >= 0 ? 1 : -1;
    const push = (minDistance - Math.abs(dx)) / 2;
    p1.x = clamp(p1.x - direction * push, ARENA_LEFT + 15, ARENA_RIGHT - 15);
    p2.x = clamp(p2.x + direction * push, ARENA_LEFT + 15, ARENA_RIGHT - 15);
  }
}

function handleTimeout() {
  const winner = p1.hp === p2.hp ? null : (p1.hp > p2.hp ? p1 : p2);
  game.winner = winner;
  game.loser = winner ? (winner === p1 ? p2 : p1) : null;
  game.endReason = 'timeout';
  game.state = 'ko';
  game.koTimer = 0;
  if (winner) winner.victory = true;
  game.calloutTimer = 0;
  AudioEngine.play('timeup');
}

function formatDuration(seconds) {
  const total = Math.max(0, Math.ceil(seconds));
  const mm = Math.floor(total / 60).toString().padStart(2, '0');
  const ss = (total % 60).toString().padStart(2, '0');
  return `${mm}:${ss}`;
}

function showResult() {
  game.state = 'result';
  const winner = game.winner;
  const elapsed = Math.min(ROUND_TIME, Math.max(0, ROUND_TIME - game.timeLeft));

  resultTitle.classList.remove('red', 'draw');
  if (!winner) {
    resultTitle.textContent = 'DRAW';
    resultTitle.classList.add('draw');
    resultTag.textContent = game.endReason === 'timeout' ? 'TIME UP' : 'DOUBLE K.O.';
    resultSub.textContent = '双方装甲同时归零 · 战局判定为平手';
  } else {
    if (game.mode === 'cpu') {
      resultTitle.textContent = winner === p1 ? 'VICTORY' : 'DEFEAT';
    } else {
      resultTitle.textContent = `${winner.name} WINS`;
    }
    if (winner === p2) resultTitle.classList.add('red');
    resultTag.textContent = game.endReason === 'timeout' ? 'TIME UP' : 'SYSTEM DOWN';
    resultSub.textContent = game.endReason === 'timeout'
      ? `时间耗尽 · ${winner.name} 以剩余装甲判定获胜`
      : `${game.loser.name} 机体失去响应 · 战斗结束`;
  }

  statTime.textContent = formatDuration(elapsed);
  statHp.textContent = winner ? `${Math.round(winner.hp)}%` : '0%';
  statHits.textContent = winner ? String(game.hits[winner.index]) : '0';
  setOverlay(resultOverlay, true);
  if (winner && (game.mode === '2p' || winner === p1)) AudioEngine.play('win');
}

function update(dt) {
  if (game.paused) return;

  if (game.hitPause > 0) {
    game.hitPause = Math.max(0, game.hitPause - dt);
    return;
  }

  game.time += dt;

  if (game.state === 'menu') {
    p1.update(dt, p2, neutralControl());
    p2.update(dt, p1, neutralControl());
    updateEffects(dt);
    return;
  }

  if (game.state === 'countdown') {
    game.countdown -= dt;
    p1.update(dt, p2, neutralControl());
    p2.update(dt, p1, neutralControl());
    updateEffects(dt);
    if (game.countdown <= 0) {
      game.state = 'fight';
      game.callout = 'FIGHT!';
      game.calloutTimer = 0.72;
      AudioEngine.play('fight');
    }
    return;
  }

  if (game.state === 'fight') {
    game.timeLeft = Math.max(0, game.timeLeft - dt);
    p1.update(dt, p2, humanControl(0));
    if (p2.isCPU) {
      p2.update(dt, p1, cpuControl(p2, p1, dt));
    } else {
      p2.update(dt, p1, humanControl(1));
    }
    resolvePush();
    updateEffects(dt);

    if (game.state === 'fight' && game.timeLeft <= 0) {
      handleTimeout();
    }
    return;
  }

  if (game.state === 'ko') {
    game.koTimer += dt;
    p1.update(dt, p2, neutralControl());
    p2.update(dt, p1, neutralControl());
    updateEffects(dt);
    if (game.koTimer > 1.65) showResult();
    return;
  }

  if (game.state === 'result') {
    p1.update(dt, p2, neutralControl());
    p2.update(dt, p1, neutralControl());
    updateEffects(dt);
  }
}

function drawFighters() {
  p2.draw(game.time);
  p1.draw(game.time);
}

function render() {
  ctx.clearRect(0, 0, W, H);
  drawBackground(game.time);

  const shake = game.reduceMotion ? 0 : game.shake;
  const offsetX = Math.round(Math.sin(game.time * 91) * shake);
  const offsetY = Math.round(Math.cos(game.time * 73) * shake * 0.55);

  ctx.save();
  ctx.translate(offsetX, offsetY);
  drawFighters();
  drawEffects();
  ctx.restore();

  drawHUD(game.time);
  drawCallout(game.time);
}

function handleGlobalKey(code) {
  if (code === 'Escape') {
    if (game.paused) {
      resumeGame();
    } else if (game.state === 'fight' || game.state === 'countdown') {
      pauseGame();
    }
    return;
  }

  if (code === 'KeyR') {
    if (game.state !== 'menu') {
      startGame(game.mode);
    }
    return;
  }

  if (game.state === 'menu') {
    if (code === 'Digit1' || code === 'Numpad1') startGame('cpu');
    if (code === 'Digit2' || code === 'Numpad2') startGame('2p');
  }
}

function syncSoundButton() {
  soundBtn.textContent = AudioEngine.enabled ? 'SOUND ON' : 'SOUND OFF';
  soundBtn.setAttribute('aria-pressed', String(AudioEngine.enabled));
}

soundBtn.addEventListener('click', () => {
  AudioEngine.setEnabled(!AudioEngine.enabled);
  syncSoundButton();
});

document.querySelectorAll('.mode-btn').forEach((button) => {
  button.addEventListener('click', () => {
    startGame(button.dataset.mode);
  });
});

document.getElementById('resumeBtn').addEventListener('click', resumeGame);
document.getElementById('restartPauseBtn').addEventListener('click', () => startGame(game.mode));
document.getElementById('menuPauseBtn').addEventListener('click', () => showMenu(true));
document.getElementById('restartBtn').addEventListener('click', () => startGame(game.mode));
document.getElementById('menuBtn').addEventListener('click', () => showMenu(true));

document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    keys.clear();
    pressed.clear();
    if (game.state === 'fight' || game.state === 'countdown') pauseGame();
  }
});

syncSoundButton();
showMenu();

let lastFrame = performance.now();
function frame(now) {
  const dt = Math.min(0.033, Math.max(0, (now - lastFrame) / 1000));
  lastFrame = now;

  update(dt);
  render();
  pressed.clear();

  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
