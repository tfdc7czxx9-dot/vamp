// Loads the shared C# simulation (WebAssembly) and exposes each frame's snapshot as plain numbers.
// The layout mirrors Bridge.Pack() in Program.cs.
export const PHASE = { PLAYING: 0, LEVELUP: 1, BUILD: 2, VICTORY: 3, DEFEAT: 4 };
export const EV = {};
['EnemyHit', 'EnemyKilled', 'EliteSpawned', 'BossSpawned', 'PlayerHit', 'PlayerRevived', 'LevelUp', 'Recruited', 'Scrapped',
  'CompanionAttack', 'CompanionLost', 'StructureBuilt', 'StructureUpgraded', 'StructureDestroyed', 'NotEnoughBrass', 'Lightning',
  'Explosion', 'Flame', 'Pulse', 'PickupCollected', 'GadgetFired', 'Evolved', 'Synergy', 'EnemyShot', 'BossCharge'].forEach((n, i) => EV[n] = i);

const HEADER = 64, SIZE = 65536;
export const STRIDE = { enemies: 8, projectiles: 7, pickups: 4, remnants: 6, companions: 6, plots: 7, gadgets: 6, passives: 1, offers: 3, builds: 2, events: 7 };
const ORDER = Object.keys(STRIDE);

export async function loadCore(onProgress) {
  const { dotnet } = await import('../_framework/dotnet.js');
  const rt = await dotnet.withModuleConfig({ onDownloadResourceProgress: (a, b) => onProgress?.(a / b) }).create();
  const api = (await rt.getAssemblyExports('BrasslightWeb.dll')).Bridge;
  const snap = { b: null };
  /** Advances the run and refreshes `snap`: header fields plus {o: offset, n: count} per list. */
  api.step = (dt, x, y) => {
    const ptr = api.Frame(dt, x, y);
    const b = snap.b = new Float32Array(rt.localHeapViewU8().buffer, ptr, SIZE);
    let o = HEADER;
    ORDER.forEach((k, i) => { const l = snap[k] ??= {}; l.o = o; l.n = b[40 + i]; o += l.n * STRIDE[k]; });
    [snap.phase, snap.time, snap.hp, snap.maxHp, snap.level, snap.xp, snap.xpNext, snap.brass, snap.kills, snap.crew, snap.crewCap,
      snap.x, snap.y, snap.fx, snap.fy, snap.invuln] = b;
    snap.onPlot = b[16] > 0; snap.plotX = b[17]; snap.plotY = b[18]; snap.plotProgress = b[19];
    snap.remnant = b[20]; snap.willScrap = b[21] > 0; snap.recruited = b[22]; snap.built = b[23];
    snap.brassTotal = b[24]; snap.points = b[25]; snap.magnet = b[26]; snap.revives = b[27]; snap.scrapped = b[28];
    return snap;
  };
  return api;
}
