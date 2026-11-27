import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

s = txt.index("def acquire_official_visual(")
e = txt.index("def get_audio_duration(")

fixed_vis = '''def acquire_official_visual(query: str, work_dir: str, brand: str = "subconscious") -> dict:
    import time as _t
    BANNED_WORDS = [
        "poster", "logo", "2mass", "messier", "diagram",
        "infographic", "banner", "catalog", "annotated", "brochure"
    ]

    def is_clean_metadata(meta_text: str) -> bool:
        low = (meta_text or "").lower()
        return not any(bw in low for bw in BANNED_WORDS)

    # KURAL 1: Subconscious Matrix & Whale Wallet Tracker -> Pollinations AI (1080x1920 dikey niş görsel)
    if brand in ("subconscious", "whale"):
        prompts = (
            [
                "dark shadow silhouette mystery",
                "mysterious hooded figure dark fog",
                "dark moody psychology mind shadow",
            ]
            if brand == "subconscious"
            else [
                "golden bitcoin crypto vault",
                "luxury dark gold blockchain network",
                "glowing golden financial chart dark",
            ]
        )
        for prm in prompts:
            q_enc = requests.utils.quote(prm)
            p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&nologo=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{uuid.uuid4().hex[:6]}.jpg")
            ok, st, sz = download_and_verify(p_url, dest, min_bytes=20000)
            if ok:
                return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
            _t.sleep(1.5)
        raise RuntimeError(f"Pollinations AI {brand} niş görseli üretilemedi.")

    # KURAL 1 & 2: The Quantum Archive -> NASA & Wikimedia API (Logosuz temiz uzay)
    try:
        nasa_u = "https://images-api." + "nasa." + "gov/search?q=nebula%20galaxy&media_type=image"
        nr = requests.get(nasa_u, timeout=15).json()
        items = nr.get("collection", {}).get("items", [])[:30]
        random.shuffle(items)
        for it in items:
            meta = next(iter(it.get("data") or []), {})
            title_only = meta.get("title", "")
            if not is_clean_metadata(title_only):
                continue
            links = it.get("links") or []
            href = links.get("href", "") if links else ""
            if href and is_clean_metadata(href):
                dest = os.path.join(work_dir, f"nasa_{uuid.uuid4().hex[:6]}.jpg")
                ok, st, sz = download_and_verify(href, dest, min_bytes=81920)
                if ok:
                    return {"path": dest, "layer": "NASA Clean Space", "status": st, "size_kb": round(sz / 1024, 1)}
    except Exception:
        pass

    raise RuntimeError("The Quantum Archive için temiz (logosuz) 80KB+ uzay görseli alınamadı.")


'''

open(p, "w", encoding="utf-8").write(txt[:s] + fixed_vis + txt[e:])
print("✅ REV4 VISUAL FILTER & POLLINATIONS FIX OK!")
