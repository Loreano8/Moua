"""Score and footsteps for The Chart. Needs numpy, soundfile, ffmpeg.

Score: the marimba / log-drum groove written for videos/creator-network, re-scored at 128 BPM so every step of the
walk lands on a beat. It plays the story: it stops on the explosion, on the liquidation and through the crash.
Footsteps: one recorded key press per candle, on the frame the foot lands (S mirrors `const S` in world.html).
Writes assets/audio/score.wav and assets/audio/steps.wav.
"""
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/audio"
OUT.mkdir(exist_ok=True)
SR, DUR, BPM = 48000, 48, 128
B = 60 / BPM
N = SR * DUR
rng = np.random.default_rng(4242)
S = [(0, 3), (4.21875, 12), (5.3, 12), (7.1, 21), (9.9, 21), (11.3, 24), (12.6, 24), (14.7, 33), (17.0, 18), (17.7, 18), (18.7, 20),
     (23.7, 20), (25.4, 24), (29.0625, 24), (33.75, 34), (40.78125, 49), (43.59375, 49), (46.40625, 55), (48, 55)]
FLIGHT = (12.6, 17.0)

midi = lambda n: 440 * 2 ** ((n - 69) / 12)
CHORDS = [[62, 65, 69], [58, 62, 65], [53, 57, 60], [60, 64, 67]]  # Dm Bb F C
KICK = [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0]
CLAP = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0]
CLAVE = [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0]
LOG = [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0]
SHAKE = [1, .35, .65, .35, 1, .35, .65, .5, 1, .35, .65, .35, 1, .5, .65, .35]
MARIMBA = [0, None, 2, 1, None, 0, None, 2, 1, None, 0, 2, None, 1, 2, None]


def tone(d):
    return np.arange(int(d * SR)) / SR


def put(buf, t, x, g=1.0):
    i = int(round(t * SR))
    n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i + n] += x[:n] * g


mar, shk, drums = np.zeros(N), np.zeros(N), np.zeros(N)
for step in range(int(DUR / (B / 4))):
    t0, s, chord = step * B / 4, step % 16, CHORDS[(step // 16) % 4]
    if t0 > 47.75:
        break
    ts = tone(.12)
    put(shk, t0, np.diff(rng.standard_normal(len(ts) + 1)) * np.exp(-ts * 70), .045 * SHAKE[s])
    if MARIMBA[s] is not None:
        f, ts = midi(chord[MARIMBA[s]] + 12), tone(.5)
        put(mar, t0, (np.sin(2 * np.pi * f * ts) + .25 * np.sin(8 * np.pi * f * ts)) * np.exp(-ts * 13), .24 if s % 4 else .3)
    if KICK[s]:
        ts = tone(.5)
        put(drums, t0, np.sin(2 * np.pi * (50 * ts + 90 * (1 - np.exp(-ts * 35)) / 35)) * np.exp(-ts * 10), .46)
    if CLAP[s]:
        ts = tone(.2)
        put(drums, t0, .7 * rng.standard_normal(len(ts)) * np.exp(-ts * 34), .1)
    if CLAVE[s]:
        ts = tone(.08)
        put(drums, t0, np.sin(5000 * np.pi * ts) * np.exp(-ts * 90), .07)
    if LOG[s]:
        f0, ts = midi(chord[0] - 12), tone(.6)
        put(drums, t0, np.sin(2 * np.pi * (f0 * 1.5 * ts - f0 * .5 * (1 - np.exp(-ts * 12)) / 12)) * np.exp(-ts * 5), .3)

T = np.arange(N) / SR
#            t:   0  run    boom       DYOR        dead        chute      land       hook        clang      crash        golden steps  calm
def env(keys):
    return np.interp(T, [k[0] for k in keys], [k[1] for k in keys])
A = env([(0, 1), (7.06, 1), (7.1, 0), (8.85, 0), (8.9, 1), (14.66, 1), (14.7, 0), (15.44, 0), (15.47, .9), (26.2, .9), (26.25, 0), (28.7, 0), (28.75, 1), (48, 1)])
D = env([(0, 0), (4.2, 0), (4.22, 1), (7.06, 1), (7.1, 0), (8.85, 0), (8.9, 1), (14.66, 1), (14.7, 0), (16.95, 0), (17.0, 1), (18.7, 1), (18.76, .25),
         (21.3, .25), (21.35, 0), (21.85, 0), (22.0, 1), (26.2, 1), (26.25, 0), (33.72, 0), (33.75, 1), (40.75, 1), (40.8, .3), (43.55, .3), (43.6, 1.1), (47.8, 1.1), (47.82, 0), (48, 0)])
mix = (mar + shk) * A + drums * D
end = tone(.19)  # last chord on the last step
for n in (50, 62, 65, 69, 74):
    put(mix, 47.8125, np.sin(2 * np.pi * midi(n) * end) * np.exp(-end * 5) * np.minimum(1, (.1875 - end).clip(0) / .03), .13)
mix = np.tanh(mix * 1.25)
sf.write(OUT / "score.wav", (mix / np.abs(mix).max() * .7).astype(np.float32), SR, subtype="PCM_16")

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/sfx/key-press.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
press = np.frombuffer(raw, np.float32)
on = int(np.argmax(np.abs(press) > np.abs(press).max() * .5))
steps = np.zeros(N)
for (t0, a), (t1, b) in zip(S, S[1:]):
    if b > a and not (FLIGHT[0] <= t0 < FLIGHT[1]):
        for k in range(a + 1, b + 1):
            t = t0 + (t1 - t0) * (k - a) / (b - a)
            put(steps, max(0, t - on / SR), press, .8 + .2 * rng.random())
sf.write(OUT / "steps.wav", (steps / np.abs(steps).max() * .8).astype(np.float32), SR, subtype="PCM_16")
print("ok")
