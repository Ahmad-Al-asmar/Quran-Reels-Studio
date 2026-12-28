"""
ASS Subtitle Generator for Quranic Reels.
Implements the Dark Minimalist Aesthetic:
- Center alignment (\\pos(540,960))
- Smooth Fade In / Fade Out (\\fad(250,250))
- Soft drop shadow and clean white typography
- Native HarfBuzz OpenType RTL text handling
"""
import os
from typing import List, Dict

FONT_NAME_MAP = {
    # Aref Ruqaa
    "Aref Ruqaa": "Aref Ruqaa",
    "ArefRuqaa": "Aref Ruqaa",
    "خط الرقعة": "Aref Ruqaa",
    "رقعة": "Aref Ruqaa",
    # AGA Mashq V2
    "خط مشق": "AGA Mashq V2 مشق",
    "مشق": "AGA Mashq V2 مشق",
    "AGA Mashq": "AGA Mashq V2 مشق",
    "AGA Mashq V2": "AGA Mashq V2 مشق",
    "AGA Mashq V2 مشق": "AGA Mashq V2 مشق",
    "Mashq": "AGA Mashq V2 مشق",
    # Arabic Ejaza
    "خط إجازة": "Arabic Ejaza",
    "إجازة": "Arabic Ejaza",
    "Arabic Ejaza": "Arabic Ejaza",
    "ArabicEjaza": "Arabic Ejaza",
    "Ejaza": "Arabic Ejaza",
    # DecoType Naskh Variants
    "Deco Type Naskh Variants": "DecoType Naskh Variants",
    "DecoType Naskh Variants": "DecoType Naskh Variants",
    "DecoType Naskh": "DecoType Naskh Variants",
    "خط ديكو نسخ": "DecoType Naskh Variants",
    "ديكو نسخ": "DecoType Naskh Variants",
    # Farsi Simple Bold
    "Farsi Simple Bold": "Farsi Simple Bold",
    "Farsi Simple": "Farsi Simple Bold",
    "خط فارسي بسيط": "Farsi Simple Bold",
    "فارسي بسيط": "Farsi Simple Bold",
    "فارسي": "Farsi Simple Bold",
    # GE Thuluth
    "GEThuluth": "GE Thuluth",
    "GE Thuluth": "GE Thuluth",
    "GE Thuluth Light": "GE Thuluth",
    "خط ثلث": "GE Thuluth",
    "ثلث": "GE Thuluth",
    "ثلث رفيع": "GE Thuluth",
    # Standard Arabic Fonts
    "Amiri": "Amiri",
    "Amiri Quran": "Amiri Quran",
    "Othmani": "Othmani",
    "خط عثماني": "Othmani",
    "Cairo": "Cairo",
    "Reem Kufi": "Reem Kufi",
    "Scheherazade New": "Scheherazade New",
    "Marhey": "Marhey"
}

def ms_to_ass_time(ms: int) -> str:
    """Converts milliseconds to ASS timestamp format H:MM:SS.cc"""
    total_seconds = ms / 1000.0
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = total_seconds % 60
    return f"{hours}:{minutes:02d}:{seconds:05.2f}"

def generate_ass_content(
    phrases: List[Dict],
    font_name: str = "Aref Ruqaa",
    font_size: int = 80,
    fade_in_ms: int = 250,
    fade_out_ms: int = 250,
    glow_blur: float = 1.5,
    pos_x: int = 540,
    pos_y: int = 960,
    **kwargs
) -> str:
    """
    Generates ASS subtitle file string.
    """
    # Map user/display font names to exact libass/HarfBuzz font family names
    resolved_font_name = FONT_NAME_MAP.get(font_name.strip(), font_name.strip())

    # For a 1080x1920 vertical canvas (PlayResY: 1920):
    # Standard UI slider sizes (typically 50-130 pt) are scaled to match the 1920 vertical resolution.
    # Sizes <= 130 are scaled by ~2.6x (e.g. 74 -> 192, 90 -> 256) so text fills 55%-75% of the frame.
    # Amiri Quran has large vertical diacritic margins, so it receives an extra optical boost.
    if font_size <= 130:
        multiplier = 2.85 if "Quran" in resolved_font_name else 2.6
        effective_font_size = int(font_size * multiplier)
    else:
        effective_font_size = font_size

    # Spacing MUST be 0 to keep HarfBuzz Arabic OpenType ligatures connected
    header = f"""[Script Info]
Title: Quran Reel Subtitles (Dark Minimalist)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: QuranStyle,{resolved_font_name},{effective_font_size},&H00FFFFFF,&H000000FF,&H80000000,&H90000000,0,0,0,0,100,100,0,0,1,1.5,4,5,50,50,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for item in phrases:
        start_str = ms_to_ass_time(item['start_ms'])
        end_str = ms_to_ass_time(item['end_ms'])
        text = item['text'].strip()
        
        # Tags: \fad(fade_in, fade_out)\pos(x, y)
        tags = f"{{\\fad({fade_in_ms},{fade_out_ms})\\pos({pos_x},{pos_y})}}"
        line = f"Dialogue: 0,{start_str},{end_str},QuranStyle,,0,0,0,,{tags}{text}"
        events.append(line)
        
    return header + "\n".join(events) + "\n"

def write_ass_file(output_path: str, phrases: List[Dict], **kwargs) -> str:
    """Writes phrases to an ASS file."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    content = generate_ass_content(phrases, **kwargs)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return output_path
