using UnityEngine;

namespace Vamp.Game
{
    /// <summary>
    /// References to the shipped art and audio (Assets/Art). Created and filled by Brasslight > Setup Project,
    /// assigned to <see cref="GameRoot"/>. Sheets hold one subject per row and animation frames as columns.
    /// </summary>
    public sealed class ArtCatalog : ScriptableObject
    {
        /// <summary>Colour sheets.</summary>
        public Texture2D creatures, bosses, leaders, structures, small, props;
        /// <summary>Matching glow sheets (only self-lit pixels).</summary>
        public Texture2D creaturesGlow, bossesGlow, leadersGlow, structuresGlow, smallGlow, propsGlow;
        /// <summary>Tiling ground per world.</summary>
        public Texture2D[] grounds = System.Array.Empty<Texture2D>();
        /// <summary>Row order and names of the sheets.</summary>
        public TextAsset spriteMap;
        /// <summary>Loop points and stems of the score.</summary>
        public TextAsset musicMap;
        /// <summary>Music stems, found by name.</summary>
        public AudioClip[] music = System.Array.Empty<AudioClip>();
        /// <summary>Sound effects, found by name.</summary>
        public AudioClip[] sfx = System.Array.Empty<AudioClip>();

        /// <summary>True if every sheet needed for rendering is present.</summary>
        public bool HasSprites => creatures && bosses && leaders && structures && small && props && creaturesGlow && bossesGlow
            && leadersGlow && structuresGlow && smallGlow && propsGlow && spriteMap && grounds.Length > 0 && grounds[0];

        /// <summary>Finds a clip by name, or null.</summary>
        public static AudioClip Find(AudioClip[] list, string clipName)
        {
            foreach (var c in list) if (c != null && c.name == clipName) return c;
            return null;
        }
    }

    /// <summary>JSON layout of sprites.json.</summary>
    [System.Serializable]
    public sealed class SpriteMap
    {
        /// <summary>Balance sprite indices in creature-sheet row order.</summary>
        public int[] creatures;
        /// <summary>Balance sprite indices in boss-sheet row order.</summary>
        public int[] bosses;
        /// <summary>Row names of the small sheet.</summary>
        public string[] small;
    }
}
