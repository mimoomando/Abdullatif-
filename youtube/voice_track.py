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
PITCH = {"narrator": 1.0, "nuri": 1.0, "mohammed": 1.0, "mona": 1.0}
MAX_TEMPO = 1.45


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
    starts = sorted([c["s"] for c in cues] + [v["s"] for v in verses] + [dur])
    buf = np.zeros(int(SR * dur) + SR, np.float32)
    report = []
    for c in cues:
        nxt = min(s for s in starts if s > c["s"] + 0.01)
        room = nxt - c["s"] - 0.2
        tempo = min(MAX_TEMPO, max(1.0, c["dur"] / room))
        if c["dur"] / tempo > room + 0.05:
            report.append((c["i"], round(c["dur"] / tempo - room, 1)))
        who = ["narrator"]  # "kids" lines are already mixed by el_synth.py
        src = f"{raw_dir}/raw_{c['i']:03d}.wav"
        for w in who:
            x = load(src, PITCH[w], tempo) * (0.75 if len(who) > 1 else 1.0)
            i = int((c["s"] + 0.1) * SR)
            buf[i:i + len(x)] += x[: len(buf) - i]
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
