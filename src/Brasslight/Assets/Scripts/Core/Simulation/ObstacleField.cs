using System;
using Vamp.Core.Config;
using Vamp.Core.Math;

namespace Vamp.Core.Simulation
{
    /// <summary>
    /// Deterministic, infinite field of circular obstacles, derived from the run seed like the build lattice.
    /// Presentation layers query the same function to place matching scenery.
    /// </summary>
    public static class ObstacleField
    {
        /// <summary>Returns the obstacle of a lattice cell, if any.</summary>
        public static bool TryGet(BalanceConfig config, uint seed, int cx, int cy, out Vec2 pos, out float radius)
        {
            var o = config.obstacles;
            uint h = Rng.Hash(cx, cy, seed ^ 0x0B57AC1Eu);
            pos = default;
            radius = 0f;
            if ((h & 0x3FF) / 1023f >= o.chance) return false;
            radius = o.minRadius + (o.maxRadius - o.minRadius) * (((h >> 10) & 0x7F) / 127f);
            // Keep the whole circle inside its cell so only directly overlapped cells must be checked.
            float free = MathF.Max(0f, o.cellSize - 2f * radius);
            pos = new Vec2(cx * o.cellSize + radius + free * (((h >> 17) & 0x7F) / 127f), cy * o.cellSize + radius + free * (((h >> 24) & 0x7F) / 127f));
            if (pos.SqrMagnitude < o.startClearance * o.startClearance) return false;

            var b = config.build;
            BuildLattice.CellOf(b, pos, out int px, out int py);
            for (int x = px - 1; x <= px + 1; x++)
            for (int y = py - 1; y <= py + 1; y++)
            {
                if (!BuildLattice.HasPlot(x, y)) continue;
                float clear = o.plotClearance + radius;
                if (Vec2.SqrDistance(BuildLattice.PlotPosition(b, x, y, seed), pos) < clear * clear) return false;
            }
            return true;
        }
    }
}
