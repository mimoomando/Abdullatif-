"""يولّد أصوات الشخصيات من ElevenLabs (الخطة المجانية: الأصوات الأساسية فقط)
ثم يرفع طبقتها لتصبح أصوات أطفال كرتونية.
- منى: Laura، محمد: Will، نوري: Charlie، الراوي: George.
- «منى ومحمد» معاً = الصوتان ممزوجان.
- لا يُستعمل أبداً لتلاوة الآيات أو الأحاديث.
المفتاح يضيفه وسيط الشبكة؛ لا يوجد في الكود.
الاستخدام: python3 el_synth.py speech.json out_dir
يتخطّى المقاطع الموجودة (لتوفير الرصيد).
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

API = "https://api.elevenlabs.io/v1/text-to-speech/{}?output_format=mp3_44100_128"
VOICE = {  # voice id, pitch factor (formants shifted = cartoon child), speed (<1 = slower)
    "mona": ("FGY2WhTYpPnrIDTdsKH5", 1.30, 0.85),
    "mohammed": ("bIHbv24MWmeRgasZH58o", 1.45, 1.0),
    "nuri": ("IKne3meq5aSn9XLyUdCD", 1.35, 1.0),
    "narrator": ("JBFqnCBsd6RMkjVDRZzb", 1.0, 1.0),
}
TAG = {"wow": "[excited] ", "ouch": "", "cough": "[coughs] "}
SR = 48000


def tts(voice_id, text, path):
    body = json.dumps({"text": text, "model_id": "eleven_v3"}).encode()
    req = urllib.request.Request(API.format(voice_id), body, {
        "Content-Type": "application/json", "xi-api-key": os.environ.get("XI_API_KEY", "proxy-injected")})
    for k in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                open(path, "wb").write(r.read())
            return
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code in (401, 402, 403):
                sys.exit(f"ElevenLabs refused ({e.code}): {msg}")
            print("retry", e.code, msg)
        except Exception as e:  # network
            print("retry", e)
        time.sleep(3 * (k + 1))
    sys.exit("failed: " + text)


def kid(src, pitch, speed, dst):
    af = f"rubberband=pitch={pitch}:tempo={speed}:formant=shifted," if (pitch, speed) != (1.0, 1.0) else ""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af + f"aresample={SR}", "-ac", "1", dst], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)


def main():
    cues = json.load(open(sys.argv[1]))["cues"]
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for i, c in enumerate(cues):
        c["i"] = i
        dst = f"{out}/raw_{i:03d}.wav"
        if not os.path.exists(dst):
            text = TAG.get(c.get("expr"), "") + c["text"]
            who = ["mona", "mohammed"] if c["who"] == "kids" else [c["who"]]
            parts = []
            for w in who:
                mp3 = f"{out}/el_{i:03d}_{w}.mp3"
                if not os.path.exists(mp3):
                    tts(VOICE[w][0], text, mp3)
                part = f"{out}/k_{i:03d}_{w}.wav"
                kid(mp3, VOICE[w][1], VOICE[w][2], part)
                parts.append(part)
            if len(parts) == 1:
                os.replace(parts[0], dst)
            else:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", parts[0], "-i", parts[1], "-filter_complex",
                                "amix=inputs=2:duration=longest:normalize=0,volume=0.75", dst], check=True)
                for p in parts:
                    os.remove(p)
            print(i, c["who"], round(dur(dst), 1), "/", c["e"] - c["s"], flush=True)
        c["dur"] = dur(dst)
    json.dump(cues, open(f"{out}/cues_dur.json", "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
