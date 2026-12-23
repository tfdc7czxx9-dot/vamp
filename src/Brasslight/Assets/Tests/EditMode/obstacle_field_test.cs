using NUnit.Framework;
using Vamp.Core.Math;
using Vamp.Core.Simulation;

namespace Vamp.Tests
{
    public class ObstacleFieldTest
    {
        private static bool FirstObstacle(GameSimulation sim, out Vec2 pos, out float radius)
        {
            for (int cx = 1; cx < 20; cx++)
                for (int cy = 1; cy < 20; cy++)
                    if (ObstacleField.TryGet(sim.Config, sim.Setup.Seed, cx, cy, out pos, out radius)) return true;
            pos = default;
            radius = 0f;
            return false;
        }

        [Test]
        public void test_obstacles_keep_start_and_plots_clear()
        {
            var sim = TestHelpers.NewRun();
            var o = sim.Config.obstacles;
            int count = 0;
            for (int cx = -15; cx <= 15; cx++)
            for (int cy = -15; cy <= 15; cy++)
            {
                if (!ObstacleField.TryGet(sim.Config, sim.Setup.Seed, cx, cy, out Vec2 p, out float r)) continue;
                count++;
                Assert.GreaterOrEqual(p.Magnitude, o.startClearance);
                BuildLattice.CellOf(sim.Config.build, p, out int px, out int py);
                for (int x = px - 1; x <= px + 1; x++)
                for (int y = py - 1; y <= py + 1; y++)
                    if (BuildLattice.HasPlot(x, y))
                        Assert.GreaterOrEqual(Vec2.Distance(p, BuildLattice.PlotPosition(sim.Config.build, x, y, sim.Setup.Seed)), o.plotClearance + r - 1e-3f);
            }
            Assert.Greater(count, 100);
        }

        [Test]
        public void test_player_walking_into_obstacle_slides_around_it()
        {
            var sim = TestHelpers.NewRun();
            Assert.IsTrue(FirstObstacle(sim, out Vec2 o, out float r));
            sim.Player.Pos = o + new Vec2(-4f, 0.01f);
            for (int i = 0; i < 180; i++)
            {
                TestHelpers.ResolveChoices(sim, false);
                sim.Player.Hp = sim.Player.MaxHp;
                sim.Step(1f / 60f, new Vec2(1f, 0f));
                Assert.GreaterOrEqual(Vec2.Distance(sim.Player.Pos, o), r + sim.Config.player.radius - 0.02f);
            }
            Assert.Greater(sim.Player.Pos.X, o.X + r, "player should get past the obstacle, not stick to it");
        }

        [Test]
        public void test_enemy_reaches_player_behind_obstacle()
        {
            var sim = TestHelpers.NewRun();
            Assert.IsTrue(FirstObstacle(sim, out Vec2 o, out float r));
            sim.Player.Pos = o + new Vec2(r + 1f, 0f);
            int e = sim.SpawnEnemy(0, o + new Vec2(-r - 2f, 0f), false, false);
            sim.Enemies[e].Hp = 1e6f;
            float best = 99f;
            for (int i = 0; i < 480; i++)
            {
                TestHelpers.ResolveChoices(sim, false);
                sim.Player.Hp = sim.Player.MaxHp;
                sim.Step(1f / 60f, Vec2.Zero);
                best = System.MathF.Min(best, Vec2.Distance(sim.Enemies[e].Pos, sim.Player.Pos));
            }
            Assert.Less(best, 1.2f);
        }
    }
}
