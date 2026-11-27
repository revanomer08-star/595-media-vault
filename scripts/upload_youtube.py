import os, sys, json
from dotenv import load_dotenv

BASE = os.path.expanduser("~/595_media_engine")
load_dotenv(f"{BASE}/.env")

from ip_guard import check_ip
check_ip()

uk_proxy = os.getenv("PROXY_UK")
if uk_proxy:
    os.environ["HTTP_PROXY"] = uk_proxy
    os.environ["HTTPS_PROXY"] = uk_proxy

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

token_num = sys.argv[1] if len(sys.argv) > 1 else "1"
video_path = sys.argv[2] if len(sys.argv) > 2 else f"{BASE}/temp/final_short_1.mp4"
title_arg = sys.argv[3] if len(sys.argv) > 3 else "3 Dark Psychology Tricks You Should Know #Shorts"
desc_arg = sys.argv[4] if len(sys.argv) > 4 else "Unlock the secrets of human psychology and persuasion.\n\n#psychology #mindset #shorts"

token_path = f"{BASE}/state/token_{token_num}.json"

creds = Credentials.from_authorized_user_file(token_path)
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(token_path, "w") as f:
        f.write(creds.to_json())

youtube = build("youtube", "v3", credentials=creds)

body = {
    "snippet": {
        "title": title_arg,
        "description": desc_arg,
        "tags": ["psychology", "wealth", "quantum", "shorts"],
        "categoryId": "22"
    },
    "status": {
        "privacyStatus": "public",
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": True
    }
}

media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
response = request.execute()
print("UPLOAD_PUBLIC_SUCCESS_ID:", response.get("id"))
