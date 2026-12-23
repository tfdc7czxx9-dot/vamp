using NUnit.Framework;
using Vamp.Core.Math;
using Vamp.Core.Simulation;

namespace Vamp.Tests
{
    /// <summary>Evolutions, ranged enemies, boss patterns and crew/structure synergies.</summary>
    public class ContentFeaturesTest
    {
        private static void MaxGadgetAndPassive(GameSimulation sim, string passiveId)
        {
            var g = sim.Gadgets[0];
            g.Level = sim.Config.player.maxGadgetLevel;
            sim.Gadgets[0] = g;
            for (int i = 0; i < sim.Config.passives.Length; i++)
                if (sim.Config.passives[i].id == passiveId) sim.PassiveLevels[i] = 1;
        }

        [Test]
        public void test_max_gadget_with_partner_passive_is_offered_evolution()
        {
            var sim = TestHelpers.NewRun();
            var d = sim.Config.gadgets[sim.Gadgets[0].Def];
            MaxGadgetAndPassive(sim, d.evolveWithPassive);
            Assert.IsTrue(sim.CanEvolve(sim.Gadgets[0]));
            sim.AddXp(5);
            sim.Step(1f / 60f, Vec2.Zero);
            Assert.AreEqual(UpgradeOptionKind.Evolve, sim.LevelUpOffers[0].Kind);
        }

        [Test]
        public void test_without_partner_passive_no_evolution()
        {
            var sim = TestHelpers.NewRun();
            var g = sim.Gadgets[0];
            g.Level = sim.Config.player.maxGadgetLevel;
            sim.Gadgets[0] = g;
            Assert.IsFalse(sim.CanEvolve(sim.Gadgets[0]));
        }

        [Test]
        public void test_evolving_multiplies_damage_and_counts_stat()
        {
            var sim = TestHelpers.NewRun();
            var d = sim.Config.gadgets[sim.Gadgets[0].Def];
            MaxGadgetAndPassive(sim, d.evolveWithPassive);
            float before = sim.EffectiveDamage(sim.Gadgets[0]);
            sim.AddXp(5);
            sim.Step(1f / 60f, Vec2.Zero);
            sim.ChooseUpgrade(0);
            Assert.IsTrue(sim.Gadgets[0].Evolved);
            Assert.AreEqual(before * d.evolvedDamageMultiplier, sim.EffectiveDamage(sim.Gadgets[0]), 1e-3f);
            Assert.AreEqual(1, sim.Stats.Evolutions);
        }

        [Test]
        public void test_ranged_enemy_shot_damages_player()
        {
            var sim = TestHelpers.NewRun();
            int moth = sim.Config.EnemyIndex("glow_moth");
            int idx = sim.SpawnEnemy(moth, new Vec2(5f, 0f), false, false);
            sim.Enemies[idx].ShootTimer = 0f;
            sim.Enemies[idx].Speed = 0f;
            float hp = sim.Player.Hp;
            TestHelpers.RunFor(sim, 1.2f);
            Assert.Less(sim.Player.Hp, hp);
        }

        [Test]
        public void test_boss_fires_radial_volley_and_charges()
        {
            var sim = TestHelpers.NewRun();
            int boss = sim.Config.EnemyIndex(sim.World.bossId);
            int idx = sim.SpawnEnemy(boss, new Vec2(10f, 0f), false, true);
            sim.Enemies[idx].ShootTimer = 0f;
            sim.Enemies[idx].ChargeTimer = 0f;
            sim.Step(1f / 60f, Vec2.Zero);
            int shots = 0;
            foreach (var p in sim.Projectiles) if (p.Active && p.Kind == ProjectileKind.EnemyShot) shots++;
            Assert.AreEqual(sim.Config.enemies[boss].shotCount, shots);
            Assert.Greater(sim.Enemies[idx].Charging, 0f);
        }

        [Test]
        public void test_companion_near_lightning_mast_triggers_synergy()
        {
            var sim = TestHelpers.NewRun();
            sim.Player.Brass = 500;
            var plot = BuildLattice.PlotPosition(sim.Config.build, 1, 0, sim.Setup.Seed);
            sim.Player.Pos = plot;
            for (int i = 0; i < 200 && sim.Phase == RunPhase.Playing; i++) sim.Step(1f / 60f, Vec2.Zero);
            int mast = -1;
            for (int i = 0; i < sim.Config.structures.Length; i++) if (sim.Config.structures[i].Kind == Core.Config.StructureKind.LightningMast) mast = i;
            sim.BuildOffers[0] = mast;
            Assert.IsTrue(sim.ChooseStructure(0));

            TestHelpers.KillEliteAt(sim, plot + new Vec2(1f, 0f));
            sim.Player.Pos = plot + new Vec2(1f, 0f);
            TestHelpers.RunFor(sim, sim.RecruitSeconds + 0.1f);
            Assert.AreEqual(1, sim.CrewCount);
            sim.SpawnEnemy(sim.Config.EnemyIndex("primeval_giant"), plot + new Vec2(3f, 0f), false, false);
            TestHelpers.RunFor(sim, 2f);
            Assert.IsTrue(sim.Stats.SynergyTriggered);
        }

        [Test]
        public void test_new_leaders_apply_bonuses()
        {
            var c = TestHelpers.Config();
            int sefa = c.LeaderIndex("sefa_okoro");
            var mods = RunModifiers.Create(c, sefa, null);
            Assert.AreEqual(1, mods.CrewBonus);
            Assert.Greater(mods.Magnet, 0f);
            Assert.AreEqual(6, c.leaders.Length);
        }

        private static GameSimulation BossFight(string worldId, out int index)
        {
            var c = TestHelpers.Config();
            var sim = new GameSimulation(c, new RunSetup { World = c.WorldIndex(worldId), Leader = 0, Seed = 5, Mobile = true });
            index = sim.SpawnEnemy(c.EnemyIndex(sim.World.bossId), new Vec2(8f, 0f), false, true);
            sim.Enemies[index].Speed = 0f;
            sim.Enemies[index].ShootTimer = 0f;
            return sim;
        }

        private static int Count(GameSimulation sim, ProjectileKind kind)
        {
            int n = 0;
            foreach (var p in sim.Projectiles) if (p.Active && p.Kind == kind) n++;
            return n;
        }

        [Test]
        public void test_great_engine_shells_are_telegraphed_and_dodgeable()
        {
            var sim = BossFight("martian_invasion", out _);
            sim.Step(1f / 60f, Vec2.Zero);
            Assert.AreEqual(4, Count(sim, ProjectileKind.EnemyShell));
            foreach (var p in sim.Projectiles)
                if (p.Active && p.Kind == ProjectileKind.EnemyShell) Assert.Greater(p.Life, 1f, "the player needs time to react");

            // Standing still under the first shell hurts.
            for (int i = 0; i < sim.Projectiles.Length; i++) if (sim.Projectiles[i].Kind == ProjectileKind.EnemyShot) sim.Projectiles[i].Active = false;
            float hp = sim.Player.Hp;
            for (int i = 0; i < 75; i++) sim.Step(1f / 60f, Vec2.Zero);
            Assert.Less(sim.Player.Hp, hp);
        }

        [Test]
        public void test_grand_lunar_ring_has_a_gap_and_guards_arrive()
        {
            var sim = BossFight("lunar_caverns", out int boss);
            var def = sim.Config.enemies[sim.Enemies[boss].Def];
            sim.Step(1f / 60f, Vec2.Zero);
            Assert.AreEqual(def.shotCount - 3, Count(sim, ProjectileKind.EnemyShot));
            int guard = sim.Config.EnemyIndex(def.summonId);
            for (int v = 0; v < 2; v++) { sim.Enemies[boss].ShootTimer = 0f; sim.Player.Hp = sim.Player.MaxHp; sim.Step(1f / 60f, Vec2.Zero); }
            int guards = 0;
            foreach (var e in sim.Enemies) if (e.Active && e.Def == guard) guards++;
            Assert.AreEqual(2, guards);
        }

        [Test]
        public void test_maelstrom_matriarch_rests_between_spirals()
        {
            var sim = BossFight("ocean_depths", out _);
            int firing = 0, resting = 0;
            for (int i = 0; i < 312; i++)
            {
                sim.Player.Hp = sim.Player.MaxHp;
                TestHelpers.ResolveChoices(sim, false);
                sim.Step(1f / 60f, Vec2.Zero);
                foreach (var ev in sim.Events)
                    if (ev.Type == SimEventType.EnemyShot && ev.Index == sim.Config.EnemyIndex(sim.World.bossId)) { if (sim.Time % 5.2f <= 3.2f) firing++; else resting++; }
            }
            Assert.Greater(firing, 8);
            Assert.AreEqual(0, resting);
        }
    }
}
