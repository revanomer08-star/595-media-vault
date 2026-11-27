import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

if "from quality_gate import validate_video_for_telegram" not in txt:
    txt = txt.replace(
        "from filelock import FileLock",
        "from filelock import FileLock\nfrom quality_gate import validate_video_for_telegram"
    )

v_start = txt.index("BRAND_VOICES = {")
v_end = txt.index("BRAND_SAVE_BAIT = {")
new_voices = '''BRAND_VOICES = {
    "subconscious": ("en-GB-RyanNeural", "-2%"),
    "whale": ("en-US-GuyNeural", "+2%"),
    "quantum": ("en-GB-SoniaNeural", "-2%"),
}

'''
txt = txt[:v_start] + new_voices + txt[v_end:]

s = txt.index("def acquire_official_visual(")
e = txt.index("def get_audio_duration(")

rev4_vis = '''def acquire_official_visual(query: str, work_dir: str, brand: str = "subconscious", scene_idx: int = 0) -> dict:
    import time as _t
    BANNED_WORDS = [
        "poster", "logo", "2mass", "messier", "diagram",
        "infographic", "banner", "catalog", "annotated", "brochure"
    ]

    def is_clean_metadata(meta_text: str) -> bool:
        low = (meta_text or "").lower()
        return not any(bw in low for bw in BANNED_WORDS)

    if brand in ("subconscious", "whale"):
        sub_prompts = [
            "dark psychology mysterious shadow silhouette dramatic lighting",
            "enigmatic person in dark fog cinematic portrait",
            "chess mastermind dark moody shadows dramatic contrast",
            "mysterious eye reflection in darkness cinematic",
            "lone silhouette walking dark rainy street moody",
            "human mind silhouette glowing neural light dark",
        ]
        whale_prompts = [
            "golden bitcoin coin dark luxury vault dramatic light",
            "futuristic glowing blockchain network dark blue gold",
            "dark financial trading screen golden light abstract",
            "giant glowing whale silhouette deep dark ocean",
            "luxury gold bars dark minimalist studio lighting",
            "digital crypto wallet vault security dark aesthetic",
        ]
        pool = sub_prompts if brand == "subconscious" else whale_prompts
        for attempt in range(10):
            prm = pool[(scene_idx + attempt) % len(pool)]
            seed = random.randint(1, 999999)
            q_enc = requests.utils.quote(prm + " ultra detailed intricate texture")
            p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&seed={seed}&nologo=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{scene_idx}_{uuid.uuid4().hex[:6]}.jpg")
            ok, st, sz = download_and_verify(p_url, dest, min_bytes=81920)
            if ok:
                return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
            _t.sleep(1.2)
        raise RuntimeError(f"Pollinations AI {brand} için 80 KB+ niş görsel üretilemedi.")

    try:
        nasa_u = "https://images-api." + "nasa." + "gov/search?q=nebula%20galaxy%20cosmos&media_type=image"
        nr = requests.get(nasa_u, timeout=15).json()
        items = nr.get("collection", {}).get("items", [])[:40]
        random.shuffle(items)
        for it in items:
            meta = next(iter(it.get("data") or []), {})
            if not is_clean_metadata(meta.get("title", "")):
                continue
            links = it.get("links") or []
            href = next(iter(links), {}).get("href", "")
            if href and is_clean_metadata(href):
                dest = os.path.join(work_dir, f"nasa_{scene_idx}_{uuid.uuid4().hex[:6]}.jpg")
                ok, st, sz = download_and_verify(href, dest, min_bytes=81920)
                if ok:
                    return {"path": dest, "layer": "NASA Clean Space", "status": st, "size_kb": round(sz / 1024, 1)}
    except Exception:
        pass

    for attempt in range(5):
        seed = random.randint(1, 999999)
        q_enc = requests.utils.quote("deep space glowing black hole accretion disk intricate cosmic dust")
        p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&seed={seed}&nologo=true"
        dest = os.path.join(work_dir, f"pl_quantum_{scene_idx}_{uuid.uuid4().hex[:6]}.jpg")
        ok, st, sz = download_and_verify(p_url, dest, min_bytes=81920)
        if ok:
            return {"path": dest, "layer": "Pollinations AI (quantum)", "status": st, "size_kb": round(sz / 1024, 1)}
        _t.sleep(1.2)

    raise RuntimeError("The Quantum Archive için temiz (logosuz) 80KB+ uzay görseli alınamadı.")


'''
open(p, "w", encoding="utf-8").write(txt[:s] + rev4_vis + txt[e:])
print("✅ PARÇA 2 / 3 TAMAM: SESLER + 80KB+ GÖRSEL MOTORU HAZIR!")
