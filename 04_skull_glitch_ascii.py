"""
Reel 4: Laughing RGB-Glitch ASCII Skull
Turns the skull movement from Skull.mp4 into an interactive RGB-glitch ASCII animation.

Usage:
  python 04_skull_glitch_ascii.py --tab   # Opens in browser tab
  python 04_skull_glitch_ascii.py         # Clean borderless app window
"""

import argparse
import functools
import http.server
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def find_chromium_browser() -> str | None:
    candidates = [
        Path(os.environ.get("ProgramFiles", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LocalAppData", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Microsoft/Edge/Application/msedge.exe",
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    return shutil.which("chrome") or shutil.which("msedge")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tab", action="store_true", help="Open in normal browser tab.")
    parser.add_argument("--smoke-test", action="store_true", help="Verify server startup and files, then exit.")
    args = parser.parse_args()

    html_file = BASE_DIR / "skull_ascii.html"
    if not html_file.is_file():
        print(f"Missing simulation file: {html_file}", file=sys.stderr)
        sys.exit(1)

    handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        url = f"http://127.0.0.1:{port}/skull_ascii.html"

        if args.smoke_test:
            print(f"SKULL_ASCII_READY:{url}")
            return

        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()

        browser_exe = find_chromium_browser()
        print(f"Launching RGB-Glitch ASCII Skull at {url}")
        print("Controls: [Left-Click/G] Glitch burst | [Mouse] Tilt | [Space] Pause/Play | [R] Replay | [F] Fullscreen")

        if browser_exe and not args.tab:
            proc = subprocess.Popen([browser_exe, f"--app={url}", "--window-size=1280,800"])
            try:
                proc.wait()
            except KeyboardInterrupt:
                proc.terminate()
        else:
            webbrowser.open(url)
            try:
                thread.join()
            except KeyboardInterrupt:
                pass
        httpd.shutdown()


if __name__ == "__main__":
    main()
