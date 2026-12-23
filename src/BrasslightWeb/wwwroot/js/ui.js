// All screens and the HUD as DOM. Every control is a real button, reachable by mouse, touch, keyboard and gamepad.
import { STRIDE as S } from './core.js';
const $ = (s, e = document) => e.querySelector(s);
const esc = v => String(v).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
export const LANGS = ['en', 'de', 'fr'];

export class UI {
  constructor(game) {
    this.g = game; this.root = $('#screen'); this.hud = $('#hud'); this.nums = $('#numbers'); this.ctx = this.nums.getContext('2d'); this.toasts = $('#toasts'); this.el = {};
    for (const id of ['xp', 'lvl', 'hp', 'hpt', 'clock', 'brass', 'crew', 'kills', 'gads', 'prompt', 'boss', 'arrows', 'hint']) this.el[id] = $('#h-' + id);
    this.root.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (b && !b.disabled) { this.g.sound.fx('click'); this.g.act(b.dataset.act, b.dataset.v); } });
    $('#h-pause').addEventListener('click', () => this.g.act('pause')); this.root.addEventListener('focusin', e => { if (e.target.dataset.act && this.focused && e.target !== this.focused) this.g.sound.fx('select'); this.focused = e.target; });
    this.root.addEventListener('pointerover', e => { const b = e.target.closest('[data-act]'); if (b && !b.disabled && e.pointerType === 'mouse' && document.activeElement !== b) b.focus({ preventScroll: true }); });
  }
  // ---- text ---------------------------------------------------------------------
  strings(en, active) { const m = t => new Map(t.entries.map(e => [e.k, e.v])); this.en = m(en); this.loc = m(active); }
  t(k, ...a) { return (this.loc.get(k) ?? this.en.get(k) ?? k).replace(/\{(\d)(?::[^}]*)?\}/g, (_, i) => a[i] ?? ''); }
  name(p, d, f = 'displayName') { return this.loc.get(`${p}.${d.id}.name`) ?? d[f]; }
  desc(p, d, f = 'description') { return this.loc.get(`${p}.${d.id}.desc`) ?? d[f]; }
  icon(n, cls = '') { const i = this.g.stage.map.icons.indexOf(n); return `<i class="ic ${cls}" style="--c:${i % 8};--r:${Math.floor(i / 8)}"></i>`; }
  creature(sprite, cls = '') { const m = this.g.stage.map, b = m.bosses.indexOf(sprite); return b < 0 ? `<i class="cr ${cls}" style="--r:${m.creatures.indexOf(sprite)}"></i>` : `<i class="cr boss ${cls}" style="--r:${b}"></i>`; }

  // ---- screens --------------------------------------------------------------------
  show(name, focus) {
    this.name_ = name; const f = this[name]; this.root.className = name || 'none'; this.root.innerHTML = f ? f.call(this) : ''; this.hud.hidden = !['run', 'pause', 'levelup', 'build', 'results'].includes(name || 'run') || this.g.demo; this.focused = null; if (name) this.set(this.el.hint, 'hidden', true);
    const b = (focus && $(focus, this.root)) || $('[autofocus]', this.root) || $('[data-act]:not(:disabled)', this.root); if (b) { b.focus({ preventScroll: true }); this.focused = b; }
  }
  btn(act, label, o = {}) { return `<button data-act="${act}" ${o.v !== undefined ? `data-v="${o.v}"` : ''} ${o.id ? `id="${o.id}"` : ''} class="${o.cls || ''}" ${o.off ? 'disabled' : ''} ${o.focus ? 'autofocus' : ''}>${label}</button>`; }
  panel(title, body, foot = '', cls = '') { return `<section class="panel ${cls}"><h2>${title}</h2><div class="body">${body}</div><footer>${foot}</footer></section>`; }
  points() { return `<p class="points">${this.icon('research')} ${this.t('menu.points', this.g.api.Points())}</p>`; }

  title() {
    const seen = this.g.save().seenSpecies.length; return `<div class="hero"><h1>Brasslight</h1><p class="sub">${this.t('subtitle')}</p><nav>${this.btn('go', this.t('menu.start'), { v: 'expedition', cls: 'main', focus: true })}${this.btn('go', `${this.t('menu.research')}<small>${this.g.api.Points()}</small>`, { v: 'research' })}${this.btn('go', `${this.t('menu.bestiary')}<small>${seen}/${this.g.cfg.enemies.length}</small>`, { v: 'bestiary' })}${this.btn('go', this.t('menu.options'), { v: 'options' })}${this.btn('go', this.t('menu.credits'), { v: 'credits' })}${window.desktop ? this.btn('quit', this.t('menu.quit')) : ''}</nav><p class="foot">${this.t('title.footer')}</p></div>`;
  }
  expedition() {
    const { cfg, api, sel } = this.g, w = cfg.worlds[sel.world], l = cfg.leaders[sel.leader], wo = api.WorldOpen(sel.world), lo = api.LeaderOpen(sel.leader), gd = cfg.gadgets.find(g => g.id === l.startingGadget), need = w.unlockedByWorld && cfg.worlds.find(x => x.id === w.unlockedByWorld);
    const worlds = cfg.worlds.map((x, i) => this.btn('world', `<span class="map" style="background-image:url(assets/sprites/ground_${i}.png)">${this.creature(cfg.enemies.find(e => e.id === x.bossId).sprite)}</span><b>${esc(this.name('world', x))}</b>`, { v: i, cls: 'tile' + (i === sel.world ? ' on' : '') + (api.WorldOpen(i) ? '' : ' locked') })).join('');
    const leaders = cfg.leaders.map((x, i) => this.btn('leader', `<i class="le" style="--r:${x.sprite}"></i>`, { v: i, cls: 'face' + (i === sel.leader ? ' on' : '') + (api.LeaderOpen(i) ? '' : ' locked') })).join('');
    return this.panel(this.t('expedition.title'), `<div class="tiles">${worlds}</div><p class="note">${wo ? esc(w.source) : this.t('expedition.locked', esc(this.name('world', need)))}</p><div class="faces">${leaders}</div><div class="who"><b>${esc(this.name('leader', l))}</b><p>${esc(this.desc('leader', l))}</p><p>${this.icon(gd.id)} ${esc(this.name('gadget', gd))}</p></div>`,
      this.btn('go', this.t('menu.back'), { v: 'title' }) + (lo ? this.btn('begin', this.t('expedition.begin'), { cls: 'main', off: !wo, focus: true, id: 'begin' }) : this.btn('hire', this.t('expedition.unlock', l.unlockCost), { cls: 'main', off: api.Points() < l.unlockCost, id: 'begin' })), 'wide');
  }
  research() {
    const { cfg, api } = this.g; return this.panel(this.t('research.title'), this.points() + `<div class="list">${cfg.metaUpgrades.map((u, i) => { const l = api.Level(i), c = api.NextCost(i); return this.btn('buy', `${this.icon(u.id)}<span><b>${esc(this.name('research', u))}</b><em>${esc(this.desc('research', u))}</em></span><span class="pips">${'<i class="on"></i>'.repeat(l)}${'<i></i>'.repeat(u.maxLevel - l)}</span><strong>${c < 0 ? '✓' : c}</strong>`, { v: i, cls: 'row' + (c >= 0 && api.Points() < c ? ' poor' : ''), id: 'u' + i }); }).join('')}</div>`, this.btn('go', this.t('menu.back'), { v: 'title' }), 'wide');
  }
  bestiary() {
    const { cfg } = this.g, s = this.g.save(); return this.panel(this.t('bestiary.title'), cfg.worlds.map(w => `<h3>${esc(this.name('world', w))}</h3><div class="beasts">${[...w.enemyIds, w.bossId].map(id => { const e = cfg.enemies.find(x => x.id === id), seen = s.seenSpecies.includes(id), rec = s.recruitedSpecies.includes(id); return `<figure class="${seen ? '' : 'unseen'}">${this.creature(e.sprite)}<figcaption>${seen ? esc(this.name('enemy', e)) : this.t('bestiary.unknown')}${rec ? ' ★' : ''}</figcaption>${seen ? `<p>${this.t('lore.' + id)}</p>` : ''}</figure>`; }).join('')}</div>`).join('') + `<p class="note">${this.t('bestiary.legend')}</p>`, this.btn('go', this.t('menu.back'), { v: 'title', focus: true }), 'wide');
  }
  options() {
    const s = this.g.settings, q = ['Low', 'Medium', 'High', 'Ultra'], on = v => this.t(v ? 'options.on' : 'options.off'); const step = (k, label) => `<div class="opt"><span>${label}</span>${this.btn('opt', '−', { v: k + ':-1', id: 'o' + k + 'm' })}${this.btn('opt', '+', { v: k + ':1', id: 'o' + k + 'p' })}</div>`, tog = (k, label) => `<div class="opt"><span>${label}</span>${this.btn('opt', '⇄', { v: k + ':1', id: 'o' + k + 'p' })}</div>`;
    return this.panel(this.t('options.title'), step('musicVolume', this.t('options.music', Math.round(s.musicVolume * 100))) + step('sfxVolume', this.t('options.sfx', Math.round(s.sfxVolume * 100))) + step('qualityTier', this.t('options.quality', s.qualityTier < 0 ? `${this.t('options.auto')} (${this.t('quality.' + q[this.g.tier])})` : this.t('quality.' + q[s.qualityTier]))) + tog('depthOfField', this.t('options.dof', on(s.depthOfField))) + tog('screenShake', this.t('options.shake', on(s.screenShake))) + tog('damageNumbers', this.t('options.numbers', on(s.damageNumbers))) + tog('language', this.t('options.language', this.t('language.' + this.g.lang))), this.btn('back', this.t('menu.back'), { focus: true }));
  }
  credits() { return this.panel(this.t('credits.title'), `<p class="pre">${esc(this.t('credits.body'))}</p>`, this.btn('go', this.t('menu.back'), { v: 'title' })); }
  pause() {
    const { cfg, snap: s } = this.g, b = s.b, g = [], p = []; for (let i = 0; i < s.gadgets.n; i++) { const o = s.gadgets.o + i * S.gadgets, d = cfg.gadgets[b[o]]; g.push(`<li>${this.icon((b[o + 2] ? 'evo_' : '') + d.id)}<span>${esc(b[o + 2] ? this.loc.get(`evolution.${d.id}.name`) ?? d.evolvedName : this.name('gadget', d))}</span><b>${b[o + 1]}</b></li>`); } for (let i = 0; i < s.passives.n; i++) { const l = b[s.passives.o + i]; if (l) p.push(`<li>${this.icon(cfg.passives[i].id)}<span>${esc(this.name('passive', cfg.passives[i]))}</span><b>${l}</b></li>`); }
    return this.panel(this.t('pause.title'), `<ul class="kit">${g.join('')}${p.join('')}</ul>`, this.btn('resume', this.t('pause.resume'), { cls: 'main', focus: true }) + this.btn('go', this.t('menu.options'), { v: 'options' }) + this.btn('abandon', this.t('pause.abandon')));
  }
  levelup() {
    const { cfg, snap: s } = this.g, b = s.b; let h = ''; for (let i = 0; i < s.offers.n; i++) {
      const o = s.offers.o + i * 3, k = b[o], d = k === 2 ? cfg.passives[b[o + 1]] : k === 4 ? null : cfg.gadgets[b[o + 1]], evo = k === 3, tag = k === 0 ? this.t('levelup.new') : evo ? this.t('levelup.evolve') : d ? this.t('levelup.level', b[o + 2]) : ''; let hint = ''; if (k === 1 || k === 0) { const q = cfg.passives.find(x => x.id === d.evolveWithPassive); hint = `<small>${this.icon(q.id)} + ${this.t('levelup.level', cfg.player.maxGadgetLevel)} = ${this.icon('evo_' + d.id)}</small>`; }
      if (k === 2) for (let j = 0; j < s.gadgets.n; j++) { const q = s.gadgets.o + j * S.gadgets, gd = cfg.gadgets[b[q]]; if (gd.evolveWithPassive === d.id && !b[q + 2]) hint = `<small>${this.icon(gd.id)} → ${this.icon('evo_' + gd.id)}</small>`; }
      h += this.btn('pick', `${this.icon(d ? (evo ? 'evo_' : '') + d.id : 'heal', 'xl')}<b>${esc(!d ? this.t('levelup.heal') : evo ? this.loc.get(`evolution.${d.id}.name`) ?? d.evolvedName : this.name(k === 2 ? 'passive' : 'gadget', d))}</b><em>${tag}</em><p>${esc(!d ? this.t('levelup.healdesc') : evo ? this.loc.get(`evolution.${d.id}.desc`) ?? d.evolvedDescription : this.desc(k === 2 ? 'passive' : 'gadget', d))}</p>${hint}`, { v: i, cls: 'card' + (evo ? ' evo' : k === 0 ? ' new' : ''), focus: !i });
    } return `<div class="choice"><h2>${this.t('levelup.title', s.level)}</h2><div class="cards">${h}</div></div>`;
  }
  build() {
    const { cfg, snap: s } = this.g, b = s.b; let h = '', first = true; for (let i = 0; i < s.builds.n; i++) { const o = s.builds.o + i * 2, d = cfg.structures[b[o]], ok = b[o + 1] > 0; h += this.btn('raise', `<i class="st" style="--r:${d.sprite}"></i><b>${esc(this.name('structure', d))}</b><em>${this.icon('brass')} ${d.cost}</em><p>${esc(this.desc('structure', d))}</p>`, { v: i, cls: 'card', off: !ok, focus: ok && first }); if (ok) first = false; }
    return `<div class="choice"><h2>${this.t('build.title')}</h2><p class="points">${this.t('build.brass', s.brass)}</p><div class="cards">${h}</div>${this.btn('raise', this.t('build.leave'), { v: -1 })}</div>`;
  }
  results() {
    const { snap: s, result: r } = this.g, m = Math.floor(s.time / 60), sec = String(Math.floor(s.time % 60)).padStart(2, '0'), rows = this.t('results.body', m, sec, s.level, s.kills, s.recruited, s.built, s.brassTotal).split('\n').map(l => { const i = l.indexOf(':'); return `<div><dt>${esc(l.slice(0, i))}</dt><dd>${esc(l.slice(i + 1).trim())}</dd></div>`; }).join('');
    return this.panel(this.t(r.won ? 'results.victory' : 'results.defeat'), `<dl>${rows}</dl><p class="points big">${this.icon('research')} ${this.t('results.points', r.points, this.g.api.Points())}</p>${r.ach.map(a => `<p class="ach">★ ${esc(this.t('ach.' + a))}</p>`).join('')}`, this.btn('go', this.t('results.continue'), { v: 'title' }) + this.btn('go', this.t('menu.research'), { v: 'research', cls: 'main', focus: true }), r.won ? 'won' : '');
  }

  // ---- navigation -------------------------------------------------------------------
  navigate([dx, dy]) {
    const all = [...this.root.querySelectorAll('[data-act]:not(:disabled)')]; if (!all.length) return; const cur = document.activeElement; if (!all.includes(cur)) return all[0].focus(); const a = cur.getBoundingClientRect(), ax = a.x + a.width / 2, ay = a.y + a.height / 2; let best, score = 1e9;
    for (const e of all) { if (e === cur) continue; const r = e.getBoundingClientRect(), x = r.x + r.width / 2 - ax, y = r.y + r.height / 2 - ay, along = x * dx + y * dy, across = Math.abs(x * dy) + Math.abs(y * dx); if (along < 4) continue; const v = along + across * 2.4; if (v < score) { score = v; best = e; } } if (best) { best.focus(); best.scrollIntoView({ block: 'nearest' }); }
  }
  accept() { const e = document.activeElement; if (this.root.contains(e) && e.dataset.act) e.click(); }

  // ---- HUD ------------------------------------------------------------------------------
  toast(text, cls = '') { const p = document.createElement('p'); p.textContent = text; p.className = cls; this.toasts.append(p); while (this.toasts.children.length > 4) this.toasts.firstChild.remove(); setTimeout(() => p.remove(), 3400); }
  set(el, k, v) { const c = el._ ??= {}; if (c[k] === v) return; c[k] = v; if (k === 'text') el.textContent = v; else if (k === 'html') el.innerHTML = v; else if (k === 'hidden') el.hidden = v; else el.style.setProperty(k, v); }

  update(s) {
    const { cfg, stage, gfx } = this.g, E = this.el, b = s.b, set = this.set, pct = v => (Math.max(0, Math.min(1, v)) * 100).toFixed(1) + '%', left = cfg.run.bossTimeSeconds - s.time, tm = Math.max(0, Math.floor(s.time)); set(E.xp, '--v', pct(s.xp / s.xpNext)); set(E.lvl, 'text', this.t('hud.level', s.level)); set(E.hp, '--v', pct(s.hp / s.maxHp)); set(E.hpt, 'text', `${Math.ceil(Math.max(0, s.hp))} / ${Math.round(s.maxHp)}`); set(E.clock, 'text', `${String(Math.floor(tm / 60)).padStart(2, '0')}:${String(tm % 60).padStart(2, '0')}`); set(E.clock, '--v', pct(s.time / cfg.run.bossTimeSeconds)); set(E.brass, 'text', s.brass); set(E.crew, 'text', `${s.crew}/${s.crewCap}`); set(E.kills, 'text', s.kills);
    let g = ''; for (let i = 0; i < s.gadgets.n; i++) { const o = s.gadgets.o + i * S.gadgets; g += this.icon((b[o + 2] ? 'evo_' : '') + cfg.gadgets[b[o]].id) + `<b>${b[o + 1]}</b>`; } set(E.gads, 'html', g);
    // Prompt above the plot or remnant the player stands on
    let txt = '', px = s.x, pz = s.y, prog = 0; if (s.remnant >= 0) for (let i = 0; i < s.remnants.n; i++) { const o = s.remnants.o + i * S.remnants; if (b[o + 5] === s.remnant) { txt = s.willScrap ? this.t('hud.scrapping', cfg.recruit.scrapBrass) : this.t('hud.recruiting', this.name('enemy', cfg.enemies[b[o + 2]])); px = b[o]; pz = b[o + 1]; prog = b[o + 4]; } }
    if (!txt && s.onPlot) for (let i = 0; i < s.plots.n; i++) { const o = s.plots.o + i * S.plots; if (Math.hypot(b[o] - s.plotX, b[o + 1] - s.plotY) > .1) continue; px = b[o]; pz = b[o + 1]; prog = s.plotProgress; if (b[o + 2] < 0) txt = this.t('hud.surveying'); else { const d = cfg.structures[b[o + 2]], n = this.name('structure', d); txt = b[o + 3] >= cfg.build.maxStructureLevel ? this.t('hud.maxed', n) : this.t('hud.upgrading', n, b[o + 3] + 1, b[o + 6]); } }
    set(E.prompt, 'hidden', !txt); if (txt) { const [x, y] = gfx.project(px, 3, pz); E.prompt.style.transform = `translate(${Math.min(innerWidth - 150, Math.max(150, x))}px,${y}px) translate(-50%,-100%)`; set(E.prompt.firstElementChild, 'text', txt); set(E.prompt, '--v', pct(prog)); }
    // Boss bar and off-screen markers
    let boss = -1; const marks = []; for (let i = 0; i < s.enemies.n; i++) { const o = s.enemies.o + i * S.enemies; if (b[o + 5] & 2) boss = o; if (b[o + 5] & 3) marks.push([b[o], b[o + 1], b[o + 5] & 2 ? 'boss' : 'elite']); } for (let i = 0; i < s.remnants.n; i++) { const o = s.remnants.o + i * S.remnants; marks.push([b[o], b[o + 1], 'remnant']); }
    if (s.brass >= 15 && s.built < 1 || s.brass >= 60) { let d = 1e9, q; for (let i = 0; i < s.plots.n; i++) { const o = s.plots.o + i * S.plots, k = Math.hypot(b[o] - s.x, b[o + 1] - s.y); if (b[o + 2] < 0 && k < d) { d = k; q = o; } } if (q !== undefined) marks.push([b[q], b[q + 1], 'plot']); }
    set(E.boss, 'hidden', boss < 0); if (boss >= 0) { set(E.boss.firstElementChild, 'text', this.name('enemy', cfg.enemies[b[boss + 3]])); set(E.boss, '--v', pct(b[boss + 6])); }
    const W = innerWidth, H = innerHeight, A = E.arrows; while (A.children.length < marks.length) A.append(document.createElement('i')); for (let i = 0; i < A.children.length; i++) { const e = A.children[i], m = marks[i]; if (!m) { e.hidden = true; continue; } const [x, y] = gfx.project(m[0], .8, m[1]), M = 34; if (x > M && x < W - M && y > 70 && y < H - M) { e.hidden = true; continue; } const a = Math.atan2(y - H / 2, x - W / 2), k = Math.min((W / 2 - M) / Math.abs(Math.cos(a) || 1e-6), (H / 2 - 62) / Math.abs(Math.sin(a) || 1e-6)); e.hidden = false; e.className = m[2]; e.style.transform = `translate(${W / 2 + Math.cos(a) * k}px,${H / 2 + Math.sin(a) * k + 14}px) rotate(${a}rad)`; }
    if (left < 60 && left > 0) set(E.clock, '--late', '1'); else set(E.clock, '--late', '0');
  }
  numbers() {
    const { stage, gfx } = this.g, c = this.ctx, d = Math.min(2, devicePixelRatio || 1), W = Math.round(innerWidth * d), H = Math.round(innerHeight * d); if (this.nums.width !== W || this.nums.height !== H) { this.nums.width = W; this.nums.height = H; } else c.clearRect(0, 0, W, H); if (!stage.numbers.length) return; c.textAlign = 'center'; c.lineJoin = 'round';
    for (const n of stage.numbers) { const k = n.t / .65, [x, y] = gfx.project(n.x, 1.7 + k * .9, n.z); c.globalAlpha = k > .6 ? (1 - k) / .4 : 1; const sz = (n.big ? 23 : 16) * (k < .15 ? 1.35 - k * 2.3 : 1); c.font = `800 ${sz * d}px "Alegreya Sans",sans-serif`; c.lineWidth = 3.4 * d; c.strokeStyle = '#1a0f12'; c.fillStyle = n.big ? '#ffcf55' : '#fff4dc'; const t = Math.round(n.v); c.strokeText(t, x * d, y * d); c.fillText(t, x * d, y * d); } c.globalAlpha = 1;
  }
}
