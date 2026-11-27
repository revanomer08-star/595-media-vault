import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

ALLOWED_COUNTRIES = {"GB", "US"}
IP_CHECK_ENDPOINTS = [
    "https://ipapi.co",
    "http://ip-api.com",
    "https://ipinfo.io"
]

def send_security_alert(message: str):
    token = os.getenv("TELEGRAM_SECURE_BOT_TOKEN") or os.getenv("TELEGRAM_MAIN_BOT_TOKEN")
    chat_id = os.getenv("PATRON_CHAT_ID", "8416252577")
    if not token:
        print(f"[UYARI - TELEGRAM TOKEN YOK]: {message}")
        return
    try:
        url = f"https://telegram.org{token}/sendMessage"
        requests.post(url, json={"chat_id": chat_id, "text": f"🚨 595 SENTINEL IP KILL-SWITCH 🚨\n{message}"}, timeout=10)
    except Exception as e:
        print(f"[TELEGRAM UYARI HATASI]: {e}")

def verify_ip(strict: bool = True) -> dict:
    for endpoint in IP_CHECK_ENDPOINTS:
        try:
            resp = requests.get(endpoint, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                ip = data.get("ip") or data.get("query", "UNKNOWN")
                country = (data.get("country_code") or data.get("countryCode") or data.get("country", "")).upper()
                if country in ALLOWED_COUNTRIES:
                    print(f"✅ [IP GUARD] Onaylı Çıkış: {ip} ({country})")
                    return {"ok": True, "ip": ip, "country": country}
                else:
                    msg = f"Yetkisiz Çıkış Ülkesi Tespit Edildi! IP: {ip} | Ülke: {country}. Bağlantı kesildi!"
                    print(f"❌ [IP GUARD] {msg}")
                    send_security_alert(msg)
                    if strict:
                        sys.exit(1)
                    return {"ok": False, "ip": ip, "country": country}
        except Exception:
            continue
    msg = "IP doğrulama servislerine ulaşılamadı! Güvenlik gereği işlem durduruldu."
    print(f"❌ [IP GUARD] {msg}")
    if strict:
        sys.exit(1)
    return {"ok": False, "ip": "UNKNOWN", "country": "UNKNOWN"}

if __name__ == "__main__":
    verify_ip(strict=False)
