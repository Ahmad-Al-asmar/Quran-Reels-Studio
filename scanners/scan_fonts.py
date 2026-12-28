"""
Dynamic Font Discovery and Metadata Scanner for Quran Reels Studio.
Scans the 'fonts/' folder and extracts authentic TrueType / OpenType font family names.
"""
import os
import json
import struct
import urllib.request
from typing import List, Dict, Any, Optional

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = os.path.join(PROJECT_ROOT, "fonts")

_GF_BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl"

# Curated extra SIL OFL fonts downloadable on demand from Google Fonts (static TTFs only)
DOWNLOADABLE_FONT_CATALOG: List[Dict[str, str]] = [
    {
        "id": "aref-ruqaa-ink",
        "font_family": "Aref Ruqaa Ink",
        "filename": "ArefRuqaaInk-Regular.ttf",
        "label": "Aref Ruqaa Ink (رقعة حبرية)",
        "style": "Ruqaa / Ink",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/arefruqaaink/ArefRuqaaInk-Regular.ttf",
    },
    {
        "id": "lateef-bold",
        "font_family": "Lateef Bold",
        "filename": "Lateef-Bold.ttf",
        "label": "Lateef Bold (نسخ عريض هادئ)",
        "style": "Naskh / Bold",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/lateef/Lateef-Bold.ttf",
    },
    {
        "id": "harmattan-bold",
        "font_family": "Harmattan Bold",
        "filename": "Harmattan-Bold.ttf",
        "label": "Harmattan Bold (نسخ واضح عريض)",
        "style": "Naskh / Bold",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/harmattan/Harmattan-Bold.ttf",
    },
    {
        "id": "lalezar",
        "font_family": "Lalezar",
        "filename": "Lalezar-Regular.ttf",
        "label": "Lalezar (عناوين عريضة قوية)",
        "style": "Display",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/lalezar/Lalezar-Regular.ttf",
    },
    {
        "id": "ibm-plex-arabic",
        "font_family": "IBM Plex Sans Arabic",
        "filename": "IBMPlexSansArabic-Bold.ttf",
        "label": "IBM Plex Arabic (حديث أنيق)",
        "style": "Modern",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/ibmplexsansarabic/IBMPlexSansArabic-Bold.ttf",
    },
    {
        "id": "tajawal-bold",
        "font_family": "Tajawal",
        "filename": "Tajawal-Bold.ttf",
        "label": "Tajawal Bold (بسيط ونظيف)",
        "style": "Modern",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/tajawal/Tajawal-Bold.ttf",
    },
    {
        "id": "almarai-bold",
        "font_family": "Almarai",
        "filename": "Almarai-Bold.ttf",
        "label": "Almarai Bold (معاصر واضح)",
        "style": "Modern",
        "license": "SIL OFL",
        "url": f"{_GF_BASE}/almarai/Almarai-Bold.ttf",
    },
]

def get_font_catalog_status() -> Dict[str, Any]:
    os.makedirs(FONTS_DIR, exist_ok=True)
    existing = set(os.listdir(FONTS_DIR))
    items = []
    for entry in DOWNLOADABLE_FONT_CATALOG:
        items.append({
            **entry,
            "installed": entry["filename"] in existing,
        })
    return {
        "status": "ok",
        "catalog": items,
        "external": [
            {
                "id": "kfgqpc-hafs",
                "label": "KFGQPC Uthmanic Script Hafs (مجمع الملك فهد)",
                "license": "Free non-modified redistribution",
                "url": "https://qurancomplex.gov.sa/",
            }
        ],
    }

def download_catalog_font(font_id: str) -> Dict[str, Any]:
    entry = next((e for e in DOWNLOADABLE_FONT_CATALOG if e["id"] == font_id), None)
    if not entry:
        raise ValueError(f"Unknown font id: {font_id}")
    os.makedirs(FONTS_DIR, exist_ok=True)
    dest = os.path.join(FONTS_DIR, os.path.basename(entry["filename"]))
    req = urllib.request.Request(entry["url"], headers={"User-Agent": "QuranReelsStudio/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    if len(data) < 1024:
        raise ValueError("Downloaded font file appears invalid")
    with open(dest, "wb") as f:
        f.write(data)
    scanned = scan_fonts()
    target = next((ft for ft in scanned.get("fonts", []) if ft["filename"] == entry["filename"]), None)
    return {
        "status": "ok",
        "id": font_id,
        "filename": entry["filename"],
        "font": target or {"font_family": entry["font_family"], "filename": entry["filename"]},
        "total": scanned.get("total", 0),
    }

def extract_ttf_names(file_path: str) -> Dict[str, str]:
    """
    Parses TrueType / OpenType font header & 'name' table in pure Python.
    Extracts Font Family (nameID 1) and Full Name (nameID 4).
    """
    results = {"font_family": "", "full_name": ""}
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            
        if len(data) < 12:
            return results
            
        sfnt_version, num_tables = struct.unpack(">IH", data[:6])
        name_offset = None
        for i in range(num_tables):
            entry = data[12 + i * 16 : 12 + (i + 1) * 16]
            tag = entry[:4]
            if tag == b"name":
                name_offset = struct.unpack(">I", entry[8:12])[0]
                break
                
        if not name_offset or name_offset + 6 > len(data):
            return results
            
        format_ver, count, string_offset = struct.unpack(">HHH", data[name_offset : name_offset + 6])
        strings_start = name_offset + string_offset
        names = {}
        
        for i in range(count):
            rec_offset = name_offset + 6 + i * 12
            if rec_offset + 12 > len(data):
                break
            rec = data[rec_offset : rec_offset + 12]
            platform_id, encoding_id, language_id, name_id, length, offset = struct.unpack(">HHHHHH", rec)
            
            str_start = strings_start + offset
            str_end = str_start + length
            if str_end > len(data):
                continue
            str_data = data[str_start:str_end]
            
            val = None
            if platform_id == 3 or (platform_id == 0 and b"\x00" in str_data):
                try:
                    val = str_data.decode("utf-16-be").strip()
                except Exception:
                    pass
            elif platform_id == 1:
                try:
                    val = str_data.decode("latin1").strip()
                except Exception:
                    pass
            if not val:
                try:
                    val = str_data.decode("utf-8", errors="ignore").strip()
                except Exception:
                    pass
                    
            if val and name_id not in names:
                names[name_id] = val
                
        # 1: Font Family, 4: Full Font Name
        results["font_family"] = names.get(1) or names.get(4) or ""
        results["full_name"] = names.get(4) or names.get(1) or ""
    except Exception as e:
        pass
        
    return results

def scan_fonts() -> Dict[str, Any]:
    """
    Scans the 'fonts/' directory and returns a structured list of available fonts.
    """
    if not os.path.exists(FONTS_DIR):
        os.makedirs(FONTS_DIR, exist_ok=True)
        
    font_entries = []
    seen_names = set()
    
    # Priority order for preferred display
    priority_order = [
        "Aref Ruqaa",
        "AGA Mashq",
        "Arabic Ejaza",
        "Amiri",
        "Amiri Quran",
        "DecoType Naskh",
        "Farsi Simple Bold",
        "GE Thuluth"
    ]

    files = [f for f in os.listdir(FONTS_DIR) if f.lower().endswith((".ttf", ".otf", ".woff", ".woff2"))]
    files.sort(key=lambda x: os.path.getmtime(os.path.join(FONTS_DIR, x)), reverse=True)

    for filename in files:
        full_path = os.path.join(FONTS_DIR, filename)
        try:
            stat = os.stat(full_path)
            size = stat.st_size
            mtime = stat.st_mtime
            
            ttf_meta = extract_ttf_names(full_path)
            base_name = os.path.splitext(filename)[0]
            
            # Resolve clean family name
            family = ttf_meta.get("font_family")
            full_name = ttf_meta.get("full_name") or family or base_name
            
            if not family or len(family) < 2:
                family = base_name.replace("-", " ").replace("_", " ")
                
            # Clean up common garbage or encoding artifacts
            family = family.replace("ãÔÞ", "").strip()
            full_name = full_name.replace("ãÔÞ", "").strip()

            # Friendly Arabic label mapping if applicable
            arabic_label = None
            f_low = family.lower()
            if "aref" in f_low and "ink" in f_low:
                arabic_label = "Aref Ruqaa Ink (رقعة حبرية ✦)"
            elif "aref" in f_low:
                arabic_label = "Aref Ruqaa (رقعة - ريفرنس ✦)"
            elif "scheherazade" in f_low:
                arabic_label = "Scheherazade New (نسخ قرآني واضح ✦)"
            elif "lateef" in f_low:
                arabic_label = "Lateef (نسخ انسيابي هادئ ✦)"
            elif "harmattan" in f_low:
                arabic_label = "Harmattan (نسخ واسع مريح ✦)"
            elif "gulzar" in f_low:
                arabic_label = "Gulzar (نسخ مخطوطات فاخر ✦)"
            elif "mirza" in f_low:
                arabic_label = "Mirza (خط يدوي دافئ ✦)"
            elif "katibeh" in f_low:
                arabic_label = "Katibeh (مخطوطة شرقية ✦)"
            elif "rakkas" in f_low:
                arabic_label = "Rakkas (عريض سينمائي ✦)"
            elif "alkalami" in f_low:
                arabic_label = "Alkalami (خط قصب تراثي ✦)"
            elif "lalezar" in f_low:
                arabic_label = "Lalezar (عناوين قوية)"
            elif "ibm plex" in f_low:
                arabic_label = "IBM Plex Arabic (حديث أنيق)"
            elif "tajawal" in f_low:
                arabic_label = "Tajawal (عربي نظيف)"
            elif "almarai" in f_low:
                arabic_label = "Almarai (معاصر واضح)"
            elif "mashq" in f_low:
                arabic_label = "خط مشق (AGA Mashq - خط أصيل ✦)"
            elif "ejaza" in f_low:
                arabic_label = "خط إجازة (Arabic Ejaza - فاخر ✦)"
            elif "decotype" in f_low or "ديكو" in filename:
                arabic_label = "Deco Type Naskh Variants (نسخ ديكو ✦)"
            elif "farsi" in f_low or "fars" in f_low:
                arabic_label = "Farsi Simple Bold (فارسي عريض ✦)"
            elif "amiri quran" in f_low:
                arabic_label = "Amiri Quran (رسم مصحف ✦)"
            elif "amiri" in f_low:
                arabic_label = "Amiri (نسخ كلاسيكي ✦)"
            elif "thuluth" in f_low or "ثلث" in filename:
                arabic_label = "GE Thuluth (خط الثلث ✦)"
            else:
                arabic_label = f"{family} ({filename})"

            font_entries.append({
                "filename": filename,
                "font_family": family,
                "full_name": full_name,
                "display_label": arabic_label,
                "url": f"/fonts/{filename}",
                "size_bytes": size,
                "size_formatted": f"{size / 1024:.1f} KB",
                "modified_time": mtime
            })
        except Exception as e:
            print(f"⚠️ Error reading font {filename}: {e}")

    # Deduplicate display while keeping all valid families
    unique_fonts = []
    seen = set()
    for entry in font_entries:
        key = (entry["font_family"], entry["filename"])
        if key not in seen:
            seen.add(key)
            unique_fonts.append(entry)

    res_data = {
        "status": "ok",
        "total": len(unique_fonts),
        "fonts_dir": os.path.abspath(FONTS_DIR),
        "fonts": unique_fonts
    }

    # Save cache file so system_design.html can read it directly even without backend
    cache_dir = os.path.join(PROJECT_ROOT, "cache")
    os.makedirs(cache_dir, exist_ok=True)
    target_path = os.path.join(cache_dir, "fonts_cache.json")
    try:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(res_data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

    return res_data

if __name__ == "__main__":
    data = scan_fonts()
    print(f"Found {data['total']} fonts in {data['fonts_dir']}:")
    for f in data["fonts"]:
        print(f"  • {f['font_family']:<25} | {f['display_label']:<35} | {f['filename']}")
