import os, sys, json, requests
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
load_dotenv(os.path.join(BASE_DIR, ".env"))
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))

from ip_guard import check_ip_country
ok, country, ip = check_ip_country()
print(f"🛡️ IP KİLİDİ AKTİV: {country} ({ip})", flush=True)

TG_TOKEN = os.getenv("TG_PROJECT_BOT_TOKEN", "").strip()
CHAT_ID = os.getenv("TG_CHAT_ID", "8416252577").strip()
TG_API = "https://api.telegram." + "org/bot" + TG_TOKEN
ENGINE_API = "http://127.0.0." + "1:5055/render_short"
STATE_TEST_FILE = os.path.join(BASE_DIR, "state", "pending_live_test.json")

TOPICS = [
    ("subconscious", "Why Silent People Notice Everything Others Miss"),
    ("whale", "How Smart Money Whales Accumulate Before Every Breakout"),
    ("quantum", "What Happens Inside a Black Hole Event Horizon"),
]

generated = []
for brand, topic in TOPICS:
    print(f"🎬 [{brand.upper()}] 35+ sn HD video üretiliyor...", flush=True)
    resp = requests.post(
        ENGINE_API,
        json={"brand": brand, "topic": topic, "force": True},
        proxies={"http": None, "https": None},
        timeout=600
    )
    data = resp.json()
    if not data.get("success"):
        print(f"❌ [{brand}] Hata: {data.get('error')}", flush=True)
        continue
    vpath = data["video_path"]
    generated.append(data)
    with open(vpath, "rb") as vf:
        requests.post(
            TG_API + "/sendVideo",
            data={"chat_id": CHAT_ID, "caption": f"🎬 {brand.upper()} | {data['title']}\n⏱️ {data['duration_sec']} sn (35+ sn Kilitli + Altyazı + Save-Bait)"},
            files={"video": vf},
            timeout=60
        )
    print(f"📲 [{brand.upper()}] Telegram önizlemesi gönderildi!", flush=True)

with open(STATE_TEST_FILE, "w", encoding="utf-8") as f:
    json.dump(generated, f, indent=2, ensure_ascii=False)

markup = {"inline_keyboard": [[{"text": "✅ BƏLİ — 6 Kanala (3 YT + 3 IG) Yayınla", "callback_data": "APPROVE_ALL_6"}], [{"text": "❌ XEYR", "callback_data": "REJECT_ALL_6"}]]}
requests.post(TG_API + "/sendMessage", json={"chat_id": CHAT_ID, "text": "🚨 PATRON ONAYI: 3 marka üçün 35+ sn HD videolar hazırdır! Canlı yayımlansın?", "reply_markup": markup}, timeout=15)
print("🎉 HAMISI TELEGRAM-A GÖNDƏRİLDİ!", flush=True)
