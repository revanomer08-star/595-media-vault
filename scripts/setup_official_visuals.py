import os, re, uuid, random, requests
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

# 1. Yasaklı Wikimedia denemesini temizle, resmi 3 katmanlı motoru (Pexels -> Pixabay -> Pollinations 80KB+) kur
preview_path = os.path.join(BASE_DIR, "scripts", "direct_preview_gen.py")
if os.path.exists(preview_path):
    ptxt = open(preview_path, "r", encoding="utf-8").read()
    s = ptxt.index("def get_real_visual(q, wdir):")
    e = ptxt.index("def make_ass(")
    official_fn = '''def get_real_visual(q, wdir):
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

'''
    open(preview_path, "w", encoding="utf-8").write(ptxt[:s] + official_fn + ptxt[e:])

# 2. Pollinations AI 80KB+ gerçek HD görsel indirme doğrulama testi
test_img = os.path.join(BASE_DIR, "temp", "test_pollinations_80kb.jpg")
seed = random.randint(10000, 999999)
pu = "https://image.pollinations." + f"ai/prompt/cinematic%20dark%20psychology%20vertical%209%3A16%20hd?width=1080&height=1920&seed={seed}&nologo=true"
r = requests.get(pu, timeout=45)
open(test_img, "wb").write(r.content)
sz = os.path.getsize(test_img)
print(f"✅ WIKIMEDIA TEMİZLENDİ | RESMİ 3 KATMANLI MOTOR TESTİ: HTTP {r.status_code} | BOYUT: {round(sz/1024, 1)} KB (>80 KB: {sz >= 81920})")
