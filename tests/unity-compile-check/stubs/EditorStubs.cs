// Compile-check stubs mirroring the UnityEditor 6000.3 members used by Vamp.Editor (signatures checked against UnityCsReference).
using System;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace UnityEditor
{
    [AttributeUsage(AttributeTargets.Method)] public sealed class MenuItem : Attribute { public int priority; public MenuItem(string itemName) { } }
    public enum BuildTarget { StandaloneOSX = 2, iOS = 9, Android = 13, StandaloneWindows64 = 19, StandaloneLinux64 = 24 }
    [Flags] public enum BuildOptions { None = 0 }
    public enum UIOrientation { Portrait, PortraitUpsideDown, LandscapeRight, LandscapeLeft, AutoRotation }
    public enum ScriptingImplementation { Mono2x, IL2CPP }
    [Flags] public enum AndroidArchitecture : uint { None = 0, ARMv7 = 1, ARM64 = 2 }
    public enum AndroidSdkVersions { AndroidApiLevelAuto = 0, AndroidApiLevel26 = 26 }
    [Flags] public enum ImportAssetOptions { Default = 0, ForceUpdate = 1, ImportRecursive = 256 }
    public struct BuildPlayerOptions { public string[] scenes { get; set; } public string locationPathName { get; set; } public BuildTarget target { get; set; } public BuildOptions options { get; set; } }
    public sealed class EditorBuildSettingsScene { public EditorBuildSettingsScene(string path, bool enabled) { } public bool enabled { get; set; } public string path { get; set; } }
    public static class EditorBuildSettings { public static EditorBuildSettingsScene[] scenes { get; set; } }
    public static class EditorUserBuildSettings { public static bool buildAppBundle { get; set; } }
    public static class EditorApplication { public static void Exit(int returnValue) { } }
    public static class EditorUtility { public static void SetDirty(UnityEngine.Object target) { } }
    public static class BuildPipeline { public static Build.Reporting.BuildReport BuildPlayer(BuildPlayerOptions options) => null; }

    public static class PlayerSettings
    {
        public static string productName { get; set; }
        public static string companyName { get; set; }
        public static string bundleVersion { get; set; }
        public static ColorSpace colorSpace { get; set; }
        public static UIOrientation defaultInterfaceOrientation { get; set; }
        public static bool allowedAutorotateToPortrait { get; set; }
        public static bool allowedAutorotateToPortraitUpsideDown { get; set; }
        public static bool allowedAutorotateToLandscapeLeft { get; set; }
        public static bool allowedAutorotateToLandscapeRight { get; set; }
        public static bool runInBackground { get; set; }
        public static string GetApplicationIdentifier(Build.NamedBuildTarget t) => "";
        public static void SetApplicationIdentifier(Build.NamedBuildTarget t, string id) { }
        public static void SetScriptingBackend(Build.NamedBuildTarget t, ScriptingImplementation b) { }
        public static string GetScriptingDefineSymbols(Build.NamedBuildTarget t) => "";
        public static void SetScriptingDefineSymbols(Build.NamedBuildTarget t, string defines) { }
        public static class Android
        {
            public static AndroidArchitecture targetArchitectures { get; set; }
            public static AndroidSdkVersions minSdkVersion { get; set; }
            public static AndroidSdkVersions targetSdkVersion { get; set; }
            public static int bundleVersionCode { get; set; }
        }
        public static class iOS { public static string buildNumber { get; set; } }
    }

    public static class AssetDatabase
    {
        public static UnityEngine.Object[] LoadAllAssetsAtPath(string path) => null;
        public static T LoadAssetAtPath<T>(string path) where T : UnityEngine.Object => null;
        public static void CreateAsset(UnityEngine.Object asset, string path) { }
        public static void ImportAsset(string path, ImportAssetOptions options) { }
        public static void SaveAssets() { }
        public static bool IsValidFolder(string path) => false;
        public static string CreateFolder(string parent, string name) => "";
        public static string[] FindAssets(string filter, string[] folders) => null;
        public static string GUIDToAssetPath(string guid) => "";
    }

    public class SerializedObject : IDisposable
    {
        public SerializedObject(UnityEngine.Object obj) { }
        public SerializedProperty FindProperty(string path) => null;
        public bool ApplyModifiedProperties() => true;
        public bool ApplyModifiedPropertiesWithoutUndo() => true;
        public void Dispose() { }
    }

    public class SerializedProperty
    {
        public int intValue { get; set; }
        public int arraySize { get; set; }
        public UnityEngine.Object objectReferenceValue { get; set; }
        public SerializedProperty GetArrayElementAtIndex(int i) => null;
    }

    public class AssetImporter : UnityEngine.Object { }
    public class AssetPostprocessor { public string assetPath { get; set; } public AssetImporter assetImporter => null; }
    public enum TextureImporterType { Default = 0 }
    public enum TextureImporterNPOTScale { None = 0 }
    public enum TextureImporterCompression { Uncompressed = 0 }
    public sealed class TextureImporter : AssetImporter
    {
        public TextureImporterType textureType { get; set; }
        public FilterMode filterMode { get; set; }
        public TextureWrapMode wrapMode { get; set; }
        public bool mipmapEnabled { get; set; }
        public TextureImporterNPOTScale npotScale { get; set; }
        public bool alphaIsTransparency { get; set; }
        public TextureImporterCompression textureCompression { get; set; }
        public bool sRGBTexture { get; set; }
    }
    public struct AudioImporterSampleSettings { public AudioClipLoadType loadType; public AudioCompressionFormat compressionFormat; public float quality; }
    public sealed class AudioImporter : AssetImporter { public AudioImporterSampleSettings defaultSampleSettings { get; set; } public bool forceToMono { get; set; } }
}

namespace UnityEditor.Build
{
    public readonly struct NamedBuildTarget
    {
        public static readonly NamedBuildTarget Standalone, iOS, Android;
    }
}

namespace UnityEditor.Build.Reporting
{
    public enum BuildResult { Unknown, Succeeded, Failed, Cancelled }
    public struct BuildSummary { public BuildResult result => default; public ulong totalSize => 0; public int totalErrors => 0; }
    public sealed class BuildReport : UnityEngine.Object { public BuildSummary summary => default; }
}

namespace UnityEditor.SceneManagement
{
    public enum NewSceneSetup { EmptyScene, DefaultGameObjects }
    public enum NewSceneMode { Single, Additive }
    public static class EditorSceneManager
    {
        public static Scene NewScene(NewSceneSetup setup, NewSceneMode mode) => default;
        public static bool SaveScene(Scene scene, string dstScenePath) => true;
    }
}
