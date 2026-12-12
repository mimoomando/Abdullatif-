"""يكتب ep/cue_len.js من out/el/cues_dur.json: طول كل تسجيل حقيقي (ثوانٍ) لجمل ركن التفسير،
فتُحسب أوقات الحوار في timeline.js من الأصوات الفعلية بدل التقدير.
الاستخدام: python3 cue_len.py ep01"""
import json
import sys

ep = sys.argv[1]
cues = json.load(open(f"{ep}/out/el/cues_dur.json"))
m = {f"{c['who']}|{c['text']}": round(c["dur"] + 0.15, 2) for c in cues}
open(f"{ep}/cue_len.js", "w").write("// مولَّد تلقائياً بواسطة cue_len.py — لا تعدّله يدوياً\nconst CUELEN = " +
                                    json.dumps(m, ensure_ascii=False, indent=0) + ";\n")
print(len(m), "lengths")
