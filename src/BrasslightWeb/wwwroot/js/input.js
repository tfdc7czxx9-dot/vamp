// Keyboard, gamepad and a floating touch stick. Menus use the same devices for navigation.
export class Input {
  constructor(stickEl) {
    this.keys = new Set(); this.x = this.y = 0; this.nav = null; this.accept = this.back = this.pause = false; this.stick = null; this.el = stickEl; this.active = false; this.pad = {}; this.onAny = null; this.device = matchMedia('(pointer:coarse)').matches ? 'touch' : 'keys';
    const NAV = { ArrowUp: [0, -1], KeyW: [0, -1], ArrowDown: [0, 1], KeyS: [0, 1], ArrowLeft: [-1, 0], KeyA: [-1, 0], ArrowRight: [1, 0], KeyD: [1, 0] };
    addEventListener('keydown', e => { this.device = 'keys'; this.onAny?.(); if (NAV[e.code]) { e.preventDefault(); this.keys.add(e.code); this.nav = NAV[e.code]; } else if (e.code === 'Escape' || e.code === 'KeyP') { if (!e.repeat) this.pause = this.back = true; } else if (e.code === 'Space' && !e.repeat) { e.preventDefault(); this.accept = true; } });
    addEventListener('keyup', e => this.keys.delete(e.code)); addEventListener('blur', () => { this.keys.clear(); this.#drop(); });
    addEventListener('pointerdown', e => { this.onAny?.(); if (e.pointerType === 'touch') this.device = 'touch'; if (!this.active || this.stick || e.target.closest('button,[data-act]')) return; if (e.pointerType === 'mouse' && e.button !== 0) return; this.stick = { id: e.pointerId, ox: e.clientX, oy: e.clientY, x: 0, y: 0 }; this.#show(); });
    addEventListener('pointermove', e => { const s = this.stick; if (!s || e.pointerId !== s.id) return; const R = 56; let dx = e.clientX - s.ox, dy = e.clientY - s.oy, d = Math.hypot(dx, dy); if (d > R) { s.ox += dx * (1 - R / d); s.oy += dy * (1 - R / d); dx *= R / d; dy *= R / d; } s.x = dx / R; s.y = dy / R; this.#show(); });
    for (const n of ['pointerup', 'pointercancel']) addEventListener(n, e => { if (this.stick?.id === e.pointerId) this.#drop(); });
    addEventListener('contextmenu', e => e.preventDefault());
  }
  #drop() { this.stick = null; this.el.hidden = true; }
  #show() { const s = this.stick, e = this.el; e.hidden = false; e.style.transform = `translate(${s.ox}px,${s.oy}px)`; e.firstElementChild.style.transform = `translate(${s.x * 56}px,${s.y * 56}px)`; }

  /** Call once per frame. */
  poll(gameplay) {
    this.active = gameplay; if (!gameplay && this.stick) this.#drop(); const k = c => this.keys.has(c) ? 1 : 0; let x = Math.max(k('KeyD'), k('ArrowRight')) - Math.max(k('KeyA'), k('ArrowLeft')), y = Math.max(k('KeyS'), k('ArrowDown')) - Math.max(k('KeyW'), k('ArrowUp'));
    for (const p of navigator.getGamepads?.() ?? []) {
      if (!p?.connected) continue; const dead = v => Math.abs(v) < .22 ? 0 : v; let gx = dead(p.axes[0] ?? 0), gy = dead(p.axes[1] ?? 0); const B = i => p.buttons[i]?.pressed; if (B(14)) gx = -1; if (B(15)) gx = 1; if (B(12)) gy = -1; if (B(13)) gy = 1; const q = this.pad; if (gx || gy || p.buttons.some(b => b.pressed)) { this.device = 'pad'; this.onAny?.(); }
      const dir = Math.hypot(gx, gy) > .55 ? (Math.abs(gx) > Math.abs(gy) ? [Math.sign(gx), 0] : [0, Math.sign(gy)]) : null, t = performance.now(); if (dir && (!q.dir || dir.join() !== q.dir.join() || t > q.next)) { this.nav = dir; q.next = t + (q.dir && dir.join() === q.dir.join() ? 130 : 380); } q.dir = dir;
      if (B(0) && !q.a) this.accept = true; if (B(1) && !q.b) this.back = true; if (B(9) && !q.s) this.pause = true; q.a = B(0); q.b = B(1); q.s = B(9); if (gx || gy) { x = gx; y = gy; }
    }
    if (this.stick) { const d = Math.hypot(this.stick.x, this.stick.y); if (d > .14) { x = this.stick.x; y = this.stick.y; } else x = y = 0; }
    const d = Math.hypot(x, y); if (d > 1) { x /= d; y /= d; } this.x = x; this.y = y;
  }
  clear() { this.nav = null; this.accept = this.back = this.pause = false; }
}
