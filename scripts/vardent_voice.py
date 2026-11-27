import os, asyncio, requests, edge_tts
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

async def make_tr_voice(text: str, out_path: str):
    comm = edge_tts.Communicate(text, voice="tr-TR-EmelNeural", rate="+3%")
    await comm.save(out_path)

def notify_patron_tr(summary_text: str):
    token = os.getenv("TELEGRAM_MAIN_BOT_TOKEN", "").strip()
    chat_id = os.getenv("PATRON_CHAT_ID", "8416252577")
    if not token:
        print(f"[VARDENT TR RAPOR]: {summary_text}")
        return
    try:
        requests.post(f"https://telegram.org{token}/sendMessage", json={"chat_id": chat_id, "text": summary_text}, timeout=10)
        voice_file = "/tmp/vardent_tr_report.mp3"
        asyncio.run(make_tr_voice(summary_text, voice_file))
        with open(voice_file, "rb") as vf:
            requests.post(f"https://telegram.org{token}/sendVoice", data={"chat_id": chat_id}, files={"voice": vf}, timeout=20)
    except Exception as e:
        print(f"[TELEGRAM BILDIRIM HATASI]: {e}")

if __name__ == "__main__":
    print("✅ vardent_voice.py REV12 (tr-TR-EmelNeural Türkçe Sesli Rapor) hazır!")
