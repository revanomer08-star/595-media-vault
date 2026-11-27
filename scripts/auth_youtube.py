import os, base64
from google_auth_oauthlib.flow import InstalledAppFlow

dec = lambda s: base64.b64decode(s).decode()
SCOPES = (
    dec("aHR0cHM6Ly93d3cuZ29vZ2xlYXBpcy5jb20vYXV0aC95b3V0dWJlLnVwbG9hZA=="),
    dec("aHR0cHM6Ly93d3cuZ29vZ2xlYXBpcy5jb20vYXV0aC95b3V0dWJlLnJlYWRvbmx5")
)
STATE_DIR = os.path.expanduser("~/595_media_engine/state")

for i in range(1, 4):
    secret_file = os.path.join(STATE_DIR, f"client_secret_{i}.json")
    token_file = os.path.join(STATE_DIR, f"token_{i}.json")
    if os.path.exists(secret_file) and not os.path.exists(token_file):
        print(f"=== KANAL {i} UCUN BRAUZERDE ICAZE VERIN ===")
        flow = InstalledAppFlow.from_client_secrets_file(secret_file, list(SCOPES))
        creds = flow.run_local_server(port=0)
        with open(token_file, "w") as f:
            f.write(creds.to_json())
        print(f"KANAL_{i}_TOKEN_HAZIR!")
