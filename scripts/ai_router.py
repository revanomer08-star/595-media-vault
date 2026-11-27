import os, time, json, requests
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
STATE_FILE = os.path.expanduser("~/595_media_engine/state/quota_circuit.json")

AI_LAYERS = [
    {"name": "PLAN_A_NVIDIA_NEMOTRON", "type": "nvidia", "key_env": "NVIDIA_API_KEY_1", "model": "nvidia/llama-3.3-nemotron-super-49b-v1", "daily_limit": 1000},
    {"name": "PLAN_B_NVIDIA_LLAMA70B", "type": "nvidia", "key_env": "NVIDIA_API_KEY_2", "model": "meta/llama-3.3-70b-instruct", "daily_limit": 1000},
    {"name": "PLAN_C_NVIDIA_MISTRAL", "type": "nvidia", "key_env": "NVIDIA_API_KEY_3", "model": "mistralai/mistral-large-2-instruct", "daily_limit": 1000},
    {"name": "PLAN_D_GEMINI_1", "type": "gemini", "key_env": "GEMINI_API_KEY_1", "model": "gemini-2.5-flash", "daily_limit": 1500},
    {"name": "PLAN_E_GEMINI_2", "type": "gemini", "key_env": "GEMINI_API_KEY_2", "model": "gemini-2.5-flash", "daily_limit": 1500},
    {"name": "PLAN_F_GEMINI_3", "type": "gemini", "key_env": "GEMINI_API_KEY_3", "model": "gemini-2.5-flash", "daily_limit": 1500},
    {"name": "PLAN_G_GROQ_1", "type": "groq", "key_env": "GROQ_API_KEY_1", "model": "llama-3.3-70b-versatile", "daily_limit": 1000},
    {"name": "PLAN_H_GROQ_2", "type": "groq", "key_env": "GROQ_API_KEY_2", "model": "llama-3.1-8b-instant", "daily_limit": 1000},
    {"name": "PLAN_I_OPENROUTER", "type": "openrouter", "key_env": "OPENROUTER_API_KEY", "model": "meta-llama/llama-3.3-70b-instruct:free", "daily_limit": 500},
]

def load_state() -> dict:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if os.path.exists(STATE_FILE):
        try:
            data = json.load(open(STATE_FILE))
            if data.get("date") == today:
                return data
        except Exception:
            pass
    return {"date": today, "usage": {}, "tripped_until": {}}

def save_state(state: dict):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    json.dump(state, open(STATE_FILE, "w"), indent=2)

def generate_ai_text(prompt: str) -> dict:
    state = load_state()
    now = time.time()
    for layer in AI_LAYERS:
        name = layer["name"]
        key = os.getenv(layer["key_env"], "").strip()
        if not key:
            continue
        if state["tripped_until"].get(name, 0) > now:
            continue
        # 120 Günlük %30 Kota Tavanı Kalkanı
        max_allowed = int(layer["daily_limit"] * 0.30)
        used = state["usage"].get(name, 0)
        if used >= max_allowed:
            continue
        try:
            if layer["type"] in ("nvidia", "groq", "openrouter"):
                base_url = {
                    "nvidia": "https://nvidia.com",
                    "groq": "https://groq.com",
                    "openrouter": "https://openrouter.ai"
                }[layer["type"]]
                r = requests.post(
                    base_url,
                    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                    json={"model": layer["model"], "messages": [{"role": "user", "content": prompt}], "temperature": 0.7},
                    timeout=25
                )
                if r.status_code == 200:
                    txt = r.json()["choices"][0]["message"]["content"]
                    state["usage"][name] = used + 1
                    save_state(state)
                    return {"ok": True, "layer": name, "text": txt}
            elif layer["type"] == "gemini":
                url = f"https://googleapis.com{layer['model']}:generateContent?key={key}"
                r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=25)
                if r.status_code == 200:
                    txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    state["usage"][name] = used + 1
                    save_state(state)
                    return {"ok": True, "layer": name, "text": txt}
            # Hata durumunda 15 dk Devre Kesici (Circuit Breaker)
            state["tripped_until"][name] = now + 900
            save_state(state)
        except Exception:
            state["tripped_until"][name] = now + 900
            save_state(state)
    return {"ok": False, "layer": "BUILTIN_TEMPLATE_FALLBACK", "text": ""}

if __name__ == "__main__":
    print("✅ ai_router.py REV12 (10 Katman NVIDIA Liderlikli + %30 Kota Kalkanı) hazır!")
