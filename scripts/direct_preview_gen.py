import os, sys, re, json, time, uuid, random, shutil, asyncio, subprocess, requests, edge_tts
BASE_DIR = os.path.expanduser("~/595_media_engine")
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))
from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, ".env"))

from ip_guard import check_ip_country
ok, country, ip = check_ip_country()
print(f"🛡️ IP KİLİDİ AKTİV: {country} ({ip}) — Bütün endirmələr bu təhlükəsiz xəttlə gedəcək!", flush=True)

TG_TOKEN = os.getenv("TG_PROJECT_BOT_TOKEN", "").strip()
CHAT_ID = os.getenv("TG_CHAT_ID", "8416252577").strip()
TG_API = "https://api.telegram." + "org/bot" + TG_TOKEN
PEXELS_KEY = os.getenv("PEXELS_API_KEY", "").strip()
PIXABAY_KEY = os.getenv("PIXABAY_API_KEY", "").strip()
TEMP_DIR = os.path.join(BASE_DIR, "temp")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
STATE_TEST_FILE = os.path.join(BASE_DIR, "state", "pending_live_test.json")
os.makedirs(TEMP_DIR, exist_ok=True); os.makedirs(ASSETS_DIR, exist_ok=True)

BRAND_VOICES = {
    "subconscious": ("en-US-ChristopherNeural", "-4%"),
    "whale": ("en-US-GuyNeural", "+2%"),
    "quantum": ("en-US-EricNeural", "-2%"),
}
BRAND_SAVE = {
    "subconscious": "SAVE THIS: 3 Dark Psychology Triggers You Must Recognize",
    "whale": "SAVE THIS: Smart Money On-Chain Checklist Before Every Move",
    "quantum": "SAVE THIS: Quantum & Cosmic Reality Laws Most People Miss",
}

def get_dur(p):
    res = subprocess.run(["ffmpeg", "-i", p], stderr=subprocess.PIPE, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", res.stderr)
    return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))

def dl_ok(url, dst, hdr=None, min_b=81920):
    try:
        r = requests.get(url, headers=hdr or {}, stream=True, timeout=12)
        if r.status_code != 200: return False
        with open(dst, "wb") as f:
            for ch in r.iter_content(16384):
                if ch: f.write(ch)
        if os.path.getsize(dst) < min_b:
            os.remove(dst); return False
        return True
    except Exception:
        if os.path.exists(dst): os.remove(dst)
        return False

def get_real_visual(q, wdir):
    # Katman 1: Pexels HD Video API
    if PEXELS_KEY and "BURAYA" not in PEXELS_KEY:
        try:
            u = "https://api.pexels." + f"com/videos/search?query={requests.utils.quote(q)}&orientation=portrait&size=medium&per_page=8"
            r = requests.get(u, headers={"Authorization": PEXELS_KEY}, timeout=12)
            for v in r.json().get("videos", []):
                for vf in v.get("video_files", []):
                    if vf.get("file_type") == "video/mp4" and vf.get("height", 0) >= 1080:
                        d = os.path.join(wdir, f"px_{uuid.uuid4().hex[:5]}.mp4")
                        if dl_ok(vf["link"], d, min_b=150000):
                            print(f"   ✅ [Katman 1 - Pexels HD Video] İndirildi: {os.path.basename(d)}")
                            return d
        except Exception:
            pass

    # Katman 2: Pixabay HD Foto API
    if PIXABAY_KEY and "BURAYA" not in PIXABAY_KEY:
        try:
            u = "https://pixabay." + f"com/api/?key={PIXABAY_KEY}&q={requests.utils.quote(q)}&orientation=vertical&image_type=photo&per_page=8"
            r = requests.get(u, timeout=12)
            for h in r.json().get("hits", []):
                if h.get("largeImageURL"):
                    d = os.path.join(wdir, f"pb_{uuid.uuid4().hex[:5]}.jpg")
                    if dl_ok(h["largeImageURL"], d, min_b=81920):
                        print(f"   ✅ [Katman 2 - Pixabay HD Foto] İndirildi: {os.path.basename(d)}")
                        return d
        except Exception:
            pass

    # Katman 3: Pollinations AI (80 KB+ doğrulamalı)
    for attempt in range(4):
        seed = random.randint(10000, 999999)
        prompt = f"cinematic moody vertical 9:16 ultra hd {q}, dramatic lighting, no text"
        pu = "https://image.pollinations." + f"ai/prompt/{requests.utils.quote(prompt)}?width=1080&height=1920&seed={seed}&nologo=true"
        d = os.path.join(wdir, f"pl_{uuid.uuid4().hex[:5]}.jpg")
        if dl_ok(pu, d, min_b=81920):
            print(f"   ✅ [Katman 3 - Pollinations AI 80KB+] İndirildi: {os.path.basename(d)}")
            return d

    raise RuntimeError(f"Resmi 3 katmanlı görsel motorundan 80KB+ HD görsel alınamadı: {q}")

def make_ass(words, dur, brand, ass_p):
    hdr = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Kara,Arial,62,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,360,1\nStyle: SaveCard,Arial,42,&H0000FFFF,&H00FFFFFF,&H00000000,&HC0101010,-1,0,0,0,100,100,0,0,3,3,0,8,50,50,180,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ts = lambda s: f"{int(s//3600)}:{int((s%3600)//60):02d}:{s%60:05.2f}"
    evs, chunks = [], [words[i:i+3] for i in range(0, len(words), 3)]
    step = dur / max(1, len(chunks))
    for idx, ch in enumerate(chunks):
        t0, t1 = idx*step, min(dur, (idx+1)*step)
        ss = (t1 - t0) / len(ch)
        for wi in range(len(ch)):
            st = [r"{\c&H0000FFFF&\b1}" + re.sub(r"[^\w\s'.,!?-]", "", w).upper() + r"{\c&H00FFFFFF&}" if j==wi else re.sub(r"[^\w\s'.,!?-]", "", w).upper() for j, w in enumerate(ch)]
            evs.append(f"Dialogue: 0,{ts(t0+wi*ss)},{ts(t0+(wi+1)*ss)},Kara,,0,0,0,,{' '.join(st)}")
    evs.append(f"Dialogue: 1,{ts(max(0.0, dur-4.0))},{ts(dur)},SaveCard,,0,0,0,,📌 {BRAND_SAVE[brand]}")
    open(ass_p, "w", encoding="utf-8").write(hdr + "\n".join(evs) + "\n")

TOPICS = [
    ("subconscious", "Why Silent People Notice Everything Others Miss", "dark shadow"),
    ("whale", "How Smart Money Whales Accumulate Before Every Breakout", "bitcoin crypto"),
    ("quantum", "What Happens Inside a Black Hole Event Horizon", "galaxy space"),
]

generated = []
for brand, topic, vis_q in TOPICS:
    print(f"\n🎬 [{brand.upper()}] Başladı: {topic}", flush=True)
    title = f"The Hidden Truth About {topic}"
    script = (
        f"Have you ever wondered what really happens behind the scenes of {topic}? "
        "Most people scroll past the surface without noticing the hidden pattern controlling every outcome. "
        "First, observe how small signals compound silently before anyone reacts. "
        "Second, notice why crowd emotion always peaks at the exact wrong moment. "
        "Third, when you apply disciplined pattern recognition, you stop reacting and start anticipating. "
        "Save this breakdown right now so you never miss these critical signals again, and follow for the next deep dive."
    )
    wdir = os.path.join(TEMP_DIR, f"dir_{brand}_{int(time.time())}")
    os.makedirs(wdir, exist_ok=True)
    voice, rate = BRAND_VOICES[brand]
    raw_mp3 = os.path.join(wdir, "raw.mp3")
    asyncio.run(edge_tts.Communicate(script, voice=voice, rate=rate).save(raw_mp3))
    dur = get_dur(raw_mp3)
    lock_mp3 = os.path.join(wdir, "lock.mp3")
    if dur < 35.5:
        tempo = max(0.78, round(dur / 36.5, 3))
        subprocess.run(["ffmpeg", "-y", "-i", raw_mp3, "-filter:a", f"atempo={tempo},apad=pad_dur=2", "-t", "36.5", lock_mp3], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dur = 36.5
    else:
        shutil.copy2(raw_mp3, lock_mp3)
    print(f"   🎙️ Səs hazır ({dur} sn)", flush=True)

    clips = []
    for i in range(3):
        print(f"   🖼️ Real HD vizual {i+1}/3 endirilir...", flush=True)
        asset = get_real_visual(f"{vis_q} {i+1}", wdir)
        c_mp4 = os.path.join(wdir, f"c_{i}.mp4")
        sd = dur / 3.0
        inp = ["-stream_loop", "-1", "-i", asset] if asset.endswith(".mp4") else ["-loop", "1", "-i", asset]
        subprocess.run(["ffmpeg", "-y"] + inp + ["-t", str(sd), "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-an", c_mp4], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clips.append(c_mp4)

    ctxt = os.path.join(wdir, "c.txt")
    open(ctxt, "w").write("\n".join([f"file '{c}'" for c in clips]))
    m_mp4 = os.path.join(wdir, "m.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", ctxt, "-c", "copy", m_mp4], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ass_p = os.path.join(wdir, "s.ass")
    make_ass(script.split(), dur, brand, ass_p)
    fname = f"{brand}_live_{int(time.time())}.mp4"
    out_p = os.path.join(ASSETS_DIR, fname)
    subprocess.run(["ffmpeg", "-y", "-i", m_mp4, "-i", lock_mp3, "-vf", "ass=" + ass_p, "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out_p], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(wdir, ignore_errors=True)
    print(f"   ✅ VİDEO HAZIR ({dur} sn): {fname}", flush=True)

    generated.append({"brand": brand, "title": title, "duration_sec": dur, "video_path": out_p, "filename": fname})
    with open(out_p, "rb") as vf:
        requests.post(TG_API + "/sendVideo", data={"chat_id": CHAT_ID, "caption": f"🎬 {brand.upper()} | {title}\n⏱️ {dur} sn (35+ sn Kilitli + Altyazı + Save-Bait)"}, files={"video": vf}, timeout=60)
    print(f"   📲 Telegram-a göndərildi!", flush=True)

json.dump(generated, open(STATE_TEST_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
markup = {"inline_keyboard": [[{"text": "✅ BƏLİ — 3 YouTube Kanalına Yayınla", "callback_data": "APPROVE_ALL_6"}], [{"text": "❌ XEYR", "callback_data": "REJECT_ALL_6"}]]}
requests.post(TG_API + "/sendMessage", json={"chat_id": CHAT_ID, "text": "🚨 PATRON ONAYI: 3 marka üçün 35+ sn HD videolar hazırdır! Canlı yayımlansın?", "reply_markup": markup}, timeout=15)
print("\n🎉 HAMISI BİTDİ! İndi Telegram-da '✅ BƏLİ' düyməsinə bas!", flush=True)
