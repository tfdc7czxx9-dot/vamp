using System;
using System.Collections.Generic;
using Vamp.Core.Math;

namespace Vamp.Core.Simulation
{
    public sealed partial class GameSimulation
    {
        /// <summary>Resolved obstacle of a cell (radius 0 = none); cells are cached because enemies revisit them every tick.</summary>
        private readonly Dictionary<long, (Vec2 Pos, float Radius)> _obstacles = new Dictionary<long, (Vec2, float)>(1024);

        /// <summary>
        /// Pushes a circle out of scenery. Bodies heading straight at an obstacle also slide sideways,
        /// so the swarm flows around it. Returns the corrected position.
        /// </summary>
        public Vec2 AvoidObstacles(Vec2 pos, float radius, Vec2 heading, float slide)
        {
            float size = Config.obstacles.cellSize;
            int x0 = (int)MathF.Floor((pos.X - radius) / size), x1 = (int)MathF.Floor((pos.X + radius) / size);
            int y0 = (int)MathF.Floor((pos.Y - radius) / size), y1 = (int)MathF.Floor((pos.Y + radius) / size);
            for (int cx = x0; cx <= x1; cx++)
            for (int cy = y0; cy <= y1; cy++)
            {
                long key = BuildLattice.Key(cx, cy);
                if (!_obstacles.TryGetValue(key, out var o))
                {
                    if (_obstacles.Count > 20000) _obstacles.Clear();
                    if (ObstacleField.TryGet(Config, Setup.Seed, cx, cy, out Vec2 p, out float r)) o = (p, r);
                    _obstacles[key] = o;
                }
                if (o.Radius <= 0f) continue;
                Vec2 delta = pos - o.Pos;
                float min = o.Radius + radius;
                float sq = delta.SqrMagnitude;
                if (sq >= min * min) continue;
                float d = MathF.Sqrt(sq);
                Vec2 n = d > 1e-4f ? delta / d : new Vec2(1f, 0f);
                pos = o.Pos + n * min;
                if (Vec2.Dot(n, heading) > -0.2f) continue;
                Vec2 tangent = new Vec2(-n.Y, n.X);
                pos += tangent * (Vec2.Dot(tangent, heading) >= 0f ? slide : -slide);
            }
            return pos;
        }
    }
}
