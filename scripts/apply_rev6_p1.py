import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index("def acquire_official_visual(")
e = txt.index("def get_audio_duration(")

part1_code = '''def acquire_official_visual(query: str, work_dir: str, brand: str = "subconscious", scene_idx: int = 0) -> dict:
    BANNED_WORDS = [
        "poster", "logo", "2mass", "messier", "diagram", "lro",
        "infographic", "banner", "catalog", "annotated", "brochure"
    ]

    def is_clean_metadata(meta_text: str) -> bool:
        low = (meta_text or "").lower()
        return not any(bw in low for bw in BANNED_WORDS)

    seen_f = os.path.join(work_dir, "seen_scene_hashes.txt")
    seen = open(seen_f).read().splitlines() if os.path.exists(seen_f) else []

    def accept_if_unique(fpath: str, layer: str, status: int) -> dict | None:
        h = get_sha256(fpath)
        if h not in seen:
            open(seen_f, "a").write(h + "\\n")
            sz = os.path.getsize(fpath)
            res_dest = os.path.join(ASSETS_DIR, "reserve_hd", f"{brand}_{os.path.basename(fpath)}")
            try:
                shutil.copy2(fpath, res_dest)
            except Exception:
                pass
            return {"path": fpath, "layer": layer, "status": status, "size_kb": round(sz / 1024, 1)}
        if os.path.exists(fpath):
            os.remove(fpath)
        return None

    if brand in ("subconscious", "whale"):
        sub_prompts = [
            "dark psychology mysterious shadow silhouette fog dramatic lighting",
            "enigmatic chess king piece in dark moody shadows cinematic",
            "close up human eye reflection in dark shadows cinematic",
            "lone silhouette walking dark rainy alley moody atmosphere",
            "glowing neural pathways inside dark human silhouette",
            "mysterious porcelain mask in dark studio lighting",
            "antique hourglass golden sand in dark shadows",
            "dramatic shadow hands dark moody contrast",
            "shattered dark mirror reflection mysterious atmosphere",
            "hooded figure in dark neon mist cinematic",
            "dark stone labyrinth corridor dramatic beam of light",
            "silent observer shadow silhouette dark background",
        ]
        whale_prompts = [
            "golden bitcoin coin inside dark luxury vault dramatic light",
            "futuristic glowing blockchain network dark blue and gold",
            "dark financial candlestick chart glowing golden light",
            "giant glowing whale swimming deep dark ocean",
            "stacked luxury gold bullion bars dark studio lighting",
            "high tech digital crypto vault lock dark aesthetic",
            "antique golden compass on dark world map",
            "glowing crystal diamond dark financial luxury",
            "dark skyscrapers night city golden financial lights",
            "ornate golden key and dark steel vault lock",
            "abstract liquid gold waves on dark obsidian background",
            "futuristic glowing financial data matrix dark background",
        ]
        pool = sub_prompts if brand == "subconscious" else whale_prompts
        for attempt in range(4):
            prm = pool[(scene_idx + attempt) % len(pool)]
            seed = random.randint(10000, 9999999)
            q_enc = requests.utils.quote(f"{prm}, scene {scene_idx + 1}")
            p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&seed={seed}&nologo=true&private=true&enhance=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{scene_idx:02d}_{uuid.uuid4().hex[:6]}.jpg")
            ok, st, _ = download_and_verify(p_url, dest, min_bytes=81920)
            if ok:
                res = accept_if_unique(dest, f"Pollinations AI ({brand})", st)
                if res:
                    return res

        res_dir = os.path.join(ASSETS_DIR, "reserve_hd")
        if os.path.exists(res_dir):
            cands = [os.path.join(res_dir, fn) for fn in os.listdir(res_dir) if fn.startswith(f"{brand}_") and fn.lower().endswith((".jpg", ".jpeg", ".png", ".mp4"))]
            random.shuffle(cands)
            for cp in cands:
                dest = os.path.join(work_dir, f"res_{brand}_{scene_idx:02d}_{os.path.basename(cp)}")
                shutil.copy2(cp, dest)
                res = accept_if_unique(dest, f"Reserve HD ({brand})", 200)
                if res:
                    return res
        raise RuntimeError(f"{brand} için 12 benzersiz niş sahnesi alınamadı.")

    # QUANTUM_PLACEHOLDER
'''

open(p, "w", encoding="utf-8").write(txt[:s] + part1_code + txt[e:])
print("✅ PARÇA 1 / 2 TAMAM!")
