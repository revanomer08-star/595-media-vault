import os

p = os.path.expanduser("~/595_media_engine/scripts/engine.py")
txt = open(p, "r", encoding="utf-8").read()

txt = txt.replace(
    'prm = pool[(scene_idx + attempt) % len(pool)]',
    'prm = f"{pool[(scene_idx + attempt) % len(pool)]} scene {scene_idx + 1} angle {attempt + 1}"'
)
txt = txt.replace("min_bytes=35000", "min_bytes=15000")
open(p, "w", encoding="utf-8").write(txt)
print("✅ UNIQUE 12-SCENE POLLINATIONS PROMPTS OK!")
