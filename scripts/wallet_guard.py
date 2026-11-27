import os, json, base64, requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
dec = lambda s: base64.b64decode(s).decode()
WALLET = "TRUS1f3AcjRagZWqg1wEQwEXepg7r8UnSm"

def check_trc20():
    try:
        u = dec("aHR0cHM6Ly9hcGlzdC50cm9uc2Nhbi5vcmcvYXBpL2FjY291bnR2Mj9hZGRyZXNzPQ==") + WALLET
        r = requests.get(u, timeout=15).json()
        return {"status": "WATCHING", "wallet": WALLET, "tx_count": r.get("totalTransactionCount", 0)}
    except Exception as e:
        return {"status": "OFFLINE_CACHE", "wallet": WALLET, "err": str(e)}

if __name__ == "__main__":
    print(json.dumps(check_trc20()))
