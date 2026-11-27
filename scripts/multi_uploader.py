import os
import sys
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
load_dotenv(os.path.join(BASE_DIR, ".env"))
sys.path.append(os.path.join(BASE_DIR, "scripts"))

from ig_publisher import publish_instagram_reel
from yt_publisher import publish_youtube_short


def publish_to_all_channels(
    job_id: str,
    title: str,
    video_path: str,
    description: str = "",
    immediate_public: bool = False,
) -> str:
    report = []
    fname = os.path.basename(video_path)
    desc = description or title

    for brand in ["subconscious", "whale", "quantum"]:
        try:
            rid = publish_instagram_reel(brand, fname, f"{title} #shorts #595media")
            report.append(f"✅ IG ({brand}): {rid}")
        except Exception as e:
            report.append(f"⚠️ IG ({brand}): {str(e)[:60]}")

    for brand in ["subconscious", "whale", "quantum"]:
        try:
            res = publish_youtube_short(
                brand_key=brand,
                video_path=video_path,
                title=title,
                description=desc,
                immediate_public=immediate_public,
            )
            report.append(f"✅ YT ({brand}): {res['url']} [{res['status']}]")
        except Exception as e:
            report.append(f"⚠️ YT ({brand}): {str(e)[:60]}")

    return "\n".join(report)


if __name__ == "__main__":
    print("MULTI_UPLOADER_V2_READY")
