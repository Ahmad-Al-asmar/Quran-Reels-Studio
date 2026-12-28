"""
Local Bridge Server for Quran Reels Studio.
Serves the UI at http://localhost:8000 and provides real-time API endpoints for:
- Live scanning of 'Assets/videos/Downloaded Videos'
- Direct auto-saving and loading of 'reel_config.json'
"""
import os
import sys
import json
import time
import platform
import threading
import http.server
import socketserver
import subprocess
from scanners.scan_downloaded_videos import scan_downloaded_videos, DOWNLOADED_DIR
from scanners.scan_background_audio import scan_background_audio, BACKGROUND_AUDIO_DIR
from scanners.scan_my_recordings import scan_my_recordings, MY_RECORDINGS_DIR
from scanners.scan_fonts import scan_fonts, FONTS_DIR
import base64

PORT = 8000

RENDER_LOCK = threading.Lock()
RENDER_STATE = {
    "status": "idle",
    "running": False,
    "progress": 0,
    "stage": "",
    "detail": "",
    "output_file": "",
    "error": "",
    "started_at": 0.0
}

def _open_folder_native(folder: str):
    system = platform.system()
    if system == "Windows":
        os.startfile(folder)
    elif system == "Darwin":
        subprocess.Popen(["open", folder])
    else:
        subprocess.Popen(["xdg-open", folder])

def _ensure_directories():
    for d in [
        DOWNLOADED_DIR,
        BACKGROUND_AUDIO_DIR,
        MY_RECORDINGS_DIR,
        FONTS_DIR,
        "cache",
        os.path.join("output", "Final Reels"),
        os.path.join("output", "subtitles"),
    ]:
        os.makedirs(d, exist_ok=True)

def _run_render_worker():
    global RENDER_STATE
    cmd = [sys.executable, "-u", "generate_reel.py", "--config", "reel_config.json"]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    output_lines = []
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            bufsize=1
        )

        # Smooth progress ticker during FFmpeg rendering phase
        def _ticker():
            while proc.poll() is None:
                time.sleep(1.0)
                with RENDER_LOCK:
                    if not RENDER_STATE["running"]:
                        break
                    if 62 <= RENDER_STATE["progress"] < 94:
                        RENDER_STATE["progress"] += 1

        threading.Thread(target=_ticker, daemon=True).start()

        for raw_line in proc.stdout:
            line = raw_line.strip()
            if not line:
                continue
            output_lines.append(line)
            with RENDER_LOCK:
                RENDER_STATE["detail"] = line
                if "[1/4]" in line:
                    RENDER_STATE["progress"] = 15
                    RENDER_STATE["stage"] = "جاري جلب الآيات والتوقيتات..."
                elif "[2/4]" in line:
                    RENDER_STATE["progress"] = 30
                    RENDER_STATE["stage"] = "جاري تجهيز ومزامنة الصوت..."
                elif "[3/4]" in line:
                    RENDER_STATE["progress"] = 48
                    RENDER_STATE["stage"] = "جاري تقسيم الآيات إلى عبارات..."
                elif "[4/4]" in line:
                    RENDER_STATE["progress"] = 60
                    RENDER_STATE["stage"] = "جاري إنشاء ملف الترجمة والبدء بالرندرة..."
                elif "Rendering Reel" in line:
                    RENDER_STATE["progress"] = max(RENDER_STATE["progress"], 65)
                    RENDER_STATE["stage"] = "جاري رندرة الفيديو عبر FFmpeg..."
                elif "SUCCESS! Output saved to:" in line:
                    RENDER_STATE["progress"] = 98
                    RENDER_STATE["output_file"] = line.split("SUCCESS! Output saved to:", 1)[1].strip()
                    RENDER_STATE["stage"] = "تم حفظ الفيديو النهائي بنجاح!"

        proc.wait()
        with RENDER_LOCK:
            RENDER_STATE["running"] = False
            if proc.returncode == 0:
                RENDER_STATE["status"] = "done"
                RENDER_STATE["progress"] = 100
                RENDER_STATE["stage"] = "تم إنتاج وتصدير الفيديو بنجاح!"
            else:
                RENDER_STATE["status"] = "error"
                RENDER_STATE["error"] = "\n".join(output_lines[-15:]) or "Render failed"
                RENDER_STATE["stage"] = "حدث خطأ أثناء الرندرة"
    except Exception as e:
        with RENDER_LOCK:
            RENDER_STATE["running"] = False
            RENDER_STATE["status"] = "error"
            RENDER_STATE["error"] = str(e)
            RENDER_STATE["stage"] = "تعذر تشغيل عملية الرندرة"

class BridgeHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Enable CORS for all local browser requests
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.path = '/system_design.html'
            return super().do_GET()

        if self.path.startswith('/api/scan_videos'):
            try:
                data = scan_downloaded_videos()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/scan_audio'):
            try:
                data = scan_background_audio()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/scan_recordings'):
            try:
                data = scan_my_recordings()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/fonts/catalog'):
            try:
                from scanners.scan_fonts import get_font_catalog_status
                data = get_font_catalog_status()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        if self.path.startswith('/api/scan_fonts'):
            try:
                data = scan_fonts()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/info'):
            info = {
                "status": "ok",
                "dirs": {
                    "fonts": os.path.abspath(FONTS_DIR),
                    "recordings": os.path.abspath(MY_RECORDINGS_DIR),
                    "audio": os.path.abspath(BACKGROUND_AUDIO_DIR),
                    "videos": os.path.abspath(DOWNLOADED_DIR),
                    "reels": os.path.abspath(os.path.join("output", "Final Reels")),
                }
            }
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(info, ensure_ascii=False).encode('utf-8'))
            return

        if self.path.startswith('/api/open_folder'):
            try:
                import urllib.parse
                qs = urllib.parse.urlparse(self.path).query
                params = urllib.parse.parse_qs(qs)
                target = params.get('dir', ['recordings'])[0]
                if target == 'recordings':
                    folder = os.path.abspath(MY_RECORDINGS_DIR)
                elif target == 'audio':
                    folder = os.path.abspath(BACKGROUND_AUDIO_DIR)
                elif target == 'videos':
                    folder = os.path.abspath(DOWNLOADED_DIR)
                elif target == 'fonts':
                    folder = os.path.abspath(FONTS_DIR)
                elif target == 'reels':
                    folder = os.path.abspath(os.path.join("output", "Final Reels"))
                else:
                    folder = os.path.abspath(".")
                os.makedirs(folder, exist_ok=True)
                _open_folder_native(folder)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'ok', 'opened': folder}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/outputs'):
            try:
                final_dir = os.path.join("output", "Final Reels")
                os.makedirs(final_dir, exist_ok=True)
                reels = []
                for f in os.listdir(final_dir):
                    if f.lower().endswith(('.mp4', '.mov', '.webm', '.mkv')):
                        fp = os.path.join(final_dir, f)
                        sz = os.path.getsize(fp) / (1024 * 1024)
                        mt = os.path.getmtime(fp)
                        reels.append({
                            "filename": f,
                            "path": f"output/Final Reels/{f}",
                            "size_mb": round(sz, 2),
                            "modified": mt
                        })
                reels.sort(key=lambda x: x["modified"], reverse=True)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({"directory": "output/Final Reels", "count": len(reels), "reels": reels}, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/verses'):
            try:
                import math
                import re
                import urllib.parse
                from core.quran_api import fetch_verse_words

                tashkeel_re = re.compile(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]')
                dangling_raw = {
                    'من', 'لمن', 'عن', 'في', 'فى', 'على', 'إلى', 'الى', 'مع', 'حتى',
                    'ان', 'أن', 'إن', 'إنا', 'انا', 'أنهم', 'إنهم', 'انه', 'إنه', 'وإن', 'وان',
                    'ما', 'وما', 'بما', 'فيما', 'عما', 'مما', 'لما', 'لا', 'ولا', 'فلا', 'إلا', 'الا',
                    'بل', 'قد', 'لقد', 'لن', 'لم', 'ثم', 'أو', 'او', 'أم', 'ام', 'كي', 'لكي',
                    'بين', 'عند', 'لدن', 'فوق', 'تحت', 'قبل', 'بعد', 'نحو', 'مثل', 'غير',
                    'كل', 'بعض', 'ذو', 'ذات', 'أهل', 'رب', 'يوم', 'يا', 'أيها', 'ايها',
                    'لعلكم', 'لعلهم', 'كأن', 'كان', 'فإن', 'فان', 'منهم', 'الذى', 'الذي', 'التى', 'التي',
                    'الذين', 'اللائي', 'أولئك', 'هو', 'هي', 'هم', 'هن', 'نحن', 'أنت', 'أنتم',
                    'وهم', 'وهو', 'وهي', 'فهم', 'فهو', 'لهم', 'اليك', 'إليك', 'عليك', 'علينا', 'إلينا', 'لنا', 'له', 'لها'
                }

                def _norm_ar(w):
                    s = tashkeel_re.sub('', w).strip()
                    return s.replace('ٱ', 'ا').replace('إ', 'ا').replace('أ', 'ا').replace('آ', 'ا')

                dangling_norm = {_norm_ar(x) for x in dangling_raw}

                def _is_dangling(w):
                    nw = _norm_ar(w)
                    return len(nw) <= 2 or nw in dangling_norm

                def _split_segment_balanced(seg):
                    n = len(seg)
                    if n <= 5:
                        return [seg]
                    k = max(2, math.ceil(n / 5))
                    while k > 1 and n / k < 2.2:
                        k -= 1
                    base, rem = divmod(n, k)
                    sizes = [base + (1 if i < rem else 0) for i in range(k)]
                    chunks, idx = [], 0
                    for s in sizes:
                        chunks.append(seg[idx:idx + s])
                        idx += s
                    # Shift dangling prepositions/particles to the start of the next phrase
                    for i in range(len(chunks) - 1):
                        if len(chunks[i]) >= 3 and _is_dangling(chunks[i][-1]):
                            chunks[i + 1].insert(0, chunks[i].pop())
                    # Ensure no single-word orphan chunk remains
                    merged = []
                    for ch in chunks:
                        if len(ch) == 1 and merged:
                            merged[-1].extend(ch)
                        else:
                            merged.append(ch)
                    if len(merged) >= 2 and len(merged[0]) == 1:
                        merged[1] = merged[0] + merged[1]
                        merged.pop(0)
                    return merged

                def _split_words_balanced(words):
                    if not words:
                        return []
                    waqf_marks = ('ۜ', 'ۚ', 'ۗ', 'ۘ', 'ۖ', '۩')
                    raw_segs, cur = [], []
                    for w in words:
                        cur.append(w)
                        if any(m in w for m in waqf_marks):
                            raw_segs.append(cur)
                            cur = []
                    if cur:
                        raw_segs.append(cur)
                    segs = []
                    for s in raw_segs:
                        if len(s) == 1 and segs:
                            segs[-1].extend(s)
                        else:
                            segs.append(s)
                    if len(segs) >= 2 and len(segs[0]) == 1:
                        segs[1] = segs[0] + segs[1]
                        segs.pop(0)
                    out = []
                    for s in segs:
                        out.extend(_split_segment_balanced(s))
                    return out

                qs = urllib.parse.urlparse(self.path).query
                params = urllib.parse.parse_qs(qs)
                surah = int(params.get('surah', [1])[0])
                from_ayah = int(params.get('from', [1])[0])
                to_ayah = int(params.get('to', [from_ayah])[0])
                if from_ayah > to_ayah:
                    from_ayah, to_ayah = to_ayah, from_ayah
                to_ayah = min(to_ayah, from_ayah + 20)
                verses = fetch_verse_words(surah, from_ayah, to_ayah)
                phrases = []
                for v in verses:
                    words = [w['text'] for w in v.get('words', []) if w.get('text')]
                    for chunk in _split_words_balanced(words):
                        est = max(2.2, min(6.0, round(len(chunk) * 0.85, 1)))
                        phrases.append({"text": " ".join(chunk), "duration": f"{est}s", "verse_key": v.get("verse_key", "")})
                payload = {"status": "ok", "surah": surah, "from": from_ayah, "to": to_ayah, "phrases": phrases}
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(payload, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        if self.path.startswith('/api/translations'):
            try:
                import urllib.parse
                from core.quran_api import fetch_verse_translations, TRANSLATION_EDITIONS
                qs = urllib.parse.urlparse(self.path).query
                params = urllib.parse.parse_qs(qs)
                surah = int(params.get('surah', [1])[0])
                from_ayah = int(params.get('from', [1])[0])
                to_ayah = int(params.get('to', [from_ayah])[0])
                lang = (params.get('lang', ['en'])[0] or 'en').lower()
                if from_ayah > to_ayah:
                    from_ayah, to_ayah = to_ayah, from_ayah
                to_ayah = min(to_ayah, from_ayah + 20)
                translations = fetch_verse_translations(surah, from_ayah, to_ayah, lang)
                payload = {
                    "status": "ok",
                    "surah": surah,
                    "from": from_ayah,
                    "to": to_ayah,
                    "lang": lang,
                    "dir": TRANSLATION_EDITIONS.get(lang, {"dir": "ltr"})["dir"],
                    "translations": translations
                }
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(payload, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        if self.path.startswith('/api/render_status'):
            with RENDER_LOCK:
                snapshot = dict(RENDER_STATE)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(snapshot, ensure_ascii=False).encode('utf-8'))
            return

        if self.path.startswith('/api/config'):
            try:
                cfg_path = 'reel_config.json'
                if os.path.exists(cfg_path):
                    with open(cfg_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                else:
                    content = '{}'
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        return super().do_GET()

    def do_POST(self):
        if self.path.startswith('/api/upload_recording'):
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length)
                payload = json.loads(body.decode('utf-8'))
                filename = payload.get('filename', 'custom_recitation.mp3')
                filename = os.path.basename(filename)
                b64_data = payload.get('data', '')
                if ',' in b64_data:
                    b64_data = b64_data.split(',', 1)[1]
                raw_bytes = base64.b64decode(b64_data)
                
                os.makedirs(MY_RECORDINGS_DIR, exist_ok=True)
                save_path = os.path.join(MY_RECORDINGS_DIR, filename)
                with open(save_path, 'wb') as f:
                    f.write(raw_bytes)
                    
                scanned = scan_my_recordings()
                target_rec = next((r for r in scanned.get('recordings', []) if r['filename'] == filename), None)
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({
                    'status': 'ok',
                    'filename': filename,
                    'path': save_path.replace('\\', '/'),
                    'info': target_rec or {}
                }, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/fonts/download'):
            try:
                from scanners.scan_fonts import download_catalog_font
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                req_data = json.loads(body)
                font_id = str(req_data.get('id') or '').strip()
                res = download_catalog_font(font_id)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(res, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}, ensure_ascii=False).encode('utf-8'))
            return

        if self.path.startswith('/api/upload_font'):
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                req_data = json.loads(body)
                filename = req_data.get('filename')
                b64_content = req_data.get('content')
                
                if not filename or not b64_content:
                    raise ValueError("Missing font filename or content")
                    
                raw_bytes = base64.b64decode(b64_content)
                os.makedirs(FONTS_DIR, exist_ok=True)
                save_path = os.path.join(FONTS_DIR, filename)
                with open(save_path, 'wb') as f:
                    f.write(raw_bytes)
                    
                scanned = scan_fonts()
                target_font = next((ft for ft in scanned.get('fonts', []) if ft['filename'] == filename), None)
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({
                    'status': 'ok',
                    'filename': filename,
                    'font': target_font or {'font_family': filename, 'filename': filename}
                }, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/config'):
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                # Validate JSON
                parsed = json.loads(body)
                with open('reel_config.json', 'w', encoding='utf-8') as f:
                    json.dump(parsed, f, indent=2, ensure_ascii=False)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'ok', 'saved': True}).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        if self.path.startswith('/api/render'):
            try:
                with RENDER_LOCK:
                    if RENDER_STATE["running"]:
                        snapshot = dict(RENDER_STATE)
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/json; charset=utf-8')
                        self.end_headers()
                        self.wfile.write(json.dumps(snapshot, ensure_ascii=False).encode('utf-8'))
                        return
                    RENDER_STATE.update({
                        "status": "running",
                        "running": True,
                        "progress": 5,
                        "stage": "جاري بدء عملية الرندرة...",
                        "detail": "Starting pipeline...",
                        "output_file": "",
                        "error": "",
                        "started_at": time.time()
                    })
                threading.Thread(target=_run_render_worker, daemon=True).start()
                with RENDER_LOCK:
                    snapshot = dict(RENDER_STATE)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps(snapshot, ensure_ascii=False).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()

if __name__ == '__main__':
    _ensure_directories()
    # Allow port reuse and concurrent requests (for render progress polling)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", PORT), BridgeHandler) as httpd:
        print(f"==================================================")
        print(f" Quran Reels Studio Local Bridge Server Active!")
        print(f" URL: http://localhost:{PORT}")
        print(f" Direct API: http://localhost:{PORT}/api/scan_videos")
        print(f" Auto-Save: http://localhost:{PORT}/api/config")
        print(f"==================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Server shutting down.")
