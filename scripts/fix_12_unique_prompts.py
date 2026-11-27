import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index("    if brand in (\"subconscious\", \"whale\"):")
e = txt.index("    try:\n        nasa_u =")

new_block = '''    if brand in ("subconscious", "whale"):
        sub_prompts = [
            "dark shadow silhouette",
            "mysterious hooded figure dark",
            "dark chess king shadow",
            "glowing eye in darkness",
            "lone man rainy dark street",
            "dark human brain silhouette",
            "dark hallway shadow light",
            "mysterious dark mask",
            "antique clock dark shadow",
            "shadow hands dark dramatic",
            "dark mirror reflection",
            "silhouette in dark fog",
        ]
        whale_prompts = [
            "golden bitcoin coin dark",
            "glowing blockchain network dark",
            "golden trading chart dark",
            "giant whale deep dark ocean",
            "luxury gold bars dark",
            "digital crypto vault dark",
            "golden compass dark map",
            "glowing ethereum crystal dark",
            "dark skyscraper night gold",
            "golden key dark lock",
            "abstract gold waves dark",
            "futuristic finance data dark",
        ]
        pool = sub_prompts if brand == "subconscious" else whale_prompts
        for attempt in range(12):
            prm = pool[(scene_idx + attempt) % len(pool)]
            q_enc = requests.utils.quote(prm)
            p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&nologo=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{scene_idx}_{uuid.uuid4().hex[:6]}.jpg")
            ok, st, sz = download_and_verify(p_url, dest, min_bytes=15000)
            if ok:
                return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
            time.sleep(1.0)
        raise RuntimeError(f"Pollinations AI {brand} niş görseli üretilemedi.")

'''

open(p, "w", encoding="utf-8").write(txt[:s] + new_block + txt[e:])
print("✅ 12 UNIQUE SHORT PROMPTS INSTALLED!")
