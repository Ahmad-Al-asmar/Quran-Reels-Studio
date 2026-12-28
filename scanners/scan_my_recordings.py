"""
Scanner for user custom recitations in 'Assets/audio/my_recordings'.
Generates 'my_recordings.json' and returns metadata.
"""
import os
import json
import subprocess

MY_RECORDINGS_DIR = os.path.join("Assets", "audio", "my_recordings")
OUTPUT_JSON = os.path.join("cache", "my_recordings.json")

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
                "duration_str": f"{duration:.1f}s",
                "size_mb": round(size_mb, 2)
            }
    except Exception:
        pass
    size_mb = os.path.getsize(file_path) / (1024 * 1024) if os.path.exists(file_path) else 0.0
    return {"duration": 0.0, "duration_str": "0.0s", "size_mb": round(size_mb, 2)}

def scan_my_recordings():
    os.makedirs(MY_RECORDINGS_DIR, exist_ok=True)
    audio_extensions = ('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac', '.opus', '.wma')
    
    recordings = []
    for f in os.listdir(MY_RECORDINGS_DIR):
        if f.lower().endswith(audio_extensions):
            full_path = os.path.join(MY_RECORDINGS_DIR, f)
            rel_path = os.path.relpath(full_path).replace("\\", "/")
            info = get_audio_info(full_path)
            recordings.append({
                "filename": f,
                "path": rel_path,
                "full_path": os.path.abspath(full_path).replace("\\", "/"),
                **info
            })
            
    result = {
        "directory": MY_RECORDINGS_DIR.replace("\\", "/"),
        "count": len(recordings),
        "recordings": recordings
    }
    
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(result, out, indent=2, ensure_ascii=False)
        
    return result

if __name__ == '__main__':
    res = scan_my_recordings()
    print(f"Scanned {res['count']} custom recordings in {res['directory']}")
