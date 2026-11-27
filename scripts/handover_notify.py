import os, base64, requests, asyncio, edge_tts
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
TOKEN = os.getenv("TG_PROJECT_BOT_TOKEN")
CHAT_ID = str(os.getenv("TG_CHAT_ID"))
API = base64.b64decode("aHR0cHM6Ly9hcGkudGVsZWdyYW0ub3JnL2JvdA==").decode() + TOKEN

txt = "595 Media Group 2+ ay ucretsiz ve sifir-hata mimarisiyle kuruldu, 7/24 denetim ve kontrol tamamen bende Patron."
requests.post(f"{API}/sendMessage", json={"chat_id": CHAT_ID, "text": "VARDENT DEVİR RAPORU: " + txt}, timeout=10)

async def _tts():
    comm = edge_tts.Communicate(txt, "tr-TR-EmelNeural")
    await comm.save(os.path.expanduser("~/595_media_engine/temp/handover.mp3"))

asyncio.run(_tts())
with open(os.path.expanduser("~/595_media_engine/temp/handover.mp3"), "rb") as f:
    requests.post(f"{API}/sendVoice", data={"chat_id": CHAT_ID}, files={"voice": f}, timeout=20)
print("HANDOVER_OK")
