using System;
using System.Collections.Generic;
using System.Runtime.InteropServices.JavaScript;
using System.Text.Json;
using System.Text.Json.Serialization;
using Vamp.Core.Config;
using Vamp.Core.Math;
using Vamp.Core.Meta;
using Vamp.Core.Simulation;

/// <summary>JSON metadata generated at compile time (trimming/AOT safe).</summary>
[JsonSourceGenerationOptions(IncludeFields = true)]
[JsonSerializable(typeof(BalanceConfig))]
[JsonSerializable(typeof(SaveData))]
[JsonSerializable(typeof(SettingsData))]
internal partial class JsonContext : JsonSerializerContext { }

/// <summary>
/// Browser bridge. JavaScript drives the shared Vamp.Core simulation through these exports and reads one
/// packed float snapshot per frame directly from WebAssembly memory (layout mirrored in wwwroot/js/core.js).
/// </summary>
public static partial class Bridge
{
    private const int HeaderSize = 64;
    private static readonly float[] Buffer = GC.AllocateArray<float>(65536, pinned: true);
    private static readonly AutoPilot Pilot = new AutoPilot();
    private static readonly HashSet<int> Seen = new HashSet<int>();
    private static readonly List<int> Recruited = new List<int>();
    private static readonly List<string> NewAchievements = new List<string>();
    private static readonly Vec2[] PlotPos = new Vec2[64];
    private static readonly int[] PlotStruct = new int[64];
    private static BalanceConfig _config;
    private static MetaProgress _meta;
    private static GameSimulation _sim;
    private static bool _demo, _mobile, _recorded;

    public static void Main() { }

    /// <summary>Loads balance data and save game. Returns an error text or an empty string.</summary>
    [JSExport]
    internal static string Init(string balanceJson, string saveJson, bool mobile)
    {
        _mobile = mobile;
        _config = JsonSerializer.Deserialize(balanceJson, JsonContext.Default.BalanceConfig);
        var errors = _config.Resolve();
        SaveData save = null;
        try { if (!string.IsNullOrEmpty(saveJson)) save = JsonSerializer.Deserialize(saveJson, JsonContext.Default.SaveData); }
        catch (JsonException) { save = null; }
        _meta = new MetaProgress(_config, save);
        return string.Join("; ", errors);
    }

    [JSExport] internal static string GetSave() => JsonSerializer.Serialize(_meta.Save, JsonContext.Default.SaveData);
    [JSExport] internal static void SetSettings(string json) => _meta.Save.settings = JsonSerializer.Deserialize(json, JsonContext.Default.SettingsData) ?? new SettingsData();
    [JSExport] internal static void Select(string world, string leader) { _meta.Save.selectedWorld = world; _meta.Save.selectedLeader = leader; }
    [JSExport] internal static int Points() => _meta.Save.researchPoints;
    [JSExport] internal static int Level(int upgrade) => _meta.Level(_config.metaUpgrades[upgrade].id);
    [JSExport] internal static int NextCost(int upgrade) => _meta.NextCost(_config.metaUpgrades[upgrade]);
    [JSExport] internal static bool Buy(int upgrade) => _meta.Buy(_config.metaUpgrades[upgrade]) && Evaluate();
    [JSExport] internal static bool WorldOpen(int world) => _meta.IsWorldUnlocked(_config.worlds[world]);
    [JSExport] internal static bool LeaderOpen(int leader) => _meta.IsLeaderUnlocked(_config.leaders[leader]);
    [JSExport] internal static bool UnlockLeader(int leader) => _meta.UnlockLeader(_config.leaders[leader]) && Evaluate();

    private static bool Evaluate()
    {
        AchievementRules.EvaluateLifetime(_config, _meta.Save, NewAchievements);
        return true;
    }

    /// <summary>Comma-separated achievements unlocked since the last call.</summary>
    [JSExport]
    internal static string DrainAchievements()
    {
        if (NewAchievements.Count == 0) return "";
        string s = string.Join(",", NewAchievements);
        NewAchievements.Clear();
        return s;
    }

    /// <summary>Starts a run. A demo run is played by the autopilot and never recorded.</summary>
    [JSExport]
    internal static void StartRun(int world, int leader, int seed, bool demo)
    {
        _demo = demo;
        _recorded = false;
        Seen.Clear();
        Recruited.Clear();
        var mods = demo ? new RunModifiers { MaxHpBonus = 100000f, StartingBrass = 60 } : _meta.CreateModifiers(leader);
        _sim = new GameSimulation(_config, new RunSetup { World = world, Leader = leader, Seed = (uint)seed | 1u, Mobile = _mobile, Modifiers = mods });
    }

    /// <summary>Blocking scenery around a point as a flat list of x, y, radius.</summary>
    [JSExport]
    internal static double[] Obstacles(float x, float y, float range)
    {
        var list = new List<double>();
        float size = _config.obstacles.cellSize;
        int r = (int)MathF.Ceiling(range / size), cx = (int)MathF.Floor(x / size), cy = (int)MathF.Floor(y / size);
        for (int i = cx - r; i <= cx + r; i++)
        for (int j = cy - r; j <= cy + r; j++)
            if (ObstacleField.TryGet(_config, _sim.Setup.Seed, i, j, out Vec2 p, out float radius)) { list.Add(p.X); list.Add(p.Y); list.Add(radius); }
        return list.ToArray();
    }

    [JSExport] internal static bool ChooseUpgrade(int offer) => _sim.ChooseUpgrade(offer);
    [JSExport] internal static bool ChooseStructure(int offer) => _sim.ChooseStructure(offer);

    /// <summary>Records the finished or abandoned run once and returns the research points earned.</summary>
    [JSExport]
    internal static int EndRun()
    {
        if (_recorded || _demo) return 0;
        _recorded = true;
        AchievementRules.EvaluateDuringRun(_sim, _meta.Save, NewAchievements);
        int points = _meta.RecordRun(_sim, Recruited, Seen);
        Evaluate();
        return points;
    }

#if DEBUG_TOOLS
    /// <summary>Test hook: fast-forwards with the autopilot.</summary>
    [JSExport]
    internal static void FastForward(float seconds)
    {
        for (int i = 0; i < seconds * 60 && !_sim.IsOver; i++) { Pilot.ResolveChoices(_sim); _sim.Step(1f / 60f, Pilot.Steer(_sim)); }
    }
#endif

    /// <summary>Advances the run and returns the address of the snapshot buffer.</summary>
    [JSExport]
    internal static unsafe int Frame(float dt, float moveX, float moveY)
    {
        if (_demo)
        {
            for (int i = 0; i < 8 && (_sim.Phase == RunPhase.LevelUpChoice || _sim.Phase == RunPhase.BuildChoice); i++) Pilot.ResolveChoices(_sim);
            _sim.Step(dt, Pilot.Steer(_sim));
        }
        else
        {
            _sim.Step(dt, new Vec2(moveX, moveY));
            foreach (var e in _sim.Events)
            {
                if (e.Type == SimEventType.EnemyKilled) Seen.Add(e.Index);
                else if (e.Type == SimEventType.Recruited) Recruited.Add(e.Index);
            }
            if (_sim.Events.Count > 0) AchievementRules.EvaluateDuringRun(_sim, _meta.Save, NewAchievements);
        }
        Pack();
        fixed (float* p = Buffer) return (int)p;
    }

    private static void Pack()
    {
        var s = _sim;
        var b = Buffer;
        var p = s.Player;
        int k = HeaderSize;
        b[0] = (int)s.Phase; b[1] = s.Time; b[2] = p.Hp; b[3] = p.MaxHp; b[4] = p.Level; b[5] = p.Xp; b[6] = p.XpToNext;
        b[7] = p.Brass; b[8] = s.Stats.Kills; b[9] = s.CrewCount; b[10] = s.CrewCapacity;
        b[11] = p.Pos.X; b[12] = p.Pos.Y; b[13] = p.Facing.X; b[14] = p.Facing.Y; b[15] = p.Invuln;
        b[16] = s.OnPlot ? 1 : 0; b[17] = s.CurrentPlotPos.X; b[18] = s.CurrentPlotPos.Y; b[19] = s.PlotProgress;
        b[20] = s.ActiveRemnant; b[21] = s.ActiveRemnantWillScrap ? 1 : 0; b[22] = s.Stats.Recruited; b[23] = s.Stats.StructuresBuilt;
        b[24] = s.Stats.BrassCollected; b[25] = s.ResearchPoints; b[26] = s.MagnetRadius; b[27] = p.RevivesLeft; b[28] = s.Stats.Scrapped;

        int n = 0;
        for (int i = 0; i < s.Enemies.Length; i++)
        {
            ref var e = ref s.Enemies[i];
            if (!e.Active) continue;
            int flags = (e.Elite ? 1 : 0) | (e.Boss ? 2 : 0) | (e.Flash > 0f ? 4 : 0) | (e.Charging > 0f ? 8 : 0) | (e.Slow > 0f ? 16 : 0);
            b[k++] = e.Pos.X; b[k++] = e.Pos.Y; b[k++] = e.Radius; b[k++] = e.Def; b[k++] = e.Facing.X; b[k++] = flags; b[k++] = e.Hp / e.MaxHp; b[k++] = i;
            n++;
        }
        b[40] = n; n = 0;
        for (int i = 0; i < s.Projectiles.Length; i++)
        {
            ref var q = ref s.Projectiles[i];
            if (!q.Active) continue;
            b[k++] = q.Pos.X; b[k++] = q.Pos.Y; b[k++] = q.Vel.X; b[k++] = q.Vel.Y; b[k++] = (int)q.Kind; b[k++] = q.Radius; b[k++] = q.Life;
            n++;
        }
        b[41] = n; n = 0;
        for (int i = 0; i < s.Pickups.Length; i++)
        {
            ref var q = ref s.Pickups[i];
            if (!q.Active) continue;
            b[k++] = q.Pos.X; b[k++] = q.Pos.Y; b[k++] = (int)q.Kind; b[k++] = q.Value;
            n++;
        }
        b[42] = n; n = 0;
        for (int i = 0; i < s.Remnants.Length; i++)
        {
            ref var q = ref s.Remnants[i];
            if (!q.Active) continue;
            b[k++] = q.Pos.X; b[k++] = q.Pos.Y; b[k++] = q.Def; b[k++] = q.Life; b[k++] = q.Progress; b[k++] = i;
            n++;
        }
        b[43] = n; n = 0;
        for (int i = 0; i < s.Companions.Length; i++)
        {
            ref var q = ref s.Companions[i];
            if (!q.Active) continue;
            b[k++] = q.Pos.X; b[k++] = q.Pos.Y; b[k++] = q.Def; b[k++] = q.Facing.X; b[k++] = q.Hp / q.MaxHp; b[k++] = q.Radius;
            n++;
        }
        b[44] = n;
        n = s.PlotsNear(p.Pos, 34f, PlotPos, PlotStruct);
        b[45] = n;
        for (int i = 0; i < n; i++)
        {
            int si = PlotStruct[i];
            b[k++] = PlotPos[i].X; b[k++] = PlotPos[i].Y;
            if (si < 0) { b[k++] = -1; b[k++] = 0; b[k++] = 0; b[k++] = 0; b[k++] = 0; continue; }
            ref var q = ref s.Structures[si];
            var d = s.Config.structures[q.Def];
            bool active = d.Kind == StructureKind.LureBeacon ? q.Cycle < d.activeSeconds : d.Kind != StructureKind.MineField || q.Armed;
            b[k++] = q.Def; b[k++] = q.Level; b[k++] = q.MaxHp > 0f ? q.Hp / q.MaxHp : 1f; b[k++] = active ? 1 : 0; b[k++] = s.UpgradeCost(q);
        }
        b[46] = s.Gadgets.Count;
        foreach (var g in s.Gadgets)
        {
            b[k++] = g.Def; b[k++] = g.Level; b[k++] = g.Evolved ? 1 : 0; b[k++] = g.Angle; b[k++] = s.EffectiveCount(g);
            b[k++] = s.Config.gadgets[g.Def].area * s.EffectiveAreaMultiplier(g);
        }
        b[47] = s.PassiveLevels.Length;
        foreach (int l in s.PassiveLevels) b[k++] = l;
        b[48] = s.Phase == RunPhase.LevelUpChoice ? s.LevelUpOffers.Count : 0;
        if (b[48] > 0) foreach (var o in s.LevelUpOffers) { b[k++] = (int)o.Kind; b[k++] = o.Index; b[k++] = o.NextLevel; }
        b[49] = s.Phase == RunPhase.BuildChoice ? s.BuildOffers.Count : 0;
        if (b[49] > 0) foreach (int o in s.BuildOffers) { b[k++] = o; b[k++] = s.CanAfford(o) ? 1 : 0; }
        int events = Math.Min(s.Events.Count, (Buffer.Length - k) / 7);
        b[50] = events;
        for (int i = 0; i < events; i++)
        {
            var e = s.Events[i];
            b[k++] = (int)e.Type; b[k++] = e.A.X; b[k++] = e.A.Y; b[k++] = e.B.X; b[k++] = e.B.Y; b[k++] = e.Value; b[k++] = e.Index;
        }
    }
}
