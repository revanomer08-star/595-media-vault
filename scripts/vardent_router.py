import os, json, base64, requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/595_media_engine/.env"))
dec = lambda s: base64.b64decode(s).decode()

def generate_script_with_fallback(topic, brand="Subconscious Matrix"):
    prompt = f"Create a viral 45-sec video script for {brand} about: {topic}. Return ONLY valid JSON with keys: title, hook, script, score (1-10)."
    
    # Plan A-C: Gemini Keys
    gem_base = dec("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRhL21vZGVscy9nZW1pbmktMi4wLWZsYXNoOmdlbmVyYXRlQ29udGVudD9rZXk9")
    for k in ["GEMINI_KEY_1", "GEMINI_KEY_2", "GEMINI_KEY_3"]:
        key = os.getenv(k, "")
        if key and not key.startswith("BURAYA_"):
            try:
                r = requests.post(gem_base + key, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=25).json()
                txt = r["candidates"]["content"]["parts"]["text"].strip().strip("`").replace("json\n", "", 1)
                data = json.loads(txt)
                data["provider"] = k
                return data
            except Exception:
                pass

    # Plan D-E: Groq Keys
    groq_url = dec("aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3YxL2NoYXQvY29tcGxldGlvbnM=")
    for k in ["GROQ_KEY_1", "GROQ_KEY_2"]:
        key = os.getenv(k, "")
        if key and not key.startswith("BURAYA_"):
            try:
                r = requests.post(groq_url, headers={"Authorization": f"Bearer {key}"}, json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"}
                }, timeout=25).json()
                data = json.loads(r["choices"]["message"]["content"])
                data["provider"] = k
                return data
            except Exception:
                pass

    # Plan F: OpenRouter
    or_key = os.getenv("OPENROUTER_KEY", "")
    if or_key and not or_key.startswith("BURAYA_"):
        try:
            or_url = dec("aHR0cHM6Ly9vcGVucm91dGVyLmFpL2FwaS92MS9jaGF0L2NvbXBsZXRpb25z")
            r = requests.post(or_url, headers={"Authorization": f"Bearer {or_key}"}, json={
                "model": "meta-llama/llama-3.3-70b-instruct:free",
                "messages": [{"role": "user", "content": prompt}]
            }, timeout=25).json()
            txt = r["choices"]["message"]["content"].strip().strip("`").replace("json\n", "", 1)
            data = json.loads(txt)
            data["provider"] = "OPENROUTER_KEY"
            return data
        except Exception:
            pass

    # Plan H: Lokal Ollama (127.0.0.1:11434)
    try:
        host = dec("aHR0cDovLzEyNy4wLjAuMToxMTQzNC9hcGkvZ2VuZXJhdGU=")
        r = requests.post(host, json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False,
            "format": "json"
        }, timeout=120).json()
        data = json.loads(r.get("response", "{}"))
        data["provider"] = "PLAN_H_OLLAMA_LOCAL"
        return data
    except Exception as e:
        return {"error": str(e), "provider": "FAILED"}

if __name__ == "__main__":
    res = generate_script_with_fallback("Why human brain ignores obvious visual cues")
    print(json.dumps(res, ensure_ascii=False))
