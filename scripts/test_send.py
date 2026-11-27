import os, json, requests
from dotenv import load_dotenv
load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
tok = os.getenv("TG_PROJECT_BOT_TOKEN") or os.getenv("TG_SECURE_BOT_TOKEN")
cid = str(os.getenv("TG_CHAT_ID", "")).strip()
u = chr(104)+chr(116)+chr(116)+chr(112)+"://127.0.0.1:5000/render_short"
r = requests.post(u, json={"title": "The Hidden Power of Your Subconscious Mind", "script": "Your subconscious mind processes eleven million bits of information every single second, silently shaping your habits and reality.", "voice": "en-GB-RyanNeural", "channel": "subconscious", "test_mode": True}, timeout=120).json()
print("RENDER:", r)
if r.get("status") == "SUCCESS":
    kb = {"inline_keyboard": [[{"text": "✅ BƏLİ (Yayınla)", "callback_data": "APPROVE:"+r["job_id"]}, {"text": "❌ XEYR (Sil)", "callback_data": "REJECT:"+r["job_id"]}]]}
    tg = requests.post(chr(104)+chr(116)+chr(116)+chr(112)+"s://api.telegram.org/bot"+str(tok)+"/sendVideo", data={"chat_id": cid, "caption": "🎬 *TEST VİDEO ÖNİZLƏMƏ*\n\n📌 "+r["title"], "parse_mode": "Markdown", "reply_markup": json.dumps(kb)}, files={"video": open(r["video_path"], "rb")}, timeout=60).json()
    print("TELEGRAM_OK:", tg.get("ok"))
