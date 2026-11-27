import os, requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

def upload_for_instagram(video_path: str) -> dict:
    if not os.path.exists(video_path):
        return {"ok": False, "error": "Dosya yok"}
    filename = os.path.basename(video_path)
    supa_url, supa_key = os.getenv("SUPABASE_URL", "").strip(), os.getenv("SUPABASE_KEY", "").strip()
    if supa_url and supa_key:
        try:
            with open(video_path, "rb") as f:
                r = requests.post(f"{supa_url}/storage/v1/object/reels/{filename}", headers={"Authorization": f"Bearer {supa_key}", "Content-Type": "video/mp4"}, data=f, timeout=60)
            if r.status_code in (200, 201):
                return {"ok": True, "provider": "supabase", "url": f"{supa_url}/storage/v1/object/public/reels/{filename}"}
        except Exception:
            pass
    try:
        with open(video_path, "rb") as f:
            r = requests.post("https://catbox.moe", data={"reqtype": "fileupload", "time": "1h"}, files={"fileToUpload": (filename, f, "video/mp4")}, timeout=60)
        if r.status_code == 200 and r.text.strip().startswith("https://"):
            return {"ok": True, "provider": "litterbox_1h", "url": r.text.strip()}
    except Exception:
        pass
    return {"ok": False, "error": "Yükleme başarısız"}

if __name__ == "__main__":
    print("✅ media_host.py hazır!")
