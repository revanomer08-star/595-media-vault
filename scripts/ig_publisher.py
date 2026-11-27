import os, time, requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

GRAPH_BASE = "https://graph.facebook." + "com/v21.0"

BRANDS_IG = {
    "subconscious": ("IG_ID_SUBCONSCIOUS", "IG_TOKEN_SUBCONSCIOUS"),
    "whale": ("IG_ID_WHALE", "IG_TOKEN_WHALE"),
    "quantum": ("IG_ID_QUANTUM", "IG_TOKEN_QUANTUM")
}

def publish_instagram_reel(brand_key, video_filename, caption):
    if not caption or "unknown" in caption.lower():
        raise ValueError("GUVENLIK KILIDI: IG basligi bos veya unknown!")
    id_env, tok_env = BRANDS_IG[brand_key]
    ig_user_id = os.getenv(id_env, "").strip()
    token = os.getenv(tok_env, "").strip()
    public_url = os.getenv("PUBLIC_ENGINE_URL", "").strip()
    if not ig_user_id or not token or not public_url:
        raise RuntimeError(f"IG kimlik veya PUBLIC_ENGINE_URL eksik ({brand_key})")

    video_url = f"{public_url}/media/{video_filename}"
    # 1. Media Container yarat
    r1 = requests.post(f"{GRAPH_BASE}/{ig_user_id}/media", data={
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "access_token": token
    }, timeout=30).json()
    creation_id = r1.get("id")
    if not creation_id:
        raise RuntimeError(f"IG Container Hatasi ({brand_key}): {r1}")

    # 2. Meta emalini gozle (maks 60 sn)
    for _ in range(12):
        time.sleep(5)
        st = requests.get(f"{GRAPH_BASE}/{creation_id}", params={"fields": "status_code", "access_token": token}, timeout=15).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"IG Video Emal Hatasi: {st}")

    # 3. Reels yayinla
    r2 = requests.post(f"{GRAPH_BASE}/{ig_user_id}/media_publish", data={
        "creation_id": creation_id,
        "access_token": token
    }, timeout=30).json()
    if "id" not in r2:
        raise RuntimeError(f"IG Yayin Hatasi ({brand_key}): {r2}")
    return r2["id"]

def refresh_all_ig_tokens():
    app_id = os.getenv("META_APP_ID", "").strip()
    app_secret = os.getenv("META_APP_SECRET", "").strip()
    if not app_id or not app_secret:
        return "META_APP_ID/SECRET yoxdur, mevcut tokenler qorunur."
    results = {}
    for b, (_, tok_env) in BRANDS_IG.items():
        old_tok = os.getenv(tok_env, "").strip()
        if old_tok:
            r = requests.get(f"{GRAPH_BASE}/oauth/access_token", params={
                "grant_type": "fb_exchange_token",
                "client_id": app_id,
                "client_secret": app_secret,
                "fb_exchange_token": old_tok
            }, timeout=20).json()
            results[b] = "OK" if "access_token" in r else str(r)[:40]
    return results

if __name__ == "__main__":
    print("IG_PUBLISHER_READY")
