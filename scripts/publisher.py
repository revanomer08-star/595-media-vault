import os, time, requests
from dotenv import load_dotenv
from media_host import upload_for_instagram

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

INSTAGRAM_ACCOUNTS = {
    "subconscious_matrix": {"ig_id": os.getenv("IG_ID_MATRIX", ""), "token": os.getenv("IG_TOKEN_MATRIX", "")},
    "whale_wallet_tracker": {"ig_id": os.getenv("IG_ID_WALLET", ""), "token": os.getenv("IG_TOKEN_WALLET", "")},
    "the_quantum_archive": {"ig_id": os.getenv("IG_ID_ARCHIVE", ""), "token": os.getenv("IG_TOKEN_ARCHIVE", "")},
}

def publish_instagram_reel(brand: str, video_path: str, caption: str) -> dict:
    acc = INSTAGRAM_ACCOUNTS.get(brand, {})
    ig_id, token = acc.get("ig_id", "").strip(), acc.get("token", "").strip()
    if not ig_id or not token:
        return {"ok": False, "status": "SKIPPED_NO_TOKEN", "brand": brand}

    host_res = upload_for_instagram(video_path)
    if not host_res.get("ok"):
        return {"ok": False, "error": host_res.get("error")}

    video_url = host_res["url"]
    c_res = requests.post(
        f"https://facebook.com{ig_id}/media",
        data={"media_type": "REELS", "video_url": video_url, "caption": caption, "access_token": token},
        timeout=30
    ).json()
    creation_id = c_res.get("id")
    if not creation_id:
        return {"ok": False, "error": c_res}

    time.sleep(15)
    p_res = requests.post(
        f"https://facebook.com{ig_id}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=30
    ).json()
    return {"ok": "id" in p_res, "response": p_res}

def publish_all(brand: str, video_path: str, title: str, caption: str) -> dict:
    ig_res = publish_instagram_reel(brand, video_path, caption)
    yt_ready = bool(os.getenv(f"YT_TOKEN_{brand.upper()}", "").strip())
    return {"brand": brand, "instagram": ig_res, "youtube_token_ready": yt_ready}

if __name__ == "__main__":
    print("✅ publisher.py (3 YouTube + 3 Instagram) hazır!")
