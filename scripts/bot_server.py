import os, threading, subprocess
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
app = Flask(__name__)
PATRON_ID = str(os.getenv("PATRON_CHAT_ID", "8416252577"))
BASE_DIR = os.path.expanduser("~/595_media_engine")
SYSTEM_STATE = {"status": "ACTIVE", "lockdown": False, "last_boot": datetime.now(timezone.utc).isoformat()}

@app.route("/", methods=["GET"])
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "service": "595-VARDENT", "state": SYSTEM_STATE}), 200

@app.route("/command", methods=["POST"])
def handle_command():
    data = request.get_json(silent=True) or {}
    if str(data.get("chat_id", "")) != PATRON_ID:
        return jsonify({"ok": False, "error": "UNAUTHORIZED"}), 403
    cmd = (data.get("command") or "").strip().lower()
    if cmd == "/lockdown":
        SYSTEM_STATE.update({"lockdown": True, "status": "LOCKDOWN"})
        return jsonify({"ok": True, "message": "🔒 LOCKDOWN AKTİF"})
    elif cmd == "/unlock":
        SYSTEM_STATE.update({"lockdown": False, "status": "ACTIVE"})
        return jsonify({"ok": True, "message": "🔓 SİSTEM AKTİF"})
    elif cmd.startswith("/produce"):
        if SYSTEM_STATE["lockdown"]:
            return jsonify({"ok": False, "message": "🔒 LOCKDOWN MODUNDA"})
        brand = cmd.split() if len(cmd.split()) > 1 else "subconscious_matrix"
        threading.Thread(target=subprocess.run, args=([os.path.join(BASE_DIR, "venv/bin/python"), os.path.join(BASE_DIR, "scripts/engine.py"), brand],), daemon=True).start()
        return jsonify({"ok": True, "message": f"🎬 [{brand}] başlatıldı"})
    return jsonify({"ok": True, "state": SYSTEM_STATE})

if __name__ == "__main__":
    print("✅ bot_server.py hazır!")
