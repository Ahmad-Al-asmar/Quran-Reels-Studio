"""
Quran API client for fetching Uthmani text, translations, and timestamps.
Uses the official Quran.com API v4.
"""
import urllib.request
import json
import os
import re

HEADERS = {'User-Agent': 'AntigravityReels/1.0'}

def fetch_verse_words(chapter: int, start_ayah: int, end_ayah: int):
    """
    Fetches word-by-word Uthmani text for a range of ayahs.
    """
    verses = []
    # Fetch verses with full Uthmani text for words
    url = f"https://api.quran.com/api/v4/verses/by_chapter/{chapter}?words=true&word_fields=text_uthmani&per_page=150"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        
    for v in data.get('verses', []):
        ayah_num = int(v['verse_key'].split(':')[1])
        if start_ayah <= ayah_num <= end_ayah:
            clean_words = []
            for w in v.get('words', []):
                # Word text may be in 'text_uthmani' or 'text'
                w_text = w.get('text_uthmani') or w.get('text') or ''
                if w.get('char_type_name') != 'end' and w_text:
                    clean_words.append({
                        'position': w.get('position'),
                        'text': w_text,
                        'verse_key': v['verse_key']
                    })
            verses.append({
                'verse_key': v['verse_key'],
                'ayah': ayah_num,
                'words': clean_words,
                'full_text': " ".join(w['text'] for w in clean_words)
            })
    return verses

def fetch_chapter_audio_timestamps(reciter_id: int, chapter: int):
    """
    Fetches audio URL and segment timestamps for a reciter and chapter.
    Reciter IDs:
      7 = Mishari Rashid Alafasy
    """
    url = f"https://api.quran.com/api/v4/chapter_recitations/{reciter_id}/{chapter}?segments=true"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    return data.get('audio_file', {})

def download_audio_file(url: str, output_path: str):
    """Downloads audio file from URL if not already present."""
    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        return output_path
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp, open(output_path, 'wb') as f:
        f.write(resp.read())
    return output_path

if __name__ == '__main__':
    verses = fetch_verse_words(18, 1, 2)
    print(f"Fetched {len(verses)} verses:")
    for v in verses:
        print(f"[{v['verse_key']}] {v['full_text']}")
