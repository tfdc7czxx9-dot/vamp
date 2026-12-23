// Boot, app states and the frame loop.
import { loadCore, PHASE, EV, STRIDE as S } from './core.js';
import { Gfx } from './gfx.js';
import { Stage } from './stage.js';
import { UI, LANGS } from './ui.js';
import { Sound } from './audio.js';
import { Input } from './input.js';

const KEY = 'brasslight.save', store = { get: () => { try { return localStorage.getItem(KEY) || ''; } catch { return ''; } }, set: v => { try { localStorage.setItem(KEY, v); } catch { /* private window: play without saving */ } } };
const json = async u => { const r = await fetch(u); if (!r.ok) throw Error(`${u}: ${r.status}`); return r.json(); };

class Game {
  constructor() { this.state = 'boot'; this.demo = true; this.sel = { world: 0, leader: 0 }; this.sound = new Sound('assets/audio/'); this.input = new Input(document.querySelector('#stick')); this.input.onAny = () => this.sound.unlock(); }

  async boot() {
    const bar = document.querySelector('#boot i'), prog = v => bar.style.setProperty('--v', v * 100 + '%');
    const [text, api] = await Promise.all([fetch('assets/balance.json').then(r => r.text()), loadCore(v => prog(v * .7))]); this.api = api; this.cfg = JSON.parse(text);
    const coarse = matchMedia('(pointer:coarse)').matches, err = api.Init(text, store.get(), coarse); if (err) throw Error(err); this.coarse = coarse;
    const save = this.save(); this.settings = save.settings; this.sel.world = Math.max(0, this.cfg.worlds.findIndex(w => w.id === save.selectedWorld)); this.sel.leader = Math.max(0, this.cfg.leaders.findIndex(l => l.id === save.selectedLeader));
    this.gfx = new Gfx(document.querySelector('#view')); this.stage = new Stage(this.gfx, this.cfg); await this.stage.load('assets/sprites/'); prog(.9);
    this.ui = new UI(this); const sys = (navigator.language || 'en').slice(0, 2); await this.language(LANGS.includes(this.settings.language) ? this.settings.language : LANGS.includes(sys) ? sys : 'en'); await document.fonts?.load('40px "Fell"').catch(() => { }); this.apply(); prog(1);
    addEventListener('resize', () => this.gfx.resize()); document.addEventListener('visibilitychange', () => { if (document.hidden) { this.pauseIfRunning(); this.sound.suspend(true); this.persist(); } else this.sound.suspend(false); }); addEventListener('blur', () => this.pauseIfRunning());
    this.attract(); this.ui.show('title'); this.state = 'title'; document.querySelector('#boot').remove(); this.last = performance.now(); requestAnimationFrame(t => this.loop(t)); setTimeout(() => console.info(`Brasslight ready: ${this.gfx.renderer.info.render.triangles} triangles`), 3000);
  }
  save() { return JSON.parse(this.api.GetSave()); }
  persist() { this.api.Select(this.cfg.worlds[this.sel.world].id, this.cfg.leaders[this.sel.leader].id); this.api.SetSettings(JSON.stringify(this.settings)); store.set(this.api.GetSave()); }
  async language(l) { this.lang = l; document.documentElement.lang = l; this.enTable ??= await json('assets/loc/en.json'); this.ui.strings(this.enTable, l === 'en' ? this.enTable : await json(`assets/loc/${l}.json`)); }
  detect() { const m = navigator.deviceMemory ?? 8, c = navigator.hardwareConcurrency ?? 8; return this.coarse ? (m >= 6 && c >= 8 ? 1 : c >= 6 ? 1 : 0) : c >= 8 ? 2 : 1; }
  apply() { const s = this.settings; this.tier = s.qualityTier < 0 ? this.autoTier ?? this.detect() : s.qualityTier; this.gfx.configure(this.tier, s.depthOfField); this.gfx.half = this.coarse ? 7.4 : 8.6; this.stage.options.shake = s.screenShake; this.stage.options.numbers = s.damageNumbers; this.sound.volumes(s.musicVolume, s.sfxVolume); }

  start(world, leader, demo) { const seed = Math.floor(Math.random() * 2 ** 30); this.demo = demo; this.api.StartRun(world, leader, seed, demo); this.stage.start(world, seed, this.api); this.snap = this.api.step(0, 0, 0); this.leader = leader; this.hints = { moved: 0 }; this.danger = 0; this.boss = false; }
  attract() { const open = this.cfg.worlds.map((_, i) => i).filter(i => this.api.WorldOpen(i)); this.start(open[Math.floor(Math.random() * open.length)], Math.floor(Math.random() * 6), true); this.sound.play('title'); }
  pauseIfRunning() { if (this.state === 'run') this.act('pause'); }

  go(screen, focus) { if (screen === 'title' && this.state === 'results') this.attract(); if (screen === 'research' && this.state === 'results') this.attract(); if (screen === 'options') this.from = this.state; this.state = screen; this.ui.show(screen, focus); }

  act(a, v) {
    const { api, sel, settings: s } = this; switch (a) {
      case 'go': this.go(v); break;
      case 'quit': this.persist(); window.desktop?.quit(); break;
      case 'back': this.persist(); this.state = this.from; this.ui.show(this.from); break;
      case 'world': sel.world = +v; this.go('expedition', `[data-act=world][data-v="${v}"]`); break;
      case 'leader': sel.leader = +v; this.go('expedition', `[data-act=leader][data-v="${v}"]`); break;
      case 'hire': if (api.UnlockLeader(sel.leader)) { this.sound.fx('recruit'); this.persist(); } this.go('expedition', '#begin'); break;
      case 'buy': if (api.Buy(+v)) { this.sound.fx('upgrade'); this.persist(); } else this.sound.fx('deny'); this.go('research', '#u' + v); break;
      case 'begin': this.persist(); this.start(sel.world, sel.leader, false); this.state = 'run'; this.ui.show(''); this.sound.play(this.cfg.worlds[sel.world].id); this.ui.toast(this.ui.name('world', this.cfg.worlds[sel.world]), 'big'); break;
      case 'pause': if (this.state === 'run') { this.state = 'pause'; this.ui.show('pause'); } break;
      case 'resume': this.state = 'run'; this.ui.show(''); break;
      case 'abandon': this.finish(false); break;
      case 'pick': if (api.ChooseUpgrade(+v)) this.choice(); break;
      case 'raise': if (api.ChooseStructure(+v)) this.choice(); else this.sound.fx('deny'); break;
      case 'opt': { const [k, d] = v.split(':'), n = +d; if (k.endsWith('Volume')) s[k] = Math.round(Math.min(1, Math.max(0, s[k] + n * .1)) * 10) / 10; else if (k === 'qualityTier') s[k] = (s[k] + 1 + n + 5) % 5 - 1; else if (k === 'language') { s.language = LANGS[(LANGS.indexOf(this.lang) + 1) % LANGS.length]; this.language(s.language).then(() => this.ui.show('options', '#olanguagep')); return; } else s[k] = !s[k]; this.apply(); this.ui.show('options', `#o${k}${n < 0 ? 'm' : 'p'}`); break; }
    }
  }
  /** After a card was chosen: show the next choice or return to play. */
  choice() { this.snap = this.api.step(0, 0, 0); this.state = 'run'; this.checkPhase() || this.ui.show(''); }
  checkPhase() {
    const p = this.snap.phase; if (p === PHASE.LEVELUP) { this.state = 'levelup'; this.ui.show('levelup'); return true; } if (p === PHASE.BUILD) { this.state = 'build'; this.ui.show('build'); return true; }
    if (p >= PHASE.VICTORY && !this.ending) { this.ending = true; const won = p === PHASE.VICTORY; this.state = 'ending'; this.ui.show(''); this.sound.play(won ? 'victory' : 'defeat'); setTimeout(() => { this.ending = false; this.finish(won); }, won ? 2600 : 1700); return true; } return false;
  }
  finish(won) { const points = this.api.EndRun(), ach = this.api.DrainAchievements().split(',').filter(Boolean); this.result = { won, points, ach: [...(this.runAch || []), ...ach] }; this.runAch = []; this.persist(); this.state = 'results'; this.ui.show('results'); if (!won && this.sound.want !== 'defeat') this.sound.play('defeat'); }

  loop(t) {
    requestAnimationFrame(n => this.loop(n)); let dt = Math.min(.1, (t - this.last) / 1000); this.last = t; if (Math.abs(dt - 1 / 60) < .004) dt = 1 / 60; const { input: i, ui, stage } = this; i.poll(this.state === 'run');
    if (this.state !== 'run' && this.state !== 'ending') { if (i.nav) ui.navigate(i.nav); if (i.accept) ui.accept(); if (i.back) this.back(); } else if (i.pause && this.state === 'run') this.act('pause'); i.clear();
    const live = this.demo || this.state === 'run', slow = this.state === 'ending' ? .35 : 1;
    if (live) { this.snap = this.api.step(dt, i.x, i.y); stage.events(this.snap, (type, v, idx) => this.react(type, v, idx)); if (this.demo && this.snap.phase >= PHASE.VICTORY) this.attract(); }
    this.gfx.shift = this.demo && innerWidth > 700 ? .34 : 0; const vdt = live ? dt : this.state === 'ending' ? dt * slow : 0; stage.draw(this.snap, vdt, { mx: this.demo ? this.snap.fx : i.x, my: this.demo ? this.snap.fy : i.y, leader: this.leader, demo: this.demo });
    if (!this.demo) { ui.update(this.snap); if (this.state === 'run') { this.guide(dt); this.mood(); const a = this.api.DrainAchievements(); if (a) for (const id of a.split(',')) { (this.runAch ??= []).push(id); ui.toast(ui.t('toast.achievement', ui.t('ach.' + id)), 'gold'); } this.checkPhase(); } } ui.numbers(); this.#perf(t);
  }
  back() { const s = this.state; if (s === 'pause') this.act('resume'); else if (s === 'build') this.act('raise', -1); else if (s === 'options') this.act('back'); else if (['expedition', 'research', 'bestiary', 'credits', 'results'].includes(s)) this.go('title'); }

  react(t, v, idx) {
    if (this.demo) return; const { ui, cfg } = this; this.sound.event(t, idx); const e = () => ui.name('enemy', cfg.enemies[idx]);
    switch (t) {
      case EV.EliteSpawned: ui.toast(ui.t('toast.elite', e()), 'warn'); break; case EV.BossSpawned: ui.toast(ui.t('toast.boss', e()), 'warn big'); this.boss = true; this.sound.play('boss'); break;
      case EV.Recruited: ui.toast(ui.t('toast.recruited', e()), 'good'); this.hints.recruited = 1; break; case EV.Scrapped: ui.toast(ui.t('toast.scrapped', v)); break; case EV.CompanionLost: ui.toast(ui.t('toast.lost', e()), 'warn'); break; case EV.NotEnoughBrass: ui.toast(ui.t('toast.nobrass', v)); break;
      case EV.StructureDestroyed: ui.toast(ui.t('toast.destroyed', ui.name('structure', cfg.structures[idx])), 'warn'); break; case EV.PlayerRevived: ui.toast(ui.t('toast.revived'), 'gold'); break; case EV.Synergy: ui.toast(ui.t(v > 1.5 ? 'toast.overclocked' : 'toast.charged'), 'good'); break;
      case EV.Evolved: ui.toast(ui.t('toast.evolved', ui.loc.get(`evolution.${cfg.gadgets[idx].id}.name`) ?? cfg.gadgets[idx].evolvedName), 'gold big'); break;
    }
  }
  /** Contextual hints during the first expeditions. */
  guide(dt) {
    const s = this.snap, h = this.hints, u = this.ui; h.runs ??= this.save().totalRuns; let k = ''; if (Math.hypot(this.input.x, this.input.y) > .3) h.moved += dt;
    if (h.runs < 3) { if (h.moved < 1.2) k = 'hint.move.' + this.input.device; else if (s.remnants.n && !h.recruited) k = 'hint.recruit'; else if (s.brass >= 15 && s.built < 1) k = 'hint.build'; else if (s.time < 14) k = 'hint.collect'; } u.set(u.el.hint, 'hidden', !k); if (k) u.set(u.el.hint, 'text', u.t(k));
  }
  mood() { const s = this.snap; if (this.boss) return; let near = 0; for (let i = 0; i < s.enemies.n; i++) { const o = s.enemies.o + i * S.enemies, d = Math.hypot(s.b[o] - s.x, s.b[o + 1] - s.y); if (d < 8) near += s.b[o + 5] & 1 ? 8 : 1; } const v = Math.min(1, Math.max(0, (near - 3) / 12) + (s.hp / s.maxHp < .35 ? .4 : 0)); this.danger += (v - this.danger) * .02; if (Math.abs(this.danger - (this.sent ?? 0)) > .03) this.sound.danger(this.sent = this.danger); }
  /** Lowers the automatic quality tier when frames stay slow. */
  #perf(t) { const p = this.p ??= { t, n: 0 }; p.n++; if (t - p.t < 3000) return; this.fps = p.n / (t - p.t) * 1000; p.t = t; p.n = 0; if (document.hidden) return; if (this.fps < 40 && this.settings.qualityTier < 0 && this.tier > 0) { if (++this.slow > 1) { this.autoTier = this.tier - 1; this.slow = 0; this.apply(); } } else this.slow = 0; }
}
const game = window.game = new Game(); game.slow = 0;
game.boot().catch(e => { console.error(e); const b = document.querySelector('#boot'); if (b) { b.querySelector('p').textContent = 'BRASSLIGHT could not start: ' + e.message; b.classList.add('failed'); } });
