#!/usr/bin/env python3
"""秘密花园 - 静态文件 + 留言 API 服务器"""
import json
import os
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
MSG_FILE = ROOT / "messages.json"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080


def load_messages():
    if MSG_FILE.exists():
        try:
            return json.loads(MSG_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_messages(msgs):
    MSG_FILE.write_text(json.dumps(msgs, ensure_ascii=False, indent=2), encoding="utf-8")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path == "/api/messages":
            msgs = load_messages()
            body = json.dumps(msgs, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", len(body))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/api/messages":
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            persona = data.get("persona", "")
            content = data.get("content", "").strip()
            if persona not in ("pig", "sheep") or not content:
                body = b'{"error":"invalid"}'
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", len(body))
                self.end_headers()
                self.wfile.write(body)
                return
            msgs = load_messages()
            from datetime import datetime, timezone, timedelta
            tz = timezone(timedelta(hours=8))
            msgs.insert(0, {
                "persona": persona,
                "content": content,
                "time": datetime.now(tz).isoformat()
            })
            save_messages(msgs)
            body = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", len(body))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"🌷 秘密花园已开放 → http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 再见 ~")
        server.server_close()
