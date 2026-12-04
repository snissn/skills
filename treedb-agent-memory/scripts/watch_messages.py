#!/usr/bin/env python3
"""Production-grade, stdlib-only SSE message watcher for treedb-repo-mcp.

Zero polling, automatic Last-Event-ID reconnect across daemon restarts, and clean
JSON output for reactive agent wakeups (AGY, Codex, Claude Code, scripts).
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


DEFAULT_URL = "http://192.168.0.185:7337"


def build_stream_url(base_url: str, agent_id: str, session_id: str, repo: str, no_replay: bool) -> str:
    base = base_url.rstrip("/")
    params: dict[str, str] = {
        "agent_id": agent_id,
        "transport": "watch",
    }
    if session_id:
        params["session_id"] = session_id
    if repo:
        params["repo"] = repo
    if no_replay:
        params["deliver_unread"] = "false"
    return f"{base}/api/messages/stream?{urllib.parse.urlencode(params)}"


def ack_message(base_url: str, agent_id: str, session_id: str, msg_id: str, timeout: float = 10.0) -> None:
    url = f"{base_url.rstrip('/')}/api/messages/{urllib.parse.quote(msg_id, safe='')}/ack"
    payload = {"agent_id": agent_id}
    if session_id:
        payload["session_id"] = session_id
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        resp.read()


def emit_json(obj: dict) -> None:
    print(json.dumps(obj, separators=(",", ":")), flush=True)


def stream_once(
    url: str,
    last_event_id: str,
    deadline: float | None,
    on_message,
) -> str:
    headers = {
        "Accept": "text/event-stream",
        "Cache-Control": "no-cache",
    }
    if last_event_id:
        headers["Last-Event-ID"] = last_event_id
    req = urllib.request.Request(url, headers=headers, method="GET")
    timeout = 60.0
    if deadline is not None:
        rem = deadline - time.monotonic()
        if rem <= 0:
            raise TimeoutError
        timeout = min(timeout, max(1.0, rem))

    event_name = ""
    event_id = ""
    data_lines: list[str] = []

    with urllib.request.urlopen(req, timeout=timeout) as resp:
        while True:
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError
            raw_line = resp.readline()
            if not raw_line:
                return last_event_id
            line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
            if line == "":
                if event_name == "message" and data_lines:
                    payload_text = "\n".join(data_lines)
                    try:
                        msg = json.loads(payload_text)
                    except ValueError:
                        msg = None
                    if isinstance(msg, dict):
                        msg_id = str(msg.get("id") or event_id or "")
                        if msg_id:
                            last_event_id = msg_id
                        if on_message(msg):
                            return last_event_id
                event_name = ""
                event_id = ""
                data_lines = []
                continue
            if line.startswith(":"):
                continue
            if line.startswith("event:"):
                event_name = line[6:].strip()
            elif line.startswith("id:"):
                event_id = line[3:].strip()
                if event_id:
                    last_event_id = event_id
            elif line.startswith("data:"):
                data_lines.append(line[5:].lstrip(" "))


def watch(args: argparse.Namespace) -> int:
    url = build_stream_url(args.url, args.agent_id, args.session_id, args.repo, args.no_replay)
    deadline = (time.monotonic() + args.max_wait) if args.max_wait > 0 else None
    last_event_id = args.after_id or ""
    received_any = False
    backoff = 1.0

    def handle_msg(msg: dict) -> bool:
        nonlocal received_any
        received_any = True
        msg_id = str(msg.get("id") or "")
        if args.ack and msg_id:
            try:
                ack_message(args.url, args.agent_id, args.session_id, msg_id)
            except Exception:
                pass
        emit_json(msg)
        return args.once

    while True:
        if deadline is not None and time.monotonic() >= deadline:
            return 124
        try:
            last_event_id = stream_once(url, last_event_id, deadline, handle_msg)
            if received_any and args.once:
                return 0
            # Clean EOF (e.g. daemon restart): reset backoff if we got a message,
            # otherwise reconnect with bounded backoff.
            if received_any:
                backoff = 1.0
        except TimeoutError:
            if deadline is not None and time.monotonic() >= deadline:
                return 124
            # Idle socket timeout on an unbounded watch: reconnect cleanly.
        except urllib.error.HTTPError as exc:
            if 400 <= exc.code < 500 and exc.code != 429:
                print(f"watch_messages: HTTP {exc.code}", file=sys.stderr)
                return 2
        except (urllib.error.URLError, OSError):
            pass

        sleep_for = backoff
        if deadline is not None:
            rem = deadline - time.monotonic()
            if rem <= 0:
                return 124
            sleep_for = min(sleep_for, rem)
        time.sleep(sleep_for)
        backoff = min(backoff * 2.0, 15.0)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default=os.environ.get("TREEDB_MCP_URL") or DEFAULT_URL,
                    help=f"treedb-repo-mcp base URL (default: $TREEDB_MCP_URL or {DEFAULT_URL})")
    ap.add_argument("--agent-id", default=os.environ.get("TREEDB_AGENT_ID", ""),
                    help="Agent ID to listen for (default: $TREEDB_AGENT_ID)")
    ap.add_argument("--session-id", default=os.environ.get("TREEDB_SESSION_ID", ""),
                    help="Optional canonical session ID for alias/session routing")
    ap.add_argument("--repo", default="", help="Optional repository filter")
    ap.add_argument("--after-id", default="", help="Initial Last-Event-ID cursor")
    ap.add_argument("--once", action="store_true", help="Exit 0 after receiving the first message")
    ap.add_argument("--no-replay", action="store_true", help="Only deliver new messages (deliver_unread=false)")
    ap.add_argument("--ack", action="store_true", help="Automatically ack received messages")
    ap.add_argument("--max-wait", type=float, default=0.0,
                    help="Max seconds to wait before exit 124 (0 = wait indefinitely)")
    args = ap.parse_args(argv)
    if not args.agent_id.strip():
        ap.error("--agent-id (or TREEDB_AGENT_ID) is required")
    args.agent_id = args.agent_id.strip()
    args.session_id = args.session_id.strip()
    args.repo = args.repo.strip()
    return args


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        sys.exit(watch(parse_args()))
    except KeyboardInterrupt:
        sys.exit(130)
