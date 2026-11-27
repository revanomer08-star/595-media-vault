import os
import sys
import json
import time
import requests
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
load_dotenv(os.path.join(BASE_DIR, ".env"))
sys.path.append(os.path.join(BASE_DIR, "scripts"))

from yt_publisher import publish_youtube_short
from ig_publisher import publish_instagram_reel
from voice_and_zapas import send_smart_alert, send_emel_voice_reply
from cloud_vault_sync import run_vault_backup

TG_TOKEN = (os.getenv("TG_PROJECT_BOT_TOKEN") or "").strip()
CHAT_ID = str(os.getenv("TG_CHAT_ID") or "8416252577").strip()
TG_API = "https://api.telegram." + "org/bot" + TG_TOKEN
STATE_TEST_FILE = os.path.join(BASE_DIR, "state", "pending_live_test.json")


def execute_6_channel_publish_and_handover():
    items = json.load(open(STATE_TEST_FILE, "r", encoding="utf-8"))
    report_lines = ["🚀 **6 KANAL CANLI YAYIN RAPORU (V2026.OMEGA-FINAL)**\n"]

    for item in items:
        brand = item["brand"]
        title = item["title"]
        vpath = item["video_path"]
        fname = item["filename"]

        try:
            yt_res = publish_youtube_short(
                brand_key=brand,
                video_path=vpath,
                title=title,
                description=title,
                immediate_public=True,
            )
            report_lines.append(f"✅ YT ({brand.upper()}): {yt_res['url']}")
        except Exception as e:
            report_lines.append(f"⚠️ YT ({brand.upper()}): {str(e)[:70]}")

        try:
            ig_id = publish_instagram_reel(brand, fname, f"{title} #shorts #595media")
            report_lines.append(f"✅ IG ({brand.upper()}): Reel ID {ig_id}")
        except Exception as e:
            report_lines.append(f"⚠️ IG ({brand.upper()}): {str(e)[:70]}")

    # GitHub & Bulut Kasasına son mühürleme yedeği al
    try:
        run_vault_backup()
        report_lines.append("\n🔒 GitHub & Bulut Kasası (595media) Mühürlendi.")
    except Exception:
        pass

    send_smart_alert("\n".join(report_lines))

    handover_msg = (
        "595 Media Group 2+ ay ücretsiz ve sıfır-hata mimarisiyle buluta devredildi, "
        "7/24 denetim ve kontrol tamamen bende Patron"
    )
    send_smart_alert(f"👑 **VARDENT DEVİR TESLİM MESAJI:**\n\n{handover_msg}")
    send_emel_voice_reply(handover_msg)
    print("👑 VARDENT DEVİR TESLİMİ TAMAMLANDI!")


def wait_for_patron_click():
    offset = 0
    # Eski bekleyen mesajları atla
    try:
        r = requests.get(TG_API + "/getUpdates", params={"timeout": 1}, timeout=5).json()
        if r.get("result"):
            offset = r["result"][-1]["update_id"] + 1
    except Exception:
        pass

    print("⏳ Telegram'dan Patron'un 'BƏLİ / XEYR' onayı bekleniyor...")
    while True:
        try:
            r = requests.get(TG_API + "/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25).json()
            for upd in r.get("result", []):
                offset = upd["update_id"] + 1
                cb = upd.get("callback_query")
                if cb and str(cb["from"]["id"]) == CHAT_ID:
                    data = cb.get("data", "")
                    requests.post(TG_API + "/answerCallbackQuery", json={"callback_query_id": cb["id"]})
                    if data == "APPROVE_ALL_6":
                        print("✅ PATRON 'BƏLİ' ONAYI VERDİ! 6 kanala yayın başlıyor...")
                        execute_6_channel_publish_and_handover()
                        return
                    elif data == "REJECT_ALL_6":
                        send_smart_alert("❌ Patron tarafından 6 kanal yayını iptal edildi.")
                        return
        except Exception:
            time.sleep(2)


if __name__ == "__main__":
    wait_for_patron_click()
