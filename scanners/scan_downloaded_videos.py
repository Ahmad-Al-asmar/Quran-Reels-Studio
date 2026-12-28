"""
Scanner for user downloaded videos in 'Assets/videos/Downloaded Videos'.
Generates 'downloaded_videos.json' and updates presets.
"""
import os
import json
import subprocess

DOWNLOADED_DIR = os.path.join("Assets", "videos", "Downloaded Videos")
OUTPUT_JSON = os.path.join("cache", "downloaded_videos.json")

def get_video_info(file_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "stream=width,height,duration,r_frame_rate",
        "-show_entries", "format=duration,size",
        "-of", "json",
        file_path
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            data = json.loads(res.stdout)
            streams = data.get("streams", [])
            v_stream = next((s for s in streams if "width" in s), {})
            width = v_stream.get("width", 0)
            height = v_stream.get("height", 0)
            duration = float(data.get("format", {}).get("duration", 0.0))
            size_mb = os.path.getsize(file_path) / (1024 * 1024)
            return {
                "width": width,
                "height": height,
                "duration": round(duration, 1),
                "size_mb": round(size_mb, 2),
                "is_vertical": (height > width) if (width and height) else True
            }
    except Exception:
        pass
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    return {"width": 1080, "height": 1920, "duration": 0.0, "size_mb": round(size_mb, 2), "is_vertical": True}

def scan_downloaded_videos():
    os.makedirs(DOWNLOADED_DIR, exist_ok=True)
    video_extensions = ('.mp4', '.mov', '.webm', '.mkv', '.m4v')
    
    videos = []
    for f in os.listdir(DOWNLOADED_DIR):
        if f.lower().endswith(video_extensions):
            full_path = os.path.join(DOWNLOADED_DIR, f)
            rel_path = os.path.relpath(full_path).replace("\\", "/")
            info = get_video_info(full_path)
            videos.append({
                "filename": f,
                "path": rel_path,
                "full_path": os.path.abspath(full_path).replace("\\", "/"),
                **info
            })
            
    result = {
        "directory": DOWNLOADED_DIR.replace("\\", "/"),
        "count": len(videos),
        "videos": videos
    }
    
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(result, out, indent=2, ensure_ascii=False)
        
    print(f"Scanned {len(videos)} videos in '{DOWNLOADED_DIR}'. Saved to '{OUTPUT_JSON}'.")
    return result

if __name__ == '__main__':
    scan_downloaded_videos()
