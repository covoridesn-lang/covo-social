"""Synthesize a short royalty-free background track (marimba melody, soft pads, kick and shaker).

make_track(path, duration, seed) writes a 44.1 kHz stereo WAV. The seed varies the melody so
each post's video sounds a little different. No samples or licensed audio are used.
"""
import wave
import numpy as np

SR = 44100
BPM = 106
# i–VI–III–VII in A minor (Am F C G), common in afro-pop
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
SCALE = [57, 60, 62, 64, 67, 69, 72, 74, 76]  # A minor pentatonic-ish, two octaves

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def env(n, attack=0.005, decay=0.25):
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1)
    return a * np.exp(-t / decay)

def marimba(m, length, vel=1.0):
    n = int(length * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.05)
    return vel * s * env(n, 0.002, 0.35)

def pad(ms, length):
    n = int(length * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.003 * t) for m in ms)
    a = np.clip(t / 0.4, 0, 1) * np.clip((length - t) / 0.4, 0, 1)
    return 0.12 * s * a

def kick(length=0.35):
    n = int(length * SR); t = np.arange(n) / SR
    f = 120 * np.exp(-t / 0.05) + 45
    return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)

def shaker(rng, length=0.06):
    n = int(length * SR)
    return 0.12 * rng.standard_normal(n) * env(n, 0.003, 0.02)

def add(buf, x, start):
    i = int(start * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x

def make_track(path, duration, seed=0):
    rng = np.random.default_rng(seed)
    beat = 60 / BPM
    n = int(duration * SR)
    L = np.zeros(n); R = np.zeros(n)
    bar = 4 * beat
    nbars = int(np.ceil(duration / bar))
    motif = rng.choice(len(SCALE), size=8)
    for b in range(nbars):
        ch = CHORDS[b % 4]
        p = pad(ch, bar)
        add(L, p, b * bar); add(R, p, b * bar)
        for k in range(4):
            add(L, kick(), b * bar + k * beat); add(R, kick(), b * bar + k * beat)
        for k in range(8):
            sh = shaker(rng)
            add(L if k % 2 else R, sh, b * bar + k * beat / 2 + (0.02 if k % 2 else 0))
        # syncopated marimba line: chord tones + seeded motif, 3-3-2 feel
        for k, off in enumerate([0, 0.75, 1.5, 2.0, 2.75, 3.5]):
            m = SCALE[(motif[(b * 6 + k) % 8] + ch[0] - 57) % len(SCALE)] if k % 2 else ch[k % 3] + 12
            x = marimba(m, 0.6, 0.35 if k % 2 else 0.45)
            pan = 0.6 if k % 2 else 0.4
            add(L, x * (1 - pan) * 2, b * bar + off * beat); add(R, x * pan * 2, b * bar + off * beat)
    # fades and normalisation
    fade = np.ones(n); fi, fo = int(0.3 * SR), int(1.2 * SR)
    fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
    st = np.stack([L * fade, R * fade], 1)
    st = st / (np.abs(st).max() + 1e-9) * 0.8
    data = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
