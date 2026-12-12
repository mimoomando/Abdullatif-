"""يبني شريط الأصوات من مقاطع الصوت الاصطناعي لكل سطر.
- كل سطر يبدأ في وقته من timeline.js.
- إن كان أطول من المساحة المتاحة (حتى السطر أو الآية التالية) يُسرَّع قليلاً.
- المقاطع جاهزة من el_synth.py (صوت كل شخصية وطبقته).
- تلاوة القارئ (إن وُجد ملفها في verses.json) توضع في وقت بطاقة الآية.
الاستخدام: python3 voice_track.py cues_dur.json verses.json DURATION raw_dir out.wav [ep_dir]
"""
import json
import subprocess
import sys

import numpy as np

SR = 48000
# clips from el_synth.py already carry each character's voice: only fit the tempo

MAX_TEMPO = 1.45  # only to stay clear of a verse card
SOFT_TEMPO = 1.15  # normal limit; beyond it the next line waits


def load(path, pitch, tempo):
    filt = f"rubberband=pitch={pitch}:tempo={tempo},aresample={SR}"
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-af", filt, "-ac", "1", "-f", "s16le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    cues = json.load(open(sys.argv[1]))
    verses = json.load(open(sys.argv[2]))
    dur = float(sys.argv[3])
    raw_dir, out = sys.argv[4], sys.argv[5]
    # Lines play in order. A line longer than its slot is sped up a little (at most SOFT_TEMPO) and may
    # push the next line slightly later; it never runs into a Quran/hadith card (up to MAX_TEMPO then).
    hard = sorted([v["s"] for v in verses] + [dur])
    buf = np.zeros(int(SR * dur) + SR, np.float32)
    report = []
    order = sorted(cues, key=lambda c: c["s"])
    prev_end = 0.0
    for k, c in enumerate(order):
        start = max(c["s"] + 0.1, prev_end + 0.15)
        nxt = order[k + 1]["s"] + 0.1 if k + 1 < len(order) else dur
        wall = min(h for h in hard if h > c["s"] + 0.01) - 0.2
        tempo = min(SOFT_TEMPO, max(1.0, c["dur"] / max(0.5, nxt - start - 0.15)))
        if start + c["dur"] / tempo > wall:
            tempo = min(MAX_TEMPO, max(tempo, c["dur"] / max(0.5, wall - start)))
        if start + c["dur"] / tempo > wall + 0.05:
            report.append((c["i"], round(start + c["dur"] / tempo - wall, 1)))
        if start - c["s"] > 0.6:
            report.append((c["i"], "late", round(start - c["s"], 1)))
        x = load(f"{raw_dir}/raw_{c['i']:03d}.wav", 1.0, tempo)  # "kids" lines are already mixed by el_synth.py
        i = int(start * SR)
        buf[i:i + len(x)] += x[: len(buf) - i]
        prev_end = start + len(x) / SR
    ep_dir = sys.argv[6] if len(sys.argv) > 6 else "."
    for v in verses:
        if v.get("audio"):
            x = load(f"{ep_dir}/{v['audio']}", 1.0, 1.0)
            i = int((v["s"] + 0.5) * SR)
            buf[i:i + len(x)] += x[: len(buf) - i]
    buf = buf[: int(SR * dur)]
    buf *= 0.9 / max(1e-6, np.max(np.abs(buf)))
    pcm = (buf * 32767).astype(np.int16)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", out],
        input=pcm.tobytes(), check=True,
    )
    print("lines still overlapping the next one (index, seconds):", report)


if __name__ == "__main__":
    main()
