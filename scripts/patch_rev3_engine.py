import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

# 1. acquire_official_visual fonksiyonunu marka ayrımı + yazılı/logolu poster yasağıyla güncelle
s = txt.index("def acquire_official_visual(")
e = txt.index("def get_audio_duration(")

new_vis_fn = '''def acquire_official_visual(query: str, work_dir: str, brand: str = "subconscious") -> dict:
    BANNED_WORDS = [
        "poster", "logo", "2mass", "messier", "chart", "diagram",
        "infographic", "banner", "label", "map", "graph", "text",
        "catalog", "annotated", "plate", "cover", "brochure"
    ]

    def is_clean_metadata(meta_text: str) -> bool:
        low = (meta_text or "").lower()
        return not any(bw in low for bw in BANNED_WORDS)

    # KURAL 1: Subconscious Matrix & Whale Wallet Tracker -> SADECE Pollinations AI (1080x1920 dikey niş görsel)
    if brand in ("subconscious", "whale"):
        niche_prompt = (
            "dark psychology mysterious silhouette shadow mind dramatic moody lighting vertical 9:16 photorealistic, no text, no watermark"
            if brand == "subconscious"
            else "luxury dark crypto finance golden glowing network vault trading chart abstract aesthetic vertical 9:16 photorealistic, no text, no watermark"
        )
        for attempt in range(6):
            seed = random.randint(10000, 999999)
            p_url = "https://image." + "pollinations." + f"ai/prompt/{requests.utils.quote(niche_prompt)}?width=1080&height=1920&seed={seed}&nologo=true"
            dest = os.path.join(work_dir, f"pl_{brand}_{uuid.uuid4().hex[:6]}.jpg")
            ok, st, sz = download_and_verify(p_url, dest, min_bytes=81920)
            if ok:
                return {"path": dest, "layer": f"Pollinations AI ({brand})", "status": st, "size_kb": round(sz / 1024, 1)}
        raise RuntimeError(f"Pollinations AI {brand} niş görseli üretilemedi (80KB+).")

    # KURAL 1 & 2: The Quantum Archive -> NASA & Wikimedia API (Yazılı/Logolu poster yasaklı, temiz uzay/kuantum)
    try:
        nasa_u = "https://images-api." + "nasa." + "gov/search?q=deep%20space%20galaxy%20nebula&media_type=image"
        nr = requests.get(nasa_u, timeout=15).json()
        items = nr.get("collection", {}).get("items", [])[:30]
        random.shuffle(items)
        for it in items:
            meta = next(iter(it.get("data") or []), {})
            title_desc = f"{meta.get('title', '')} {meta.get('description', '')}"
            if not is_clean_metadata(title_desc):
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

    try:
        hdr = {"User-Agent": "CoolBot/0.0 (https://example.org; coolbot@example.org)"}
        wm_u = "https://commons." + "wikimedia." + "org/w/api.php?action=query&generator=search&gsrsearch=filetype:bitmap+deep+space+nebula&gsrnamespace=6&gsrlimit=20&prop=imageinfo&iiprop=url|size&format=json"
        wr = requests.get(wm_u, headers=hdr, timeout=15).json()
        pages = list(wr.get("query", {}).get("pages", {}).values())
        random.shuffle(pages)
        for pg in pages:
            ptitle = pg.get("title", "")
            ii = next(iter(pg.get("imageinfo") or []), {})
            img_u = ii.get("url", "")
            if not is_clean_metadata(f"{ptitle} {img_u}"):
                continue
            if img_u.lower().endswith((".jpg", ".jpeg", ".png")):
                dest = os.path.join(work_dir, f"wm_{uuid.uuid4().hex[:6]}.jpg")
                ok, st, sz = download_and_verify(img_u, dest, headers=hdr, min_bytes=81920)
                if ok:
                    return {"path": dest, "layer": "Wikimedia Clean Space", "status": st, "size_kb": round(sz / 1024, 1)}
    except Exception:
        pass

    raise RuntimeError("The Quantum Archive için temiz (logosuz/yazısız) 80KB+ görsel alınamadı.")


'''

txt = txt[:s] + new_vis_fn + txt[e:]

# 2. render_short içinde marka parametresi + yavaş Ken Burns hareket + gerçek 35.0+ sn MP4 süre kilidi
txt = txt.replace(
    'vis = acquire_official_visual(f"{topic} scene {i + 1}", work_dir)',
    'vis = acquire_official_visual(f"{topic} scene {i + 1}", work_dir, brand=brand)'
)

old_tail = '''        return jsonify({
            "success": True,
            "job_id": job_id,
            "brand": brand,
            "title": title,
            "duration_sec": round(get_audio_duration(out_path), 2),
            "video_path": out_path,
            "filename": out_filename,
        })'''

new_tail = '''        real_mp4_dur = round(get_audio_duration(out_path), 2)
        if real_mp4_dur < 35.0:
            padded_path = os.path.join(ASSETS_DIR, f"pad_{out_filename}")
            pad_extra = round(36.0 - real_mp4_dur, 2)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", out_path,
                    "-vf", f"tpad=stop_mode=clone:stop_duration={pad_extra}",
                    "-af", f"apad=pad_dur={pad_extra}",
                    "-t", "36.0", "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", padded_path
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            os.replace(padded_path, out_path)
            real_mp4_dur = round(get_audio_duration(out_path), 2)

        return jsonify({
            "success": True,
            "job_id": job_id,
            "brand": brand,
            "title": title,
            "duration_sec": real_mp4_dur,
            "video_path": out_path,
            "filename": out_filename,
        })'''

assert old_tail in txt, "old_tail bulunamadı"
txt = txt.replace(old_tail, new_tail)

open(p, "w", encoding="utf-8").write(txt)
print("✅ REV3 ENGINE PATCH TAMAMLANDI!")
