import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

r_start = txt.index("        scene_dur = ")
r_end = txt.index("        concat_txt = os.path.join(work_dir, \"concat.txt\")")
new_scene_block = '''        num_scenes = 12
        scene_dur = dur / float(num_scenes)
        clips = []
        sources_used = []
        for i in range(num_scenes):
            vis = acquire_official_visual(f"{topic} scene {i + 1}", work_dir, brand=brand, scene_idx=i)
            sources_used.append(vis["layer"])
            asset = vis["path"]
            clip_mp4 = os.path.join(work_dir, f"clip_{i}.mp4")
            frames = max(30, int(round(scene_dur * 30)))
            zoom_expr = "min(zoom+0.0015,1.20)" if i % 2 == 0 else "max(1.20-0.0015*on,1.0)"
            vf_motion = (
                f"scale=1280:2276:force_original_aspect_ratio=increase,crop=1280:2276,"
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
txt = txt[:r_start] + new_scene_block + txt[r_end:]

m_start = txt.index("        out_filename = f\"{brand}_{job_id}.mp4\"")
m_end = txt.index("        real_mp4_dur = round(get_audio_duration(out_path), 2)")
new_mix_block = '''        out_filename = f"{brand}_{job_id}.mp4"
        out_path = os.path.join(ASSETS_DIR, out_filename)
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", merged_video, "-i", final_voice,
                "-f", "lavfi", "-i", f"sine=frequency=432:duration={dur + 2}",
                "-filter_complex", "[1:a]volume=1.0[v];[2:a]volume=0.05[amb];[v][amb]amix=inputs=2:duration=first[aout]",
                "-vf", "ass=" + ass_path,
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", out_path
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

'''
txt = txt[:m_start] + new_mix_block + txt[m_end:]

g_start = txt.index("        file_size = os.path.getsize(out_path)")
g_end = txt.index("        return jsonify({")
new_gate_call = '''        file_size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
        qg_ok, qg_msg = validate_video_for_telegram(out_path, brand, sources_used)
        if not qg_ok:
            if os.path.exists(out_path):
                os.remove(out_path)
            raise RuntimeError(f"QUALITY_GATE REDDETTİ: {qg_msg}")

'''
txt = txt[:g_start] + new_gate_call + txt[g_end:]

open(p, "w", encoding="utf-8").write(txt)
print("✅ PARÇA 3 / 3 TAMAM: 12 SAHNE + ZOOMPAN + 432HZ + QUALITY_GATE HAZIR!")
