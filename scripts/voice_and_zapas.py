import os
import uuid
import asyncio
import requests
import edge_tts
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
load_dotenv(os.path.join(BASE_DIR, ".env"))

TG_TOKEN = (os.getenv("TG_PROJECT_BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
CHAT_ID = (os.getenv("TG_CHAT_ID") or os.getenv("PATRON_CHAT_ID") or "8416252577").strip()
DISCORD_URL = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
GROQ_KEY = (os.getenv("GROQ_KEY_1") or os.getenv("GROQ_KEY_2") or os.getenv("GROQ_API_KEY") or "").strip()
TG_API_BASE = "https://api.telegram." + "org/bot" + TG_TOKEN


def send_smart_alert(text: str, reply_markup: dict = None) -> bool:
    """Önce Telegram'a gönderir; kesinti olursa milisaniyede Discord Zapas (Plan B) hattına düşer."""
    if TG_TOKEN and CHAT_ID:
        try:
            payload = {"chat_id": CHAT_ID, "text": text}
            if reply_markup:
                payload["reply_markup"] = reply_markup
            r = requests.post(TG_API_BASE + "/sendMessage", json=payload, timeout=8)
            if r.status_code == 200:
                return True
        except Exception:
            pass

    if DISCORD_URL:
        try:
            r = requests.post(
                DISCORD_URL,
                json={"content": f"🛡️ **[PLAN B - DISCORD ZAPAS]**\n{text}"},
                timeout=8,
            )
            return r.status_code in (200, 204)
        except Exception:
            pass
    return False


async def _tts_emel(text: str, out_mp3: str):
    communicate = edge_tts.Communicate(text, voice="tr-TR-EmelNeural", rate="+3%")
    await communicate.save(out_mp3)


def send_emel_voice_reply(text: str, chat_id: str = None) -> bool:
    """tr-TR-EmelNeural kadın asistan sesiyle Telegram'a sesli mesaj gönderir."""
    target_chat = str(chat_id or CHAT_ID)
    out_mp3 = os.path.join(BASE_DIR, "temp", f"emel_{uuid.uuid4().hex[:8]}.mp3")
    try:
        asyncio.run(_tts_emel(text, out_mp3))
        if TG_TOKEN and os.path.exists(out_mp3):
            with open(out_mp3, "rb") as vf:
                r = requests.post(
                    TG_API_BASE + "/sendVoice",
                    data={"chat_id": target_chat, "caption": f"🎙️ VARDENT: {text[:180]}"},
                    files={"voice": vf},
                    timeout=15,
                )
            if r.status_code == 200:
                return True
    except Exception:
        pass
    finally:
        if os.path.exists(out_mp3):
            os.remove(out_mp3)

    return send_smart_alert(f"🎙️ [Sesli Yanıt Yedeği]: {text}")


def transcribe_voice_file(ogg_path: str) -> str:
    """Groq Whisper API üzerinden Patron'un sesli mesajını saniyeler içinde metne çevirir."""
    if not GROQ_KEY:
        return ""
    try:
        with open(ogg_path, "rb") as af:
            r = requests.post(
                "https://groq.com",
                headers={"Authorization": f"Bearer {GROQ_KEY}"},
                files={"file": (os.path.basename(ogg_path), af, "audio/ogg")},
                data={"model": "whisper-large-v3-turbo"},
                timeout=20,
            )
        if r.status_code == 200:
            return r.json().get("text", "").strip()
    except Exception:
        pass
    return ""


if __name__ == "__main__":
    ok = send_emel_voice_reply("Patron, VARDENT sesli asistan ve Discord Zapas yedek hattı başarıyla aktif edildi.")
    print("VOICE_AND_ZAPAS_TEST:", ok)
