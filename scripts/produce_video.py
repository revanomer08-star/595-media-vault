import os, json, asyncio, subprocess
import edge_tts
from vardent_router import generate_script_with_fallback

BASE_DIR = os.path.expanduser("~/595_media_engine")
TEMP_DIR = os.path.join(BASE_DIR, "temp")

async def make_tts(text, out_mp3):
    communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural")
    await communicate.save(out_mp3)

def build_full_short(topic, brand="Subconscious Matrix"):
    data = generate_script_with_fallback(topic, brand)
    title = data.get("title", "Hidden Brain Signal")
    script_text = f"{data.get('hook', '')} {data.get('script', topic)}"
    
    voice_mp3 = os.path.join(TEMP_DIR, "test_voice.mp3")
    bg_wav = os.path.join(TEMP_DIR, "test_432hz.wav")
    final_mp4 = os.path.join(TEMP_DIR, "final_short_1.mp4")

    asyncio.run(make_tts(script_text, voice_mp3))
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=432:duration=20", "-af", "volume=0.04", bg_wav], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0a0f1c:s=1080x1920:d=15",
        "-i", voice_mp3, "-i", bg_wav,
        "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=shortest[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-shortest", final_mp4
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print(json.dumps({"status": "VIDEO_PRODUCED", "title": title, "file": final_mp4, "size_kb": round(os.path.getsize(final_mp4)/1024, 1)}))

if __name__ == "__main__":
    build_full_short("Why your subconscious notices danger 5 seconds before you do")
