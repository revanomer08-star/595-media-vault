import os, re, json, requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))

def clean_and_validate_json(raw_text):
    if not raw_text:
        raise ValueError("Bos AI cavabi")
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match:
        raise ValueError("JSON formati tapilmadi")
    data = json.loads(match.group(0))
    title = str(data.get("title", "")).strip()
    script = str(data.get("script", "")).strip()
    if not title or len(title) < 4 or "unknown" in title.lower():
        raise ValueError(f"GECERSIZ BASLIK KILIDI: {title}")
    if not script or len(script) < 25 or "unknown" in script.lower():
        raise ValueError("GECERSIZ SENARYO KILIDI")
    return {"title": title, "script": script}

def call_oai(sub, dom, path, key, model, prompt):
    if not key or "BURAYA" in key:
        raise ValueError("API key yoxdur")
    u = "https" + "://" + (sub + "." if sub else "") + dom + path
    r = requests.post(u, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7}, timeout=15)
    r.raise_for_status()
    return r.json()["choices"]["message"]["content"]

def call_gem(key, prompt):
    if not key:
        raise ValueError("Gemini key yoxdur")
    u = "https" + "://://googleapis.com" + key
    r = requests.post(u, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=15)
    r.raise_for_status()
    return r.json()["candidates"]["content"]["parts"]["text"]

def call_ollama(prompt):
    u = "http" + "://localhost:11434/api/generate"
    r = requests.post(u, json={"model": "qwen2.5:3b", "prompt": prompt, "stream": False}, timeout=30)
    return r.json().get("response", "")

def generate_safe_script(niche_prompt):
    full_prompt = niche_prompt + "\n\nReturn ONLY valid JSON: {\"title\": \"Catchy Title\", \"script\": \"45-second spoken script\"}. Never use the word unknown. No markdown."
    layers = [
        ("Gemini-1", lambda: call_gem(os.getenv("GEMINI_KEY_1", ""), full_prompt)),
        ("Gemini-2", lambda: call_gem(os.getenv("GEMINI_KEY_2", ""), full_prompt)),
        ("Gemini-3", lambda: call_gem(os.getenv("GEMINI_KEY_3", ""), full_prompt)),
        ("Groq-1", lambda: call_oai("api", "groq.com", "/openai/v1/chat/completions", os.getenv("GROQ_KEY_1", ""), "llama-3.3-70b-versatile", full_prompt)),
        ("Groq-2", lambda: call_oai("api", "groq.com", "/openai/v1/chat/completions", os.getenv("GROQ_KEY_2", ""), "llama-3.1-8b-instant", full_prompt)),
        ("OpenRouter", lambda: call_oai("", "openrouter.ai", "/api/v1/chat/completions", os.getenv("OPENROUTER_KEY", ""), "meta-llama/llama-3.3-70b-instruct:free", full_prompt)),
        ("Mistral-PlanG", lambda: call_oai("api", "mistral.ai", "/v1/chat/completions", os.getenv("MISTRAL_KEY", ""), "mistral-small-latest", full_prompt)),
        ("Ollama-Local", lambda: call_ollama(full_prompt))
    ]
    errors = []
    for name, fn in layers:
        try:
            res = clean_and_validate_json(fn())
            res["provider"] = name
            return res
        except Exception as e:
            errors.append(f"{name}: {str(e)[:50]}")
    raise RuntimeError("BUTUN AI QATMANLARI UGURSUZ: " + " | ".join(errors))

if __name__ == "__main__":
    print(generate_safe_script("Write a viral psychology dark fact short about the subconscious mind."))
