"""يصنع شريط المؤثرات الصوتية (بدون موسيقى) من قائمة SFX في timeline.js.
الاستخدام: python3 sfx.py sfx.json DURATION out.wav
"""
import json
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(5)


def t_(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.005, r=None):
    e = np.ones(n)
    na = max(1, int(SR * a))
    e[:na] = np.linspace(0, 1, na)
    if r:
        e *= np.exp(-np.arange(n) / (SR * r))
    return e


def lowpass(x, width):
    k = np.ones(width) / width
    return np.convolve(x, k, mode="same")


def tone(f, d, r=0.3, a=0.004):
    t = t_(d)
    return np.sin(2 * np.pi * f * t) * env(len(t), a, r)


def sweep(f0, f1, d, r=None):
    t = t_(d)
    f = np.linspace(f0, f1, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(len(t), 0.003, r)


def noise(d):
    return rng.uniform(-1, 1, int(SR * d))


def mix_at(buf, x, s):
    i = int(s * SR)
    j = min(len(buf), i + len(x))
    if i < len(buf):
        buf[i:j] += x[: j - i]


def make(kind):
    if kind == "tick":
        return 0.35 * tone(1600, 0.06, 0.012)
    if kind == "pop":
        return 0.55 * sweep(900, 260, 0.12, 0.04)
    if kind == "ding":
        return 0.4 * (tone(1318.5, 1.4, 0.35) + 0.5 * tone(1975.5, 1.4, 0.25) + 0.2 * tone(2637, 1.4, 0.15))
    if kind == "chime":
        out = np.zeros(int(SR * 1.6))
        for i, f in enumerate([1046.5, 1318.5, 1568, 2093]):
            mix_at(out, 0.28 * tone(f, 1.0, 0.3), i * 0.09)
        return out
    if kind == "fanfare":
        out = np.zeros(int(SR * 1.6))
        for i, f in enumerate([523.3, 659.3, 784, 1046.5, 784, 1046.5]):
            mix_at(out, 0.3 * (tone(f, 0.5, 0.15) + 0.3 * tone(2 * f, 0.5, 0.1)), i * 0.11)
        return out
    if kind == "sparkle":
        out = np.zeros(int(SR * 1.2))
        for i in range(12):
            mix_at(out, 0.18 * tone(rng.uniform(2200, 4800), 0.3, 0.06), i * 0.07)
        return out
    if kind == "whoosh":
        d = 0.9
        n = noise(d)
        lo = lowpass(n, 30) * 4
        e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
        return 0.5 * lo * e
    if kind == "boing":
        t = t_(0.7)
        f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 160 * t
        return 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.25)
    if kind == "boom":
        d = 2.5
        lo = lowpass(lowpass(noise(d), 120), 120) * 18
        return 0.8 * (lo + 0.8 * sweep(90, 35, d)) * env(int(SR * d), 0.004, 0.6)
    if kind == "rumble":
        d = 4.0
        lo = lowpass(lowpass(noise(d), 200), 200) * 25
        return 0.5 * lo * np.linspace(0.1, 1, len(lo)) ** 2
    if kind == "rocket":
        d = 3.5
        lo = lowpass(noise(d), 40) * 6
        e = np.minimum(1, np.linspace(0, 6, len(lo))) * np.exp(-np.linspace(0, 1.6, len(lo)))
        return 0.55 * lo * e
    if kind == "inflate":
        out = np.zeros(int(SR * 10))
        for i in range(5):
            p = lowpass(noise(0.7), 6) * np.sin(np.linspace(0, np.pi, int(SR * 0.7)))
            sq = 0.12 * sweep(300 + i * 90, 420 + i * 90, 0.7)
            mix_at(out, 0.35 * p + sq, i * 2.0)
        return out
    raise ValueError(kind)


def main():
    cues = json.load(open(sys.argv[1]))
    dur = float(sys.argv[2])
    buf = np.zeros(int(SR * dur) + SR)
    for c in cues:
        mix_at(buf, make(c["type"]), c["t"])
    buf = buf[: int(SR * dur)]
    peak = np.max(np.abs(buf)) or 1
    buf = buf / max(peak, 1.0) * 0.8
    pcm = (np.clip(buf, -1, 1) * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(sys.argv[3], "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


if __name__ == "__main__":
    main()
