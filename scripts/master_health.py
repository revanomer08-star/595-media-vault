import os, json, requests

BASE = os.path.expanduser("~/595_media_engine")
status = {
    "system": "595_MEDIA_GROUP_V1",
    "engine_5000": requests.get("http://localhost:5000/health", timeout=5).json().get("status"),
    "n8n_5678": requests.get("http://localhost:5678/", timeout=5).status_code == 200,
    "ollama_11434": requests.get("http://localhost:11434/", timeout=5).status_code == 200,
    "youtube_secrets": [f for f in os.listdir(os.path.join(BASE, "state")) if f.startswith("client_secret_") and f.endswith(".json")],
    "wallet_trc20": "TRUS1f3AcjRagZWqg1wEQwEXepg7r8UnSm",
    "handoff": "VARDENT_READY"
}
print(json.dumps(status, indent=2))
