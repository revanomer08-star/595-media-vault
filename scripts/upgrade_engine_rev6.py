import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

# 1. The Quantum Archive için NASA gerçek HD MP4 uzay videoları + temiz NASA görselleri
s = txt.index("    try:\n        nasa_u =")
e = txt.index("def get_audio_duration(")

quantum_rev6 = '''    # The Quantum Archive -> 1) NASA Gerçek HD MP4 Uzay Videoları + 2) NASA Temiz Fotoğraflar + 3) Pollinations AI
    try:
        nasa_v = "https://images-api." + "nasa." + "gov/search?q=nebula%20galaxy%20black%20hole&media_type=video"
        vr = requests.get(nasa_v, timeout=15).json()
        v_items = vr.get("collection", {}).get("items", [])[:25]
        random.shuffle(v_items)
        for it in v_items:
            meta = next(iter(it.get("data") or []), {})
            if not is_clean_metadata(meta.get("title", "")):
                continue
            coll_href = it.get("href", "")
            if coll_href:
                assets_list = requests.get(coll_href, timeout=10).json()
                mp4s = [u for u in assets_list if isinstance(u, str) and u.lower().endswith(".mp4") and ("orig" in u or "medium" in u or "mobile" in u)]
                if mp4s:
                    dest = os.path.join(work_dir, f"nasa_vid_{scene_idx}_{uuid.uuid4().hex[:6]}.mp4")
                    ok, st, sz = download_and_verify(mp4s[0], dest, min_bytes=150000)
                    if ok:
                        return {"path": dest, "layer": "NASA HD Space Video", "status": st, "size_kb": round(sz / 1024, 1)}
    except Exception:
        pass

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

    for attempt in range(6):
        q_enc = requests.utils.quote(f"deep space glowing black hole accretion disk scene {scene_idx + 1} angle {attempt + 1}")
        p_url = "https://" + "image." + "pollinations." + "ai" + f"/prompt/{q_enc}?width=1080&height=1920&nologo=true&private=true&enhance=true"
        dest = os.path.join(work_dir, f"pl_quantum_{scene_idx}_{uuid.uuid4().hex[:6]}.jpg")
        ok, st, sz = download_and_verify(p_url, dest, min_bytes=15000)
        if ok:
            return {"path": dest, "layer": "Pollinations AI (quantum)", "status": st, "size_kb": round(sz / 1024, 1)}
        time.sleep(1.0)

    raise RuntimeError("The Quantum Archive için temiz (logosuz) HD uzay görseli/videosu alınamadı.")


'''
txt = txt[:s] + quantum_rev6 + txt[e:]

# 2. 4 görsel havuzu yerine 12 FARKLI SAHNE (scene_01 ... scene_12) + MP4/Zoompan clip desteği
r_start = txt.index("        num_scenes = 12")
r_end = txt.index("        concat_txt = os.path.join(work_dir, \"concat.txt\")")

rev6_12_clips = '''        num_scenes = 12
        scene_dur = dur / float(num_scenes)
        clips = []
        sources_used = []
        for i in range(num_scenes):
            vis = acquire_official_visual(f"{topic} scene {i + 1}", work_dir, brand=brand, scene_idx=i)
            sources_used.append(vis["layer"])
            asset = vis["path"]
            clip_mp4 = os.path.join(work_dir, f"clip_{i:02d}.mp4")
            if asset.lower().endswith(".mp4"):
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-stream_loop", "-1", "-i", asset,
                        "-t", str(scene_dur),
                        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p",
                        "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", clip_mp4
                    ],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            else:
                frames = max(30, int(round(scene_dur * 30)))
                zoom_expr = "min(zoom+0.0016,1.22)" if i % 2 == 0 else "max(1.22-0.0016*on,1.0)"
                vf_motion = (
                    f"crop=iw:ih*0.96:0:0,scale=1280:2276:force_original_aspect_ratio=increase,crop=1280:2276,"
                    f"zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,"
                    f"setsar=1,format=yuv420p"
                )
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-i", asset,
                        "-t", str(scene_dur),
                        "-vf", vf_motion,
                        "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", clip_mp4
                    ],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            clips.append(clip_mp4)

'''
txt = txt[:r_start] + rev6_12_clips + txt[r_end:]

# 3. validate_video_for_telegram çağrısına clip_paths=clips parametresini ve REV6 versiyon etiketini ekle
txt = txt.replace(
    "qg_ok, qg_msg = validate_video_for_telegram(out_path, brand, sources_used)",
    "qg_ok, qg_msg = validate_video_for_telegram(out_path, brand, sources_used, clip_paths=clips)"
)
txt = txt.replace("V2026.OMEGA-FINAL-REV5", "V2026.OMEGA-FINAL-REV6")

open(p, "w", encoding="utf-8").write(txt)
print("✅ PARÇA 1 TAMAM: ENGINE.PY REV6 (12 BENZERSİZ SAHNE + NASA MP4 + CONCAT) HAZIR!")
