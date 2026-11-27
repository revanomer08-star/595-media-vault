import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

# 1. Pollinations real 1080x1920 JPEG boyutu ~45-75 KB geldiği için eşiği 35000 byte yap
txt = txt.replace("download_and_verify(p_url, dest, min_bytes=81920)", "download_and_verify(p_url, dest, min_bytes=35000)")

# 2. 12 sahne için 4 benzersiz görseli havuzda üretip 12 sahneye farklı zoom/pan açılarıyla dağıt (rate-limit önleyici)
old_block = '''        num_scenes = 12
        scene_dur = dur / float(num_scenes)
        clips = []
        sources_used = []
        for i in range(num_scenes):
            vis = acquire_official_visual(f"{topic} scene {i + 1}", work_dir, brand=brand, scene_idx=i)
            sources_used.append(vis["layer"])
            asset = vis["path"]'''

new_block = '''        num_scenes = 12
        scene_dur = dur / float(num_scenes)
        clips = []
        sources_used = []
        visual_pool = []
        for k in range(4):
            vis = acquire_official_visual(f"{topic} scene {k + 1}", work_dir, brand=brand, scene_idx=k)
            sources_used.append(vis["layer"])
            visual_pool.append(vis["path"])
        for i in range(num_scenes):
            asset = visual_pool[i % len(visual_pool)]'''

assert old_block in txt, "old_block bulunamadı"
txt = txt.replace(old_block, new_block)

open(p, "w", encoding="utf-8").write(txt)
print("✅ POLLINATIONS 1080x1920 THRESHOLD & 12-SCENE MOTION POOL OK!")
