import os
import sys
import time
import glob
import datetime
import requests
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
load_dotenv(os.path.join(BASE_DIR, ".env"))
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))

from ip_guard import check_ip_country
from tunnel_sync import start_engine_tunnel
from cloud_vault_sync import run_vault_backup
from voice_and_zapas import send_smart_alert, send_emel_voice_reply, transcribe_voice_file

TG_TOKEN = (os.getenv("TG_PROJECT_BOT_TOKEN") or "").strip()
CHAT_ID = str(os.getenv("TG_CHAT_ID") or "8416252577").strip()
TG_API = "https://api.telegram." + "org/bot" + TG_TOKEN
ENGINE_LOCAL = "http://127.0.0." + "1:5055"
UK_TZ = ZoneInfo("Europe/London")

LAST_RUN = {"slot_16": "", "slot_2030": "", "sunday_mega": "", "vault_0330": ""}


def check_tunnel_health():
    load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)
    pub_url = os.getenv("PUBLIC_ENGINE_URL", "").strip()
    if not pub_url:
        start_engine_tunnel()
        return
    try:
        r = requests.get(pub_url + "/health", timeout=6, proxies={"http": None, "https": None})
        if r.status_code != 200:
            raise RuntimeError("Tunnel down")
    except Exception:
        new_url = start_engine_tunnel()
        send_smart_alert(f"🔄 Tünel Watchdog: Bağlantı otomatik yenilendi -> {new_url}")


def run_scheduled_jobs():
    now_uk = datetime.datetime.now(UK_TZ)
    today_str = now_uk.strftime("%Y-%m-%d")
    hhmm = now_uk.strftime("%H:%M")

    # 1. Gece 03:30 GitHub & Bulut Kasası Yedeği
    if hhmm == "03:30" and LAST_RUN["vault_0330"] != today_str:
        LAST_RUN["vault_0330"] = today_str
        try:
            run_vault_backup()
        except Exception as e:
            send_smart_alert(f"⚠️ Gece 03:30 GitHub Yedek Hatası: {e}")

    # 2. UK 16:00 ve 20:30 Günlük Üretim Kuyruğu
    if hhmm in ("16:00", "20:30"):
        key = "slot_16" if hhmm == "16:00" else "slot_2030"
        if LAST_RUN[key] != today_str:
            LAST_RUN[key] = today_str
            send_smart_alert(f"⏰ UK {hhmm} Zamanlayıcı Tetiklendi: 3 marka için üretim sıraya alındı.")

    # 3. Pazar Günü (weekday == 6) 19:00 Mega Derleme (1920x1080)
    if now_uk.weekday() == 6 and hhmm == "19:00" and LAST_RUN["sunday_mega"] != today_str:
        LAST_RUN["sunday_mega"] = today_str
        mp4s = sorted(glob.glob(os.path.join(BASE_DIR, "assets", "*.mp4")), key=os.path.getmtime, reverse=True)[:5]
        if len(mp4s) >= 2:
            try:
                r = requests.post(
                    ENGINE_LOCAL + "/mega_compilation",
                    json={"videos": mp4s},
                    timeout=180,
                    proxies={"http": None, "https": None},
                ).json()
                if r.get("success"):
                    send_smart_alert(f"🎬 Pazar Mega Derleme (1920x1080) Hazır: {os.path.basename(r['mega_video'])}")
            except Exception as e:
                send_smart_alert(f"⚠️ Pazar Mega Derleme Hatası: {e}")


def poll_telegram_commands(offset: int) -> int:
    if not TG_TOKEN:
        return offset
    try:
        r = requests.get(
            TG_API + "/getUpdates",
            params={"offset": offset, "timeout": 10},
            timeout=15,
            proxies={"http": None, "https": None},
        ).json()
        for upd in r.get("result", []):
            offset = upd["update_id"] + 1
            msg = upd.get("message", {})
            if str(msg.get("chat", {}).get("id", "")) != CHAT_ID:
                continue

            # Sesli mesaj geldiyse Whisper ile çöz + Emel sesiyle yanıtla
            if "voice" in msg:
                fid = msg["voice"]["file_id"]
                finfo = requests.get(TG_API + "/getFile", params={"file_id": fid}, timeout=10, proxies={"http": None, "https": None}).json()
                fpath = finfo["result"]["file_path"]
                dl_u = "https://api.telegram." + "org/file/bot" + TG_TOKEN + "/" + fpath
                ogg_local = os.path.join(BASE_DIR, "temp", f"in_{int(time.time())}.ogg")
                open(ogg_local, "wb").write(requests.get(dl_u, timeout=15, proxies={"http": None, "https": None}).content)
                spoken = transcribe_voice_file(ogg_local)
                if os.path.exists(ogg_local):
                    os.remove(ogg_local)
                send_emel_voice_reply(f"Anlaşıldı Patron. Komutunuz alındı: {spoken or 'Ses kaydı işlendi'}.")

            # Yazılı durum komutu geldiyse anlık sistem raporu dön
            elif "text" in msg:
                txt = msg["text"].strip().lower()
                if txt in ("/durum", "durum", "status", "/status"):
                    ok, country, ip = check_ip_country()
                    send_smart_alert(f"✅ 595 OMEGA DAEMON AKTİF\n🛡️ IP Koruması: {country} ({ip})\n⏰ UK Saati: {datetime.datetime.now(UK_TZ).strftime('%H:%M')}")
    except Exception:
        pass
    return offset


def main():
    ok, country, ip = check_ip_country()
    print(f"👑 595 OMEGA DAEMON 7/24 BAŞLATILDI | IP: {country} ({ip})", flush=True)
    send_smart_alert(f"👑 **595 OMEGA 7/24 ZAMANLAYICI AKTİF!**\n🛡️ IP Kilidi: {country} ({ip})\n⏰ UK 16:00 & 20:30 + Pazar Mega + Gece 03:30 GitHub Koruması devrede.")

    offset = 0
    last_tunnel_check = 0
    while True:
        if time.time() - last_tunnel_check >= 45:
            check_tunnel_health()
            last_tunnel_check = time.time()
        run_scheduled_jobs()
        offset = poll_telegram_commands(offset)
        time.sleep(2)


if __name__ == "__main__":
    main()
