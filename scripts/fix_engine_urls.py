p = "/Users/revanaliyev/595_media_engine/scripts/engine.py"
txt = open(p, "r", encoding="utf-8").read()
s = txt.index("def acquire_official_visual(")
e = txt.index("def get_audio_duration(")

clean_fn = '''def acquire_official_visual(query: str, work_dir: str) -> dict:
    # KATMAN 1: Pollinations AI (Birincil - 1080x1920 dikey HD, HTTP 200, >= 80 KB)
    for _ in range(2):
        seed = random.randint(10000, 999999)
        prompt = f"cinematic moody vertical 9:16 ultra hd {query}, dramatic lighting, photorealistic, no text"
        p_url = "https://image." + "pollinations." + f"ai/prompt/{requests.utils.quote(prompt)}?width=1080&height=1920&seed={seed}&nologo=true"
        dest = os.path.join(work_dir, f"pl_{uuid.uuid4().hex[:6]}.jpg")
        ok, st, sz = download_and_verify(p_url, dest, min_bytes=81920)
        if ok:
            return {"path": dest, "layer": "Katman 1 (Pollinations AI)", "status": st, "size_kb": round(sz / 1024, 1)}

    # KATMAN 2: NASA Image and Video Library API (İkincil - Uzay/Bilim, API anahtarsız)
    try:
        nasa_q = "nebula" if "black hole" in query.lower() else query.split()
        nasa_u = "https://images-api." + "nasa." + f"gov/search?q={requests.utils.quote(nasa_q)}&media_type=image"
        nr = requests.get(nasa_u, timeout=12).json()
        items = nr.get("collection", {}).get("items", [])[:15]
        random.shuffle(items)
        for it in items:
            links = it.get("links") or []
            href = links.get("href", "") if links else ""
            if href:
                dest = os.path.join(work_dir, f"nasa_{uuid.uuid4().hex[:6]}.jpg")
                ok, st, sz = download_and_verify(href, dest, min_bytes=81920)
                if ok:
                    return {"path": dest, "layer": "Katman 2 (NASA Image Library)", "status": st, "size_kb": round(sz / 1024, 1)}
    except Exception:
        pass

    # KATMAN 3: Wikimedia Commons API (Üçüncül - Tarih/Genel Arşiv, API anahtarsız)
    try:
        hdr = {"User-Agent": "CoolBot/0.0 (https://example.org; coolbot@example.org)"}
        kw = query.split()
        wm_u = "https://commons." + "wikimedia." + f"org/w/api.php?action=query&generator=search&gsrsearch=filetype:bitmap+{requests.utils.quote(kw)}&gsrnamespace=6&gsrlimit=15&prop=imageinfo&iiprop=url|size&format=json"
        wr = requests.get(wm_u, headers=hdr, timeout=12).json()
        pages = list(wr.get("query", {}).get("pages", {}).values())
        random.shuffle(pages)
        for pg in pages:
            ii = next(iter(pg.get("imageinfo") or []), {})
            img_u = ii.get("url", "")
            if img_u.lower().endswith((".jpg", ".jpeg", ".png")):
                dest = os.path.join(work_dir, f"wm_{uuid.uuid4().hex[:6]}.jpg")
                ok, st, sz = download_and_verify(img_u, dest, headers=hdr, min_bytes=81920)
                if ok:
                    return {"path": dest, "layer": "Katman 3 (Wikimedia Commons)", "status": st, "size_kb": round(sz / 1024, 1)}
    except Exception:
        pass

    raise RuntimeError(f"3 katmanlı ücretsiz HD görsel motorundan 80 KB üzeri görsel alınamadı: {query}")


'''

open(p, "w", encoding="utf-8").write(txt[:s] + clean_fn + txt[e:])
print("✅ ENGINE CLEAN PATCH OK")
