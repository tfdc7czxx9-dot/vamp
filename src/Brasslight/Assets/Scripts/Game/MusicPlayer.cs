using System;
using System.Collections.Generic;
using UnityEngine;

namespace Vamp.Game
{
    /// <summary>
    /// Gapless looping for the score's calm/battle stems. Each file holds a short pre-roll, one exact loop and a
    /// post-roll; two sources per stem hand over sample-accurately on the DSP clock, so codec padding is never heard.
    /// </summary>
    public sealed class MusicPlayer
    {
        private sealed class Piece { public double Start, Length; public bool Loop; public AudioClip[] Stems; }

        private const double Ahead = 0.5;
        private readonly AudioSource[,] _sources = new AudioSource[2, 2];
        private readonly Dictionary<string, Piece> _pieces = new Dictionary<string, Piece>();
        private readonly float[] _gain = { 0f, 0f };
        private Piece _now, _next;
        private string _name;
        private int _turn;
        private double _handover;
        private float _danger, _fade = 1f, _volume = 0.8f;

        /// <summary>True if the catalog provided at least one piece.</summary>
        public bool Available => _pieces.Count > 0;

        /// <summary>Name of the requested piece.</summary>
        public string Current => _name;

        /// <summary>Creates sources and reads the loop table. The JSON is an object keyed by piece name.</summary>
        public MusicPlayer(GameObject host, ArtCatalog art)
        {
            for (int s = 0; s < 2; s++)
            for (int t = 0; t < 2; t++)
            {
                var a = _sources[s, t] = host.AddComponent<AudioSource>();
                a.playOnAwake = false;
                a.spatialBlend = 0f;
                a.priority = 0;
            }
            if (art == null || art.musicMap == null) return;
            foreach (var e in ParseTable(art.musicMap.text))
            {
                var clips = Array.ConvertAll(e.stems, n => ArtCatalog.Find(art.music, n));
                if (Array.IndexOf(clips, null) < 0) _pieces[e.name] = new Piece { Start = e.loopStart, Length = e.length, Loop = e.loop, Stems = clips };
            }
        }

        [Serializable] private sealed class Entry { public string name; public double loopStart; public double length; public bool loop; public string[] stems; }

        /// <summary>JsonUtility cannot read dictionaries: splits {"a":{...},"b":{...}} into its entries.</summary>
        private static List<Entry> ParseTable(string json)
        {
            var list = new List<Entry>();
            int depth = 0, start = 0, key = 0;
            string name = null;
            for (int i = 0; i < json.Length; i++)
            {
                char c = json[i];
                if (c == '"' && depth == 1)
                {
                    int end = json.IndexOf('"', key = i + 1);
                    name = json.Substring(key, end - key);
                    i = end;
                }
                else if (c == '{' && ++depth == 2) start = i;
                else if (c == '}' && --depth == 1)
                {
                    var e = JsonUtility.FromJson<Entry>(json.Substring(start, i - start + 1));
                    e.name = name;
                    list.Add(e);
                }
            }
            return list;
        }

        /// <summary>Music volume 0..1.</summary>
        public void SetVolume(float v) => _volume = v;

        /// <summary>Battle layer level 0..1 (smoothed).</summary>
        public void SetDanger(float v) => _danger = Mathf.Clamp01(v);

        /// <summary>Fades to a piece; repeated calls with the same name are ignored.</summary>
        public void Play(string piece)
        {
            if (_name == piece || !_pieces.TryGetValue(piece, out var p)) return;
            _name = piece;
            _next = p;
        }

        /// <summary>Call every frame (unscaled time).</summary>
        public void Update(float dt)
        {
            if (_next != null)
            {
                _fade = _now == null ? 0f : Mathf.MoveTowards(_fade, 0f, dt * 2f);
                if (_fade <= 0f) Begin(_next);
            }
            else _fade = Mathf.MoveTowards(_fade, 1f, dt * 2f);
            _gain[0] = 1f;
            _gain[1] = Mathf.MoveTowards(_gain[1], _danger, dt * 0.6f);
            for (int s = 0; s < 2; s++)
            for (int t = 0; t < 2; t++)
                _sources[s, t].volume = _gain[s] * _fade * _volume * 0.8f;
            if (_now != null && _now.Loop && AudioSettings.dspTime > _handover - Ahead) Schedule(_handover);
        }

        private void Begin(Piece p)
        {
            foreach (var a in _sources) { a.Stop(); a.clip = null; }
            _now = p;
            _next = null;
            _fade = p.Loop ? 0.01f : 1f;
            Schedule(AudioSettings.dspTime + 0.08);
        }

        private void Schedule(double when)
        {
            _turn ^= 1;
            for (int s = 0; s < _now.Stems.Length; s++)
            {
                var a = _sources[s, _turn];
                a.Stop();
                a.clip = _now.Stems[s];
                a.timeSamples = (int)(_now.Start * a.clip.frequency);
                a.PlayScheduled(when);
                if (_now.Loop) a.SetScheduledEndTime(when + _now.Length);
            }
            _handover = _now.Loop ? when + _now.Length : double.MaxValue;
        }
    }
}
