import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

quantum_code = '''    try:
        nasa_v = "https://images-api." + "nasa." + "gov/search?q=nebula%20galaxy%20black%20hole&media_type=video"
        vr = requests.get(nasa_v, timeout=15).json()
        v_items = vr.get("collection", {}).get("items", [])[:20]
        random.shuffle(v_items)
        for it in v_items:
            meta = next(iter(it.get("data") or []), {})
            if not is_clean_metadata(meta.get("title", "")):
                continue
            coll_href = it.get("href", "")
            if coll_href:
                assets_list = requests.get(coll_href, timeout=10).json()
                mp4s = [u for u in assets_list if isinstance(u, str) and u.lower().endswith(".mp4") and ("medium" in u or "mobile" in u or "orig" in u)]
                if mp4s:
                    dest = os.path.join(work_dir, f"nasa_vid_{scene_idx:02d}_{uuid.uuid4().hex[:6]}.mp4")
                    ok, st, _ = download_and_verify(mp4s, dest, min_bytes=150000)
                    if ok:
                        res = accept_if_unique(dest, "NASA HD Space Video", st)
                        if res:
                            return res
    except Exception:
        pass

    for page in range(1, 4):
        try:
            nasa_u = "https://images-api." + "nasa." + f"gov/search?q=nebula%20galaxy%20deep%20space&media_type=image&page={page}"
            nr = requests.get(nasa_u, timeout=15).json()
            items = nr.get("collection", {}).get("items", [])
            random.shuffle(items)
            for it in items:
                meta = next(iter(it.get("data") or []), {})
                if not is_clean_metadata(meta.get("title", "")):
                    continue
                href = next(iter(it.get("links") or []), {}).get("href", "")
                if href and is_clean_metadata(href):
                    dest = os.path.join(work_dir, f"nasa_img_{scene_idx:02d}_{uuid.uuid4().hex[:6]}.jpg")
                    ok, st, _ = download_and_verify(href, dest, min_bytes=50000)
                    if ok:
                        res = accept_if_unique(dest, "NASA Clean Space", st)
                        if res:
                            return res
        except Exception:
            continue

    raise RuntimeError("The Quantum Archive için 12 benzersiz temiz uzay sahnesi alınamadı.")


'''

txt = txt.replace("    # QUANTUM_PLACEHOLDER\n", quantum_code)
open(p, "w", encoding="utf-8").write(txt)
print("✅ PARÇA 2 / 2 TAMAM: REV6 NİŞ-İZOLASYONLU MOTOR HAZIR!")
