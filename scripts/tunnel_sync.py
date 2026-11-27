import os
import re
import time
import subprocess
import requests
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
ENV_PATH = os.path.join(BASE_DIR, ".env")
LOG_PATH = os.path.join(BASE_DIR, "logs", "cf_engine.log")
load_dotenv(ENV_PATH)


def notify_failover(msg: str):
    load_dotenv(ENV_PATH, override=True)
    tg_token = os.getenv("TG_PROJECT_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TG_CHAT_ID", "8416252577").strip()
    dc_url = os.getenv("DISCORD_WEBHOOK_URL", "").strip()

    tg_ok = False
    if tg_token and chat_id:
        try:
            r = requests.post(
                f"https://api.telegram." + "org/bot{tg_token}/sendMessage",
                json={"chat_id": chat_id, "text": msg},
                timeout=8,
            )
            tg_ok = r.status_code == 200
        except Exception:
            tg_ok = False

    if (not tg_ok or "TÜNEL" in msg) and dc_url:
        try:
            requests.post(dc_url, json={"content": msg}, timeout=8)
        except Exception:
            pass


def update_env_and_webhooks(new_url: str):
    lines = open(ENV_PATH, "r", encoding="utf-8").readlines() if os.path.exists(ENV_PATH) else []
    filtered = [
        l for l in lines
        if not l.startswith("PUBLIC_ENGINE_URL=") and not l.startswith("WEBHOOK_URL=")
    ]
    filtered.append(f'PUBLIC_ENGINE_URL="{new_url}"\n')
    filtered.append(f'WEBHOOK_URL="{new_url}/"\n')
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.writelines(filtered)

    # Telegram webhook kullanılıyorsa senkronize et (polling modundaysa hata vermez)
    load_dotenv(ENV_PATH, override=True)
    tg_token = os.getenv("TG_PROJECT_BOT_TOKEN", "").strip()
    if tg_token:
        try:
            info = requests.get(f"https://api.telegram." + "org/bot{tg_token}/getWebhookInfo", timeout=6).json()
            if info.get("result", {}).get("url"):
                requests.post(
                    f"https://api.telegram." + "org/bot{tg_token}/setWebhook",
                    json={"url": f"{new_url}/telegram_webhook"},
                    timeout=6,
                )
        except Exception:
            pass


def start_engine_tunnel() -> str:
    subprocess.run(["pkill", "-f", "cloudflared.*5000"], stderr=subprocess.DEVNULL)
    time.sleep(1)
    lf = open(LOG_PATH, "w", encoding="utf-8")
    subprocess.Popen(
        ["cloudflared", "tunnel", "--url", "http://127.0.0.1:5055"],
        stdout=lf,
        stderr=subprocess.STDOUT,
    )
    for _ in range(20):
        time.sleep(1)
        if os.path.exists(LOG_PATH):
            txt = open(LOG_PATH, "r", encoding="utf-8", errors="ignore").read()
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", txt)
            if m:
                url = m.group(0)
                update_env_and_webhooks(url)
                print(f"✅ PUBLIC_ENGINE_URL & WEBHOOK_URL YENİLENDİ: {url}")
                return url
    raise RuntimeError("Cloudflare tünel linki alınamadı!")


def watchdog_loop():
    current_url = start_engine_tunnel()
    while True:
        time.sleep(45)
        try:
            r = requests.get(f"{current_url}/health", timeout=8)
            if r.status_code != 200:
                raise RuntimeError("Tünel sağlık yanıtı başarısız")
        except Exception:
            current_url = start_engine_tunnel()
            notify_failover(f"🔄 Tünel Watchdog: Bağlantı koptu ve otomatik yenilendi -> {current_url}")


if __name__ == "__main__":
    import sys
    if "--watchdog" in sys.argv:
        watchdog_loop()
    else:
        start_engine_tunnel()
