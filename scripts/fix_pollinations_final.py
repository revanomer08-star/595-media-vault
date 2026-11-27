import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index('    # KURAL 1: Subconscious Matrix & Whale Wallet Tracker')
e = txt.index('    # KURAL 1 & 2: The Quantum Archive')

clean_poll = '''    # KURAL 1: Subconscious Matrix & Whale Wallet Tracker -> SADECE Pollinations AI (1080x1920 dikey niş görsel)
    if brand in ("subconscious", "whale"):
        import time as _t
        niche_prompt = "dark shadow silhouette mystery" if brand == "subconscious" else "golden bitcoin crypto vault"
        q_enc = requests.utils.quote(niche_prompt)
        for attempt in range(6):
            seed = random.randint(1, 9999)
            p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&seed={seed}&nologo=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{uuid.uuid4().hex[:6]}.jpg")
            ok, st, sz = download_and_verify(p_url, dest, min_bytes=20000)
            if ok:
                return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
            _t.sleep(1.5)
        raise RuntimeError(f"Pollinations AI {brand} niş görseli üretilemedi.")

'''

txt = txt[:s] + clean_poll + txt[e:]
open(p, "w", encoding="utf-8").write(txt)
print("✅ POLLINATIONS SHORT PROMPT FIX OK!")
