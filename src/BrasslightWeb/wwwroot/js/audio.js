// Music with synchronised calm/battle stems, voice-limited effects. Everything starts after the first input (browser rule).
import { EV } from './core.js';

const FOR_EVENT = {
  [EV.EnemyHit]: 'hit', [EV.EnemyKilled]: 'kill', [EV.EliteSpawned]: 'elite', [EV.BossSpawned]: 'boss', [EV.PlayerHit]: 'hurt', [EV.PlayerRevived]: 'revive', [EV.LevelUp]: 'levelup',
  [EV.Recruited]: 'recruit', [EV.Scrapped]: 'scrap', [EV.CompanionLost]: 'lost', [EV.StructureBuilt]: 'build', [EV.StructureUpgraded]: 'upgrade', [EV.StructureDestroyed]: 'destroyed',
  [EV.NotEnoughBrass]: 'deny', [EV.Lightning]: 'zap', [EV.Explosion]: 'boom', [EV.Flame]: 'flame', [EV.Pulse]: 'pulse', [EV.GadgetFired]: 'shot', [EV.Evolved]: 'evolve', [EV.EnemyShot]: 'enemyshot', [EV.BossCharge]: 'charge', [EV.CompanionAttack]: 'hit',
};
const GAP = { hit: .06, kill: .05, xp: .045, zap: .1, flame: .22, shot: .07, enemyshot: .09, boom: .08, pulse: .3 };

export class Sound {
  constructor(base) { this.base = base; this.buffers = {}; this.last = {}; this.music = 1; this.sfx = 1; this.voices = 0; }

  /** Call from a user gesture. */
  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.ctx = new C(); const comp = c.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 5; comp.connect(c.destination);
    this.mBus = c.createGain(); this.sBus = c.createGain(); this.mBus.connect(comp); this.sBus.connect(comp); this.volumes(this.music, this.sfx);
    for (const n of new Set([...Object.values(FOR_EVENT), 'xp', 'brass', 'heal', 'click', 'select'])) this.#load(`Sfx/${n}.mp3`).then(b => { this.buffers[n] = b; }).catch(() => { });
    if (this.want) { const w = this.want; this.want = null; this.play(w); }
  }
  async #load(path) { const r = await fetch(this.base + path); if (!r.ok) throw Error(path); return this.ctx.decodeAudioData(await r.arrayBuffer()); }
  volumes(music, sfx) { this.music = music; this.sfx = sfx; if (this.ctx) { this.mBus.gain.value = music * .85; this.sBus.gain.value = sfx; } }

  /** Crossfades to a piece from music.json. */
  async play(name) {
    if (this.want === name) return; this.want = name; if (!this.ctx) return; this.meta ??= await (await fetch(this.base + 'Music/music.json')).json(); const m = this.meta[name]; if (!m) return;
    let bufs; try { bufs = await Promise.all(m.stems.map(async s => this.buffers['m:' + s] ??= await this.#load(`Music/${s}.mp3`))); } catch { return; } if (this.want !== name) return;
    const c = this.ctx, t = c.currentTime + .05; if (this.now) { const o = this.now; for (const g of o.gains) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, .45); } setTimeout(() => o.src.forEach(s => { try { s.stop(); } catch { } }), 2600); }
    const gains = [], src = bufs.map((b, i) => { const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.connect(g); g.connect(this.mBus); if (m.loop) { s.loop = true; s.loopStart = m.loopStart; s.loopEnd = m.loopStart + m.length; } g.gain.value = i ? 0 : .001; if (!i) g.gain.setTargetAtTime(1, t, m.loop ? .5 : .02); s.start(t, m.loop ? m.loopStart : 0); gains.push(g); return s; });
    this.now = { name, src, gains }; for (const k of Object.keys(this.buffers)) if (k.startsWith('m:') && !m.stems.includes(k.slice(2))) delete this.buffers[k];
  }
  /** 0 = calm, 1 = full battle layer. */
  danger(v) { const n = this.now; if (n?.gains[1]) n.gains[1].gain.setTargetAtTime(v, this.ctx.currentTime, 1.1); }

  event(type, idx) { if (type === EV.PickupCollected) return this.fx(['xp', 'brass', 'heal'][idx]); const n = FOR_EVENT[type]; if (n) this.fx(n); }
  fx(name) {
    const c = this.ctx, b = this.buffers[name]; if (!c || !b || this.sfx <= 0) return; const t = c.currentTime; if (t - (this.last[name] ?? -9) < (GAP[name] ?? .03) || this.voices > 26) return; this.last[name] = t;
    const s = c.createBufferSource(); s.buffer = b; if (name === 'xp') { this.chain = t - (this.chainT ?? 0) < .5 ? Math.min(12, (this.chain ?? 0) + 1) : 0; this.chainT = t; s.playbackRate.value = 2 ** (this.chain / 24); } else s.playbackRate.value = .94 + Math.random() * .12; s.connect(this.sBus); this.voices++; s.onended = () => this.voices--; s.start();
  }
  suspend(on) { if (this.ctx) on ? this.ctx.suspend() : this.ctx.resume(); }
}
