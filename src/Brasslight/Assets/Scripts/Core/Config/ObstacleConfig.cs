using System;

namespace Vamp.Core.Config
{
    /// <summary>Scenery that blocks movement (rocks, ruins). See design/gdd/horde-and-progression.md.</summary>
    [Serializable]
    public class ObstacleConfig
    {
        /// <summary>Size of one lattice cell; each cell holds at most one obstacle.</summary>
        public float cellSize = 7f;
        /// <summary>Chance that a cell holds an obstacle.</summary>
        public float chance = 0.42f;
        /// <summary>Smallest obstacle radius.</summary>
        public float minRadius = 0.7f;
        /// <summary>Largest obstacle radius (must stay below a quarter of the cell size).</summary>
        public float maxRadius = 1.35f;
        /// <summary>No obstacles within this distance of a build plot.</summary>
        public float plotClearance = 3.2f;
        /// <summary>No obstacles within this distance of the start point.</summary>
        public float startClearance = 5f;
    }
}
