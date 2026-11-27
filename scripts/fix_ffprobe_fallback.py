import os

p = os.path.expanduser("~/595_media_engine/scripts/quality_gate.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index("def get_ffprobe_info(")
e = txt.index("def verify_motion_between_frames(")

clean_probe = '''def get_ffprobe_info(video_path: str) -> tuple[float, str]:
    p = subprocess.run(["ffmpeg", "-i", video_path], stderr=subprocess.PIPE, text=True).stderr
    dm = re.search(r"Duration:\\s*(\\d+):(\\d+):(\\d+\\.\\d+)", p)
    dur = int(dm.group(1)) * 3600 + int(dm.group(2)) * 60 + float(dm.group(3)) if dm else 0.0
    rm = re.search(r"(\\d{3,4}x\\d{3,4})", p)
    res_str = rm.group(1) if rm else ""
    return dur, res_str


'''

open(p, "w", encoding="utf-8").write(txt[:s] + clean_probe + txt[e:])
print("✅ QUALITY_GATE FFMPEG PROBE FIX OK!")
