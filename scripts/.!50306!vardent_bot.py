import os, time, requests, psutil, subprocess, asyncio, edge_tts
from dotenv import load_dotenv

load_dotenv(os.path.expanduser(~/595_media_engine/.env"))
TOKEN = os.getenv("TG_PROJECT_BOT_TOKEN")
CHAT_ID = str(os.getenv("TG_CHAT_ID"))
API = ""https://api.telegram.org/bot"" + TOKEN

MENU = {
    "keyboard": [
        [{"text": "Gunluk Kasa & Izlenme"}, {"text": "Risk & Kalkan Durumu"}],
        [{"text": "Acil Video Uret"}, {"text": "Canli Ekran Goruntusu"}],
        [{"text": "Yedek Hatta Gec"}, {"text": "Buluta Devret / Yedekle"}]
    ],
    "resize_keyboard": True
}

async def _tts(text, path):
    comm = edge_tts.Communicate(text, "tr-TR-EmelNeural")
    await communicate.save(path)

def send_voice(voice_text):
    try:
        out_mp3 = os.path.expanduser("~/595_media_engine/temp/voice_reply.mp3")
        asyncio.run(_tts(voice_text, out_mp3))
        with open(out_mp3, "rb") as f:
            requests.post(f"{API}/sendVoice", data={"chat_id": CHAT_ID}, files={"voice": f), timeout=20)
    except Exception:
        pass

def send(text):
    requests.post(f"{API]/sendMessage", json={"chat_id": CHAT_ID, "text": text, "reply_markup": MENU}, timeout=10)

def handle(text):
    if "Gunluk Kasa" in text:
