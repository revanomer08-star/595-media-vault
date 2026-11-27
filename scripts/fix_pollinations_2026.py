import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index('    # KURAL 1: Subconscious Matrix & Whale Wallet Tracker')
e = txt.index('    # KURAL 1 & 2: The Quantum Archive')

new_block = '''    # KURAL 1: Subconscious Matrix & Whale Wallet Tracker -> SADECE Pollinations AI (1080x1920 dikey niş görsel)
    if brand in ("subconscious", "whale"):
        niche_prompt = (
            "dark psychology mysterious silhouette shadow mind dramatic moody lighting vertical 9:16 photorealistic, no text, no logo"
            if brand == "subconscious"
            else "luxury dark crypto finance golden glowing network vault abstract aesthetic vertical 9:16 photorealistic, no text, no logo"
        )
        q_enc = requests.utils.quote(niche_prompt)
        for attempt in range(6):
            seed = random.randint(10000, 999999)
            candidates = [
                "https://image." + "pollinations." + f"ai/prompt/{q_enc}?width=1080&height=1920&model=flux&seed={seed}&nologo=true",
                "https://image." + "pollinations." + f"ai/prompt/{q_enc}?width=1080&height=1920&model=turbo&seed={seed}&nologo=true",
                "https://gen." + "pollinations." + f"ai/image/{q_enc}?width=1080&height=1920&model=flux&seed={seed}&nologo=true",
            ]
            for p_url in candidates:
                dest = os.path.join(work_dir, f"pl_{brand}_{uuid.uuid4().hex[:6]}.jpg")
                ok, st, sz = download_and_verify(p_url, dest, min_bytes=45000)
                if ok:
                    return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
        raise RuntimeError(f"Pollinations AI {brand} niş görseli üretilemedi.")

'''

open(p, "w", encoding="utf-8").write(txt[:s] + new_block + txt[e:])
print("✅ POLLINATIONS 2026 ENDPOINT PATCH TAMAMLANDI!")
