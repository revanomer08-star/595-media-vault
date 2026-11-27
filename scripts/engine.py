import os
import sys
import json
import time
import math
import random
import asyncio
import requests
import subprocess
from dotenv import load_dotenv
import edge_tts

sys.path.insert(0, os.path.expanduser("~/595_media_engine/scripts"))
from trend_hunter import get_viral_brief
from quality_gate import verify_video

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

BASE_DIR = os.path.expanduser("~/595_media_engine")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

BRAND_PROFILES = {
    "subconscious_matrix": {
        "voice": "en-GB-RyanNeural",
        "rate": "+4%",
        "pitch": "-4Hz",
        "keywords": ["dark psychology", "shadow silhouette", "mind brain", "chess strategy", "eye pupil"],
        "cta": "Comment MATRIX for the full 72-page blueprint."
    },
    "whale_wallet_tracker": {
        "voice": "en-US-ChristopherNeural",
        "rate": "+6%",
        "pitch": "-2Hz",
        "keywords": ["stock market chart", "crypto trading", "data matrix", "wall street", "blockchain network"],
        "cta": "Comment WALLET to track live institutional flows."
    },
    "the_quantum_archive": {
        "voice": "en-GB-RyanNeural",
        "rate": "+2%",
        "pitch": "-6Hz",
        "keywords": ["black hole space", "galaxy nebula", "quantum physics", "cosmos stars", "deep universe"],
        "cta": "Comment ARCHIVE to unlock the classified dossier."
    }
}

def generate_script_lines(brand: str, topic: str) -> list[str]:
    cta = BRAND_PROFILES[brand]["cta"]
    return [
        f"Stop scrolling. Look closely at {topic[:65]}.",
        "Most people miss the hidden pattern happening right beneath the surface.",
        "Within the first four seconds, your brain already locks onto the trap.",
        "Top one percent operators use this exact leverage while everyone else reacts.",
        "Watch how the momentum shifts when zero emotion enters the equation.",
        "This is not coincidence. It is a repeatable system engineered for control.",
        "Save this transmission before the algorithm buries it forever.",
        cta
    ]

async def synthesize_tts(text: str, voice: str, rate: str, pitch: str, out_mp3: str):
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(out_mp3)

def fetch_pexels_clips(query: str, count: int, out_dir: str) -> list[str]:
    key = os.getenv("PEXELS_API_KEY", "").strip()
    if not key:
        return []
    clips = []
    try:
        r = requests.get(
            "https://pexels.com",
            headers={"Authorization": key},
            params={"query": query, "per_page": count, "orientation": "portrait"},
            timeout=12
        )
        if r.status_code == 200:
            for idx, v in enumerate(r.json().get("videos", [])):
                files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4"]
                if not files:
                    continue
                files.sort(key=lambda x: abs((x.get("width") or 720) - 720))
                url = files[0].get("link")
                dest = os.path.join(out_dir, f"pexels_{idx}_{random.randint(1000,9999)}.mp4")
                vr = requests.get(url, timeout=20)
                if vr.status_code == 200 and len(vr.content) > 50000:
                    with open(dest, "wb") as f:
                        f.write(vr.content)
                    clips.append(dest)
    except Exception:
        pass
    return clips

def fetch_nasa_clips(query: str, count: int, out_dir: str) -> list[str]:
    clips = []
    try:
        r = requests.get(
            "https://nasa.gov",
            params={"q": query, "media_type": "video"},
            timeout=12
        )
        if r.status_code == 200:
            items = r.json().get("collection", {}).get("items", [])[:count]
            for idx, it in enumerate(items):
                href = it.get("href")
                if not href:
                    continue
                mr = requests.get(href, timeout=10)
                if mr.status_code == 200:
                    mp4s = [u for u in mr.json() if u.endswith(".mp4") and "mobile" in u] or [u for u in mr.json() if u.endswith(".mp4")]
                    if mp4s:
                        dest = os.path.join(out_dir, f"nasa_{idx}_{random.randint(1000,9999)}.mp4")
                        vr = requests.get(mp4s[0], timeout=20)
                        if vr.status_code == 200 and len(vr.content) > 50000:
                            with open(dest, "wb") as f:
                                f.write(vr.content)
                            clips.append(dest)
    except Exception:
        pass
    return clips

def synthesize_motion_clip(idx: int, brand: str, out_dir: str, dur: float = 1.7) -> str:
    dest = os.path.join(out_dir, f"synth_motion_{idx:02d}_{random.randint(1000,9999)}.mp4")
    freq1 = 2 + (idx % 5)
    freq2 = 3 + ((idx * 2) % 7)
    hue_shift = (idx * 25) % 360
    if brand == "whale_wallet_tracker":
        vf = f"geq=r='128+127*sin(X/{18+idx}+T*{freq1})':g='128+127*cos(Y/{22+idx}-T*{freq2})':b='40',hue=h={hue_shift},scale=1080:1920,format=yuv420p"
    elif brand == "the_quantum_archive":
        vf = f"geq=r='30':g='100+100*sin(hypot(X-540,Y-960)/{20+idx}-T*{freq1})':b='140+115*cos(X/{25+idx}+T*{freq2})',scale=1080:1920,format=yuv420p"
    else:
        vf = f"geq=r='120+110*sin(X/{20+idx}-T*{freq1})':g='20':b='120+110*cos(Y/{20+idx}+T*{freq2})',scale=1080:1920,format=yuv420p"
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"nullsrc=s=540x960:d={dur}:r=30",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        dest, "-loglevel", "error"
    ]
    subprocess.run(cmd, check=True)
    return dest

def build_video(brand: str = "subconscious_matrix") -> dict:
    run_id = f"{brand}_{int(time.time())}"
    work_dir = os.path.join(TEMP_DIR, run_id)
    os.makedirs(work_dir, exist_ok=True)

    brief = get_viral_brief(brand)
    topic = brief["selected_viral_topic"]
    print(f"🎬 [{brand.upper()}] Üretim Başladı | Konu: {topic}")

    lines = generate_script_lines(brand, topic)
    full_narration = " ".join(lines)
    profile = BRAND_PROFILES[brand]

    tts_mp3 = os.path.join(work_dir, "narration.mp3")
    asyncio.run(synthesize_tts(full_narration, profile["voice"], profile["rate"], profile["pitch"], tts_mp3))

    # Ses süresini ölç ve en az 36.5 sn olacak şekilde ayarla
    import re as _re
    probe = subprocess.run(["ffmpeg", "-i", tts_mp3], capture_output=True, text=True)
    _m = _re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", probe.stderr)
    narration_dur = (int(_m.group(1))*3600 + int(_m.group(2))*60 + float(_m.group(3))) if _m else 36.0
    target_dur = max(36.8, narration_dur + 1.2)
    num_clips = 24
    clip_dur = round(target_dur / num_clips, 3)

    raw_clips = []
    for kw in profile["keywords"]:
        if len(raw_clips) >= 8:
            break
        raw_clips.extend(fetch_pexels_clips(kw, 4, work_dir))
    if brand == "the_quantum_archive" and len(raw_clips) < 6:
        raw_clips.extend(fetch_nasa_clips("black hole", 4, work_dir))

    # 24 benzersiz hareketli klip tamamla
    norm_clips = []
    for i in range(num_clips):
        norm_path = os.path.join(work_dir, f"norm_{i:02d}.mp4")
        if raw_clips:
            src = raw_clips[i % len(raw_clips)]
            ss_offset = (i // max(1, len(raw_clips))) * 1.5
            cmd = [
                "ffmpeg", "-y", "-ss", str(ss_offset), "-stream_loop", "-1", "-i", src,
                "-t", str(clip_dur),
                "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p",
                "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
                norm_path, "-loglevel", "error"
            ]
            res = subprocess.run(cmd)
            if res.returncode == 0 and os.path.exists(norm_path):
                norm_clips.append(norm_path)
                continue
        norm_clips.append(synthesize_motion_clip(i, brand, work_dir, dur=clip_dur))

    concat_txt = os.path.join(work_dir, "concat.txt")
    with open(concat_txt, "w") as f:
        for cp in norm_clips:
            f.write(f"file '{cp}'\n")

    concat_video = os.path.join(work_dir, "concat_visual.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        concat_video, "-loglevel", "error"
    ], check=True)

    ambient_wav = os.path.join(ASSETS_DIR, "sfx", "ambient_432hz.wav")
    final_mp4 = os.path.join(TEMP_DIR, f"FINAL_{run_id}.mp4")

    # Ses miksajı (Seslendirme + 432Hz Ambiyans) ve Video birleştirme
    subprocess.run([
        "ffmpeg", "-y",
        "-i", concat_video,
        "-i", tts_mp3,
        "-i", ambient_wav,
        "-filter_complex", "[1:a]apad[voice];[2:a]volume=0.35[amb];[voice][amb]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-t", f"{target_dur:.2f}",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        final_mp4, "-loglevel", "error"
    ], check=True)

    gate_res = verify_video(final_mp4, norm_clips, brand)
    print(f"🛡️ [QUALITY GATE SONUCU]: {json.dumps(gate_res, ensure_ascii=False)}")
    return {"video_path": final_mp4, "gate": gate_res, "topic": topic}

if __name__ == "__main__":
    target_brand = sys.argv[1] if len(sys.argv) > 1 else "subconscious_matrix"
    build_video(target_brand)
