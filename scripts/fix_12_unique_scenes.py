import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index("    if brand in (\"subconscious\", \"whale\"):")
e = txt.index("    # The Quantum Archive ->")

unique_12_block = '''    if brand in ("subconscious", "whale"):
        sub_styles = [
            "dark psychology silhouette in fog",
            "mysterious shadow chess king dramatic",
            "glowing eye in dark shadows",
            "lone figure walking rainy night street",
            "dark human mind neural light",
            "mysterious mask in dark studio",
            "antique hourglass dark shadow light",
            "dramatic shadow hands dark moody",
            "broken dark mirror reflection mystery",
            "enigmatic hooded figure neon mist",
            "dark labyrinth corridor dramatic light",
            "silent observer shadow silhouette",
        ]
        whale_styles = [
            "golden bitcoin coin dark vault",
            "glowing blockchain network dark gold",
            "dark financial chart golden light",
            "giant glowing whale deep dark ocean",
            "luxury gold bars dark minimalist",
            "digital crypto vault security dark",
            "golden compass on dark map",
            "glowing ethereum crystal dark",
            "dark skyscraper night golden lights",
            "golden key and dark lock",
            "abstract liquid gold waves dark",
            "futuristic finance data stream dark",
        ]
        pool = sub_styles if brand == "subconscious" else whale_styles
        for attempt in range(18):
            style = pool[(scene_idx + attempt) % len(pool)]
            uniq_tag = uuid.uuid4().hex[:5]
            seed = random.randint(10000, 9999999)
            q_enc = requests.utils.quote(f"{style}, {query}, scene {scene_idx + 1}, {uniq_tag}")
            p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&seed={seed}&nologo=true&private=true&enhance=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{scene_idx:02d}_{uniq_tag}.jpg")
            ok, st, sz = download_and_verify(p_url, dest, min_bytes=15000)
            if ok:
                h = get_sha256(dest)
                seen_file = os.path.join(work_dir, "seen_scene_hashes.txt")
                seen = open(seen_file).read().splitlines() if os.path.exists(seen_file) else []
                if h not in seen:
                    open(seen_file, "a").write(h + "\\n")
                    return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
                os.remove(dest)
            time.sleep(0.8)
        raise RuntimeError(f"Pollinations AI {brand} için 12 benzersiz sahne üretilemedi.")

'''

open(p, "w", encoding="utf-8").write(txt[:s] + unique_12_block + txt[e:])
print("✅ 12/12 BENZERSİZ SHA-256 SAHNE GARANTİSİ KURULDU!")
