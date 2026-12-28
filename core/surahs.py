"""
Surah metadata and name lookup helpers for Quran Reels Generator.
"""
import json
import os
import re

SURAHS_FILE = os.path.join(os.path.dirname(__file__), "surahs_data.json")

with open(SURAHS_FILE, "r", encoding="utf-8") as f:
    SURAHS_LIST = json.load(f)

SURAHS_BY_ID = {s["id"]: s for s in SURAHS_LIST}

def normalize_arabic(text: str) -> str:
    """Removes tatweel, diacritics, and normalizes alefs."""
    text = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", text)
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    text = text.replace("ة", "ه").replace("ى", "ي")
    text = text.strip()
    return text

def resolve_surah(input_val) -> dict:
    """
    Resolves input (int or string name) to Surah dict:
    Examples:
      18 -> Al-Kahf
      "18" -> Al-Kahf
      "الكهف" -> Al-Kahf
      "سورة الكهف" -> Al-Kahf
      "Al-Kahf" -> Al-Kahf
      "الملك" -> Al-Mulk
      "الرحمن" -> Ar-Rahman
    """
    if isinstance(input_val, int):
        if input_val in SURAHS_BY_ID:
            return SURAHS_BY_ID[input_val]
        raise ValueError(f"Invalid Surah number: {input_val} (must be 1-114)")
        
    s_str = str(input_val).strip()
    if s_str.isdigit():
        num = int(s_str)
        if num in SURAHS_BY_ID:
            return SURAHS_BY_ID[num]
        raise ValueError(f"Invalid Surah number: {num}")

    # Clean input
    clean_in = s_str
    if clean_in.startswith("سورة"):
        clean_in = clean_in[4:].strip()
        
    norm_in = normalize_arabic(clean_in)

    # 1. First pass: EXACT match in Arabic names
    for s in SURAHS_LIST:
        norm_name = normalize_arabic(s["name_arabic"])
        if norm_in == norm_name:
            return s
            
    # 2. Second pass: EXACT match in English/Simple names
    clean_lower = clean_in.lower().replace("al-", "").replace("surah", "").strip()
    for s in SURAHS_LIST:
        s_simple = s["name_simple"].lower().replace("al-", "").strip()
        if clean_lower == s_simple:
            return s

    # 3. Third pass: Substring match in Arabic names (only if >= 3 characters)
    if len(norm_in) >= 3:
        for s in SURAHS_LIST:
            norm_name = normalize_arabic(s["name_arabic"])
            if norm_in in norm_name:
                return s

    raise ValueError(f"Could not find Surah matching: '{input_val}'")
