"""
BRASSLIGHT original score. Every theme is composed here as data, written to MIDI, rendered with
FluidSynth and the FluidR3 GM soundfont (MIT licence), then mastered with ffmpeg.
Each world has two synchronised stems: `calm` (always on) and `battle` (faded in with danger).

Leitmotif "The Expedition": rising fourth, step, leap of a sixth, falling answer (scale degrees 5-1-2-3-8-7-5).
"""
import struct

PPQ = 480
NOTE = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


def n(name):
    """'fs4' -> MIDI, 'r' -> None. s = sharp, b after the letter = flat (e.g. 'bb3', 'eb4')."""
    if name == 'r':
        return None
    p = NOTE[name[0]]
    i = 1
    while i < len(name) and name[i] in 'sb':
        p += 1 if name[i] == 's' else -1
        i += 1
    return p + 12 * (int(name[i:]) + 1)


class Track:
    def __init__(self, prog, vol=100, pan=64, rev=70, drum=False):
        self.prog, self.vol, self.pan, self.rev, self.drum, self.ev = prog, vol, pan, rev, drum, []

    def note(self, beat, dur, pitch, vel=80):
        if pitch is not None:
            self.ev.append((beat, dur, int(pitch), max(1, min(127, int(vel)))))
        return self

    def line(self, beat, text, vel=80, legato=.96, octave=0):
        """'c4:1 r:.5 e4:.5' ; bar lines '|' are ignored; '>' accents."""
        for tok in text.split():
            if tok == '|':
                continue
            acc = tok.endswith('>')
            p, d = tok.rstrip('>').split(':')
            d = eval(d, {})
            m = n(p)
            if m is not None:
                self.note(beat, d * legato, m + 12 * octave, vel + (16 if acc else 0))
            beat += d
        return beat


def varlen(v):
    out = [v & 127]
    while v > 127:
        v >>= 7
        out.append((v & 127) | 128)
    return bytes(reversed(out))


def midi(tracks, bpm, loop_beats, path, passes=2):
    """Writes the loop `passes` times so reverb tails of the first pass ring into the second (seamless cut)."""
    chunks = []
    us = int(60e6 / bpm)
    chunks.append(b'\x00\xff\x51\x03' + struct.pack('>I', us)[1:] + varlen(int(loop_beats * passes * PPQ)) + b'\xff\x2f\x00')
    ch = 0
    for t in tracks:
        c = 9 if t.drum else ch
        if not t.drum:
            ch += 1
            if ch == 9:
                ch = 10
        assert ch < 17, 'too many channels'
        ev = [(0, 0, bytes([0xC0 | c, t.prog])), (0, 0, bytes([0xB0 | c, 7, t.vol])), (0, 0, bytes([0xB0 | c, 10, t.pan])),
              (0, 0, bytes([0xB0 | c, 91, t.rev]))]
        for k in range(passes):
            for b, d, p, v in t.ev:
                a = int((b + k * loop_beats) * PPQ)
                ev.append((a, 2, bytes([0x90 | c, p, v])))
                ev.append((max(a + 20, int((b + d + k * loop_beats) * PPQ)), 1, bytes([0x80 | c, p, 0])))
        ev.sort(key=lambda e: (e[0], e[1]))
        last, data = 0, b''
        for a, _, m in ev:
            data += varlen(a - last) + m
            last = a
        chunks.append(data + b'\x00\xff\x2f\x00')
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 1, len(chunks), PPQ))
        for c in chunks:
            f.write(b'MTrk' + struct.pack('>I', len(c)) + c)


# ---- harmony helpers --------------------------------------------------------------
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), 'sus': (0, 5, 7), 'aug': (0, 4, 8), 'add9': (0, 4, 7, 14), 'm9': (0, 3, 7, 14)}


def chord(sym):
    """'Bbm7/F' -> (root pc, intervals, bass pc)."""
    bass = None
    if '/' in sym:
        sym, b = sym.split('/')
        bass = n(b.lower().replace('#', 's') + '0') % 12
    i = 2 if len(sym) > 1 and sym[1] in '#b' else 1
    root = n(sym[0].lower() + ('s' if i == 2 and sym[1] == '#' else 'b' if i == 2 else '') + '0') % 12
    return root, QUAL[sym[i:]], root if bass is None else bass


def voicing(sym, lo, count=4):
    r, q, _ = chord(sym)
    pcs = {(r + i) % 12 for i in q}
    out, p = [], lo
    while len(out) < count:
        if p % 12 in pcs:
            out.append(p)
        p += 1
    return out


def bass(sym, lo=36):
    b = chord(sym)[2]
    p = lo
    while p % 12 != b:
        p += 1
    return p


def pads(t, prog, bar=4, lo=55, vel=60, count=4):
    for i, c in enumerate(prog):
        for p in voicing(c, lo, count):
            t.note(i * bar, bar * .99, p, vel)


def arps(t, prog, pattern, step=.5, bar=4, lo=60, vel=62):
    for i, c in enumerate(prog):
        v = voicing(c, lo, max(pattern) + 1)
        k = 0
        while k * step < bar - 1e-6:
            t.note(i * bar + k * step, step * 1.6, v[pattern[k % len(pattern)]], vel + (8 if k % 4 == 0 else 0) - (k % 2) * 6)
            k += 1


def ostinato(t, prog, rhythm, bar=4, lo=36, vel=84, fifth=False):
    """rhythm: list of (beat, dur, semitone-kind) kind 0 = bass, 1 = fifth, 2 = octave."""
    for i, c in enumerate(prog):
        b = bass(c, lo)
        for a, d, k in rhythm:
            t.note(i * bar + a, d, b + (0, 7, 12)[k], vel + (10 if a == 0 else 0))


KICK, SNARE, TOMS, CRASH, HAT, TAMB, ANVIL, WOOD = 36, 38, (41, 45, 48), 49, 42, 54, 56, 76


def drums(t, bars, pat, bar=4, vel=90):
    for i in range(bars):
        for a, p, v in pat:
            t.note(i * bar + a, .2, p, vel * v)


def march(t, bars, bar=4, vel=70):
    """Snare march with a roll into every fourth bar."""
    for i in range(bars):
        for a, v in ((0, 1.1), (.75, .6), (1, .8), (1.5, .55), (1.75, .6), (2, 1.05), (2.75, .6), (3, .85), (3.25, .5), (3.5, .6), (3.75, .7)):
            t.note(i * bar + a, .1, SNARE, vel * v)
        if i % 4 == 3:
            for k in range(8):
                t.note(i * bar + 3 + k / 8, .1, SNARE, vel * (.5 + k * .08))


# ---- the pieces ----------------------------------------------------------------------
# GM programs: 0 piano, 8 celesta, 10 music box, 11 vibraphone, 12 marimba, 13 xylophone, 14 tubular bells, 19 church organ,
# 21 accordion, 40 violin, 42 cello, 44 tremolo strings, 45 pizzicato, 46 harp, 47 timpani, 48 strings, 52 choir, 56 trumpet,
# 57 trombone, 58 tuba, 60 french horn, 61 brass, 68 oboe, 71 clarinet, 73 flute, 75 pan flute, 78 whistle, 89 warm pad, 92 bowed glass, 114 steel drum
def title():
    prog = ['D', 'Asus', 'Bm', 'G', 'D/F#', 'G', 'Em7', 'A', 'D', 'Asus', 'Bm', 'F#m', 'G', 'D/F#', 'Em7', 'A7',
            'Bb', 'C', 'D', 'D', 'Bb', 'C', 'A7', 'A7']
    st = Track(48, 84, 50, 90); pads(st, prog, lo=54, vel=54)
    hp = Track(46, 92, 84, 90); arps(hp, prog, [0, 2, 3, 4, 5, 4, 3, 2], lo=50, vel=60)
    bs = Track(43, 90, 64, 60)
    for i, c in enumerate(prog): bs.note(i * 4, 3.9, bass(c, 33), 66)
    hn = Track(60, 104, 44, 95)
    hn.line(0, 'a3:1 d4:1.5 e4:.5 fs4:1 | d5:3 cs5:1 | a4:2 b4:1 a4:1 | g4:3 fs4:.5 g4:.5 | a4:1.5 d4:.5 d4:2 | g4:1.5 fs4:.5 e4:1 d4:1 | e4:3 fs4:.5 g4:.5 | e4:4', 78)
    vn = Track(48, 100, 74, 95)
    vn.line(32, 'a4:1 d5:1.5 e5:.5 fs5:1 | d6:3 cs6:1 | a5:2 b5:1 a5:1 | cs6:3 a5:1 | b5:1.5 a5:.5 g5:1 b5:1 | a5:2 fs5:1 d5:1 | g5:1.5 fs5:.5 e5:1 g5:1 | a5:4', 76)
    fl = Track(73, 86, 92, 95)
    fl.line(64, 'd6:2 f6:1 d6:1 | e6:2 g6:1 e6:1 | fs6:1.5 e6:.5 d6:1 a5:1 | fs6:4 | d6:2 f6:1 d6:1 | e6:2 c6:1 e6:1 | cs6:1 e6:1 g6:1 e6:1 | a6:3 r:1', 66)
    ch = Track(52, 74, 64, 100); pads(ch, ['Bb', 'C', 'D', 'D', 'Bb', 'C', 'A7', 'A7'], lo=57, vel=50); ch.ev = [(b + 64, d, p, v) for b, d, p, v in ch.ev]
    tp = Track(47, 84, 64, 80)
    for b in (30, 31, 31.5, 62, 63, 63.5): tp.note(b, .5, n('a2'), 70)
    tp.note(32, 2, n('d2'), 84); tp.note(64, 2, n('bb1'), 80)
    return dict(bpm=84, beats=96, calm=[st, hp, bs, hn, vn, fl, ch, tp])


def hollow_earth():
    prog = ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A', 'Dm', 'C', 'Bb', 'F/A', 'Gm', 'Dm/F', 'Em7', 'A']
    ma = Track(12, 100, 40, 70); arps(ma, prog, [0, 3, 2, 3, 1, 3, 2, 4], .5, lo=50, vel=66)
    st = Track(48, 80, 70, 90); pads(st, prog, lo=57, vel=50, count=3)
    pf = Track(75, 96, 84, 95)
    pf.line(0, 'a4:1 d5:1.5 e5:.5 f5:1 | d5:3 r:1 | c5:1 a4:1 c5:1 f5:1 | e5:3 r:1 | a4:1 d5:1.5 e5:.5 f5:1 | a5:2 g5:1 f5:1 | g5:1.5 f5:.5 d5:1 bb4:1 | cs5:3 r:1', 80)
    ob = Track(68, 90, 50, 90)
    ob.line(32, 'f5:2 e5:1 d5:1 | e5:2 g5:2 | d5:1.5 c5:.5 bb4:1 d5:1 | c5:3 a4:1 | bb4:1 d5:1 g5:2 | f5:2 d5:2 | e5:1 g5:1 bb5:1 g5:1 | a5:3 r:1', 72)
    cb = Track(43, 90, 64, 60); ostinato(cb, prog, [(0, 1.8, 0), (2, 1, 0), (3, .9, 1)], lo=33, vel=66)
    pc = Track(0, 84, 64, 60, True); drums(pc, 16, [(0, 41, .8), (1.5, 45, .5), (2, 76, .5), (2.5, 77, .4), (3.5, 45, .55)], vel=78)
    # battle
    b1 = Track(48, 104, 44, 60)
    for i, c in enumerate(prog):
        v = voicing(c, 50, 3)
        for k in range(8): b1.note(i * 4 + k * .5, .22, v[(0, 0, 2, 0, 1, 0, 2, 1)[k]], 92 if k in (0, 3, 6) else 70)
    hn = Track(60, 108, 78, 85)
    hn.line(0, 'd4:3 a3:1 | bb3:3 f3:1 | c4:3 f4:1 | e4:4 | d4:2 f4:2 | d4:3 bb3:1 | d4:2 g4:2 | cs4:4 | f4:3 d4:1 | e4:3 c4:1 | d4:2 f4:2 | a4:4 | bb4:3 g4:1 | a4:3 f4:1 | g4:2 bb4:2 | a4:4', 92)
    tb = Track(57, 100, 54, 70); ostinato(tb, prog, [(0, .4, 0), (.75, .2, 0), (1.5, .4, 0), (2, .4, 0), (3, .4, 1), (3.5, .3, 1)], lo=38, vel=88)
    dr = Track(0, 108, 64, 60, True); drums(dr, 16, [(0, KICK, 1.1), (0, 41, .9), (.75, 41, .6), (1, SNARE, .8), (1.5, 45, .8), (2, KICK, .9), (2.5, 45, .7), (3, SNARE, .9), (3.5, 48, .8), (3.75, 48, .6)], vel=94)
    for i in (0, 8): dr.note(i * 4, 1, CRASH, 90)
    return dict(bpm=112, beats=64, calm=[ma, st, pf, ob, cb, pc], battle=[b1, hn, tb, dr])


def ocean_depths():
    prog = ['Bm9', 'G', 'D', 'A', 'Bm9', 'G', 'Em7', 'F#', 'G', 'A', 'F#m', 'Bm', 'Em7', 'G', 'F#sus', 'F#7']
    B = 6
    gl = Track(92, 84, 40, 110); pads(gl, prog, B, lo=59, vel=54)
    hp = Track(46, 100, 80, 95); arps(hp, prog, [0, 1, 2, 3, 4, 5, 4, 5, 4, 3, 2, 1], .5, B, lo=47, vel=62)
    ce = Track(8, 90, 92, 100)
    ce.line(0, 'fs5:2 b5:3 cs6:1 | d6:4 b5:2 | a5:3 fs5:3 | e5:6 | fs5:2 b5:3 cs6:1 | d6:2 e6:2 g6:2 | fs6:3 e6:3 | cs6:6', 70)
    vc = Track(42, 108, 54, 90)
    vc.line(48, 'b3:3 d4:3 | cs4:3 e4:3 | a3:4 cs4:2 | d4:6 | g4:3 fs4:1.5 e4:1.5 | d4:3 b3:3 | cs4:3 b3:3 | as3:6', 80)
    og = Track(19, 56, 64, 100)
    for i, c in enumerate(prog): og.note(i * B, B * .98, bass(c, 35), 56)
    b1 = Track(48, 104, 44, 70)
    for i, c in enumerate(prog):
        v = voicing(c, 47, 4)
        for k in range(12): b1.note(i * B + k * .5, .22, v[(0, 2, 3, 0, 2, 3, 0, 1, 2, 3, 2, 1)[k]], 92 if k % 3 == 0 else 66)
    br = Track(61, 96, 74, 85)
    br.line(0, 'b3:3 fs4:3 | g4:4 d4:2 | fs4:3 a4:3 | e4:6 | b3:3 d4:3 | g4:3 b4:3 | g4:3 e4:3 | fs4:6 | b4:3 d5:3 | cs5:3 a4:3 | a4:3 cs5:3 | b4:4 fs4:2 | g4:3 b4:3 | d5:3 b4:3 | cs5:3 b4:3 | as4:6', 86)
    cb = Track(43, 110, 64, 60); ostinato(cb, prog, [(0, 1.3, 0), (1.5, 1.3, 0), (3, 1.3, 0), (4.5, 1.3, 1)], B, 35, 88)
    dr = Track(0, 106, 64, 70, True); drums(dr, 16, [(0, KICK, 1.1), (0, 41, .9), (1.5, 45, .6), (2.5, 45, .5), (3, SNARE, .8), (4, 41, .6), (4.5, 45, .8), (5, 48, .6), (5.5, 48, .7)], B, 90)
    for i in (0, 8): dr.note(i * B, 1, CRASH, 84)
    return dict(bpm=144, beats=96, calm=[gl, hp, ce, vc, og], battle=[b1, br, cb, dr])


def martian_invasion():
    prog = ['Cm', 'Cm', 'Ab', 'G', 'Cm', 'Eb', 'Fm', 'G', 'Ab', 'Bb', 'Cm', 'Gm', 'Fm', 'Cm/Eb', 'Ddim', 'G7']
    tr = Track(44, 78, 64, 80); pads(tr, prog, lo=55, vel=54, count=3)
    pz = Track(45, 104, 44, 60); ostinato(pz, prog, [(0, .4, 0), (1, .4, 1), (2, .4, 2), (3, .4, 1)], lo=36, vel=78)
    cl = Track(71, 98, 54, 80)
    cl.line(0, 'g4:1 c5:1.5 d5:.5 eb5:1 | c5:3 r:1 | c5:1.5 bb4:.5 ab4:1 c5:1 | b4:3 r:1 | g4:1 c5:1.5 d5:.5 eb5:1 | g5:3 eb5:1 | ab5:1.5 g5:.5 f5:1 eb5:1 | d5:3 r:1', 82)
    vi = Track(40, 92, 80, 85)
    vi.line(32, 'c6:2 ab5:1 eb5:1 | d6:2 bb5:2 | eb6:1.5 d6:.5 c6:1 g5:1 | bb5:3 g5:1 | ab5:1 c6:1 f6:1 c6:1 | eb6:2 c6:2 | ab5:1.5 g5:.5 f5:1 d5:1 | g5:3 r:1', 76)
    an = Track(0, 78, 64, 80, True); march(an, 16, vel=48)
    b1 = Track(48, 104, 40, 60)
    for i, c in enumerate(prog):
        v = voicing(c, 48, 3)
        for a, d, k, ve in ((0, .3, 0, 96), (.5, .2, 0, 70), (.75, .2, 0, 70), (1, .3, 2, 88), (1.5, .3, 1, 78), (2, .3, 0, 92), (2.5, .2, 0, 70), (2.75, .2, 0, 70), (3, .3, 2, 88), (3.5, .3, 1, 80)): b1.note(i * 4 + a, d, v[k], ve)
    tp = Track(56, 92, 74, 80)
    tp.line(0, 'r:4 | g4:.5 g4:.25 g4:.25 c5:1 g4:1 eb4:1 | ab4:3 c5:1 | b4:4 | c5:1.5 c5:.5 d5:1 eb5:1 | g5:2 eb5:2 | f5:1.5 eb5:.5 d5:1 c5:1 | d5:4 | c5:1.5 bb4:.5 ab4:1 c5:1 | d5:1.5 c5:.5 bb4:1 d5:1 | eb5:3 c5:1 | d5:4 | f5:1 ab5:1 g5:1 f5:1 | eb5:3 c5:1 | d5:1 f5:1 ab5:1 f5:1 | g5:4', 86)
    tu = Track(58, 112, 58, 60); ostinato(tu, prog, [(0, .7, 0), (1, .4, 0), (2, .7, 1), (3, .4, 1)], lo=31, vel=96)
    dr = Track(0, 104, 64, 60, True); march(dr, 16, vel=84); drums(dr, 16, [(0, KICK, 1.1), (1, ANVIL, .5), (2, KICK, 1), (3, ANVIL, .55), (3.5, KICK, .7)], vel=94)
    for i in (0, 8): dr.note(i * 4, 1, CRASH, 90)
    return dict(bpm=120, beats=64, calm=[tr, pz, cl, vi, an], battle=[b1, tp, tu, dr])


def lunar_caverns():
    prog = ['F#m9', 'D', 'A', 'E', 'F#m9', 'D', 'Bm7', 'C#', 'D', 'E', 'C#m', 'F#m', 'Bm7', 'A/C#', 'D', 'C#7']
    mb = Track(10, 104, 84, 100); arps(mb, prog, [0, 2, 4, 3, 5, 3, 4, 2], .5, lo=61, vel=64)
    vb = Track(11, 80, 40, 100); pads(vb, prog, lo=57, vel=52, count=3)
    pd = Track(89, 72, 64, 100); pads(pd, prog, lo=49, vel=54, count=3)
    vi = Track(40, 100, 60, 105)
    vi.line(0, 'cs5:1 fs5:1.5 gs5:.5 a5:1 | fs5:4 | e5:1 a5:2 cs6:1 | b5:4 | cs5:1 fs5:1.5 gs5:.5 a5:1 | d6:3 cs6:1 | b5:1.5 a5:.5 fs5:1 d5:1 | f5:4 | a5:2 fs5:1 a5:1 | b5:2 gs5:2 | gs5:1.5 fs5:.5 e5:1 gs5:1 | a5:4 | d6:2 b5:1 fs5:1 | e5:2 a5:2 | fs5:1 a5:1 d6:1 a5:1 | gs5:3 r:1', 74)
    b1 = Track(48, 104, 44, 70)
    for i, c in enumerate(prog):
        v = voicing(c, 49, 4)
        for k in range(16): b1.note(i * 4 + k * .25, .14, v[(0, 1, 2, 1, 3, 1, 2, 1, 0, 1, 2, 1, 3, 2, 1, 2)[k]], 88 if k % 4 == 0 else 62)
    ch = Track(52, 98, 64, 100)
    ch.line(0, 'fs4:4 | a4:4 | cs5:4 | b4:4 | a4:4 | fs4:4 | b4:4 | gs4:4 | d5:4 | e5:4 | cs5:4 | a4:4 | b4:4 | cs5:4 | d5:4 | gs4:4', 84); ch.line(0, 'cs4:4 | fs4:4 | a4:4 | gs4:4 | fs4:4 | d4:4 | fs4:4 | f4:4 | a4:4 | b4:4 | gs4:4 | fs4:4 | fs4:4 | a4:4 | a4:4 | f4:4', 78)
    hn = Track(60, 96, 78, 80); hn.line(32, 'd4:2 a4:2 | e4:2 b4:2 | cs4:2 gs4:2 | fs4:2 a4:2 | b3:2 fs4:2 | cs4:2 e4:2 | d4:2 a4:2 | cs4:4', 88)
    cb = Track(43, 110, 64, 60); ostinato(cb, prog, [(0, .7, 0), (1, .4, 0), (1.5, .4, 0), (2, .7, 0), (3, .4, 1), (3.5, .4, 2)], lo=33, vel=90)
    dr = Track(0, 104, 64, 80, True); drums(dr, 16, [(0, KICK, 1.1), (.5, HAT, .5), (1, SNARE, .8), (1.5, HAT, .5), (1.75, KICK, .6), (2, KICK, .9), (2.5, HAT, .5), (3, SNARE, .85), (3.5, 45, .7), (3.75, 41, .7)], vel=90)
    for i in (0, 8): dr.note(i * 4, 1, CRASH, 82)
    return dict(bpm=108, beats=64, calm=[mb, vb, pd, vi], battle=[b1, ch, hn, cb, dr])


def boss():
    prog = ['Dm', 'Dm', 'Bb', 'A', 'Dm', 'F', 'Gm', 'A', 'Bb', 'C', 'Dm', 'Dm/C', 'Bb', 'Gm', 'Edim', 'A7', 'Gm', 'Eb', 'Bb', 'F', 'Gm', 'Eb', 'A', 'A7']
    s1 = Track(48, 110, 44, 65)
    for i, c in enumerate(prog):
        v = voicing(c, 50, 4)
        for k in range(16): s1.note(i * 4 + k * .25, .15, v[(0, 0, 2, 0, 3, 0, 2, 0, 1, 1, 2, 1, 3, 2, 1, 2)[k]], 96 if k % 4 == 0 else 68)
    ch = Track(52, 108, 64, 100)
    top = 'd5:2 a4:1 d5:1 | f5:3 e5:1 | d5:2 bb4:2 | cs5:4 | d5:2 e5:1 f5:1 | a5:3 f5:1 | g5:2 f5:1 d5:1 | e5:4 | f5:2 d5:2 | e5:2 g5:2 | f5:2 e5:1 d5:1 | a5:4 | bb5:2 a5:1 f5:1 | g5:2 d5:2 | bb4:2 e5:2 | cs5:4 | bb4:2 d5:2 | g5:2 eb5:2 | d5:2 f5:2 | c5:4 | d5:2 g5:2 | bb5:2 g5:2 | a5:2 e5:2 | cs5:4'
    ch.line(0, top, 92); ch.line(0, top, 80, octave=-1)
    br = Track(61, 104, 78, 75)
    br.line(0, 'r:4 | a3:1 d4:1.5 e4:.5 f4:1 | d5:3 bb4:1 | a4:4 | a3:1 d4:1.5 e4:.5 f4:1 | c5:3 a4:1 | bb4:1.5 a4:.5 g4:1 bb4:1 | a4:4 | d5:1.5 c5:.5 bb4:1 d5:1 | e5:1.5 d5:.5 c5:1 e5:1 | f5:3 d5:1 | a5:4 | f5:1.5 d5:.5 bb4:2 | d5:1.5 bb4:.5 g4:2 | bb4:1 g4:1 e4:1 g4:1 | a4:4 | g4:1 d5:2 bb4:1 | bb4:3 g4:1 | f4:1 bb4:2 d5:1 | c5:4 | g4:1 d5:2 bb4:1 | eb5:3 d5:1 | cs5:1 e5:1 g5:1 e5:1 | a5:4', 94)
    tb = Track(57, 110, 50, 65); ostinato(tb, prog, [(0, .4, 0), (.5, .2, 0), (.75, .2, 0), (1.5, .4, 0), (2, .4, 0), (2.5, .2, 0), (2.75, .2, 0), (3.5, .4, 1)], lo=38, vel=96)
    og = Track(19, 70, 64, 90); pads(og, prog, lo=50, vel=62, count=3)
    tm = Track(47, 112, 64, 80); ostinato(tm, prog, [(0, .5, 0), (1.5, .3, 0), (2, .5, 0), (3, .3, 1), (3.5, .3, 1)], lo=36, vel=96)
    dr = Track(0, 112, 64, 60, True); drums(dr, 24, [(0, KICK, 1.1), (.5, KICK, .7), (1, SNARE, .95), (1.75, KICK, .7), (2, KICK, 1), (2.5, 45, .8), (3, SNARE, 1), (3.25, 48, .7), (3.5, 45, .8), (3.75, 41, .9)], vel=96)
    for i in (0, 8, 16): dr.note(i * 4, 1, CRASH, 100)
    return dict(bpm=138, beats=96, calm=[s1, ch, br, tb, og, tm, dr])


def victory():
    h = Track(61, 110, 64, 90); h.line(0, 'a4:.5 a4:.25 a4:.25 d5:1 a4:.5 d5:.5 fs5:1 | e5:.75 fs5:.25 g5:1 fs5:1 e5:1 | d6:4', 96)
    s = Track(48, 104, 64, 90); pads(s, ['D', 'A', 'D'], lo=54, vel=80)
    t = Track(47, 110, 64, 80); [t.note(b, .4, n(p), 96) for b, p in ((0, 'd2'), (1, 'd2'), (3, 'a2'), (4, 'a2'), (6, 'a2'), (7, 'a2'), (8, 'd2'))]
    d = Track(0, 100, 64, 80, True); d.note(0, 1, CRASH, 90); d.note(8, 1, CRASH, 104)
    return dict(bpm=126, beats=16, calm=[h, s, t, d], once=True)


def defeat():
    c = Track(42, 112, 54, 95); c.line(0, 'a3:1 d4:1.5 e4:.5 f4:1 | d4:2 bb3:2 | a3:4', 78)
    p = Track(0, 90, 70, 95); arps(p, ['Dm', 'Gm', 'Dm'], [0, 2, 3, 4, 3, 2, 3, 2], lo=50, vel=56)
    return dict(bpm=76, beats=14, calm=[c, p], once=True)


PIECES = dict(title=title, hollow_earth=hollow_earth, ocean_depths=ocean_depths, martian_invasion=martian_invasion,
              lunar_caverns=lunar_caverns, boss=boss, victory=victory, defeat=defeat)
