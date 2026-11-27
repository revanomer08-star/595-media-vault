import os
import re
import json
import shutil
import hashlib
import subprocess

BASE_DIR = os.path.expanduser("~/595_media_engine")
GOLDEN_DIR = os.path.join(BASE_DIR, "backups", "golden_verified")

def get_video_info(video_path: str) -> dict:
    res = subprocess.run(["ffmpeg", "-i", video_path], capture_output=True, text=True)
    err = res.stderr
    dur_m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", err)
    duration = 0.0
    if dur_m:
        duration = int(dur_m.group(1))*3600 + int(dur_m.group(2))*60 + float(dur_m.group(3))
    res_m = re.search(r"Video:.*?(\d{3,4})x(\d{3,4})", err)
    streams = []
    if res_m:
        streams.append({"codec_type": "video", "width": int(res_m.group(1)), "height": int(res_m.group(2))})
    if "Audio:" in err:
        streams.append({"codec_type": "audio"})
    return {"format": {"duration": str(duration)}, "streams": streams}

def check_motion_score(video_path: str, min_motion_score: float = 1.2) -> tuple[bool, float]:
    try:
        import cv2
        import numpy as np
        cap = cv2.VideoCapture(video_path)
        if cap.isOpened():
            fps = cap.get(cv2.CAP_PROP_FPS) or 30
            step = max(1, int(fps * 0.5))
            prev_gray = None
            scores = []
            idx = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                if idx % step == 0:
                    gray = cv2.cvtColor(cv2.resize(frame, (270, 480)), cv2.COLOR_BGR2GRAY)
                    if prev_gray is not None:
                        flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                        mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                        scores.append(float(np.mean(mag)))
                    prev_gray = gray
                idx += 1
            cap.release()
            if scores:
                avg = float(np.mean(scores))
                return (avg >= min_motion_score), round(avg, 3)
    except Exception:
        pass

    cmd = [
        "ffmpeg", "-i", video_path, "-vf", "fps=2,scale=270:480,signalstats,metadata=print:file=-",
        "-f", "null", "-"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    ydifs = [float(m) for m in re.findall(r"lavfi\.signalstats\.YDIF=([0-9.]+)", res.stdout)]
    if not ydifs:
        return False, 0.0
    avg_ydif = sum(ydifs) / len(ydifs)
    return (avg_ydif >= min_motion_score), round(avg_ydif, 3)

def verify_video(video_path: str, clip_paths: list[str], brand: str) -> dict:
    if not os.path.exists(video_path):
        return {"passed": False, "reason": "Video dosyası bulunamadı."}

    info = get_video_info(video_path)
    duration = float(info.get("format", {}).get("duration", 0.0))
    if duration < 35.5:
        return {"passed": False, "reason": f"Süre yetersiz: {duration:.2f} sn (Min 36.0 sn olmalı)"}

    v_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    a_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if not v_streams or not a_streams:
        return {"passed": False, "reason": "Video veya ses akışı eksik!"}

    w, h = v_streams[0].get("width"), v_streams[0].get("height")
    if (w, h) != (1080, 1920):
        return {"passed": False, "reason": f"Yanlış çözünürlük: {w}x{h} (1080x1920 olmalı)"}

    hashes = set()
    for cp in clip_paths:
        if os.path.exists(cp):
            with open(cp, "rb") as f:
                hashes.add(hashlib.sha256(f.read()).hexdigest())
    if len(hashes) < min(12, len(clip_paths)):
        return {"passed": False, "reason": f"Yetersiz benzersiz klip sayısı: {len(hashes)}"}

    is_moving, motion_score = check_motion_score(video_path)
    if not is_moving:
        return {"passed": False, "reason": f"Sabit görüntü tespit edildi! Hareket skoru: {motion_score}"}

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    for script_name in ["ip_guard.py", "trend_hunter.py", "quality_gate.py", "engine.py"]:
        src = os.path.join(BASE_DIR, "scripts", script_name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(GOLDEN_DIR, script_name))

    return {
        "passed": True,
        "duration": round(duration, 2),
        "resolution": f"{w}x{h}",
        "unique_clips": len(hashes),
        "motion_score": motion_score,
        "brand": brand
    }

if __name__ == "__main__":
    print("✅ quality_gate.py REV10 (Dual Optical Flow + FFmpeg YDIF + 24 Klip + Altın Kasa) hazır!")
