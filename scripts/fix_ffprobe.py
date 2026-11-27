import os, re

qg_path = os.path.expanduser("~/595_media_engine/scripts/quality_gate.py")
with open(qg_path, "r") as f:
    qg = f.read()

old_func = '''def get_video_info(video_path: str) -> dict:
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", video_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return {}
    return json.loads(res.stdout)'''

new_func = '''def get_video_info(video_path: str) -> dict:
    res = subprocess.run(["ffmpeg", "-i", video_path], capture_output=True, text=True)
    err = res.stderr
    dur_m = re.search(r"Duration:\\s*(\\d+):(\\d+):([\\d.]+)", err)
    duration = 0.0
    if dur_m:
        duration = int(dur_m.group(1))*3600 + int(dur_m.group(2))*60 + float(dur_m.group(3))
    res_m = re.search(r"Video:.*?(\\d{3,4})x(\\d{3,4})", err)
    streams = []
    if res_m:
        streams.append({"codec_type": "video", "width": int(res_m.group(1)), "height": int(res_m.group(2))})
    if "Audio:" in err:
        streams.append({"codec_type": "audio"})
    return {"format": {"duration": str(duration)}, "streams": streams}'''

assert old_func in qg, "old_func bulunamadi"
with open(qg_path, "w") as f:
    f.write(qg.replace(old_func, new_func))

eng_path = os.path.expanduser("~/595_media_engine/scripts/engine.py")
with open(eng_path, "r") as f:
    eng = f.read()

old_probe = '''    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", tts_mp3],
        capture_output=True, text=True
    )
    narration_dur = float(probe.stdout.strip() or 36.0)'''

new_probe = '''    import re as _re
    probe = subprocess.run(["ffmpeg", "-i", tts_mp3], capture_output=True, text=True)
    _m = _re.search(r"Duration:\\s*(\\d+):(\\d+):([\\d.]+)", probe.stderr)
    narration_dur = (int(_m.group(1))*3600 + int(_m.group(2))*60 + float(_m.group(3))) if _m else 36.0'''

assert old_probe in eng, "old_probe bulunamadi"
with open(eng_path, "w") as f:
    f.write(eng.replace(old_probe, new_probe))
print("✅ ffprobe bağımlılığı tamamen kaldırıldı!")
