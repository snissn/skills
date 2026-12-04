#!/usr/bin/env python3
"""Unit tests for treedb-agent-memory/scripts/watch_messages.py."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "watch_messages",
    Path(__file__).parents[1] / "scripts/watch_messages.py",
)
wm = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wm)


class WatchMessagesTests(unittest.TestCase):
    def test_build_stream_url_flags(self):
        url = wm.build_stream_url("http://127.0.0.1:7337/", "agy-1", "sess-1", "snissn/gomap", True)
        self.assertIn("agent_id=agy-1", url)
        self.assertIn("session_id=sess-1", url)
        self.assertIn("repo=snissn%2Fgomap", url)
        self.assertIn("deliver_unread=false", url)
        self.assertIn("transport=watch", url)

    def test_once_reconnects_on_eof_and_exits_zero_on_message(self):
        attempts = {"count": 0}
        last_event_ids: list[str] = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                return

            def do_GET(self):
                attempts["count"] += 1
                last_event_ids.append(self.headers.get("Last-Event-ID", ""))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                if attempts["count"] == 1:
                    # Simulate daemon restart EOF before any message arrives.
                    self.wfile.write(b": connected\n\n")
                    self.wfile.flush()
                    return
                msg = {"id": "msg_123", "from_agent_id": "owner", "body": "hello"}
                frame = f"event: message\nid: msg_123\ndata: {json.dumps(msg)}\n\n"
                self.wfile.write(frame.encode("utf-8"))
                self.wfile.flush()

        srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            args = wm.parse_args([
                "--url", f"http://127.0.0.1:{srv.server_port}",
                "--agent-id", "agy-1",
                "--once",
                "--no-replay",
                "--max-wait", "5",
            ])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = wm.watch(args)
            self.assertEqual(code, 0)
            self.assertGreaterEqual(attempts["count"], 2)
            out = json.loads(buf.getvalue().strip())
            self.assertEqual(out["id"], "msg_123")
            self.assertEqual(out["body"], "hello")
        finally:
            srv.shutdown()
            srv.server_close()

    def test_max_wait_returns_124_when_silent(self):
        class SilentHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                return

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b": keepalive\n\n")
                self.wfile.flush()

        srv = ThreadingHTTPServer(("127.0.0.1", 0), SilentHandler)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            args = wm.parse_args([
                "--url", f"http://127.0.0.1:{srv.server_port}",
                "--agent-id", "agy-1",
                "--once",
                "--max-wait", "0.3",
            ])
            code = wm.watch(args)
            self.assertEqual(code, 124)
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
