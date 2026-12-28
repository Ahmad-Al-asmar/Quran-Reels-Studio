"""
Quran Reels Automated Video Generator.
CLI entry point to create Dark Minimalist aesthetic reels from scratch.
"""
import argparse
import os
import subprocess
import json
import re
import urllib.request
from typing import List, Dict, Tuple, Optional
from core.quran_api import fetch_verse_words, fetch_chapter_audio_timestamps, download_audio_file, fetch_verse_translations
from core.phrase_segmenter import segment_words_into_phrases
from core.subtitle_ass import write_ass_file
from core.video_engine import render_reel, get_media_duration
from core.surahs import resolve_surah

PRESET_VIDEOS = {
    # 🕌 Islamic Architecture & Mosques
    "mosque": "Assets/videos/islamic/mosque_turkey.mp4",
    "mosque_turkey": "Assets/videos/islamic/mosque_turkey.mp4",
    "mosque_night": "Assets/videos/islamic/mosque_at_night.mp4",
    "mosque_aerial": "Assets/videos/islamic/mosque_night_aerial.mp4",

    # 🕯️ Candles Category
    "candle": "Assets/videos/candles/candle_macro.mp4",
    "candle_macro": "Assets/videos/candles/candle_macro.mp4",
    "candles_dark": "Assets/videos/candles/candles_in_the_dark.mp4",
    "candles_burning": "Assets/videos/candles/burning_candles.mp4",
    
    # 🌧️ Rain Category
    "rain": "Assets/videos/rain/rain_on_window.mp4",
    "rain_window": "Assets/videos/rain/rain_on_window.mp4",
    "rain_leaves": "Assets/videos/rain/rain_drops_leaves.mp4",
    
    # 🌌 Night Sky Category
    "starry": "Assets/videos/night_sky/starry_galaxy.mp4",
    "galaxy": "Assets/videos/night_sky/starry_galaxy.mp4",
    "night_clouds": "Assets/videos/night_sky/clouds_at_night.mp4",
    
    # 🏔️ Nature, Mountains & Water
    "mountain_top": "Assets/videos/nature_water/mountain_top.mp4",
    "mountains": "Assets/videos/nature_water/mountain_top.mp4",
    "ocean": "Assets/videos/nature_water/ocean_waves.mp4",
    "sea": "Assets/videos/ocean/calm_sea.mp4"
}

PRESET_AMBIENT = {
    "none": None,
    "rain": "Assets/audio/ambient_rain.mp3",
    "nature": "Assets/audio/ambient_birds.mp3",
    "birds": "Assets/audio/ambient_birds.mp3",
    "wind": "Assets/audio/ambient_wind.mp3"
}

RECITERS = {
    # 1. مشاري راشد العفاسي
    "alafasy": {
        "name": "Alafasy_128kbps",
        "id": 7,
        "type": "everyayah",
        "mp3quran_read_id": 123,
        "local_folder": "العفاسي",
        "label": "مشاري راشد العفاسي"
    },
    # 2. ياسر الدوسري
    "dossari": {
        "name": "Yasser_Ad-Dussary_128kbps",
        "id": 7,
        "type": "everyayah",
        "mp3quran_read_id": 92,
        "local_folder": "الدوسري",
        "label": "ياسر الدوسري"
    },
    # 3. أحمد النفيس
    "nufais": {
        "name": "ahmad-nufais",
        "id": 7,
        "type": "mp3quran",
        "mp3quran_read_id": 259,
        "server": "https://cdn.mp3quran.net/audio/ahmad-nufais/r1/",
        "local_folder": "أحمد النفيس",
        "label": "أحمد النفيس"
    },
    # 4. محمود خليل الحصري (مرتل)
    "husary": {
        "name": "Husary_128kbps",
        "id": 6,
        "type": "everyayah",
        "mp3quran_read_id": 118,
        "local_folder": "الحصري",
        "label": "محمود خليل الحصري (مرتل)"
    },
    # 5. محمود خليل الحصري (مجود)
    "husary_mujawwad": {
        "name": "Husary_128kbps_Mujawwad",
        "id": 6,
        "type": "everyayah",
        "mp3quran_read_id": 119,
        "local_folder": "الحصري",
        "label": "محمود خليل الحصري (مجود)"
    },
    # 6. ماهر المعيقلي
    "muaiqly": {
        "name": "MaherAlMuaiqly128kbps",
        "id": 7,
        "type": "everyayah",
        "mp3quran_read_id": 133,
        "local_folder": "المعيقلي",
        "label": "ماهر المعيقلي"
    },
    # 7. محمد صديق المنشاوي (مرتل)
    "minshawi": {
        "name": "Minshawy_Murattal_128kbps",
        "id": 9,
        "type": "everyayah",
        "mp3quran_read_id": 112,
        "local_folder": "المنشاوي",
        "label": "محمد صديق المنشاوي (مرتل)"
    },
    # 8. محمد صديق المنشاوي (مجود)
    "minshawi_mujawwad": {
        "name": "Minshawy_Mujawwad_192kbps",
        "id": 8,
        "type": "everyayah",
        "local_folder": "المنشاوي",
        "label": "محمد صديق المنشاوي (مجود)"
    },
    # 9. ضياء الدين
    "diya": {
        "name": "diya_al_din",
        "id": 7,
        "type": "local",
        "local_folder": "ضياء الدين",
        "label": "ضياء الدين"
    },
    # 10. عبد الباسط عبد الصمد (مرتل)
    "abdulbasit": {
        "name": "Abdul_Basit_Murattal_192kbps",
        "id": 2,
        "type": "everyayah",
        "mp3quran_read_id": 51,
        "local_folder": "عبدالباسط",
        "label": "عبد الباسط عبد الصمد (مرتل)"
    },
    # 11. عبد الباسط عبد الصمد (مجود)
    "abdulbasit_mujawwad": {
        "name": "Abdul_Basit_Mujawwad_128kbps",
        "id": 1,
        "type": "everyayah",
        "mp3quran_read_id": 53,
        "local_folder": "عبدالباسط",
        "label": "عبد الباسط عبد الصمد (مجود)"
    },
    # 12. عبدالرحمن العوسي
    "ousi": {
        "name": "abdulrahman-oosi",
        "id": 7,
        "type": "mp3quran",
        "mp3quran_read_id": 225,
        "server": "https://cdn.mp3quran.net/audio/abdulrahman-oosi/r1/",
        "local_folder": "عبدالرحمن العوسي",
        "label": "عبدالرحمن العوسي"
    },
    # 13. عبدالعزيز التركي
    "turki": {
        "name": "abdulaziz-turki",
        "id": 7,
        "type": "mp3quran",
        "mp3quran_read_id": 282,
        "server": "https://cdn.mp3quran.net/audio/abdulaziz-turki/r1/",
        "local_folder": "عبدالعزيز التركي",
        "label": "عبدالعزيز التركي"
    },
    # 14. وديع اليمني
    "yamani": {
        "name": "wadee-yamani",
        "id": 7,
        "type": "mp3quran",
        "mp3quran_read_id": 219,
        "server": "https://cdn.mp3quran.net/audio/wadee-yamani/r1/",
        "local_folder": "وديع اليمني",
        "label": "وديع اليمني"
    },
    # 15. هاني الرفاعي
    "rifai": {
        "name": "Hani_Rifai_192kbps",
        "id": 5,
        "type": "everyayah",
        "mp3quran_read_id": 89,
        "local_folder": "هاني الرفاعي",
        "label": "هاني الرفاعي"
    },
    # 16. تسجيل مخصص (ملف صوتي خاص)
    "custom": {
        "name": "custom",
        "id": 7,
        "type": "custom",
        "label": "تسجيل صوتي خاص (My Recording)"
    }
}

LOCAL_RECITERS_DIR = os.path.join("Assets", "audio", "reciters")

DOWNLOADED_VIDEOS_DIR = os.path.join("Assets", "videos", "Downloaded Videos")

BACKGROUND_AUDIO_DIR = os.path.join("Assets", "Background Audio")

def resolve_background_audio(ambient_input) -> str:
    """
    Intelligently resolves background ambient audio from presets, custom paths, or 'Assets/Background Audio' folder.
    """
    if not ambient_input:
        return None
    if isinstance(ambient_input, dict):
        candidate = ambient_input.get("custom_path") or ambient_input.get("filename") or ambient_input.get("path") or ambient_input.get("preset")
    else:
        candidate = str(ambient_input).strip()
        
    if not candidate or candidate.lower() in ("none", "null", "false", "0", ""):
        return None
        
    # 1. Preset dictionary match
    if candidate in PRESET_AMBIENT:
        return PRESET_AMBIENT[candidate]
        
    # 2. Direct existing path
    if os.path.exists(candidate):
        return candidate
        
    # 3. Check inside 'Assets/Background Audio'
    in_bg_dir = os.path.join(BACKGROUND_AUDIO_DIR, candidate)
    if os.path.exists(in_bg_dir):
        return in_bg_dir
        
    # 4. Check if filename without ext or with ext is in Background Audio
    if os.path.exists(BACKGROUND_AUDIO_DIR):
        for f in os.listdir(BACKGROUND_AUDIO_DIR):
            if f.lower() == candidate.lower() or os.path.splitext(f)[0].lower() == candidate.lower():
                return os.path.join(BACKGROUND_AUDIO_DIR, f)
                
    # 5. Check if candidate is 'latest' or 'custom'
    if candidate.lower() in ("downloaded", "custom", "latest") and os.path.exists(BACKGROUND_AUDIO_DIR):
        files = [f for f in os.listdir(BACKGROUND_AUDIO_DIR) if f.lower().endswith(('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac'))]
        if files:
            files.sort(key=lambda x: os.path.getmtime(os.path.join(BACKGROUND_AUDIO_DIR, x)), reverse=True)
            return os.path.join(BACKGROUND_AUDIO_DIR, files[0])
            
    return None

def resolve_single_background_video(candidate) -> str:
    """
    Resolves a single background video identifier to an absolute or relative file path.
    """
    if not candidate:
        candidate = "candle"
    candidate = str(candidate).strip()
        
    # 1. Preset dictionary match (if file actually exists)
    if candidate in PRESET_VIDEOS and os.path.exists(PRESET_VIDEOS[candidate]):
        return PRESET_VIDEOS[candidate]
        
    # 2. Direct existing path
    if os.path.exists(candidate):
        return candidate
        
    # 3. Check inside 'Assets/videos/Downloaded Videos'
    in_downloaded = os.path.join(DOWNLOADED_VIDEOS_DIR, candidate)
    if os.path.exists(in_downloaded):
        return in_downloaded
        
    # 4. Check if filename without ext or with ext is in Downloaded Videos
    if os.path.exists(DOWNLOADED_VIDEOS_DIR):
        for f in os.listdir(DOWNLOADED_VIDEOS_DIR):
            if f.lower() == candidate.lower() or os.path.splitext(f)[0].lower() == candidate.lower():
                return os.path.join(DOWNLOADED_VIDEOS_DIR, f)
                
    # 5. Check if candidate is 'downloaded' or 'custom' -> take most recent video
    if os.path.exists(DOWNLOADED_VIDEOS_DIR):
        files = [f for f in os.listdir(DOWNLOADED_VIDEOS_DIR) if f.lower().endswith(('.mp4', '.mov', '.webm', '.mkv'))]
        if files:
            files.sort(key=lambda x: os.path.getmtime(os.path.join(DOWNLOADED_VIDEOS_DIR, x)), reverse=True)
            return os.path.join(DOWNLOADED_VIDEOS_DIR, files[0])
            
    raise FileNotFoundError(
        f"Background video not found for: '{candidate}'.\n"
        f"Please check presets or place the video file in '{DOWNLOADED_VIDEOS_DIR}'."
    )

def resolve_background_videos(bg_input) -> list:
    """
    Intelligently resolves background video(s) into a list of valid file paths.
    Supports single video preset/filename, or list of video filenames/paths for multi-clip montage.
    """
    if isinstance(bg_input, dict):
        if "videos" in bg_input and isinstance(bg_input["videos"], list) and len(bg_input["videos"]) > 0:
            resolved = []
            for item in bg_input["videos"]:
                try:
                    res = resolve_single_background_video(item)
                    if res and res not in resolved:
                        resolved.append(res)
                except Exception:
                    pass
            if resolved:
                return resolved
        candidate = bg_input.get("custom_path") or bg_input.get("filename") or bg_input.get("path") or bg_input.get("preset")
        return [resolve_single_background_video(candidate)]
    elif isinstance(bg_input, (list, tuple)):
        resolved = []
        for item in bg_input:
            try:
                res = resolve_single_background_video(item)
                if res and res not in resolved:
                    resolved.append(res)
            except Exception:
                pass
        if resolved:
            return resolved
        candidate = bg_input[0] if bg_input else "candle"
        return [resolve_single_background_video(candidate)]
    else:
        return [resolve_single_background_video(bg_input)]

def resolve_background_video(bg_input):
    vids = resolve_background_videos(bg_input)
    return vids[0] if len(vids) == 1 else vids

def find_local_reciter_audio(reciter_key: str, surah: int, from_ayah: int, to_ayah: int) -> str:
    """
    Checks if user placed local recitation audio in Assets/audio/reciters/<reciter_folder>/
    or Assets/audio/.
    """
    reciter_info = RECITERS.get(reciter_key, {})
    local_name = reciter_info.get("local_folder", "")
    folder_candidates = [local_name, reciter_key]
    
    # 1. Search in dedicated reciter folders inside Assets/audio/reciters/
    for fc in folder_candidates:
        if not fc:
            continue
        sdir = os.path.join(LOCAL_RECITERS_DIR, fc)
        if not os.path.isdir(sdir):
            continue
        files = os.listdir(sdir)
        for f in files:
            fl = f.lower()
            if not fl.endswith(('.mp3', '.wav', '.m4a', '.ogg', '.aac', '.flac')):
                continue
            if f"{surah:03d}_{from_ayah}_{to_ayah}" in fl or f"{surah}_{from_ayah}_{to_ayah}" in fl:
                return os.path.join(sdir, f)
            if from_ayah == to_ayah and (f"{surah:03d}{from_ayah:03d}" in fl or f"{surah}_{from_ayah}" in fl):
                return os.path.join(sdir, f)
                
        # Individual ayah check inside this reciter's folder
        has_all_ayahs = True
        local_ayah_files = []
        for a in range(from_ayah, to_ayah + 1):
            target_code = f"{surah:03d}{a:03d}"
            match = next((os.path.join(sdir, f) for f in files if target_code in f.lower() and f.lower().endswith(('.mp3', '.wav', '.m4a'))), None)
            if match:
                local_ayah_files.append(match)
            else:
                has_all_ayahs = False
                break
        if has_all_ayahs and len(local_ayah_files) == (to_ayah - from_ayah + 1):
            if len(local_ayah_files) == 1:
                return local_ayah_files[0]
            concat_out = os.path.join("Assets", "audio", f"local_{reciter_key}_surah_{surah}_{from_ayah}_{to_ayah}.mp3")
            inputs = []
            for f in local_ayah_files:
                inputs.extend(["-i", f])
            filter_complex = f"concat=n={len(local_ayah_files)}:v=0:a=1[a]"
            cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_complex, "-map", "[a]", concat_out]
            subprocess.run(cmd, capture_output=True, check=True)
            return concat_out

    return None

def fetch_mp3quran_ayat_timing(surah: int, read_id: int) -> List[Dict]:
    """
    Fetches exact millisecond verse timings from MP3Quran API.
    Caches results locally to avoid redundant API requests.
    """
    cache_dir = os.path.join("Assets", "audio", "cache")
    os.makedirs(cache_dir, exist_ok=True)
    cache_file = os.path.join(cache_dir, f"timing_read_{read_id}_surah_{surah:03d}.json")
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
            
    url = f"https://www.mp3quran.net/api/v3/ayat_timing?surah={surah}&read={read_id}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            return data
    except Exception as e:
        print(f"⚠️ Failed to fetch MP3Quran timing for read {read_id}, surah {surah}: {e}")
        return []

def detect_speech_intervals(audio_path: str, noise_db: float = -27.0, min_silence: float = 0.35) -> Tuple[List[Dict], float]:
    """
    Uses FFmpeg silencedetect to identify speech start/end boundaries and inter-verse pauses.
    """
    cmd = ['ffmpeg', '-i', audio_path, '-af', f'silencedetect=noise={noise_db}dB:d={min_silence}', '-f', 'null', '-']
    res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    
    silences = []
    for line in res.stderr.splitlines():
        if 'silence_start:' in line:
            m = re.search(r'silence_start:\s*([\d\.]+)', line)
            if m:
                silences.append({'start': float(m.group(1))})
        elif 'silence_end:' in line:
            m = re.search(r'silence_end:\s*([\d\.]+)\s*\|\s*silence_duration:\s*([\d\.]+)', line)
            if m and silences and 'end' not in silences[-1]:
                silences[-1]['end'] = float(m.group(1))
                silences[-1]['dur'] = float(m.group(2))
                
    dur_cmd = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', audio_path]
    tot_dur = float(subprocess.run(dur_cmd, capture_output=True, text=True).stdout.strip())
    
    speech_blocks = []
    cur = 0.0
    for s in silences:
        s_start = s['start']
        s_end = s.get('end', tot_dur)
        if s_start > cur + 0.15:
            speech_blocks.append({'start': cur, 'end': s_start, 'dur': s_start - cur})
        cur = s_end
    if cur < tot_dur - 0.15:
        speech_blocks.append({'start': cur, 'end': tot_dur, 'dur': tot_dur - cur})
        
    return speech_blocks, tot_dur

def resolve_reciter_reference(custom_audio_path: str) -> int:
    """
    Detects reciter identity from custom audio file name or folder.
    Returns best reciter_id for phonetic alignment (6 for Husary, 7 for Alafasy/Dossari, etc.)
    """
    basename = os.path.basename(custom_audio_path).lower() if custom_audio_path else ""
    if any(k in basename for k in ['حصري', 'husary', 'hosary']):
        return 6 # Mahmoud Khalil Al-Husary
    elif any(k in basename for k in ['منشاوي', 'minshawi', 'menshawy']):
        return 9 # Minshawi Murattal
    elif any(k in basename for k in ['عبدالباسط', 'abdulbasit', 'abdelbasset']):
        return 2 # Abdulbasit Murattal
    elif any(k in basename for k in ['بليلة', 'balilah', 'balila', 'baleelah']):
        return 10 # Sa'ud Ash-Shuraym (Haram Makkah tempo matching Bandar Baleelah)
    elif any(k in basename for k in ['دوسري', 'dossari', 'dussary']):
        return 7 # Yasser Al-Dossari
    elif any(k in basename for k in ['عفاسي', 'alafasy', 'afasy']):
        return 7 # Alafasy
    return 7 # Default standard reference

def compute_aligned_verse_spans(audio_path: str, surah: int, from_ayah: int, to_ayah: int, timing_offset_ms: float = 0.0):
    speech_blocks, total_dur = detect_speech_intervals(audio_path)
    ref_id = resolve_reciter_reference(audio_path)
    total_dur_ms = total_dur * 1000.0
    
    # Fetch reference timestamps
    try:
        audio_info = fetch_chapter_audio_timestamps(reciter_id=ref_id, chapter=surah)
        ts_list = audio_info.get('timestamps', [])
        ts_map = {item['verse_key']: item for item in ts_list}
    except Exception:
        ts_map = {}
        
    num_ayahs = to_ayah - from_ayah + 1
    
    # Case 1: Speech blocks count matches exactly the number of ayahs
    if len(speech_blocks) == num_ayahs:
        spans = {}
        for idx, a in enumerate(range(from_ayah, to_ayah + 1)):
            b = speech_blocks[idx]
            vk = f"{surah}:{a}"
            s_ms = max(0.0, (b['start'] * 1000.0) + timing_offset_ms)
            e_ms = min(total_dur_ms, (b['end'] * 1000.0) + timing_offset_ms)
            spans[vk] = {
                "start_ms": s_ms,
                "end_ms": e_ms,
                "duration_ms": max(100.0, e_ms - s_ms)
            }
        return spans, ref_id, ts_map
        
    # Case 2: Speech blocks count >= num_ayahs (due to waqf pauses within long ayahs)
    if len(speech_blocks) >= num_ayahs and ts_map:
        ref_durs = []
        for a in range(from_ayah, to_ayah + 1):
            vk = f"{surah}:{a}"
            t = ts_map.get(vk)
            d = (t['timestamp_to'] - t['timestamp_from']) if t else 1000.0
            ref_durs.append(d)
        total_ref = sum(ref_durs)
        tot_speech = sum(b['dur'] for b in speech_blocks)
        spans = {}
        blk_idx = 0
        for idx, a in enumerate(range(from_ayah, to_ayah + 1)):
            vk = f"{surah}:{a}"
            target_speech_dur = (ref_durs[idx] / total_ref) * tot_speech
            start_t = speech_blocks[blk_idx]['start']
            end_t = speech_blocks[blk_idx]['end']
            accum_dur = 0.0
            while blk_idx < len(speech_blocks):
                curr_b = speech_blocks[blk_idx]
                end_t = curr_b['end']
                accum_dur += curr_b['dur']
                blk_idx += 1
                remaining_ayahs = num_ayahs - (idx + 1)
                remaining_blocks = len(speech_blocks) - blk_idx
                if remaining_blocks <= remaining_ayahs:
                    break
                if accum_dur >= target_speech_dur * 0.85:
                    break
            s_ms = max(0.0, (start_t * 1000.0) + timing_offset_ms)
            e_ms = min(total_dur_ms, (end_t * 1000.0) + timing_offset_ms)
            spans[vk] = {
                "start_ms": s_ms,
                "end_ms": e_ms,
                "duration_ms": max(100.0, e_ms - s_ms)
            }
        return spans, ref_id, ts_map

    # Case 3: Fallback proportional scaling with leading silence preserved
    initial_silence = speech_blocks[0]['start'] * 1000.0 if speech_blocks else 0.0
    active_dur_ms = total_dur_ms - initial_silence
    ref_durs = {}
    for a in range(from_ayah, to_ayah + 1):
        vk = f"{surah}:{a}"
        t = ts_map.get(vk)
        ref_durs[vk] = max(100.0, float(t['timestamp_to'] - t['timestamp_from'])) if t else 1000.0
    total_ref_ms = sum(ref_durs.values())
    spans = {}
    cur_ms = initial_silence
    for a in range(from_ayah, to_ayah + 1):
        vk = f"{surah}:{a}"
        portion = (ref_durs[vk] / total_ref_ms) if total_ref_ms > 0 else (1.0 / num_ayahs)
        a_dur = portion * active_dur_ms
        s_ms = max(0.0, cur_ms + timing_offset_ms)
        e_ms = min(total_dur_ms, cur_ms + a_dur + timing_offset_ms)
        spans[vk] = {
            "start_ms": s_ms,
            "end_ms": e_ms,
            "duration_ms": max(100.0, e_ms - s_ms)
        }
        cur_ms += a_dur
    return spans, ref_id, ts_map

def generate_ayah_audio(surah: int, from_ayah: int, to_ayah: int, reciter_key: str = "alafasy", output_dir: str = "Assets/audio", custom_audio_path: str = None, timing_offset_ms: float = 0.0) -> Tuple[str, Dict[str, Dict], Optional[int]]:
    """
    Intelligently retrieves or slices recitation audio for the requested Surah and Ayah range:
    1. Checks if custom recording is provided (My Recordings) with automated silence & pause detection.
    2. Checks local folder Assets/audio/reciters/<reciter_folder>/
    3. Fetches verse-by-verse from EveryAyah if supported.
    4. Fetches full Surah from MP3Quran and slices using official MP3Quran ayat timings.
    Returns: (audio_path, ayah_spans, detected_ref_id)
    """
    os.makedirs(output_dir, exist_ok=True)
    reciter_info = RECITERS.get(reciter_key, RECITERS["alafasy"])
    
    # 0. Check custom recitation audio
    if reciter_key == "custom":
        custom_file = custom_audio_path or reciter_info.get("custom_audio_path")
        if not custom_file or not os.path.exists(custom_file):
            rec_dir = os.path.join("Assets", "audio", "my_recordings")
            if os.path.exists(rec_dir):
                candidates = [os.path.join(rec_dir, f) for f in os.listdir(rec_dir) if f.lower().endswith(('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac', '.opus', '.wma'))]
                if candidates:
                    candidates.sort(key=os.path.getmtime, reverse=True)
                    custom_file = candidates[0]
                    
        if custom_file and os.path.exists(custom_file):
            print(f"🎙️ Using Custom User Recitation: {custom_file}")
            spans, detected_ref_id, _ = compute_aligned_verse_spans(
                custom_file, surah, from_ayah, to_ayah, timing_offset_ms=timing_offset_ms
            )
            return custom_file, spans, detected_ref_id

    # 1. Check local audio files
    local_file = find_local_reciter_audio(reciter_key, surah, from_ayah, to_ayah)
    if local_file and os.path.exists(local_file):
        print(f"🎵 Using local reciter audio: {local_file}")
        total_dur_ms = get_media_duration(local_file) * 1000.0
        read_id = reciter_info.get("mp3quran_read_id")
        spans = {}
        if read_id:
            timings = fetch_mp3quran_ayat_timing(surah, read_id)
            v_start = next((x for x in timings if x['ayah'] == from_ayah), None)
            v_end = next((x for x in timings if x['ayah'] == to_ayah), None)
            if v_start and v_end:
                base_ms = v_start['start_time']
                for a in range(from_ayah, to_ayah + 1):
                    entry = next((x for x in timings if x['ayah'] == a), None)
                    if entry:
                        spans[f"{surah}:{a}"] = {
                            "start_ms": entry['start_time'] - base_ms,
                            "end_ms": entry['end_time'] - base_ms,
                            "duration_ms": entry['end_time'] - entry['start_time']
                        }
        if not spans:
            n_ayahs = max(1, to_ayah - from_ayah + 1)
            seg_dur = total_dur_ms / n_ayahs
            for idx, a in enumerate(range(from_ayah, to_ayah + 1)):
                spans[f"{surah}:{a}"] = {
                    "start_ms": idx * seg_dur,
                    "end_ms": (idx + 1) * seg_dur,
                    "duration_ms": seg_dur
                }
        return local_file, spans
        
    reciter_type = reciter_info.get("type", "everyayah")
    
    # 2. EveryAyah verse-by-verse download
    if reciter_type == "everyayah":
        reciter_dir = reciter_info["name"]
        file_list = []
        ayah_spans = {}
        accum_ms = 0.0
        for ayah in range(from_ayah, to_ayah + 1):
            ayah_code = f"{surah:03d}{ayah:03d}.mp3"
            dest_path = os.path.join(output_dir, f"{reciter_key}_{ayah_code}")
            url = f"https://everyayah.com/data/{reciter_dir}/{ayah_code}"
            download_audio_file(url, dest_path)
            file_list.append(dest_path)
            a_dur_ms = get_media_duration(dest_path) * 1000.0
            ayah_spans[f"{surah}:{ayah}"] = {
                "start_ms": accum_ms,
                "end_ms": accum_ms + a_dur_ms,
                "duration_ms": a_dur_ms
            }
            accum_ms += a_dur_ms
            
        if len(file_list) == 1:
            return file_list[0], ayah_spans
            
        concat_output = os.path.join(output_dir, f"{reciter_key}_surah_{surah}_{from_ayah}_{to_ayah}.mp3")
        inputs = []
        for f in file_list:
            inputs.extend(["-i", f])
            
        filter_complex = f"concat=n={len(file_list)}:v=0:a=1[a]"
        cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_complex, "-map", "[a]", concat_output]
        subprocess.run(cmd, capture_output=True, check=True)
        return concat_output, ayah_spans

    # 3. MP3Quran surah download + verse slicing
    elif reciter_type == "mp3quran":
        server = reciter_info["server"]
        surah_code = f"{surah:03d}.mp3"
        surah_dest = os.path.join(output_dir, f"{reciter_key}_{surah_code}")
        url = f"{server}{surah_code}"
        download_audio_file(url, surah_dest)
        
        read_id = reciter_info.get("mp3quran_read_id")
        timings = fetch_mp3quran_ayat_timing(surah, read_id) if read_id else []
        
        sliced_output = os.path.join(output_dir, f"{reciter_key}_surah_{surah}_{from_ayah}_{to_ayah}.mp3")
        
        if timings:
            v_start = next((x for x in timings if x['ayah'] == from_ayah), None)
            v_end = next((x for x in timings if x['ayah'] == to_ayah), None)
            if v_start and v_end:
                slice_start_ms = v_start['start_time']
                slice_end_ms = v_end['end_time']
                start_sec = slice_start_ms / 1000.0
                dur_sec = max(0.5, (slice_end_ms - slice_start_ms) / 1000.0)
                
                cmd = [
                    "ffmpeg", "-y",
                    "-ss", f"{start_sec:.3f}",
                    "-t", f"{dur_sec:.3f}",
                    "-i", surah_dest,
                    "-vn",
                    "-c:a", "libmp3lame",
                    "-q:a", "2",
                    sliced_output
                ]
                subprocess.run(cmd, capture_output=True, check=True)
                
                ayah_spans = {}
                for a in range(from_ayah, to_ayah + 1):
                    entry = next((x for x in timings if x['ayah'] == a), None)
                    if entry:
                        a_start = entry['start_time'] - slice_start_ms
                        a_end = entry['end_time'] - slice_start_ms
                        ayah_spans[f"{surah}:{a}"] = {
                            "start_ms": a_start,
                            "end_ms": a_end,
                            "duration_ms": a_end - a_start
                        }
                return sliced_output, ayah_spans

        # Fallback using Quran.com timestamps if MP3Quran timing not found
        ref_id = reciter_info.get("id", 7)
        audio_info = fetch_chapter_audio_timestamps(reciter_id=ref_id, chapter=surah)
        ts_list = audio_info.get('timestamps', [])
        if ts_list:
            v_start = next((t for t in ts_list if t['verse_key'] == f"{surah}:{from_ayah}"), None)
            v_end = next((t for t in ts_list if t['verse_key'] == f"{surah}:{to_ayah}"), None)
            if v_start and v_end:
                total_file_dur = get_media_duration(surah_dest)
                api_total_ms = ts_list[-1]['timestamp_to']
                scale = total_file_dur / (api_total_ms / 1000.0) if api_total_ms > 0 else 1.0
                
                start_sec = max(0.0, (v_start['timestamp_from'] / 1000.0) * scale)
                dur_sec = max(1.0, ((v_end['timestamp_to'] - v_start['timestamp_from']) / 1000.0) * scale)
                
                cmd = [
                    "ffmpeg", "-y",
                    "-ss", f"{start_sec:.3f}",
                    "-t", f"{dur_sec:.3f}",
                    "-i", surah_dest,
                    "-vn",
                    "-c:a", "libmp3lame",
                    "-q:a", "2",
                    sliced_output
                ]
                subprocess.run(cmd, capture_output=True, check=True)
                
                base_ms = v_start['timestamp_from']
                ayah_spans = {}
                for a in range(from_ayah, to_ayah + 1):
                    t = next((x for x in ts_list if x['verse_key'] == f"{surah}:{a}"), None)
                    if t:
                        ayah_spans[f"{surah}:{a}"] = {
                            "start_ms": (t['timestamp_from'] - base_ms) * scale,
                            "end_ms": (t['timestamp_to'] - base_ms) * scale,
                            "duration_ms": (t['timestamp_to'] - t['timestamp_from']) * scale
                        }
                return sliced_output, ayah_spans
        return surah_dest, {}
        
    else:
        # Fallback to Alafasy if local reciter audio wasn't provided
        print(f"⚠️ Local audio not found for '{reciter_key}'. Falling back to Alafasy...")
        return generate_ayah_audio(surah, from_ayah, to_ayah, reciter_key="alafasy", output_dir=output_dir)

def generate_reel_pipeline(
    surah = 18,
    from_ayah: int = 1,
    to_ayah: int = 2,
    bg_preset_or_path: str = "candle",
    ambient: str = "none",
    ambient_volume: float = 0.15,
    reciter: str = "alafasy",
    font_name: str = "Aref Ruqaa",
    font_size: int = 74,
    glow_blur: float = 1.8,
    fade_in_ms: int = 300,
    fade_out_ms: int = 300,
    transition: str = "fade",
    transition_duration: float = 0.6,
    custom_audio: str = None,
    timing_offset_ms: float = 0.0,
    custom_phrases: list = None,
    position_y: str = "center",
    translation_cfg: dict = None,
    output_path: str = None
):
    # Resolve Surah name / ID
    surah_info = resolve_surah(surah)
    surah_id = surah_info["id"]
    surah_name = surah_info["name_arabic"]
    total_ayahs = surah_info["verses_count"]
    
    if from_ayah < 1:
        from_ayah = 1
    if to_ayah > total_ayahs:
        print(f"⚠️ Adjusted to_ayah from {to_ayah} to {total_ayahs} (Surah {surah_name} has {total_ayahs} ayahs)")
        to_ayah = total_ayahs
    if from_ayah > to_ayah:
        from_ayah = to_ayah

    # Resolve background video(s)
    bg_videos = resolve_background_videos(bg_preset_or_path)
    bg_video = bg_videos if len(bg_videos) > 1 else bg_videos[0]
        
    # Resolve ambient audio (from presets, custom paths, or 'Assets/Background Audio')
    ambient_path = resolve_background_audio(ambient)
            
    print(f"\n==========================================")
    print(f"🎬 Starting Quran Reel Generation Pipeline")
    print(f"📖 Surah: {surah_id} - {surah_name} | Ayahs: {from_ayah} to {to_ayah}")
    print(f"🎙️ Reciter: {reciter} ({RECITERS.get(reciter, {}).get('label', '')})")
    if timing_offset_ms != 0.0:
        print(f"⏱️ Timing Offset: {timing_offset_ms:+.0f}ms")
    if len(bg_videos) > 1:
        print(f"🎞️ Visual Theme: Multi-clip Montage ({len(bg_videos)} clips):")
        for idx, v in enumerate(bg_videos, 1):
            print(f"   [{idx}] {os.path.basename(v)}")
    else:
        print(f"🕯️ Visual Theme: Single Video ({bg_videos[0]})")
    if ambient_path:
        print(f"🌧️ Ambient Sound: {ambient} (vol: {ambient_volume * 100:.0f}%) -> {ambient_path}")
    else:
        print(f"🔇 Ambient Sound: None")
    print(f"🔤 Font: {font_name} (Size: {font_size})")
    print(f"==========================================\n")
    
    FINAL_REELS_DIR = os.path.join("output", "Final Reels")
    SUBTITLES_DIR = os.path.join("output", "subtitles")
    os.makedirs(FINAL_REELS_DIR, exist_ok=True)
    os.makedirs(SUBTITLES_DIR, exist_ok=True)
    
    if output_path is None:
        if isinstance(bg_preset_or_path, (list, tuple)):
            theme_tag = "montage"
        elif bg_preset_or_path in PRESET_VIDEOS:
            theme_tag = bg_preset_or_path
        else:
            theme_tag = "custom"
        output_path = os.path.join(FINAL_REELS_DIR, f"reel_{theme_tag}_surah_{surah_id}_{from_ayah}_{to_ayah}.mp4").replace("\\", "/")
        
    # 1. Fetch Uthmani text and word data
    print("🔹 [1/4] Fetching Quranic text and timestamps...")
    verses = fetch_verse_words(surah_id, from_ayah, to_ayah)
    reciter_info = RECITERS.get(reciter, RECITERS["alafasy"])
    
    # 2. Prepare recitation audio
    print(f"🔹 [2/4] Preparing recitation audio for {reciter_info.get('label', reciter)}...")
    audio_res = generate_ayah_audio(surah_id, from_ayah, to_ayah, reciter_key=reciter, custom_audio_path=custom_audio, timing_offset_ms=timing_offset_ms)
    if isinstance(audio_res, tuple) and len(audio_res) == 3:
        audio_file, ayah_spans, detected_ref_id = audio_res
    else:
        audio_file, ayah_spans = audio_res[0], audio_res[1]
        detected_ref_id = reciter_info.get("id", 7)
    actual_audio_dur = get_media_duration(audio_file)
    
    reciter_id = detected_ref_id or reciter_info.get("id", 7)
    audio_info = fetch_chapter_audio_timestamps(reciter_id=reciter_id, chapter=surah_id)
    ts_map = {item['verse_key']: item for item in audio_info.get('timestamps', [])}
    
    # 3. Build contiguous word timing strictly bounded per-verse
    all_words = []
    
    for v in verses:
        vk = v['verse_key']
        v_span = ayah_spans.get(vk)
        v_words = v.get('words', [])
        if not v_words:
            continue
            
        ts_info = ts_map.get(vk)
        raw_segments = ts_info.get('segments', []) if ts_info else []
        segments = [s for s in raw_segments if isinstance(s, (list, tuple)) and len(s) >= 3]
        
        if v_span:
            v_audio_start = v_span['start_ms']
            v_audio_dur = v_span['duration_ms']
        else:
            v_audio_start = 0.0
            v_audio_dur = (actual_audio_dur * 1000.0) / max(1, len(verses))
            
        if segments:
            effective_segments = segments
            if custom_audio:
                # Detect if custom recording stopped at an intermediate Waqf mark (e.g. ۗ, ۚ, ۘ, ۖ, ۜ)
                waqf_positions = [w['position'] for w in v_words if any(m in w['text'] for m in ['ۗ', 'ۚ', 'ۘ', 'ۖ', 'ۜ'])]
                if waqf_positions:
                    for wp in waqf_positions:
                        sub_segs = [s for s in segments if s[0] <= wp]
                        sub_dur = (sub_segs[-1][2] - sub_segs[0][1])
                        full_dur = (segments[-1][2] - segments[0][1])
                        if full_dur > sub_dur * 1.05 and abs(sub_dur - v_audio_dur) < abs(full_dur - v_audio_dur):
                            print(f"✂️ Detected Waqf cutoff at word position {wp} ('{v_words[wp-1]['text']}') matching custom recording length!")
                            effective_segments = sub_segs
                            break

            ref_start = effective_segments[0][1]
            ref_end = effective_segments[-1][2]
            ref_dur = max(1.0, ref_end - ref_start)
            for pos, seg_start_ms, seg_end_ms in effective_segments:
                w_match = next((w for w in v_words if w['position'] == pos), None)
                if w_match:
                    frac_s = (seg_start_ms - ref_start) / ref_dur
                    frac_e = (seg_end_ms - ref_start) / ref_dur
                    all_words.append({
                        'text': w_match['text'],
                        'start_ms': v_audio_start + (frac_s * v_audio_dur),
                        'end_ms': v_audio_start + (frac_e * v_audio_dur),
                        'verse_key': vk
                    })
        else:
            total_chars = max(1, sum(len(w['text']) for w in v_words))
            cur_ms = v_audio_start
            for w in v_words:
                w_dur = (len(w['text']) / total_chars) * v_audio_dur
                all_words.append({
                    'text': w['text'],
                    'start_ms': cur_ms,
                    'end_ms': cur_ms + w_dur,
                    'verse_key': vk
                })
                cur_ms += w_dur
        
    # 4. Segment into 2-4 word phrases
    print("🔹 [3/4] Segmenting verses into rhythmic phrases (2-4 words)...")
    if custom_phrases and isinstance(custom_phrases, list) and len(custom_phrases) > 0:
        parsed_phrases = []
        for cp in custom_phrases:
            if isinstance(cp, dict) and "text" in cp:
                s_ms = cp.get("start_ms")
                if s_ms is None and "start" in cp:
                    s_ms = float(cp["start"]) * 1000.0
                e_ms = cp.get("end_ms")
                if e_ms is None and "end" in cp:
                    e_ms = float(cp["end"]) * 1000.0
                if s_ms is not None and e_ms is not None:
                    parsed_phrases.append({
                        "text": cp["text"],
                        "start_ms": s_ms,
                        "end_ms": e_ms
                    })
        # Validate that custom phrases match words in the requested verses
        clean_verse_chars = set(c for w in all_words for c in w['text'] if c.strip())
        matches_surah = parsed_phrases and any(any(c in clean_verse_chars for c in cp['text']) for cp in parsed_phrases)
        if parsed_phrases and matches_surah:
            print(f"📄 Using {len(parsed_phrases)} custom timestamped phrases from config...")
            phrases = parsed_phrases
        else:
            phrases = segment_words_into_phrases(all_words, max_words=4, target_duration_ms=3500)
    else:
        phrases = segment_words_into_phrases(all_words, max_words=4, target_duration_ms=3500)
    for i, p in enumerate(phrases, 1):
        dur = (p['end_ms'] - p['start_ms']) / 1000.0
        print(f"   Phrase {i}: [{dur:.1f}s] {p['text']}")
        
    # 5. Generate ASS Subtitles with RTL correction + optional translation layer
    translation_events = []
    trans_lang = "en"
    trans_font_size = 42
    if isinstance(translation_cfg, dict) and translation_cfg.get("enabled"):
        trans_lang = str(translation_cfg.get("language") or "en").lower()
        trans_font_size = int(translation_cfg.get("font_size") or 42)
        if trans_lang != "none":
            try:
                print(f"🌍 Fetching '{trans_lang}' verse translations...")
                trans_map = fetch_verse_translations(surah_id, from_ayah, to_ayah, trans_lang)
                # Align translation events to each verse's active span
                for a_num in range(from_ayah, to_ayah + 1):
                    vk = f"{surah_id}:{a_num}"
                    t_text = trans_map.get(vk)
                    if not t_text:
                        continue
                    v_span = ayah_spans.get(vk)
                    if v_span:
                        translation_events.append({
                            "text": t_text,
                            "start_ms": v_span["start_ms"],
                            "end_ms": v_span["end_ms"],
                            "verse_key": vk
                        })
                    else:
                        v_p = [p for p in phrases if p.get("verse_key") == vk]
                        if v_p:
                            translation_events.append({
                                "text": t_text,
                                "start_ms": v_p[0]["start_ms"],
                                "end_ms": v_p[-1]["end_ms"],
                                "verse_key": vk
                            })
            except Exception as te:
                print(f"⚠️ Could not fetch translation: {te}")

    print("🔹 [4/4] Generating ASS subtitle file and rendering final video...")
    ass_path = os.path.join(SUBTITLES_DIR, f"subtitles_surah_{surah_id}_{from_ayah}_{to_ayah}.ass").replace("\\", "/")
    write_ass_file(
        output_path=ass_path,
        phrases=phrases,
        font_name=font_name,
        font_size=font_size,
        fade_in_ms=fade_in_ms,
        fade_out_ms=fade_out_ms,
        glow_blur=glow_blur,
        position_y=position_y,
        translation_events=translation_events or None,
        translation_font_size=trans_font_size,
        translation_lang=trans_lang
    )
    
    # 6. Render with FFmpeg (including ambient sound layer if specified)
    success = render_reel(
        bg_video_path=bg_video,
        audio_path=audio_file,
        ass_path=ass_path,
        output_path=output_path,
        fonts_dir="fonts",
        ambient_audio_path=ambient_path,
        ambient_volume=ambient_volume,
        dark_vignette=True,
        transition=transition,
        transition_duration=transition_duration,
        crf=19,
        preset="fast"
    )
    
    if success:
        total_dur = get_media_duration(output_path)
        print(f"\n🎉 Reel successfully created!")
        print(f"📍 Location: {os.path.abspath(output_path)}")
        print(f"⏱️ Duration: {total_dur:.1f}s | Resolution: 1080x1920 (9:16)")
        return output_path
    else:
        print("\n❌ Failed to render reel.")
        return None

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Generate Quran Reels in Dark Minimalist Style")
    parser.add_argument("--config", type=str, default=None, help="Path to JSON configuration file")
    parser.add_argument("--surah", type=str, default="18", help="Surah number or name (e.g. 18, 'الكهف', 'سورة الملك')")
    parser.add_argument("--from-ayah", type=int, default=1, help="Starting Ayah number")
    parser.add_argument("--to-ayah", type=int, default=2, help="Ending Ayah number")
    parser.add_argument("--bg", type=str, default="candle", help="Background preset: 'candle', 'rain', 'forest', or custom video path")
    parser.add_argument("--ambient", type=str, default="none", help="Ambient sound preset: 'none', 'rain', 'nature', 'birds', 'wind'")
    parser.add_argument("--ambient-vol", type=float, default=0.15, help="Ambient sound volume (0.05 to 0.40)")
    parser.add_argument("--reciter", type=str, default="alafasy", help="Reciter: 'alafasy', 'dossari', 'rifai'")
    parser.add_argument("--font", type=str, default="Aref Ruqaa", help="Font family name (e.g. 'Aref Ruqaa', 'خط مشق', 'خط إجازة', 'Amiri', 'Amiri Quran')")
    parser.add_argument("--size", type=int, default=74, help="Font size")
    parser.add_argument("--out", type=str, default=None, help="Output MP4 path")
    parser.add_argument("--transition", type=str, default="fade", help="Video transition: 'fade', 'crossfade', 'none'")
    parser.add_argument("--transition-dur", type=float, default=0.6, help="Transition duration in seconds")
    parser.add_argument("--custom-audio", type=str, default=None, help="Path to custom user recitation recording")
    parser.add_argument("--timing-offset", type=float, default=0.0, help="Timing offset in seconds (e.g. -0.2 for earlier, 0.2 for later)")
    
    args = parser.parse_args()
    
    surah = args.surah
    from_ayah = args.from_ayah
    to_ayah = args.to_ayah
    bg = args.bg
    ambient = args.ambient
    ambient_vol = args.ambient_vol
    reciter = args.reciter
    font = args.font
    size = args.size
    out = args.out
    transition = args.transition
    transition_dur = args.transition_dur
    custom_audio = args.custom_audio
    timing_offset_ms = args.timing_offset * 1000.0
    
    if args.config and os.path.exists(args.config):
        import json
        with open(args.config, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        surah = cfg.get("surah") if cfg.get("surah") is not None else cfg.get("surah_name", surah)
        ayah_range = cfg.get("ayah_range", [from_ayah, to_ayah])
        if isinstance(ayah_range, list) and len(ayah_range) == 2:
            from_ayah, to_ayah = ayah_range[0], ayah_range[1]
        reciter = cfg.get("reciter", reciter)
        if reciter == "custom":
            custom_audio = cfg.get("custom_audio_path") or cfg.get("custom_audio") or cfg.get("audio", {}).get("custom_audio_path") or cfg.get("audio", {}).get("custom_recording", custom_audio)
            if custom_audio and not os.path.isabs(custom_audio) and not os.path.exists(custom_audio):
                candidate = os.path.join("Assets", "audio", "my_recordings", os.path.basename(custom_audio))
                if os.path.exists(candidate):
                    custom_audio = candidate
        else:
            custom_audio = None
                
        timing_offset_val = cfg.get("timing_offset", cfg.get("timing_offset_ms", 0.0))
        if abs(float(timing_offset_val)) > 5.0:
            timing_offset_ms = float(timing_offset_val)
        else:
            timing_offset_ms = float(timing_offset_val) * 1000.0
        
        # Background & Ambient
        bg_cfg = cfg.get("background", {})
        if isinstance(bg_cfg, dict):
            if "videos" in bg_cfg and isinstance(bg_cfg["videos"], list) and len(bg_cfg["videos"]) > 0:
                bg = bg_cfg["videos"]
            else:
                bg = bg_cfg.get("custom_path") or bg_cfg.get("filename") or bg_cfg.get("path") or bg_cfg.get("preset", bg)
            transition = bg_cfg.get("transition", transition)
            transition_dur = float(bg_cfg.get("transition_duration", transition_dur))
        elif isinstance(bg_cfg, (list, tuple)):
            bg = bg_cfg
        elif isinstance(bg_cfg, str):
            bg = bg_cfg
            
        audio_cfg = cfg.get("audio", {})
        if isinstance(audio_cfg, dict):
            ambient = audio_cfg.get("ambient_filename") or audio_cfg.get("ambient_path") or audio_cfg.get("ambient_preset", ambient)
            ambient_vol = audio_cfg.get("ambient_volume", ambient_vol)
            
        font = cfg.get("typography", {}).get("font_family", font) if isinstance(cfg.get("typography"), dict) else cfg.get("font", font)
        size = cfg.get("typography", {}).get("font_size", size) if isinstance(cfg.get("typography"), dict) else cfg.get("size", size)
        glow_blur = cfg.get("typography", {}).get("glow_blur", 1.8) if isinstance(cfg.get("typography"), dict) else 1.8
        fade_in = cfg.get("typography", {}).get("fade_in_ms", 300) if isinstance(cfg.get("typography"), dict) else 300
        fade_out = cfg.get("typography", {}).get("fade_out_ms", 300) if isinstance(cfg.get("typography"), dict) else 300
        position_y = cfg.get("typography", {}).get("position_y", "center") if isinstance(cfg.get("typography"), dict) else "center"
        translation_cfg = cfg.get("translation") if isinstance(cfg.get("translation"), dict) else None
        out = cfg.get("output_path", out)
        custom_phrases = cfg.get("phrases")
        print(f"📄 Loaded parameters from config: {args.config}")
        
        # Allow CLI explicit overrides over config
        import sys
        if "--font" in sys.argv: font = args.font
        if "--size" in sys.argv: size = args.size
        if "--out" in sys.argv: out = args.out
        if "--reciter" in sys.argv: reciter = args.reciter
        if "--transition" in sys.argv: transition = args.transition
        if "--transition-dur" in sys.argv: transition_dur = args.transition_dur
        if "--custom-audio" in sys.argv: custom_audio = args.custom_audio
        if "--timing-offset" in sys.argv: timing_offset_ms = args.timing_offset * 1000.0
    else:
        glow_blur = 1.8
        fade_in = 300
        fade_out = 300
        position_y = "center"
        translation_cfg = None
        custom_phrases = None

    generate_reel_pipeline(
        surah=surah,
        from_ayah=from_ayah,
        to_ayah=to_ayah,
        bg_preset_or_path=bg,
        ambient=ambient,
        ambient_volume=ambient_vol,
        reciter=reciter,
        font_name=font,
        font_size=size,
        glow_blur=glow_blur,
        fade_in_ms=fade_in,
        fade_out_ms=fade_out,
        transition=transition,
        transition_duration=transition_dur,
        custom_audio=custom_audio,
        timing_offset_ms=timing_offset_ms,
        custom_phrases=custom_phrases,
        position_y=position_y,
        translation_cfg=translation_cfg,
        output_path=out
    )
