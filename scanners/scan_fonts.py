"""
Dynamic Font Discovery and Metadata Scanner for Quran Reels Studio.
Scans the 'fonts/' folder and extracts authentic TrueType / OpenType font family names.
"""
import os
import json
import struct
from typing import List, Dict, Any, Optional

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = os.path.join(PROJECT_ROOT, "fonts")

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
            if "aref" in f_low:
                arabic_label = "Aref Ruqaa (رقعة - ريفرنس ✦)"
            elif "mashq" in f_low:
                arabic_label = "خط مشق (AGA Mashq - خط أصيل ✦)"
            elif "ejaza" in f_low:
                arabic_label = "خط إجازة (Arabic Ejaza - فاخر ✦)"
            elif "decotype" in f_low or "ديكو" in filename:
                arabic_label = "Deco Type Naskh Variants (نسخ ديكو ✦)"
            elif "farsi" in f_low or "fars" in f_low:
                arabic_label = "Farsi Simple Bold (فارسي عريض ✦)"
            elif "amiri" in f_low:
                arabic_label = f"Amiri ({family})"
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
