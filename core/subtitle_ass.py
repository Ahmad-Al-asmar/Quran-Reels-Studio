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
    # Standard & Curated SIL OFL Arabic Fonts
    "Amiri": "Amiri",
    "Amiri Quran": "Amiri Quran",
    "Scheherazade New": "Scheherazade New",
    "Lateef": "Lateef",
    "Harmattan": "Harmattan",
    "Gulzar": "Gulzar",
    "Mirza": "Mirza",
    "Katibeh": "Katibeh",
    "Rakkas": "Rakkas",
    "Alkalami": "Alkalami",
    "Aref Ruqaa Ink": "Aref Ruqaa Ink",
    "Lalezar": "Lalezar",
    "IBM Plex Sans Arabic": "IBM Plex Sans Arabic",
    "Tajawal": "Tajawal",
    "Almarai": "Almarai",
    "Othmani": "Othmani",
    "خط عثماني": "Othmani",
    "Cairo": "Cairo",
    "Reem Kufi": "Reem Kufi",
    "Marhey": "Marhey"
}

def ms_to_ass_time(ms: int) -> str:
    """Converts milliseconds to ASS timestamp format H:MM:SS.cc"""
    total_seconds = ms / 1000.0
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = total_seconds % 60
    return f"{hours}:{minutes:02d}:{seconds:05.2f}"

def _hex_to_ass_color(hex_color: str, alpha_hex: str = "18") -> str:
    """Converts #RRGGBB hex to ASS &HAABBGGRR format."""
    c = (hex_color or "#E2E8F0").strip().lstrip("#")
    if len(c) != 6:
        return f"&H{alpha_hex}F0E8E2"
    r, g, b = c[0:2], c[2:4], c[4:6]
    return f"&H{alpha_hex}{b}{g}{r}".upper()

def generate_ass_content(
    phrases: List[Dict],
    font_name: str = "Aref Ruqaa",
    font_size: int = 80,
    fade_in_ms: int = 250,
    fade_out_ms: int = 250,
    glow_blur: float = 1.5,
    pos_x: int = 540,
    pos_y: int = 960,
    position_y: str = "center",
    translation_events: List[Dict] = None,
    translation_font_size: int = 42,
    translation_lang: str = "en",
    translation_color: str = "#E2E8F0",
    **kwargs
) -> str:
    """
    Generates ASS subtitle file string with optional secondary translation layer.
    """
    # Map user/display font names to exact libass/HarfBuzz font family names
    resolved_font_name = FONT_NAME_MAP.get(font_name.strip(), font_name.strip())

    # Vertical anchor mapping
    if position_y == "top":
        pos_y = 540
    elif position_y == "bottom":
        pos_y = 1320
    else:
        pos_y = 900 if translation_events else 960

    # For a 1080x1920 vertical canvas (PlayResY: 1920):
    if font_size <= 130:
        multiplier = 2.85 if "Quran" in resolved_font_name else 2.6
        effective_font_size = int(font_size * multiplier)
    else:
        effective_font_size = font_size

    trans_font = "Amiri" if str(translation_lang).lower() == "ur" else "Segoe UI"
    trans_ass_color = _hex_to_ass_color(translation_color, "14")
    trans_y = min(1720, pos_y + 230)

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
Style: TransStyle,{trans_font},{int(translation_font_size)},{trans_ass_color},&H000000FF,&H90000000,&H90000000,0,0,0,0,100,100,0,0,1,1.2,2.5,8,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for item in phrases:
        start_str = ms_to_ass_time(item['start_ms'])
        end_str = ms_to_ass_time(item['end_ms'])
        text = item['text'].strip()
        tags = f"{{\\fad({fade_in_ms},{fade_out_ms})\\pos({pos_x},{pos_y})}}"
        line = f"Dialogue: 0,{start_str},{end_str},QuranStyle,,0,0,0,,{tags}{text}"
        events.append(line)

    if translation_events:
        for titem in translation_events:
            t_text = (titem.get('text') or '').strip()
            if not t_text:
                continue
            start_str = ms_to_ass_time(titem['start_ms'])
            end_str = ms_to_ass_time(titem['end_ms'])
            tags = f"{{\\fad({fade_in_ms},{fade_out_ms})\\pos({pos_x},{trans_y})}}"
            events.append(f"Dialogue: 1,{start_str},{end_str},TransStyle,,0,0,0,,{tags}{t_text}")

    return header + "\n".join(events) + "\n"

def write_ass_file(output_path: str, phrases: List[Dict], **kwargs) -> str:
    """Writes phrases to an ASS file."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    content = generate_ass_content(phrases, **kwargs)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return output_path
