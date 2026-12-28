"""
Scanner for user background audio in 'Assets/Background Audio'.
Generates 'background_audio.json' and returns metadata.
"""
import os
import json
import subprocess

BACKGROUND_AUDIO_DIR = os.path.join("Assets", "Background Audio")
OUTPUT_JSON = os.path.join("cache", "background_audio.json")

def get_audio_info(file_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size",
        "-of", "json",
        file_path
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            data = json.loads(res.stdout)
            fmt = data.get("format", {})
            duration = float(fmt.get("duration", 0.0))
            size_mb = os.path.getsize(file_path) / (1024 * 1024)
            return {
                "duration": round(duration, 1),
                "size_mb": round(size_mb, 2)
            }
    except Exception:
        pass
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    return {"duration": 0.0, "size_mb": round(size_mb, 2)}

def scan_background_audio():
    os.makedirs(BACKGROUND_AUDIO_DIR, exist_ok=True)
    audio_extensions = ('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac', '.opus')
    
    audios = []
    for f in os.listdir(BACKGROUND_AUDIO_DIR):
        if f.lower().endswith(audio_extensions):
            full_path = os.path.join(BACKGROUND_AUDIO_DIR, f)
            rel_path = os.path.relpath(full_path).replace("\\", "/")
            info = get_audio_info(full_path)
            audios.append({
                "filename": f,
                "path": rel_path,
                "full_path": os.path.abspath(full_path).replace("\\", "/"),
                **info
            })
            
    result = {
        "directory": BACKGROUND_AUDIO_DIR.replace("\\", "/"),
        "count": len(audios),
        "audios": audios
    }
    
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(result, out, indent=2, ensure_ascii=False)
        
    print(f"Scanned {len(audios)} audio files in '{BACKGROUND_AUDIO_DIR}'. Saved to '{OUTPUT_JSON}'.")
    return result

if __name__ == '__main__':
    scan_background_audio()
