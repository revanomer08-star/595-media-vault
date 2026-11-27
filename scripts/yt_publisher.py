import os
import sys
import time
import random
import threading
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

BASE_DIR = os.path.expanduser("~/595_media_engine")
load_dotenv(os.path.join(BASE_DIR, ".env"))
sys.path.append(os.path.join(BASE_DIR, "scripts"))

from ip_guard import check_ip_country

BRAND_CONFIG = {
    "subconscious": {
        "token_num": "1",
        "name": "Subconscious Matrix",
        "tags": ["dark psychology", "human behavior", "manipulation", "mindset", "shorts"],
        "category_id": "22",
        "affiliate_block": (
            "\n\n🧠 Master Dark Psychology & Human Behavior:\n"
            "👉 Free Mindset & Influence Guide: https://linktr.ee\n"
            "#darkpsychology #psychology #mindset #shorts"
        ),
        "first_comment": "🧠 Which psychological trigger surprised you the most? Comment below! 👇"
    },
    "whale": {
        "token_num": "2",
        "name": "Whale Wallet Tracker",
        "tags": ["crypto whales", "onchain analysis", "bitcoin", "smart money", "shorts"],
        "category_id": "27",
        "affiliate_block": (
            "\n\n🐋 Track Smart Money & On-Chain Whale Alerts:\n"
            "👉 VIP On-Chain Tools & Signals: https://linktr.ee\n"
            "💎 Official Support / VIP Access (USDT TRC20): TRUS1f3AcjRagZWqg1wEQwEXepg7r8UnSm\n"
            "#crypto #whalealert #bitcoin #trading #shorts"
        ),
        "first_comment": "🐋 Do you think smart money is accumulating or distributing right now? Drop your take! 👇"
    },
    "quantum": {
        "token_num": "3",
        "name": "The Quantum Archive",
        "tags": ["quantum physics", "space mysteries", "astrophysics", "universe", "shorts"],
        "category_id": "28",
        "affiliate_block": (
            "\n\n🌌 Explore Deep Space & Quantum Mysteries:\n"
            "👉 Curated Space & Science Archive: https://linktr.ee\n"
            "#quantum #space #science #universe #shorts"
        ),
        "first_comment": "🌌 What cosmic or quantum mystery should we decode next? Tell us below! 👇"
    }
}


def get_youtube_service(brand_key: str):
    """Belirtilen marka için bağımsız Google Cloud OAuth servisini döndürür ve token'ı tazeler."""
    cfg = BRAND_CONFIG[brand_key]
    token_path = os.path.join(BASE_DIR, "state", f"token_{cfg['token_num']}.json")
    if not os.path.exists(token_path):
        raise FileNotFoundError(f"OAuth token bulunamadı: {token_path}")

    creds = Credentials.from_authorized_user_file(token_path)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(token_path, "w", encoding="utf-8") as f:
            f.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def verify_all_youtube_tokens() -> dict:
    """3 ayrı Google Cloud API kanal bağlantısını (GB/US IP altında) test eder."""
    ok, country, ip = check_ip_country()
    results = {"ip_country": country, "ip": ip, "channels": {}}
    for brand_key, cfg in BRAND_CONFIG.items():
        try:
            yt = get_youtube_service(brand_key)
            resp = yt.channels().list(part="snippet,statistics", mine=True).execute()
            items = resp.get("items", [])
            if items:
                ch_title = items[0]["snippet"]["title"]
                ch_id = items[0]["id"]
                results["channels"][brand_key] = f"✅ {ch_title} ({ch_id})"
            else:
                results["channels"][brand_key] = "⚠️ Token geçerli ama kanal bulunamadı"
        except Exception as e:
            results["channels"][brand_key] = f"❌ Hata: {str(e)[:90]}"
    return results


def _delayed_public_and_comment(brand_key: str, video_id: str, wait_seconds: int):
    """5 dk telif kontrolü + 7-34 dk Jitter sonrası videoyu Public yapar ve ilk yorumu atar."""
    time.sleep(wait_seconds)
    try:
        check_ip_country()
        yt = get_youtube_service(brand_key)
        cfg = BRAND_CONFIG[brand_key]

        status_resp = yt.videos().list(part="status,processingDetails", id=video_id).execute()
        items = status_resp.get("items", [])
        if not items:
            return
        rejection = items[0].get("status", {}).get("rejectionReason")
        if rejection:
            print(f"🚨 [{brand_key}] Video reddedildi ({rejection}), Public yapılmadı: {video_id}")
            return

        yt.videos().update(
            part="status",
            body={
                "id": video_id,
                "status": {
                    "privacyStatus": "public",
                    "selfDeclaredMadeForKids": False,
                    "containsSyntheticMedia": True,
                },
            },
        ).execute()

        yt.commentThreads().insert(
            part="snippet",
            body={
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {
                        "snippet": {"textOriginal": cfg["first_comment"]}
                    },
                }
            },
        ).execute()
        print(f"✅ [{brand_key}] Video PUBLIC yapıldı ve ilk yorum atıldı: https://youtube.com{video_id}")
    except Exception as e:
        print(f"⚠️ [{brand_key}] Gecikmeli Public/Yorum hatası ({video_id}): {e}")


def publish_youtube_short(
    brand_key: str,
    video_path: str,
    title: str,
    description: str,
    immediate_public: bool = False,
) -> dict:
    """
    Videoyu önce 'unlisted' olarak yükler (containsSyntheticMedia=True).
    immediate_public=False ise 5 dk telif kontrolü + 7-34 dk Jitter sonrası Public yapar.
    immediate_public=True (canlı test onayı) ise anında Public yapar ve ilk yorumu atar.
    """
    if brand_key not in BRAND_CONFIG:
        raise ValueError(f"Geçersiz marka anahtarı: {brand_key}")

    check_ip_country()
    yt = get_youtube_service(brand_key)
    cfg = BRAND_CONFIG[brand_key]

    full_desc = description.strip() + cfg["affiliate_block"]
    if brand_key == "whale" and "TRUS1f3AcjRagZWqg1wEQwEXepg7r8UnSm" not in full_desc:
        full_desc += "\nTRC20: TRUS1f3AcjRagZWqg1wEQwEXepg7r8UnSm"

    initial_privacy = "public" if immediate_public else "unlisted"

    body = {
        "snippet": {
            "title": title[:95],
            "description": full_desc,
            "tags": cfg["tags"],
            "categoryId": cfg["category_id"],
        },
        "status": {
            "privacyStatus": initial_privacy,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
        },
    }

    media = MediaFileUpload(video_path, mimetype="video/mp4", chunksize=-1, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()

    video_id = resp["id"]
    short_url = f"https://youtube.com{video_id}"

    if immediate_public:
        try:
            yt.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": video_id,
                        "topLevelComment": {
                            "snippet": {"textOriginal": cfg["first_comment"]}
                        },
                    }
                },
            ).execute()
        except Exception:
            pass
        return {"brand": brand_key, "video_id": video_id, "url": short_url, "status": "PUBLIC + COMMENTED"}

    jitter_seconds = 300 + random.randint(7 * 60, 34 * 60)
    t = threading.Thread(
        target=_delayed_public_and_comment,
        args=(brand_key, video_id, jitter_seconds),
        daemon=True,
    )
    t.start()
    return {
        "brand": brand_key,
        "video_id": video_id,
        "url": short_url,
        "status": f"UNLISTED (Public in {round(jitter_seconds / 60, 1)} min)",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(verify_all_youtube_tokens(), indent=2, ensure_ascii=False))
