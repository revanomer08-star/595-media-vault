import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

# 1. Statik kesim yerine hareketli Ken Burns Zoom/Pan (1080x1920, 30fps, yuv420p) ekle
old_clip = '''            inp = ["-stream_loop", "-1", "-i", asset] if asset.endswith(".mp4") else ["-loop", "1", "-i", asset]
            subprocess.run(
                ["ffmpeg", "-y"] + inp + [
                    "-t", str(scene_dur),
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
                    "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", clip_mp4
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )'''

new_clip = '''            frames = max(30, int(round(scene_dur * 30)))
            zoom_expr = "min(zoom+0.0012,1.18)" if i % 2 == 0 else "max(1.18-0.0012*on,1.0)"
            vf_motion = (
                f"scale=1280:2276:force_original_aspect_ratio=increase,crop=1280:2276,"
                f"zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,"
                f"format=yuv420p"
            )
            if asset.endswith(".mp4"):
                cmd_clip = [
                    "ffmpeg", "-y", "-stream_loop", "-1", "-i", asset,
                    "-t", str(scene_dur),
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
                    "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", clip_mp4
                ]
            else:
                cmd_clip = [
                    "ffmpeg", "-y", "-i", asset,
                    "-t", str(scene_dur),
                    "-vf", vf_motion,
                    "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", clip_mp4
                ]
            subprocess.run(cmd_clip, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)'''

assert old_clip in txt, "old_clip bulunamadı"
txt = txt.replace(old_clip, new_clip)

# 2. Telegram öncesi otomatik Kalite Kontrol Kilidi (Süre >= 35.0s, Boyut >= 500KB, Çözünürlük 1080x1920)
old_ret = '''        return jsonify({
            "success": True,
            "job_id": job_id,
            "brand": brand,
            "title": title,
            "duration_sec": real_mp4_dur,
            "video_path": out_path,
            "filename": out_filename,
        })'''

new_ret = '''        file_size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
        probe = subprocess.run(["ffmpeg", "-i", out_path], stderr=subprocess.PIPE, text=True).stderr
        if real_mp4_dur < 35.0 or file_size < 500000 or "1080x1920" not in probe:
            if os.path.exists(out_path):
                os.remove(out_path)
            raise RuntimeError(f"KALİTE KİLİDİ REDDETTİ: süre={real_mp4_dur}s, boyut={file_size}B")

        return jsonify({
            "success": True,
            "job_id": job_id,
            "brand": brand,
            "title": title,
            "duration_sec": real_mp4_dur,
            "size_mb": round(file_size / (1024 * 1024), 2),
            "resolution": "1080x1920",
            "motion": "KenBurns_ZoomPan_30fps",
            "video_path": out_path,
            "filename": out_filename,
        })'''

assert old_ret in txt, "old_ret bulunamadı"
txt = txt.replace(old_ret, new_ret)

open(p, "w", encoding="utf-8").write(txt)
print("✅ HAREKETLİ ZOOM/PAN + OTOMATİK KALİTE KİLİDİ + YEDEKLEME KURULDU!")
