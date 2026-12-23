// Turns simulation snapshots into the diorama: scenery streaming, animated sprites, effects and lights.
import { Sprites, Decals, Ribbons, Pixels, Rocks, DECAL as D, texture, rockGeometry, blockGeometry, pillarGeometry, PITCH } from './gfx.js';
import { EV, STRIDE as S } from './core.js';

/** Look of each world: light, fog and grading in linear colour. */
const LOOKS = [
  { ambient: '#4d7a80', sun: '#b8c9a0', fog: '#0d2422', shadow: '#030a10', accent: '#c8a050', grade: [1.04, 1, .95], lantern: [1.5, 1, .52], glow: [1.5, .62, .2], motes: [1, .8, .35] },
  { ambient: '#3a78a8', sun: '#8fc4cc', fog: '#04243c', shadow: '#01070f', accent: '#5fb9b0', grade: [.93, 1.02, 1.08], lantern: [1.25, 1.1, .7], glow: [.35, 1.2, 1.25], motes: [.6, 1, 1] },
  { ambient: '#6a5a78', sun: '#d89a78', fog: '#24100f', shadow: '#0a0308', accent: '#c05048', grade: [1.08, .97, .92], lantern: [1.4, .95, .55], glow: [1.6, .4, .18], motes: [1, .45, .2] },
  { ambient: '#6a6cb0', sun: '#c4c2ec', fog: '#0b0a20', shadow: '#02020c', accent: '#9088d8', grade: [.98, .98, 1.08], lantern: [1.2, 1.05, .85], glow: [.65, .55, 1.5], motes: [.8, .8, 1] },
];
// Which props glow (light colour) per world, in sheet order.
const PROP_LIGHT = [[[1.1, .5, .8], 0, [1.6, .7, .2], 0], [[.9, .35, .3], 0, 0, 0], [[1.3, .35, .2], [1.5, 1.05, .5], [1.1, .4, .1], 0], [[.7, .5, 1.6], 0, [.4, 1.2, 1.3], 0]];
const PROP_WEIGHT = [[3, 5, 2, 1], [4, 5, 1.4, .4], [2.2, 1.8, 0, 2], [2.4, 0, 3, 4]];
const BRASS = [1.25, .8, .28], AETHER = [.4, 1.15, 1.4], RED = [1.6, .28, .2], GREEN = [.5, 1.3, .5];

const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

export class Stage {
  constructor(gfx, cfg) { this.gfx = gfx; this.cfg = cfg; this.time = 0; this.parts = []; this.rings = []; this.bolts = []; this.ghosts = []; this.flashes = []; this.numbers = []; this.props = new Map(); this.face = new Map(); this.options = { shake: true, numbers: true, contrast: false }; }

  async load(base) {
    const m = this.map = await (await fetch(base + 'sprites.json')).json(), g = this.gfx;
    const pair = n => Promise.all([texture(`${base}${n}.png`), texture(`${base}${n}_glow.png`)]);
    const [cr, bo, le, st, sm, pr, ...gr] = await Promise.all([...['creatures', 'bosses', 'leaders', 'structures', 'small', 'props'].map(pair), ...[0, 1, 2, 3].map(i => texture(`${base}ground_${i}.png`, true))]);
    this.creatures = new Sprites(g, ...cr, 48, 1400); this.bosses = new Sprites(g, ...bo, 96, 8); this.leaders = new Sprites(g, ...le, 48, 4, true);
    this.structures = new Sprites(g, ...st, 64, 64); this.small = new Sprites(g, ...sm, 24, 3000); this.propSprites = new Sprites(g, ...pr, 64, 700);
    this.grounds = gr; this.marks = new Decals(g, 700, false, 3); this.glows = new Decals(g, 700, true, 3.5); this.ribbons = new Ribbons(g, 400); this.pixels = new Pixels(g, 2600);
    this.rocks = [0, 1, 2].map(i => new Rocks(g, rockGeometry(i + 3), gr[0], 260)); this.blocks = new Rocks(g, blockGeometry(), gr[2], 400); this.pillars = new Rocks(g, pillarGeometry(), gr[1], 200);
    this.batches = [this.creatures, this.bosses, this.leaders, this.structures, this.small, this.marks, this.glows, this.ribbons, this.pixels];
    this.rowOf = {}; m.creatures.forEach((s, i) => this.rowOf[s] = i); this.bossRow = {}; m.bosses.forEach((s, i) => this.bossRow[s] = i); this.smallRow = {}; m.small.forEach((s, i) => this.smallRow[s] = i);
    this.colors = this.#creatureColors(cr[0].image);
  }

  /** Two characteristic colours per creature for its death burst. */
  #creatureColors(img) {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0);
    return this.map.creatures.map((_, r) => { const d = x.getImageData(0, r * 48, 48, 48).data, out = []; for (const [px, py] of [[24, 30], [20, 24], [28, 34], [24, 18], [18, 32]]) { const i = (py * 48 + px) * 4; if (d[i + 3] > 200) out.push([d[i], d[i + 1], d[i + 2]].map(v => (v / 255) ** 2 * 1.3 + .03)); } return out.length ? out : [[.8, .7, .5]]; });
  }

  start(world, seed, api) {
    this.world = world; this.seed = seed; this.api = api; this.look = LOOKS[world]; this.gfx.world(this.look, this.grounds[world]); this.props.clear(); this.chunk = null; this.first = true;
    for (const l of [this.parts, this.rings, this.bolts, this.ghosts, this.flashes, this.numbers]) l.length = 0; this.face.clear();
    for (const r of [...this.rocks, this.blocks, this.pillars]) r.uniforms.uTex.value = this.grounds[world];
    const tint = [[1.35, 1.3, 1.2], [1.5, 1.35, 1.1], [1.25, 1.05, 1], [1.5, 1.45, 1.5]][world]; for (const r of [...this.rocks, this.blocks, this.pillars]) r.uniforms.uTint.value.setRGB(...tint);
  }

  // ---- scenery --------------------------------------------------------------
  #stream(s) {
    const C = 8, cx = Math.floor(s.x / C), cz = Math.floor(s.y / C), key = cx + ',' + cz; if (key === this.chunk) return; this.chunk = key;
    const plots = []; for (let i = 0; i < s.plots.n; i++) { const o = s.plots.o + i * S.plots; plots.push([s.b[o], s.b[o + 1]]); }
    const R = 4, near = new Set(); this.obstacles = this.api.Obstacles(s.x, s.y, 34);
    for (let x = cx - R; x <= cx + R; x++) for (let z = cz - R; z <= cz + R; z++) { const k = x + ',' + z; near.add(k); if (!this.props.has(k)) this.props.set(k, this.#chunk(x, z, C, plots)); }
    for (const k of this.props.keys()) if (!near.has(k)) this.props.delete(k);
    this.#placeObstacles();
  }

  #chunk(x, z, C, plots) {
    const r = rng((x * 73856093) ^ (z * 19349663) ^ this.seed), out = [], w = PROP_WEIGHT[this.world], total = w.reduce((a, b) => a + b);
    for (let i = 0, n = 2 + Math.floor(r() * 4); i < n; i++) {
      const px = (x + r()) * C, pz = (z + r()) * C; let k = r() * total, t = 0; while (k > w[t] && t < 3) k -= w[t++]; const size = .8 + r() * .7, flip = r() < .5;
      if (Math.hypot(px, pz) < 2.5 || plots.some(p => Math.hypot(p[0] - px, p[1] - pz) < 2.2) || this.obstacles.some((_, j, a) => j % 3 === 0 && Math.hypot(a[j] - px, a[j + 1] - pz) < a[j + 2] + .5)) continue;
      out.push({ x: px, z: pz, t, size: size * [[1.5, 1.2, 1.4, 1.5], [1.7, 1.7, 1.8, 1.2], [1.4, 2.5, 2, 1.3], [1.4, 1.6, 1.6, 1.2]][this.world][t], flip, ph: r() * 9 });
    }
    return out;
  }

  /** Blocking obstacles get solid 3D scenery that fills their collision circle. */
  #placeObstacles() {
    const rocks = [[], [], []], blocks = [], pillars = [], a = this.obstacles, W = this.world;
    for (let i = 0; i < a.length; i += 3) {
      const x = a[i], z = a[i + 1], rad = a[i + 2], r = rng(Math.round(x * 131 + z * 977)), v = r();
      if (W === 2 && v < .75) { // ruined masonry
        const ry = r() * 6; for (let k = 0; k < 5; k++) { const q = ry + k * 1.4, d = rad * (.2 + r() * .45); blocks.push({ x: x + Math.cos(q) * d, y: -.05, z: z + Math.sin(q) * d, ry: ry + (r() - .5) * .5, rx: (r() - .5) * .12, rz: (r() - .5) * .12, sx: rad * (.7 + r() * .6), sz: rad * (.4 + r() * .4), sy: .5 + r() * r() * 2.4 }); }
      } else if (W === 1 && v < .5) { // sunken columns
        const n = 1 + Math.floor(r() * 2.5); for (let k = 0; k < n; k++) { const q = r() * 6, d = n > 1 ? rad * .45 : 0, w = rad * (n > 1 ? .45 : .75); pillars.push({ x: x + Math.cos(q) * d, y: -.05, z: z + Math.sin(q) * d, ry: q, rx: (r() - .5) * .2, rz: (r() - .5) * .2, sx: w, sz: w, sy: 1 + r() * 2.6 }); }
        blocks.push({ x, y: -.05, z, ry: r() * 3, sx: rad * 1.5, sz: rad * 1.5, sy: .3 });
      } else if (v > .72 && W !== 2) { // stalagmites / crags
        for (let k = 0; k < 4; k++) { const q = r() * 6.3, d = rad * .5 * (k > 0); pillars.push({ x: x + Math.cos(q) * d, y: -.05, z: z + Math.sin(q) * d, ry: q, rx: (r() - .5) * .25, rz: (r() - .5) * .25, sx: rad * (k ? .4 : .72), sz: rad * (k ? .4 : .72), sy: (k ? 1 : 2.2) * (.7 + r() * .8) }); }
      } else { rocks[Math.floor(r() * 3)].push({ x, y: .1, z, ry: r() * 6, sx: rad * 1.08, sz: rad * 1.08, sy: rad * (.8 + r() * .7) }); if (r() < .6) { const q = r() * 6.3; rocks[Math.floor(r() * 3)].push({ x: x + Math.cos(q) * rad * .8, y: 0, z: z + Math.sin(q) * rad * .8, ry: q, sx: rad * .45, sz: rad * .45, sy: rad * .5 }); } }
    }
    this.rocks.forEach((m, i) => m.set(rocks[i])); this.blocks.set(blocks); this.pillars.set(pillars);
  }

  // ---- events -----------------------------------------------------------------
  /** Consumes this frame's events; `on(type, value, index)` lets sound and UI react. */
  events(s, on) {
    const b = s.b, T = this;
    for (let i = 0; i < s.events.n; i++) {
      const o = s.events.o + i * S.events, t = b[o], x = b[o + 1], z = b[o + 2], x2 = b[o + 3], z2 = b[o + 4], v = b[o + 5], idx = b[o + 6];
      switch (t) {
        case EV.EnemyHit: if (T.options.numbers && T.numbers.length < 90) T.numbers.push({ x: x + (Math.random() - .5) * .5, z, v, t: 0, big: v >= 40 }); break;
        case EV.EnemyKilled: { const e = T.cfg.enemies[idx], c = T.colors[T.rowOf[e.sprite]] || [[1, .6, .3]]; T.burst(x, z, v > 0 ? 34 : 9, c, v > 0 ? 6 : 3.4, .6); T.ghosts.push({ x, z, def: idx, s: v > 0 ? 1.6 : 1, t: 0 }); if (v > 0) { T.ring(x, z, .4, 4, .5, BRASS); T.jolt(.35); T.flash(x, z, 7, BRASS, .4); } if (e.isBoss) { T.jolt(1); for (let k = 0; k < 5; k++) T.ring(x, z, .5, 6 + k * 3, .7 + k * .2, BRASS); T.burst(x, z, 160, [[2, 1.4, .4], [2, .5, .2], [1.6, 1.6, 1.6]], 10, 1.5); } break; }
        case EV.PlayerHit: T.jolt(.4); T.hurt = 1; T.burst(x, z, 8, [[1.6, .2, .2]], 4, .4); break;
        case EV.Lightning: T.bolt(x, z, x2, z2, .16, AETHER, true); T.flash(x2, z2, 3.2, AETHER, .14); T.burst(x2, z2, 3, [[.7, 1.5, 1.8]], 3, .25); break;
        case EV.CompanionAttack: T.bolt(x, z, x2, z2, .1, v > 0 ? AETHER : BRASS, v > 0); T.burst(x2, z2, 4, [[1.7, 1.1, .4]], 3, .25); break;
        case EV.Explosion: T.ring(x, z, .3, v * 1.1, .35, [1.8, .8, .25]); T.flash(x, z, v * 3, [1.9, .9, .3], .3); T.burst(x, z, 26, [[2, 1.1, .3], [1.6, .45, .12], [.35, .3, .3]], 5.5, .6); T.jolt(.14); break;
        case EV.Flame: { const a = Math.atan2(z2, x2); for (let k = 0; k < 9; k++) { const q = a + (Math.random() - .5) * .9, sp = v * (2 + Math.random() * 1.6); T.parts.push({ x: x + Math.cos(q) * .5, y: .6, z: z + Math.sin(q) * .5, vx: Math.cos(q) * sp, vy: .8 + Math.random(), vz: Math.sin(q) * sp, t: 0, life: .3 + Math.random() * .16, s: .13 + Math.random() * .16, c: [[2, 1.5, .5], [2, .8, .2], [1.4, .3, .1]][k % 3], g: -2 }); } T.flash(x + Math.cos(a) * 2, z + Math.sin(a) * 2, 5, [1.6, .7, .2], .2); break; }
        case EV.Pulse: T.ring(x, z, v * .35, v, .4, [.9, .5, 1.8]); T.flash(x, z, v * 2, [.6, .3, 1.3], .25); break;
        case EV.Recruited: T.ring(x, z, .4, 4.5, .7, GREEN); T.ring(x, z, .4, 3, .5, BRASS); T.fountain(x, z, 40, [[.7, 1.8, .7], [1.8, 1.4, .5]]); T.flash(x, z, 8, GREEN, .6); break;
        case EV.Scrapped: T.burst(x, z, 30, [[1.5, 1, .4], [.8, .8, .9]], 5, .7); break;
        case EV.StructureBuilt: case EV.StructureUpgraded: T.ring(x, z, .4, 3.4, .5, BRASS); T.fountain(x, z, 26, [[1.8, 1.3, .5], [1, 1, 1.1]]); T.flash(x, z, 7, BRASS, .5); T.jolt(.18); break;
        case EV.StructureDestroyed: T.burst(x, z, 40, [[1, .6, .3], [.5, .5, .55]], 5, .8); T.jolt(.3); break;
        case EV.LevelUp: T.ring(x, z, .4, 5, .6, AETHER); T.fountain(x, z, 30, [[.5, 1.5, 1.8], [1.6, 1.6, 1.6]]); break;
        case EV.Evolved: for (let k = 0; k < 3; k++) T.ring(x, z, .4, 5 + k * 3, .7 + k * .2, [1.6, .7, 1.8]); T.fountain(x, z, 70, [[1.8, .8, 1.8], [1.8, 1.5, .6]]); T.flash(x, z, 12, [1.4, .7, 1.6], .9); T.jolt(.4); break;
        case EV.PlayerRevived: for (let k = 0; k < 3; k++) T.ring(x, z, .4, 5 + k * 3, .8, [1.8, 1.4, .5]); T.flash(x, z, 14, [1.8, 1.4, .6], 1); break;
        case EV.BossSpawned: T.jolt(1); break;
        case EV.BossCharge: T.bossDash = { x, z, dx: x2, dz: z2, t: 0 }; T.jolt(.3); break;
        case EV.Synergy: T.ring(x, z, .3, 4, .8, AETHER); break;
        case EV.PickupCollected: if (idx !== 0 || Math.random() < .3) T.burst(x, z, 3, [idx ? [1.6, 1.1, .4] : [.5, 1.4, 1.8]], 2, .25); break;
      }
      on(t, v, idx, x, z);
    }
  }
  jolt(v) { if (this.options.shake) this.gfx.shake = Math.min(1, this.gfx.shake + v); }
  ring(x, z, a, b, life, c) { this.rings.push({ x, z, a, b, life, c, t: 0 }); }
  flash(x, z, r, c, life) { if (this.flashes.length < 24) this.flashes.push({ x, z, r, c, life, t: 0 }); }
  burst(x, z, n, cs, sp, life) { for (let i = 0; i < n && this.parts.length < 2200; i++) { const a = Math.random() * 6.283, v = sp * (.3 + Math.random() * .7); this.parts.push({ x, y: .4 + Math.random() * .5, z, vx: Math.cos(a) * v, vy: 1.5 + Math.random() * sp * .7, vz: Math.sin(a) * v, t: 0, life: life * (.6 + Math.random() * .6), s: .08 + Math.random() * .09, c: cs[i % cs.length], g: 13 }); } }
  fountain(x, z, n, cs) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, r = .5 + Math.random(); this.parts.push({ x: x + Math.cos(a) * r, y: Math.random() * .5, z: z + Math.sin(a) * r, vx: 0, vy: 2 + Math.random() * 3.5, vz: 0, t: 0, life: .7 + Math.random() * .6, s: .07 + Math.random() * .08, c: cs[i % cs.length], g: 1 }); } }
  bolt(ax, az, bx, bz, life, c, jag) { if (this.bolts.length > 60) return; const pts = [], n = jag ? 7 : 1; for (let i = 0; i <= n; i++) { const t = i / n, j = jag && i && i < n ? .55 : 0; pts.push([ax + (bx - ax) * t + (Math.random() - .5) * j, .75 + (Math.random() - .3) * j, az + (bz - az) * t + (Math.random() - .5) * j]); } this.bolts.push({ pts, life, c, t: 0, w: jag ? .26 : .16 }); }

  // ---- drawing -------------------------------------------------------------------
  creature(def, x, z, radius, frame, o = {}) {
    const e = this.cfg.enemies[def], boss = this.bossRow[e.sprite], size = boss === undefined ? Math.max(1.75, radius * 3.5) : radius * 3.9, set = boss === undefined ? this.creatures : this.bosses, fly = e.sprite === 4 || e.sprite === 14 || e.sprite === 8 || e.sprite === 7 || e.sprite === 1 ? .35 : 0;
    set.add(x, fly, z, size * (o.sx || 1), size * (o.sy || 1), frame, boss ?? this.rowOf[e.sprite], o); return size;
  }

  draw(s, dt, ctx) {
    const g = this.gfx, b = s.b, now = this.time += dt, tick = Math.floor(now * 7), L = this.look, T = this;
    g.follow(s.x, s.y, dt, this.first); this.first = false; this.#stream(s); for (const q of this.batches) q.begin(); this.propSprites.begin();
    // Scenery
    for (const list of this.props.values()) for (const p of list) {
      const sway = this.world === 1 ? Math.sin(now * 1.2 + p.ph) * .05 : Math.sin(now * .8 + p.ph) * .015; this.propSprites.add(p.x, 0, p.z, p.size, p.size, p.t, this.world, { flip: p.flip, rot: sway });
      const c = PROP_LIGHT[this.world][p.t]; if (c) { const f = 1 + Math.sin(now * 3 + p.ph) * .1; g.light(p.x, .9, p.z + .3, 4.2 * f, c, .8); this.glows.add(D.DISC, p.x, p.z, 1.7 * f, c, .16); }
    }
    // Drifting motes
    if (!this.motes) this.motes = Array.from({ length: 70 }, () => [Math.random() * 30, Math.random() * 5, Math.random() * 26, Math.random() * 9]);
    for (const m of this.motes) { const x = s.x + (((m[0] - s.x + Math.sin(now * .3 + m[3]) * 1.5) % 30) + 30) % 30 - 15, z = s.y + (((m[2] - s.y + now * .25) % 26) + 26) % 26 - 15; this.pixels.add(x, .3 + (m[1] + now * .2) % 5, z, .06, L.motes, .35 + .3 * Math.sin(now * 2 + m[3])); }
    // Player light and magnet range
    const moving = Math.hypot(ctx.mx, ctx.my) > .1; g.light(s.x, 2, s.y + .6, 9, L.lantern, .72);
    // Build plots and structures
    for (let i = 0; i < s.plots.n; i++) {
      const o = s.plots.o + i * S.plots, x = b[o], z = b[o + 1], def = b[o + 2], here = s.onPlot && Math.hypot(s.plotX - x, s.plotY - z) < .1, R = this.cfg.build.plotRadius;
      if (def < 0) { this.marks.add(D.DISC, x, z, R * 1.5, [.02, .02, .03], .5); this.glows.add(D.GEAR, x, z, R * (1.02 + .03 * Math.sin(now * 3)), BRASS, .5, now * .25); this.glows.add(D.DISC, x, z, R * 2, BRASS, .16); if ((tick + i) % 9 === 0 && Math.random() < .2) this.parts.push({ x: x + (Math.random() - .5) * 2, y: 0, z: z + (Math.random() - .5) * 2, vx: 0, vy: 1.4, vz: 0, t: 0, life: 1, s: .07, c: [1.6, 1.1, .4], g: 0 }); }
      else {
        const d = this.cfg.structures[def], k = d.sprite, lvl = b[o + 3], hp = b[o + 4], on = b[o + 5] > 0, size = 2.25 + lvl * .12; this.structures.add(x, 0, z - .05, size, size, k === 0 ? 0 : k === 2 && !on ? 0 : (tick >> 1) % 4, k, k === 2 && !on ? { r: .5, g: .5, b: .55 } : {});
        this.glows.add(D.GEAR, x, z, R * .95, BRASS, .16, now * .1); for (let q = 0; q < lvl; q++) this.pixels.add(x + (q - (lvl - 1) / 2) * .26, .1, z + 1.15, .15, [1.7, 1.2, .4], 1); if (hp < .99) this.glows.add(D.PROGRESS, x, z, R * 1.1, hp > .4 ? GREEN : RED, .7, hp);
        if (k === 4 && on) { this.glows.add(D.DASH, x, z, d.range * (.94 + .06 * Math.sin(now * 5)), [1.4, 1, .35], .3, now * .5); g.light(x, 2, z + .4, 8, [1.7, 1.2, .45]); } if (k === 3) g.light(x, 2, z + .3, 5, AETHER, .8 + .3 * Math.random()); if (k === 1) g.light(x, 1, z + .5, 3.4, [1.4, .7, .25], .7);
        if (k === 1 && Math.random() < .25) this.steam(x - .5, 1.7, z); if (k === 5) this.glows.add(D.RING, x, z, d.range, GREEN, .12);
      }
      if (here && s.plotProgress > 0) this.glows.add(D.PROGRESS, x, z, R * 1.3, [1.7, 1.2, .45], 1, s.plotProgress);
    }
    // Remnants: stunned elites waiting to be recruited
    for (let i = 0; i < s.remnants.n; i++) {
      const o = s.remnants.o + i * S.remnants, x = b[o], z = b[o + 1], def = b[o + 2], life = b[o + 3], p = b[o + 4], R = this.cfg.recruit.ringRadius, blink = life < 3 && now * 6 % 1 < .4 ? .3 : 1, c = s.willScrap ? BRASS : GREEN;
      this.glows.add(D.DASH, x, z, R, c, .85 * blink, -now * .5); this.glows.add(D.DISC, x, z, R * 1.8, c, .25); if (p > 0) this.glows.add(D.PROGRESS, x, z, R * 1.16, [c[0] * 1.3, c[1] * 1.3, c[2] * 1.3], 1, p); g.light(x, 1.4, z, 5, c, .9);
      this.creature(def, x, z, this.cfg.enemies[def].radius * 1.6, 0, { rot: Math.sin(now * 9) * .04 * (p > 0 ? 2 : .5), sy: .8 + Math.sin(now * 3) * .02, r: .75, g: .85, b: .9 }); for (let q = 0; q < 3; q++) { const a = now * 3 + q * 2.1; this.pixels.add(x + Math.cos(a) * .7, 1.9, z + Math.sin(a) * .3, .13, [1.9, 1.7, .5], blink); }
    }
    // Pickups
    for (let i = 0; i < s.pickups.n; i++) {
      const o = s.pickups.o + i * S.pickups, x = b[o], z = b[o + 1], k = b[o + 2], v = b[o + 3], row = k === 0 ? (v >= 20 ? 2 : v >= 4 ? 1 : 0) : k === 1 ? 3 : 4, y = .12 + Math.abs(Math.sin(now * 3 + i * 1.7)) * .14, sz = k === 0 ? .52 + Math.min(.3, v * .02) : k === 1 ? .62 + Math.min(.4, v * .04) : .9; this.small.add(x, y, z, sz, sz, (tick + i) % 4, this.smallRow[['crystal', 'crystal2', 'crystal3', 'cog', 'tea_tin'][row]] ?? row); if (row === 2 || k === 2) this.glows.add(D.DISC, x, z, .9, k === 2 ? RED : [1.4, .5, 1.2], .3);
    }
    // Enemies
    for (let i = 0; i < s.enemies.n; i++) {
      const o = s.enemies.o + i * S.enemies, x = b[o], z = b[o + 1], r = b[o + 2], def = b[o + 3], fx = b[o + 4], fl = b[o + 5], hp = b[o + 6], id = b[o + 7]; let f = this.face.get(id) ?? fx >= 0; if (Math.abs(fx) > .15) f = fx > 0; this.face.set(id, f);
      const elite = fl & 1, boss = fl & 2, hit = fl & 4, ph = Math.sin(now * 11 + id * 1.7); this.creature(def, x, z, r, (tick + id) % 4, { flip: !f, sx: 1 - ph * .025, sy: 1 + ph * .035, flash: hit ? (boss ? .14 : .75) : 0, ...(fl & 16 ? { r: .7, g: .75, b: 1.5 } : elite ? { r: 1.25, g: 1.12, b: .95 } : {}) });
      if (elite) { this.glows.add(D.GEAR, x, z, r * 1.7, L.glow, .75, now * .8); g.light(x, 1.4, z + .3, 4.5, L.glow, .8); if (hp < 1) this.glows.add(D.PROGRESS, x, z, r * 2, RED, .8, hp); }
      if (boss) { this.glows.add(D.GEAR, x, z, r * 1.7, RED, .5, now * .5); g.light(x, 2.6, z + 1, 9, L.glow, 1.3); if (fl & 8) { this.jolt(.02); if (tick % 2) this.burst(x, z, 3, [[.6, .5, .45]], 3, .5); } }
    }
    if (this.bossDash) { const q = this.bossDash; if ((q.t += dt) > .7) this.bossDash = null; else for (let k = 1; k < 9; k++) this.glows.add(D.DISC, q.x + q.dx * k * 1.1, q.z + q.dz * k * 1.1, 1.3, RED, .5 * (1 - q.t / .7)); }
    // Companions
    for (let i = 0; i < s.companions.n; i++) {
      const o = s.companions.o + i * S.companions, x = b[o], z = b[o + 1], def = b[o + 2], fx = b[o + 3], hp = b[o + 4]; this.glows.add(D.PROGRESS, x, z, .82, hp > .35 ? GREEN : RED, .75, hp); this.creature(def, x, z, this.cfg.enemies[def].radius * 1.15, (tick + i) % 4, { flip: fx < 0, r: 1.12, g: 1.22, b: 1.05 });
    }
    // Leader
    const dead = s.phase === 4, blink = s.invuln > 0 && now * 14 % 1 < .4 && !dead; if (Math.abs(s.fx) > .1) this.flip = s.fx < 0; this.glows.add(D.RING, s.x, s.y, .72, [1.5, 1.2, .6], .55); const bob = moving ? 0 : Math.sin(now * 2.4) * .02;
    this.leaders.add(s.x, 0, s.y, 1.95, 1.95 * (1 + bob), moving && !dead ? Math.floor(now * 9) % 4 : 0, ctx.leader, { flip: this.flip, rot: dead ? 1.4 : 0, flash: blink ? .6 : 0, r: 1.12, g: 1.1, b: 1.05 });
    if (moving && Math.random() < .22) this.parts.push({ x: s.x, y: .05, z: s.y, vx: (Math.random() - .5), vy: .7, vz: (Math.random() - .5), t: 0, life: .4, s: .12, c: [.35, .33, .3], g: 1 });
    // Orbiting blades and aura
    for (let i = 0; i < s.gadgets.n; i++) {
      const o = s.gadgets.o + i * S.gadgets, d = this.cfg.gadgets[b[o]], evo = b[o + 2] > 0; if (d.kind === 'GyroBlades') for (let k = 0, n = b[o + 4]; k < n; k++) { const a = b[o + 3] + k * 6.2832 / n, R = b[o + 5]; this.small.add(s.x + Math.cos(a) * R, .35, s.y + Math.sin(a) * R, 1.25, 1.25, 0, this.smallRow[evo ? 'blade_evo' : 'blade'], { rot: -now * 16, pivot: .5 }); }
      if (d.kind === 'AetherPulse') this.glows.add(D.DASH, s.x, s.y, b[o + 5] * (1 + .08 * (b[o + 1] - 1)), [.7, .35, 1.6], .2, now * .3);
    }
    // Projectiles
    for (let i = 0; i < s.projectiles.n; i++) {
      const o = s.projectiles.o + i * S.projectiles, x = b[o], z = b[o + 1], vx = b[o + 2], vz = b[o + 3], k = b[o + 4], r = b[o + 5], life = b[o + 6];
      if (k === 1) { const q = clamp(life / .6, 0, 1); this.glows.add(D.DASH, x, z, r, [1.8, .6, .2], .6, now); this.glows.add(D.DISC, x, z, r, [1.8, .5, .15], .35 * (1 - q)); this.small.add(x, q * 9, z, .9, .9, 0, this.smallRow.shell); continue; }
      if (k === 4) { const q = clamp(1 - life / 1.15, 0, 1); this.marks.add(D.DISC, x, z, r * 1.3, [.25, 0, .02], .6); this.glows.add(D.DASH, x, z, r, [2, .25, .3], .9, now); this.glows.add(D.PROGRESS, x, z, r, [2, .35, .3], .9, q); this.small.add(x, (1 - q) * 14, z, 1.2, 1.2, 0, this.smallRow.shell, { r: 1.4, g: .6, b: .6 }); continue; }
      const c = k === 3 ? [1.8, .2, .45] : k === 2 ? [.4, 1.2, 1.9] : [1.9, 1.1, .3], sz = k === 3 ? .8 : k === 2 ? .6 : .74 + r * .5, sp = Math.hypot(vx, vz) || 1; this.small.add(x, .4, z, sz, sz, tick % 4, this.smallRow[k === 3 ? 'enemy_shot' : k === 2 ? 'turret_bolt' : 'bolt']); this.ribbons.add(x, .4 + sz * .5, z, x - vx / sp * .9, .4 + sz * .5, z - vz / sp * .9, sz * .5, c, .7); this.glows.add(D.DISC, x, z, .9, c, .28); if (i < 10) g.light(x, .8, z, 2.6, c, .6);
    }
    this.#effects(dt); for (const q of this.batches) q.end(); this.propSprites.end(); this.hurt = Math.max(0, (this.hurt || 0) - dt * 2.4); const low = s.hp / s.maxHp < .3 && !ctx.demo ? .35 + .2 * Math.sin(now * 5) : 0, F = g.mFinal.uniforms; F.uHurt.value = Math.max(this.hurt * .7, low); F.uDesat.value += ((dead ? .9 : 0) - F.uDesat.value) * Math.min(1, dt * 3); g.render(now);
  }
  steam(x, y, z) { this.parts.push({ x, y, z, vx: .2 + Math.random() * .3, vy: 1.3, vz: 0, t: 0, life: .9, s: .2, c: [.7, .72, .75], g: -.4 }); }

  #effects(dt) {
    const live = (l, f) => { let n = 0; for (const e of l) { e.t += dt; if (e.t < e.life) { f(e, e.t / e.life); l[n++] = e; } } l.length = n; };
    live(this.parts, (p, k) => { p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < .04 && p.g > 0) { p.y = .04; p.vy *= -.35; p.vx *= .6; p.vz *= .6; } this.pixels.add(p.x, p.y, p.z, p.s * (1 - k * .6), p.c, k > .7 ? (1 - k) / .3 : 1); });
    live(this.rings, (r, k) => { const e = 1 - (1 - k) ** 3; this.glows.add(D.RING, r.x, r.z, r.a + (r.b - r.a) * e, r.c, 1 - k); });
    live(this.bolts, (q, k) => { for (let i = 0; i + 1 < q.pts.length; i++) this.ribbons.add(...q.pts[i], ...q.pts[i + 1], q.w * (1 - k * .5), q.c, 1 - k * k); });
    live(this.flashes, (f, k) => this.gfx.light(f.x, 1, f.z, f.r, f.c, (1 - k) * 1.5)); for (const g of this.ghosts) g.life = .16;
    live(this.ghosts, (e, k) => this.creature(e.def, e.x, e.z, this.cfg.enemies[e.def].radius * e.s, 0, { flash: 1, sx: 1 + k * .5, sy: 1 - k * .8 })); for (const n of this.numbers) n.life = .65; live(this.numbers, () => { });
  }
}
export { PITCH };
