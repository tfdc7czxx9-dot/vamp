namespace Vamp.Core.Config
{
    /// <summary>Attack style of a shooting enemy.</summary>
    public enum BossPattern
    {
        /// <summary>Aimed fan, or an even ring from 8 shots on.</summary>
        Volley,
        /// <summary>Rotating double stream in bursts; walk with the rotation.</summary>
        Spiral,
        /// <summary>Telegraphed shells around the player plus an aimed fan.</summary>
        Barrage,
        /// <summary>Ring with one gap, and a summoned guard every third volley.</summary>
        Court,
    }
}
