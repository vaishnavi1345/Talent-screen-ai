"""
TalentScreen AI — HR Interview Screener Launcher
══════════════════════════════════════════════════
Runs the web app in your browser instantly.

    python launch.py

NO pip install needed — uses Python built-in server!
"""

import os
import webbrowser
import http.server
import socketserver
import threading

PORT = 7000

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

def open_browser():
    import time; time.sleep(0.9)
    webbrowser.open(f"http://localhost:{PORT}/index.html")

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    threading.Thread(target=open_browser, daemon=True).start()
    print("""
  ╔══════════════════════════════════════════════════════╗
  ║   🎯  TalentScreen AI — HR Interview Screener        ║
  ║                                                      ║
  ║   URL:  http://localhost:7000/index.html             ║
  ║   Mode: Full offline (AIML + Python)                 ║
  ║                                                      ║
  ║   6 Roles × 10 Questions = 60 interview questions    ║
  ║   Scoring engine with keyword matching               ║
  ║   Report card + charts + history tracking            ║
  ║                                                      ║
  ║   Press Ctrl+C to stop                               ║
  ╚══════════════════════════════════════════════════════╝
""")
    with socketserver.TCPServer(("", PORT), QuietHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n  ✅ Server stopped. Good luck with your interviews!\n")

if __name__ == "__main__":
    main()
