"""
Phrase Segmenter for Quranic Verses.
Groups contiguous word-by-word timestamps into natural 2-4 word phrases
ideal for Reels reading pace (2.5s - 4.5s per phrase).
"""
from typing import List, Dict

def segment_words_into_phrases(words_with_timing: List[Dict], max_words: int = 5, target_duration_ms: int = 4000) -> List[Dict]:
    """
    Groups words into natural phrases based on word count, duration, and strict verse boundaries.
    Never mixes words from different verses in the same phrase.
    Each item in words_with_timing should have:
      - text: str
      - start_ms: int
      - end_ms: int
      - verse_key: optional str (e.g. '56:1')
    """
    if not words_with_timing:
        return []
        
    phrases = []
    
    # Group words by verse first
    verses_groups = []
    current_vk = None
    current_verse_words = []
    
    for w in words_with_timing:
        vk = w.get('verse_key')
        if vk != current_vk and current_verse_words:
            verses_groups.append(current_verse_words)
            current_verse_words = []
        current_vk = vk
        current_verse_words.append(w)
    if current_verse_words:
        verses_groups.append(current_verse_words)
        
    for v_words in verses_groups:
        # If verse is relatively short (up to 5-6 words), keep it as a single phrase
        if len(v_words) <= max_words:
            phrase_text = " ".join(w['text'] for w in v_words)
            phrases.append({
                'text': phrase_text,
                'start_ms': v_words[0]['start_ms'],
                'end_ms': v_words[-1]['end_ms'],
                'word_count': len(v_words),
                'verse_key': v_words[0].get('verse_key')
            })
            continue
            
        # For longer verses, segment within this verse
        cur_phrase = []
        for word in v_words:
            # Natural rhetorical split before coordinating conjunction 'و' if current phrase is already >= 2 words & >= 1.5s
            if cur_phrase and word['text'].startswith(('وَ', 'و')) and len(cur_phrase) >= 2 and (word['start_ms'] - cur_phrase[0]['start_ms'] >= 1500):
                phrases.append({
                    'text': " ".join(w['text'] for w in cur_phrase),
                    'start_ms': cur_phrase[0]['start_ms'],
                    'end_ms': cur_phrase[-1]['end_ms'],
                    'word_count': len(cur_phrase),
                    'verse_key': cur_phrase[0].get('verse_key')
                })
                cur_phrase = []

            cur_phrase.append(word)
            cur_dur = word['end_ms'] - cur_phrase[0]['start_ms']
            has_waqf = any(char in word['text'] for char in ['ۜ', 'ۚ', 'ۗ', 'ۘ', 'ۖ', '۩'])
            reached_limit = len(cur_phrase) >= max_words
            reached_duration = (len(cur_phrase) >= 3 and cur_dur >= target_duration_ms)
            
            if reached_limit or reached_duration or has_waqf:
                phrases.append({
                    'text': " ".join(w['text'] for w in cur_phrase),
                    'start_ms': cur_phrase[0]['start_ms'],
                    'end_ms': cur_phrase[-1]['end_ms'],
                    'word_count': len(cur_phrase),
                    'verse_key': cur_phrase[0].get('verse_key')
                })
                cur_phrase = []
                
        if cur_phrase:
            phrase_text = " ".join(w['text'] for w in cur_phrase)
            if len(cur_phrase) <= 2 and phrases and phrases[-1].get('verse_key') == cur_phrase[0].get('verse_key'):
                # Merge small tail into preceding phrase within the same verse
                phrases[-1]['text'] += " " + phrase_text
                phrases[-1]['end_ms'] = cur_phrase[-1]['end_ms']
                phrases[-1]['word_count'] += len(cur_phrase)
            else:
                phrases.append({
                    'text': phrase_text,
                    'start_ms': cur_phrase[0]['start_ms'],
                    'end_ms': cur_phrase[-1]['end_ms'],
                    'word_count': len(cur_phrase),
                    'verse_key': cur_phrase[0].get('verse_key')
                })
                
    return phrases
