using UnityEditor;
using UnityEngine;

namespace Vamp.EditorTools
{
    /// <summary>Import settings for Assets/Art: crisp pixel sheets, tiling grounds, streamed music.</summary>
    public sealed class ArtImporter : AssetPostprocessor
    {
        private void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith("Assets/Art/Sprites/")) return;
            var t = (TextureImporter)assetImporter;
            bool ground = assetPath.Contains("/ground_");
            t.textureType = TextureImporterType.Default;
            t.filterMode = FilterMode.Point;
            t.wrapMode = ground ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            t.mipmapEnabled = ground;
            t.npotScale = TextureImporterNPOTScale.None;
            t.alphaIsTransparency = !ground;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            t.sRGBTexture = true;
        }

        private void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Art/Audio/")) return;
            var a = (AudioImporter)assetImporter;
            bool music = assetPath.Contains("/Music/");
            var s = a.defaultSampleSettings;
            s.loadType = music ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = music ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM;
            s.quality = 0.6f;
            a.defaultSampleSettings = s;
            a.forceToMono = !music;
        }
    }
}
