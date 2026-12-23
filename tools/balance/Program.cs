// Balance laboratory: plays many autopilot expeditions in parallel and prints survival tables.
// Usage: dotnet run -c Release -- [seeds] [curve|worlds|leaders|gadgets]
using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading.Tasks;
using Vamp.Core.Config;
using Vamp.Core.Math;
using Vamp.Core.Simulation;

int seeds = args.Length > 0 ? int.Parse(args[0]) : 40;
string mode = args.Length > 1 ? args[1] : "curve";
string json = File.ReadAllText(Path.Combine(Root(), "src/Brasslight/Assets/StreamingAssets/balance.json"));

static string Root() { var d = new DirectoryInfo(AppContext.BaseDirectory); while (!Directory.Exists(Path.Combine(d.FullName, "src/Brasslight"))) d = d.Parent; return d.FullName; }
BalanceConfig Load() { var c = JsonSerializer.Deserialize<BalanceConfig>(json, new JsonSerializerOptions { IncludeFields = true }); c.Resolve(); return c; }

// research: 0 none, .5 half of every upgrade, 1 everything
(float time, bool win, int level, int kills, int crew, int built, int rp, int alive) Play(int world, int leader, uint seed, float research, string gadget = null)
{
    var c = Load();
    if (gadget != null) c.leaders[leader].startingGadget = gadget;
    var levels = c.metaUpgrades.Select(u => (int)MathF.Round(u.maxLevel * research)).ToArray();
    var sim = new GameSimulation(c, new RunSetup { World = world, Leader = leader, Seed = seed * 7919 + 13, Mobile = false, Modifiers = RunModifiers.Create(c, leader, levels) });
    var bot = new AutoPilot();
    while (!sim.IsOver && sim.Time < c.run.bossTimeSeconds + 240f) { bot.ResolveChoices(sim); sim.Step(1f / 60f, bot.Steer(sim)); }
    return (sim.Time, sim.Phase == RunPhase.Victory, sim.Player.Level, sim.Stats.Kills, sim.Stats.Recruited, sim.Stats.StructuresBuilt, sim.ResearchPoints, sim.EnemyCount);
}

void Row(string name, Func<uint, (float time, bool win, int level, int kills, int crew, int built, int rp, int alive)> f)
{
    var r = new (float time, bool win, int level, int kills, int crew, int built, int rp, int alive)[seeds];
    Parallel.For(0, seeds, i => r[i] = f((uint)i + 1));
    var t = r.Select(x => x.time / 60f).OrderBy(x => x).ToArray();
    Console.WriteLine($"{name,-34} win {100.0 * r.Count(x => x.win) / seeds,4:0}%  min p10/50/90 {t[seeds / 10],5:0.0} {t[seeds / 2],5:0.0} {t[seeds * 9 / 10],5:0.0}  lvl {r.Average(x => x.level),4:0}  kills {r.Average(x => x.kills),5:0}  crew {r.Average(x => x.crew),3:0.0}  built {r.Average(x => x.built),4:0.0}  rp {r.Average(x => x.rp),4:0}");
}

var cfg = Load();
if (mode == "worlds") foreach (float q in new[] { 0f, .4f, 1f }) for (int w = 0; w < cfg.worlds.Length; w++) { int ww = w; Row($"{cfg.worlds[w].id} research {q:0.0}", s => Play(ww, (int)(s % 6), s, q)); }
// The intended journey: a little more research for every new world.
if (mode == "curve") foreach (var (w, q) in new[] { (0, 0f), (0, .4f), (0, 1f), (1, .4f), (1, 1f), (2, .7f), (2, 1f), (3, 1f) }) Row($"{cfg.worlds[w].id} research {q:0.0}", s => Play(w, (int)(s % 6), s, q));
if (mode == "leaders") for (int l = 0; l < cfg.leaders.Length; l++) { int ll = l; Row(cfg.leaders[l].id, s => Play(0, ll, s, .4f)); }
if (mode == "gadgets") foreach (var g in cfg.gadgets) Row(g.id, s => Play(0, 0, s, .4f, g.id));
