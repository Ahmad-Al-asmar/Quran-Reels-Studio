"""
Quran Reels Studio — Standalone Desktop App Wrapper.
Keeps 100% of the Studio UI & backend intact while launching it as a dedicated
desktop application window (no browser tabs or address bar).

Launch priority:
  1. Native pywebview window (if installed via: pip install pywebview)
  2. Chromium App Mode (Brave / Edge / Chrome / Chromium / Vivaldi / Opera)
     — Zero extra pip packages required!
  3. Default system browser fallback.
"""
import argparse
import os
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

APP_TITLE = "Quran Reels Studio"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(BASE_DIR, "cache", "desktop_profile")
DEFAULT_WIDTH = 1420
DEFAULT_HEIGHT = 900
MIN_WIDTH = 1060
MIN_HEIGHT = 680


def _is_port_open(host: str, port: int, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _wait_for_server(url: str, timeout: float = 8.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as resp:
                if resp.status < 500:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def _start_embedded_server(port: int):
    """Starts local_bridge's ThreadingTCPServer in a daemon thread."""
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)
    import local_bridge

    local_bridge._ensure_directories()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", port), local_bridge.BridgeHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def _find_chromium_browser():
    """Returns path to an installed Chromium-based browser supporting --app mode."""
    candidates = []

    if sys.platform.startswith("win"):
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        lad = os.environ.get("LOCALAPPDATA", "")
        candidates.extend([
            os.path.join(pf, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
            os.path.join(pf86, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
            os.path.join(lad, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
            os.path.join(pf86, r"Microsoft\Edge\Application\msedge.exe"),
            os.path.join(pf, r"Microsoft\Edge\Application\msedge.exe"),
            os.path.join(lad, r"Microsoft\Edge\Application\msedge.exe"),
            os.path.join(pf, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(pf86, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(lad, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(lad, r"Vivaldi\Application\vivaldi.exe"),
            os.path.join(lad, r"Programs\Opera\opera.exe"),
        ])
        for cmd in ("brave", "msedge", "chrome", "chromium", "vivaldi"):
            w = shutil.which(cmd)
            if w:
                candidates.append(w)
    elif sys.platform == "darwin":
        candidates.extend([
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Vivaldi.app/Contents/MacOS/Vivaldi",
        ])
    else:
        for cmd in (
            "brave-browser",
            "brave",
            "google-chrome",
            "google-chrome-stable",
            "chromium",
            "chromium-browser",
            "microsoft-edge",
            "vivaldi",
        ):
            w = shutil.which(cmd)
            if w:
                candidates.append(w)

    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def _has_pywebview() -> bool:
    try:
        import webview  # noqa: F401
        return True
    except Exception:
        return False


def _launch_pywebview(url: str) -> None:
    import webview

    webview.create_window(
        APP_TITLE,
        url,
        width=DEFAULT_WIDTH,
        height=DEFAULT_HEIGHT,
        min_size=(MIN_WIDTH, MIN_HEIGHT),
        background_color="#000000",
        text_select=True,
    )
    webview.start()


def _launch_chromium_app(browser_exe: str, url: str) -> None:
    os.makedirs(PROFILE_DIR, exist_ok=True)
    cmd = [
        browser_exe,
        f"--app={url}",
        f"--user-data-dir={PROFILE_DIR}",
        f"--window-size={DEFAULT_WIDTH},{DEFAULT_HEIGHT}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=Translate",
    ]
    proc = subprocess.Popen(
        cmd,
        cwd=BASE_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()


def main() -> int:
    parser = argparse.ArgumentParser(description="Quran Reels Studio Desktop App")
    parser.add_argument("--port", type=int, default=8000, help="Local bridge port (default: 8000)")
    parser.add_argument("--mode", choices=["auto", "webview", "app", "browser"], default="auto")
    parser.add_argument("--check", action="store_true", help="Print detected launch mode and exit")
    args = parser.parse_args()

    os.chdir(BASE_DIR)
    url = f"http://127.0.0.1:{args.port}"
    has_webview = _has_pywebview()
    chromium_exe = _find_chromium_browser()

    if args.mode == "auto":
        chosen = "webview" if has_webview else ("app" if chromium_exe else "browser")
    else:
        chosen = args.mode

    if args.check:
        print(f"BASE_DIR={BASE_DIR}")
        print(f"PORT_OPEN={_is_port_open('127.0.0.1', args.port)}")
        print(f"PYWEBVIEW={has_webview}")
        print(f"CHROMIUM={chromium_exe or 'none'}")
        print(f"CHOSEN_MODE={chosen}")
        return 0

    httpd = None
    if not _is_port_open("127.0.0.1", args.port):
        httpd = _start_embedded_server(args.port)
        _wait_for_server(f"{url}/api/info", timeout=8.0)

    try:
        if chosen == "webview" and has_webview:
            _launch_pywebview(url)
        elif chosen == "app" and chromium_exe:
            _launch_chromium_app(chromium_exe, url)
        else:
            webbrowser.open(url)
            if httpd is not None:
                print(f"{APP_TITLE} is running at {url} — Press Ctrl+C to quit.")
                while True:
                    time.sleep(1.0)
    except KeyboardInterrupt:
        pass
    finally:
        if httpd is not None:
            try:
                httpd.shutdown()
                httpd.server_close()
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
