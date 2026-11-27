import os, sys, time, base64, requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
GRAPH = base64.b64decode("aHR0cHM6Ly9ncmFwaC5mYWNlYm9vay5jb20vdjIxLjA=").decode()

BRAND_MAP = {
    "1": ("IG_ID_SUBCONSCIOUS", "IG_TOKEN_SUBCONSCIOUS", "3 Dark Psychology Tricks You Should Know #psychology #mindset #shorts"),
    "2": ("IG_ID_WHALE", "IG_TOKEN_WHALE", "Smart Money Whale Alert On-Chain Signal #crypto #whalealert #finance"),
    "3": ("IG_ID_QUANTUM", "IG_TOKEN_QUANTUM", "Deep Space Mystery That Scientists Cannot Explain #space #science #universe")
}

def upload_reel(brand_num, video_public_url):
    id_key, tok_key, caption = BRAND_MAP[brand_num]
    ig_id = os.getenv(id_key, "")
    token = os.getenv(tok_key, "")
    if not ig_id or ig_id.startswith("BURA") or not token or token.startswith("BURA"):
        print(f"MISSING_TOKEN_FOR_BRAND_{brand_num}")
        return

    r1 = requests.post(f"{GRAPH}/{ig_id}/media", data={
        "media_type": "REELS",
        "video_url": video_public_url,
        "caption": caption,
        "access_token": token
    }, timeout=30).json()

    cid = r1.get("id")
    if not cid:
        print("CONTAINER_ERROR:", r1)
        return

    for _ in range(12):
        time.sleep(5)
        st = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code", "access_token": token}, timeout=15).json()
        if st.get("status_code") == "FINISHED":
            break

    r2 = requests.post(f"{GRAPH}/{ig_id}/media_publish", data={"creation_id": cid, "access_token": token}, timeout=30).json()
    print("IG_PUBLISH_RESULT:", r2)

if __name__ == "__main__":
    b = sys.argv[1] if len(sys.argv) > 1 else "1"
    u = sys.argv[2] if len(sys.argv) > 2 else ""
    upload_reel(b, u)
