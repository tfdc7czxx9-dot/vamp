"""Renders the score. Loops: the file holds PAD s of pre-roll + one exact loop + PAD s of post-roll, so a player that
loops between loopStart=PAD and loopEnd=PAD+length is seamless even if a codec adds a small delay (see music.json).
Usage: python3 build_music.py [piece ...]   (needs fluidsynth, FluidR3_GM.sf2, ffmpeg)"""
import json, os, subprocess, sys, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import score

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '../../src/Brasslight/Assets/Art/Audio/Music')
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
SR, PAD = 44100, 0.25
os.makedirs(OUT, exist_ok=True)


def render(tracks, p, d, name):
    mid, wav = f'{d}/{name}.mid', f'{d}/{name}.wav'
    once = p.get('once')
    score.midi(tracks, p['bpm'], p['beats'], mid, 1 if once else 2)
    subprocess.run(['fluidsynth', '-ni', '-g', '0.55', '-r', str(SR), '-o', 'synth.reverb.room-size=0.72', '-o', 'synth.reverb.level=0.75',
                    '-o', 'synth.chorus.active=0', '-F', wav, SF, mid], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768
    if once:
        a = a[:int((p['beats'] * 60 / p['bpm'] + 1.5) * SR)].copy(); f = int(1.2 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]; return a
    L = p['beats'] * 60 / p['bpm']; s = int((L - PAD) * SR); need = int((L + 2 * PAD) * SR); a = np.pad(a, ((0, max(0, s + need - len(a))), (0, 0)))
    a = a[s:s + need].copy(); k = int(PAD * SR); a[-k:] = a[int(PAD * SR):2 * k]; return a  # post-roll = start of the loop


# Lead instruments and their stand-ins for the second pass: program -> (new program, octave shift, volume)
LEADS = {75: (42, -1, 104), 68: (71, 0, 92), 8: (73, 0, 84), 42: (68, 1, 88), 71: (42, -1, 104), 40: (73, 0, 84)}
BATTLE_LEADS = {60, 61, 56, 52}


def arrange(p):
    """Three passes: full statement / re-orchestrated, battle brass rests / everything, lead doubled."""
    n = p['beats']
    for stem in ('calm', 'battle'):
        out = []
        for t in p[stem]:
            lead = stem == 'calm' and t.prog in LEADS and not t.drum
            rest = stem == 'battle' and t.prog in BATTLE_LEADS and not t.drum
            base = t.ev
            t.ev = [(b + k * n, d, q, v) for k in range(3) if not (k == 1 and (lead or rest)) for b, d, q, v in base]
            out.append(t)
            if lead:
                prog, o, vol = LEADS[t.prog]
                a = score.Track(prog, vol, 128 - t.pan, t.rev); a.ev = [(b + n, d, q + 12 * o, v) for b, d, q, v in base]; out.append(a)
                c = score.Track(48, 66, 64, 95); c.ev = [(b + 2 * n, d, q - 12 * (min(x[2] for x in base) > 71), v - 14) for b, d, q, v in base]; out.append(c)
            if rest and t.prog != 52:
                a = score.Track(45, 100, 128 - t.pan, 70)  # pizzicato answers while the brass rests
                a.ev = [(b + n + i * .5, .3, q + (0, 12)[i % 2], 74) for b, d, q, v in base for i in range(int(d))]; out.append(a)
        p[stem] = out
    p['beats'] = n * 3
    return p


def one(name):
    p = score.PIECES[name]()
    if 'battle' in p: p = arrange(p)
    L = p['beats'] * 60 / p['bpm']; meta = {}
    with tempfile.TemporaryDirectory() as d:
        stems = {'calm': render(p['calm'], p, d, 'calm')}
        if 'battle' in p: stems['battle'] = render(p['battle'], p, d, 'battle')
        n = min(len(x) for x in stems.values()); peak = np.abs(sum(x[:n] for x in stems.values())).max(); g = 0.89 / peak
        rms = np.sqrt((stems['calm'] ** 2).mean()) * g; g *= min(1.6, 0.13 / rms) if 'battle' not in p else 1
        for k, a in stems.items():
            a = np.tanh(a * g * 1.05) if g * np.abs(a).max() > .89 else a * g
            f = f'{name}_{k}' if 'battle' in p else name; tmp = f'{d}/{f}.wav'
            with wave.open(tmp, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a.clip(-1, 1) * 32767).astype('<i2').tobytes())
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-c:a', 'libmp3lame', '-b:a', '96k', f'{OUT}/{f}.mp3'], check=True)
        meta = {'loopStart': 0 if p.get('once') else PAD, 'length': round(L, 6), 'loop': not p.get('once'), 'stems': [f'{name}_{k}' if 'battle' in p else name for k in stems]}
    return name, meta


names = sys.argv[1:] or list(score.PIECES)
path = f'{OUT}/music.json'; meta = json.load(open(path)) if os.path.exists(path) else {}
with ThreadPoolExecutor(4) as ex:
    for k, m in ex.map(one, names): meta[k] = m; print(k, m['length'], 's')
json.dump(meta, open(path, 'w'), indent=1)
