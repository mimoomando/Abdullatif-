"""يؤلّف موسيقى الحلقة الأصلية: الأناشيد (لحن + مرافقة + إيقاع) وموسيقى خلفية هادئة/مرحة.
تُسكت الموسيقى تماماً حول تلاوة الآيات.
الاستخدام: python3 music.py music.json out.wav
"""
import json
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(3)


def mf(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(d):
    return np.arange(max(1, int(SR * d))) / SR


def env_ad(n, a, dec):
    e = np.exp(-np.arange(n) / (SR * dec))
    na = max(1, int(SR * a))
    e[:na] *= np.linspace(0, 1, na)
    return e


def bell(f, d):
    t = tt(d + 0.8)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)
    return x * env_ad(len(t), 0.006, 0.45 + 0.3 * d)


def marimba(f, d):
    t = tt(0.5)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)
    return x * env_ad(len(t), 0.003, 0.16)


def pad(fs, d):
    t = tt(d + 0.4)
    x = np.zeros_like(t)
    for f in fs:
        for det in (0.997, 1.003):
            for h in (1, 2, 3):
                x += np.sin(2 * np.pi * f * det * h * t) / (h * h)
    e = np.minimum(1, t / 0.35) * np.minimum(1, np.maximum(0, (d + 0.4 - t) / 0.4))
    return x * e / (len(fs) * 2)


def bass(f, d):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return x * env_ad(len(t), 0.005, 0.35)


def kick():
    t = tt(0.3)
    f = 45 + 110 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def clap():
    n = rng.uniform(-1, 1, int(SR * 0.18))
    n = np.diff(n, prepend=0)
    return n * env_ad(len(n), 0.001, 0.05) * 0.6


def hat():
    n = rng.uniform(-1, 1, int(SR * 0.05))
    n = np.diff(np.diff(n, prepend=0), prepend=0)
    return n * env_ad(len(n), 0.0005, 0.012) * 0.25


def put(buf, x, s, g=1.0):
    i = int(s * SR)
    if i >= len(buf) or i < 0:
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += g * x[: j - i]


TRIAD = {'C': [48, 52, 55], 'G': [43, 47, 50], 'Am': [45, 48, 52], 'F': [41, 45, 48]}
# melody per line: (midi, beats); each line = 8 beats = 2 bars
VERSE = [[(64, 1), (64, 1), (67, 1), (67, 1), (69, 1), (67, 1), (64, 2)],
         [(65, 1), (65, 1), (64, 1), (64, 1), (62, 1), (62, 1), (60, 2)],
         [(64, 1), (67, 1), (69, 1), (72, 1), (71, 1), (69, 1), (67, 2)],
         [(69, 1), (67, 1), (65, 1), (64, 1), (62, 1), (64, 1), (60, 2)]]
VCH = [['C', 'Am'], ['F', 'C'], ['Am', 'G'], ['F', 'C']]
CHORUS = [[(72, 1), (72, 1), (71, 1), (69, 1), (67, 1), (69, 1), (67, 2)],
          [(69, 1), (69, 1), (67, 1), (65, 1), (64, 1), (65, 1), (64, 2)],
          [(65, 1), (69, 1), (72, 1), (69, 1), (67, 1), (64, 1), (67, 2)],
          [(69, 1), (67, 1), (65, 1), (64, 1), (62, 1), (62, 1), (60, 2)]]
CCH = [['C', 'G'], ['F', 'C'], ['F', 'C'], ['F', 'C']]


def line(buf, s, beat, mel, chords, drums, lead_inst=bell, lead_gain=0.32, clapit=False):
    t = s
    for m, b in mel:
        put(buf, lead_inst(mf(m), b * beat), t, lead_gain)
        put(buf, lead_inst(mf(m + 12), b * beat), t, lead_gain * 0.18)
        t += b * beat
    for k, ch in enumerate(chords):
        bs = s + k * 4 * beat
        put(buf, pad([mf(n + 12) for n in TRIAD[ch]], 4 * beat), bs, 0.16)
        for q in range(4):
            put(buf, bass(mf(TRIAD[ch][0] - 12 + (7 if q == 2 else 0)), beat * 0.9), bs + q * beat, 0.42)
        if drums:
            for q in range(4):
                if q in (0, 2):
                    put(buf, kick(), bs + q * beat, 0.55)
                if q in (1, 3):
                    put(buf, clap(), bs + q * beat, 0.5 if clapit else 0.3)
            for e in range(8):
                put(buf, hat(), bs + e * beat / 2, 0.8)


def song(buf, start, bpm, plan):
    beat = 60 / bpm
    t = start
    for part, bars in plan:
        if part == 'intro':
            line(buf, t, beat, CHORUS[0], CCH[0], False)
            line(buf, t + 8 * beat, beat, CHORUS[1], CCH[1], True)
        elif part == 'V':
            for k in range(4):
                line(buf, t + k * 8 * beat, beat, VERSE[k], VCH[k], True)
        elif part == 'C':
            for k in range(4):
                line(buf, t + k * 8 * beat, beat, CHORUS[k], CCH[k], True, clapit=True)
        elif part == 'inst':
            line(buf, t, beat, CHORUS[0], CCH[0], True, lead_inst=marimba, lead_gain=0.4)
        elif part == 'outro':
            line(buf, t, beat, CHORUS[3], CCH[3], False)
        t += bars * 4 * beat


def bg(buf, s, e, style, bpm):
    beat = 60 / bpm
    prog = ['C', 'Am', 'F', 'G']
    seg = np.zeros(int(SR * (e - s)) + SR)
    if style == 'space':
        bar = 8 * beat
        n = int((e - s) / bar) + 1
        for k in range(n):
            ch = prog[k % 4]
            put(seg, pad([mf(x + 12) for x in TRIAD[ch]], bar), k * bar, 0.22)
            for q in range(4):
                note = TRIAD[ch][[0, 2, 1, 2][q]] + 24
                put(seg, bell(mf(note), beat), k * bar + q * 2 * beat, 0.07)
    elif style == 'play':
        bar = 4 * beat
        n = int((e - s) / bar) + 1
        for k in range(n):
            ch = ['C', 'G', 'Am', 'F'][k % 4]
            put(seg, pad([mf(x + 12) for x in TRIAD[ch]], bar), k * bar, 0.08)
            for q in range(8):
                note = TRIAD[ch][[0, 1, 2, 1, 0, 2, 1, 2][q]] + 24
                put(seg, marimba(mf(note), beat / 2), k * bar + q * beat / 2, 0.16)
            for q in range(4):
                put(seg, bass(mf(TRIAD[ch][0] - 12), beat * 0.8), k * bar + q * beat, 0.25)
                if q in (0, 2):
                    put(seg, kick(), k * bar + q * beat, 0.25)
            for q in range(8):
                put(seg, hat(), k * bar + q * beat / 2, 0.4)
    seg = seg[: int(SR * (e - s))]
    fade = int(SR * 1.0)
    if len(seg) > 2 * fade:
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
    put(buf, seg, s, 0.55)


def main():
    cfg = json.load(open(sys.argv[1]))
    dur = cfg['duration']
    buf = np.zeros(int(SR * dur) + SR * 2)
    for sg in cfg['songs']:
        song(buf, sg['start'], cfg['bpm'], sg['plan'])
    for b in cfg['bgm']:
        if b['style'] != 'none':
            bg(buf, b['start'], b['end'], b['style'], cfg['bpm'])
    # silence around Quran verses / hadith
    g = np.ones(len(buf))
    f = int(SR * 0.8)
    for s, e in cfg['mute']:
        i, j = int((s - 0.8) * SR), int((e + 0.8) * SR)
        g[max(0, i):j] = 0
        if i - f > 0:
            g[i - f:i] = np.minimum(g[i - f:i], np.linspace(1, 0, f))
        if j + f < len(g):
            g[j:j + f] = np.minimum(g[j:j + f], np.linspace(0, 1, f))
    buf *= g
    buf = buf[: int(SR * dur)]
    buf *= 0.85 / max(1e-6, np.max(np.abs(buf)))
    pcm = (buf * 32767).astype(np.int16)
    st = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(sys.argv[2], 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())


if __name__ == '__main__':
    main()
