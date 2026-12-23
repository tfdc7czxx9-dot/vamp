"""Synthesises every sound effect (original, no samples). Usage: python3 build_sfx.py"""
import os, wave
import numpy as np
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/Brasslight/Assets/Art/Audio/Sfx')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, k: np.minimum(1, t / a) * np.exp(-t * k)
noise = lambda t: rng.uniform(-1, 1, len(t))


def sweep(t, f0, f1, k=1.0):
    d = t[-1]; f = f0 * (f1 / f0) ** ((t / d) ** k); return np.cumsum(f) / SR * 2 * np.pi


def lp(x, fc):
    """One-pole low-pass via FFT (zero phase, cheap)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def hp(x, fc): return x - lp(x, fc)
def bell(t, f, k=6, parts=((1, 1), (2.76, .5), (5.4, .3), (8.93, .15))): return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k * (1 + i * .8)) for i, (r, a) in enumerate(parts))


def seq(notes, step, f, tail=.6):
    out = np.zeros(int((step * len(notes) + tail) * SR))
    for i, q in enumerate(notes):
        x = f(q); a = int(i * step * SR); x = x[:len(out) - a]; out[a:a + len(x)] += x
    return out


def room(x, wet=.25, d=.35):
    n = int(d * SR); ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 14); ir /= np.sqrt((ir ** 2).sum()); m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); return np.pad(x, (0, n)) + wet * y


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
S = {}
t = T(.16); S['shot'] = lp(noise(t), 3200) * env(t, .001, 42) + .8 * np.sin(sweep(t, 320, 70)) * env(t, .001, 26)
t = T(.07); S['hit'] = hp(lp(noise(t), 5200), 500) * env(t, .001, 70) + .4 * np.sin(sweep(t, 240, 120)) * env(t, .001, 60)
t = T(.17); S['kill'] = np.sin(sweep(t, 520, 90, .6)) * env(t, .002, 20) + .5 * lp(noise(t), 2400) * env(t, .001, 36)
t = T(.34); S['zap'] = hp(noise(t) * np.sign(np.sin(sweep(t, 90, 47) * 1.5)), 1400) * env(t, .001, 13) + .35 * np.sign(np.sin(sweep(t, 1900, 300))) * env(t, .001, 24)
t = T(.9); S['boom'] = room(lp(noise(t), 700) * env(t, .002, 6.4) * 1.5 + np.sin(sweep(t, 120, 32, .5)) * env(t, .002, 5), .3)
t = T(.16); S['xp'] = bell(t, hz(88), 24, ((1, 1), (2, .3)))
t = T(.2); S['brass'] = bell(t, hz(79), 22) * .8 + bell(t, hz(84), 26) * .5
S['heal'] = room(seq([72, 76, 79], .07, lambda m: bell(T(.4), hz(m), 9, ((1, 1), (2, .3)))))
S['levelup'] = room(seq([62, 66, 69, 74, 78], .075, lambda m: bell(T(.9), hz(m + 12), 5, ((1, 1), (2, .4), (3, .2)))), .4)
S['evolve'] = room(seq([62, 66, 69, 74, 78, 81, 86], .07, lambda m: bell(T(1.3), hz(m + 12), 3.4) + .3 * np.sign(np.sin(2 * np.pi * hz(m) * T(1.3))) * np.exp(-T(1.3) * 8)), .5)
S['recruit'] = room(seq([57, 62, 64, 66, 74], .1, lambda m: sum(np.sin(2 * np.pi * hz(m) * k * T(.7)) / k for k in range(1, 7)) * env(T(.7), .02, 5) * .5), .4)
clank = lambda f, k=16: bell(T(.45), f, k, ((1, 1), (1.53, .8), (2.31, .7), (3.9, .5), (5.2, .3)))
S['build'] = room(seq([0, 1, 2], .13, lambda i: clank((420, 470, 560)[i]) + .5 * lp(noise(T(.45)), 1800) * np.exp(-T(.45) * 60)), .3)
S['upgrade'] = room(seq([0, 1], .1, lambda i: clank((620, 930)[i], 11)), .35)
t = T(.6); S['scrap'] = room((clank(300)[:1] * 0 + hp(noise(t), 1800) * env(t, .004, 9) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 26 * t)))) + .5 * np.sin(sweep(t, 180, 60)) * env(t, .002, 9), .25)
t = T(.3); S['hurt'] = np.tanh(3 * np.sin(sweep(t, 230, 74))) * env(t, .002, 12) * .7 + lp(noise(t), 1500) * env(t, .001, 26)
S['elite'] = room(seq([50, 49, 45], .2, lambda m: np.tanh(2 * sum(np.sin(2 * np.pi * hz(m) * k * T(.6)) / k for k in range(1, 9))) * env(T(.6), .02, 4.4) * .6), .5)
t = T(2.2); S['boss'] = room(np.tanh(1.8 * sum(np.sin(2 * np.pi * hz(m) * k * t * (1 + .002 * np.sin(2 * np.pi * 5 * t))) / k for m in (26, 33, 38) for k in range(1, 9)) * .5) * np.minimum(1, t / .3) * np.exp(-np.maximum(0, t - 1) * 3) + lp(noise(t), 160) * env(t, .02, 2) * 2, .6, .6)
t = T(.5); S['charge'] = room(lp(noise(t), 900) * np.minimum(1, t / .25) * np.exp(-np.maximum(0, t - .25) * 14) + .7 * np.sin(sweep(t, 55, 190)) * np.minimum(1, t / .2) * np.exp(-np.maximum(0, t - .3) * 14), .3)
t = T(.18); S['enemyshot'] = np.sin(sweep(t, 760, 320)) * env(t, .004, 20) * .7 + .3 * np.sin(sweep(t, 1140, 480)) * env(t, .004, 26)
S['lost'] = room(seq([69, 65, 62, 57], .13, lambda m: sum(np.sin(2 * np.pi * hz(m) * k * T(.6)) / k ** 1.6 for k in range(1, 5)) * env(T(.6), .02, 5)), .4)
S['deny'] = seq([50, 46], .1, lambda m: np.sign(np.sin(2 * np.pi * hz(m) * T(.12))) * env(T(.12), .003, 18) * .5, .08)
t = T(.05); S['click'] = bell(t, 1500, 80) * .8 + hp(noise(t), 3000) * env(t, .0005, 160) * .5
t = T(.12); S['select'] = clank(880, 40)[:len(t)] * .7
t = T(.42); S['flame'] = lp(noise(t), 1700) * np.minimum(1, t / .05) * np.exp(-t * 8)
t = T(.5); S['pulse'] = np.sin(sweep(t, 130, 420)) * env(t, .05, 8) * .6 + .25 * np.sin(sweep(t, 262, 850)) * env(t, .05, 10)
S['revive'] = room(seq([62, 69, 74, 81], .1, lambda m: sum(np.sin(2 * np.pi * hz(m) * k * T(1.1)) / k ** 1.5 for k in range(1, 5)) * env(T(1.1), .03, 3)), .5)
t = T(.6); S['destroyed'] = room(lp(noise(t), 1300) * env(t, .002, 8) + clank(240, 9)[:len(t)].repeat(1)[:len(t)].sum() * 0 + np.pad(clank(240, 9), (0, max(0, len(t) - int(.45 * SR))))[:len(t)] * .5, .3)
LOUD = dict(hit=.32, kill=.42, xp=.30, brass=.36, shot=.42, click=.4, select=.4, enemyshot=.4, flame=.34, pulse=.36, zap=.5)
import subprocess, tempfile
TMP = tempfile.mkdtemp()
for k, x in S.items():
    x = x / np.abs(x).max() * LOUD.get(k, .8); f = min(len(x), 400); x[-f:] *= np.linspace(1, 0, f)
    w = wave.open(f'{TMP}/{k}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{TMP}/{k}.wav', '-c:a', 'libmp3lame', '-b:a', '80k', f'{OUT}/{k}.mp3'], check=True); os.remove(f'{TMP}/{k}.wav')
print(len(S), 'effects')
