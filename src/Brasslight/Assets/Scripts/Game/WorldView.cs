using System.Collections.Generic;
using UnityEngine;
using Vamp.Core.Config;
using Vamp.Core.Math;
using Vamp.Core.Simulation;

namespace Vamp.Game
{
    /// <summary>
    /// The 3D diorama environment: infinite tiled ground, solid scenery on the simulation's obstacles, decorative
    /// billboard props, pooled point lights on glowing props, sun, lantern and fog. Pure presentation.
    /// </summary>
    public sealed class WorldView
    {
        private const int CellRadius = 5;
        private const float TileSize = 5.12f; // 128 px ground tile at 25 px per unit
        private const float GroundSize = TileSize * 48f;
        private const int PropColumns = 4;

        private struct Prop { public Vector3 Pos; public int Kind; public float Size; public bool Flip; }
        private sealed class Cell { public readonly List<GameObject> Solids = new List<GameObject>(); public readonly List<Prop> Props = new List<Prop>(); }

        // Per world and prop column: spawn weight, size and light colour (black = no light). Mirrors the web build.
        private static readonly float[][] Weight = { new[] { 3f, 5f, 2f, 1f }, new[] { 4f, 5f, 1.4f, .4f }, new[] { 2.2f, 1.8f, 0f, 2f }, new[] { 2.4f, 0f, 3f, 4f } };
        private static readonly float[][] Size = { new[] { 1.5f, 1.2f, 1.4f, 1.5f }, new[] { 1.7f, 1.7f, 1.8f, 1.2f }, new[] { 1.4f, 2.5f, 2f, 1.3f }, new[] { 1.4f, 1.6f, 1.6f, 1.2f } };
        private static readonly Color[][] Glow =
        {
            new[] { new Color(1f, .5f, .75f), Color.black, new Color(1f, .5f, .15f), Color.black },
            new[] { new Color(1f, .4f, .35f), Color.black, Color.black, Color.black },
            new[] { new Color(1f, .3f, .2f), new Color(1f, .75f, .35f), new Color(1f, .4f, .1f), Color.black },
            new[] { new Color(.5f, .35f, 1f), Color.black, new Color(.35f, .9f, 1f), Color.black },
        };

        private readonly Transform _root;
        private readonly MaterialFactory _materials;
        private readonly ArtCatalog _art;
        private readonly SpriteBatcher _batcher;
        private readonly GameObject _ground;
        private readonly Light _sun;
        private readonly Light _lantern;
        private readonly List<Light> _lights = new List<Light>();
        private readonly List<(Vector3 Pos, Color Color)> _glowing = new List<(Vector3, Color)>();
        private readonly Dictionary<PrimitiveType, Stack<GameObject>> _pool = new Dictionary<PrimitiveType, Stack<GameObject>>
        {
            { PrimitiveType.Cube, new Stack<GameObject>() },
            { PrimitiveType.Cylinder, new Stack<GameObject>() },
        };
        private readonly Dictionary<GameObject, PrimitiveType> _type = new Dictionary<GameObject, PrimitiveType>();
        private readonly Dictionary<long, Cell> _cells = new Dictionary<long, Cell>();
        private readonly List<long> _release = new List<long>();
        private readonly int[] _propMat;
        private Material _groundMat, _solidMat;
        private Texture2D _generatedGround;
        private int _lastX = int.MinValue, _lastY = int.MinValue, _world;
        private GameSimulation _sim;
        private int _lightBudget = 6;
        private float _lightTimer;

        /// <summary>Creates sun, lantern and ground. <paramref name="art"/> may be null (generated ground, no props).</summary>
        public WorldView(Transform parent, MaterialFactory materials, ArtCatalog art, SpriteBatcher batcher)
        {
            _root = new GameObject("World").transform;
            _root.SetParent(parent, false);
            _materials = materials;
            _art = art != null && art.HasSprites ? art : null;
            _batcher = batcher;
            if (_art != null)
            {
                _propMat = new int[Weight.Length * PropColumns];
                for (int w = 0; w < Weight.Length; w++)
                    for (int k = 0; k < PropColumns; k++)
                        _propMat[w * PropColumns + k] = batcher.Register(materials.Cell(_art.props, _art.propsGlow, PropColumns, Weight.Length, k, w, Color.white), true);
            }

            _sun = NewLight("Sun", LightType.Directional);
            _sun.transform.rotation = Quaternion.Euler(55f, -35f, 0f);
            _sun.shadows = LightShadows.Soft;
            _lantern = NewLight("Lantern", LightType.Point);
            _lantern.range = 9f;
            _lantern.intensity = 3f;
            _lantern.color = new Color(1f, 0.78f, 0.45f);

            _ground = GameObject.CreatePrimitive(PrimitiveType.Quad);
            _ground.name = "Ground";
            Object.Destroy(_ground.GetComponent<Collider>());
            _ground.transform.SetParent(_root, false);
            _ground.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
            _ground.transform.localScale = new Vector3(GroundSize, GroundSize, 1f);
            _ground.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        private Light NewLight(string name, LightType type)
        {
            var go = new GameObject(name);
            go.transform.SetParent(_root, false);
            var l = go.AddComponent<Light>();
            l.type = type;
            return l;
        }

        /// <summary>Switches palette and scenery to a world and run.</summary>
        public void SetWorld(WorldDef world, int worldIndex, GameSimulation sim)
        {
            _sim = sim;
            _world = Mathf.Clamp(worldIndex, 0, Weight.Length - 1);
            Color g = VecExt.Hex(world.groundColor), a = VecExt.Hex(world.accentColor), f = VecExt.Hex(world.fogColor);
            if (_groundMat != null) Object.Destroy(_groundMat);
            if (_solidMat != null) Object.Destroy(_solidMat);
            if (_generatedGround != null) Object.Destroy(_generatedGround);
            _generatedGround = null;
            Texture2D tile = _art != null ? _art.grounds[Mathf.Min(_world, _art.grounds.Length - 1)] : _generatedGround = PixelArt.Ground(g, a, worldIndex);
            _groundMat = _materials.Opaque(tile, Color.white, Color.black, new Vector2(GroundSize / TileSize, GroundSize / TileSize));
            _solidMat = _materials.Opaque(tile, new Color(1.15f, 1.12f, 1.08f), Color.black, new Vector2(0.35f, 0.35f));
            _ground.GetComponent<MeshRenderer>().sharedMaterial = _groundMat;

            _sun.color = Color.Lerp(Color.white, a, 0.25f);
            _sun.intensity = 0.75f;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = Color.Lerp(f, g, 0.7f) * 1.7f;
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = f;

            foreach (var c in _cells.Values) Release(c);
            _cells.Clear();
            _lastX = int.MinValue;
        }

        /// <summary>Applies the quality tier (shadows, light budget).</summary>
        public void ApplyQuality(QualityTier tier, float cameraDistance, Color fog)
        {
            _lightBudget = tier switch { QualityTier.Low => 2, QualityTier.Medium => 4, QualityTier.High => 8, _ => 12 };
            _sun.shadows = tier == QualityTier.Low ? LightShadows.None : LightShadows.Soft;
            RenderSettings.fogStartDistance = cameraDistance + 6f;
            RenderSettings.fogEndDistance = cameraDistance + 45f;
            RenderSettings.fogColor = fog;
            while (_lights.Count < _lightBudget)
            {
                var l = NewLight("PropLight", LightType.Point);
                l.range = 5f;
                l.intensity = 2.2f;
                l.shadows = LightShadows.None;
                _lights.Add(l);
            }
            for (int i = 0; i < _lights.Count; i++) _lights[i].enabled = i < _lightBudget;
        }

        /// <summary>Moves ground and lantern with the player, streams scenery, assigns lights.</summary>
        public void Update(Vector3 player, float dt)
        {
            _ground.transform.position = new Vector3(Mathf.Round(player.x / TileSize) * TileSize, 0f, Mathf.Round(player.z / TileSize) * TileSize);
            _lantern.transform.position = player + new Vector3(0f, 2.2f, -0.5f);
            if (_sim == null) return;

            float size = _sim.Config.obstacles.cellSize;
            int cx = Mathf.FloorToInt(player.x / size), cy = Mathf.FloorToInt(player.z / size);
            if (cx != _lastX || cy != _lastY)
            {
                _lastX = cx;
                _lastY = cy;
                Stream(cx, cy, size);
            }

            _lightTimer -= dt;
            if (_lightTimer > 0f) return;
            _lightTimer = 0.25f;
            _glowing.Sort((p, q) => (p.Pos - player).sqrMagnitude.CompareTo((q.Pos - player).sqrMagnitude));
            for (int i = 0; i < _lights.Count; i++)
            {
                bool on = i < _lightBudget && i < _glowing.Count;
                _lights[i].enabled = on;
                if (!on) continue;
                _lights[i].color = _glowing[i].Color;
                _lights[i].transform.position = _glowing[i].Pos + new Vector3(0f, 1f, -0.4f);
            }
        }

        /// <summary>Adds the decorative props to the current sprite batch.</summary>
        public void Draw(float time)
        {
            if (_propMat == null) return;
            foreach (var c in _cells.Values)
                foreach (var p in c.Props)
                    _batcher.Billboard(_propMat[_world * PropColumns + p.Kind], p.Pos, p.Size, p.Size * (1f + Mathf.Sin(time * 1.3f + p.Pos.x) * 0.015f), p.Flip);
        }

        private void Stream(int cx, int cy, float size)
        {
            _release.Clear();
            foreach (var key in _cells.Keys)
            {
                int x = (int)(key >> 32), y = (int)(key & 0xFFFFFFFF);
                if (Mathf.Abs(x - cx) > CellRadius || Mathf.Abs(y - cy) > CellRadius) _release.Add(key);
            }
            foreach (var key in _release)
            {
                Release(_cells[key]);
                _cells.Remove(key);
            }
            for (int x = cx - CellRadius; x <= cx + CellRadius; x++)
            for (int y = cy - CellRadius; y <= cy + CellRadius; y++)
            {
                long key = ((long)x << 32) | (uint)y;
                if (!_cells.ContainsKey(key)) _cells[key] = Populate(x, y, size);
            }
            _glowing.Clear();
            foreach (var c in _cells.Values)
                foreach (var p in c.Props)
                    if (Glow[_world][p.Kind].maxColorComponent > 0f) _glowing.Add((p.Pos, Glow[_world][p.Kind]));
        }

        private Cell Populate(int x, int y, float size)
        {
            var cell = new Cell();
            uint seed = _sim.Setup.Seed;
            var rng = new Rng(Rng.Hash(x, y, seed ^ 0xBEEFu));
            bool blocked = ObstacleField.TryGet(_sim.Config, seed, x, y, out Vec2 o, out float radius);
            if (blocked) BuildSolid(cell, o, radius, rng);
            if (_propMat == null) return cell;

            float total = 0f;
            foreach (float w in Weight[_world]) total += w;
            int count = rng.Range(1, 5);
            for (int i = 0; i < count; i++)
            {
                var pos = new Vec2((x + rng.NextFloat()) * size, (y + rng.NextFloat()) * size);
                float roll = rng.NextFloat() * total;
                int kind = 0;
                while (kind < PropColumns - 1 && roll > Weight[_world][kind]) roll -= Weight[_world][kind++];
                float scale = rng.Range(0.8f, 1.5f);
                bool flip = rng.Chance(0.5f);
                if (pos.SqrMagnitude < 6f || NearPlot(pos) || (blocked && Vec2.Distance(pos, o) < radius + 0.5f)) continue;
                cell.Props.Add(new Prop { Pos = pos.ToWorld(), Kind = kind, Size = Size[_world][kind] * scale, Flip = flip });
            }
            return cell;
        }

        /// <summary>Fills an obstacle circle: masonry on Mars, columns under the sea, crags elsewhere.</summary>
        private void BuildSolid(Cell cell, Vec2 o, float radius, Rng rng)
        {
            bool columns = _world == 1 && rng.Chance(0.5f);
            int parts = columns ? 2 : 4;
            for (int i = 0; i < parts; i++)
            {
                float angle = rng.Range(0f, 6.28f), dist = i == 0 ? 0f : radius * rng.Range(0.3f, 0.6f);
                float width = radius * (columns ? 0.7f : i == 0 ? 1.35f : rng.Range(0.6f, 1f));
                float height = columns ? rng.Range(1f, 3.2f) : radius * (i == 0 ? rng.Range(0.7f, 1.3f) : rng.Range(0.4f, _world == 2 ? 2f : 1f));
                var go = Acquire(columns ? PrimitiveType.Cylinder : PrimitiveType.Cube);
                go.transform.localScale = new Vector3(width, columns ? height * 0.5f : height, width * rng.Range(0.7f, 1f));
                go.transform.rotation = Quaternion.Euler(rng.Range(-9f, 9f), angle * Mathf.Rad2Deg, rng.Range(-9f, 9f));
                go.transform.position = (o + Vec2.FromAngle(angle) * dist).ToWorld(height * 0.42f);
                cell.Solids.Add(go);
            }
        }

        private bool NearPlot(Vec2 pos)
        {
            var b = _sim.Config.build;
            BuildLattice.CellOf(b, pos, out int cx, out int cy);
            return BuildLattice.HasPlot(cx, cy) && Vec2.SqrDistance(BuildLattice.PlotPosition(b, cx, cy, _sim.Setup.Seed), pos) < 5f;
        }

        private GameObject Acquire(PrimitiveType type)
        {
            var pool = _pool[type];
            GameObject go = pool.Count > 0 ? pool.Pop() : null;
            if (go == null)
            {
                go = GameObject.CreatePrimitive(type);
                go.name = "Scenery";
                Object.Destroy(go.GetComponent<Collider>());
                go.transform.SetParent(_root, false);
                _type[go] = type;
            }
            go.GetComponent<MeshRenderer>().sharedMaterial = _solidMat;
            go.SetActive(true);
            return go;
        }

        private void Release(Cell cell)
        {
            foreach (var go in cell.Solids)
            {
                go.SetActive(false);
                _pool[_type[go]].Push(go);
            }
        }
    }
}
