#!/usr/bin/env python3
"""Production-grade, stdlib-only SSE message watcher for treedb-repo-mcp.

Zero polling, automatic Last-Event-ID + unread watermark catch-up across connect
retries / half-open sockets / daemon restarts, and clean JSON output for reactive
agent wakeups (AGY, Codex, Claude Code, scripts).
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
# Server emits `: keepalive <ts>` every 25s; 45s detects half-open sockets
# inside the 60s compute lease ack window.
STREAM_READ_TIMEOUT_SEC = 45.0


def build_stream_url(base_url: str, agent_id: str, session_id: str, repo: str, no_replay: bool) -> str:
    base = base_url.rstrip("/")
    params: dict[str, str] = {
        "transport": "watch",
    }
    if agent_id:
        params["agent_id"] = agent_id
    if session_id:
        params["session_id"] = session_id
    if repo:
        params["repo"] = repo
    if no_replay:
        params["deliver_unread"] = "false"
    return f"{base}/api/messages/stream?{urllib.parse.urlencode(params)}"


def fetch_unread_catchup(
    base_url: str,
    agent_id: str,
    session_id: str,
    repo: str,
    started_at: int,
    last_event_id: str,
    no_replay: bool,
    timeout: float = 10.0,
) -> list[dict]:
    """Read-only inbox catch-up after a reconnect/retry so --no-replay never drops
    messages created after watch_messages.py launched."""
    base = base_url.rstrip("/")
    params: dict[str, str] = {
        "unread_only": "true",
        "limit": "20",
    }
    if agent_id:
        params["agent_id"] = agent_id
    if session_id:
        params["session_id"] = session_id
    if repo:
        params["repo"] = repo
    url = f"{base}/api/messages?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return []
    msgs = data.get("messages") if isinstance(data, dict) else None
    if not isinstance(msgs, list):
        return []
    out: list[dict] = []
    # Server returns newest-first; iterate oldest-first for chronological delivery.
    for m in reversed(msgs):
        if not isinstance(m, dict):
            continue
        mid = str(m.get("id") or "")
        if not mid:
            continue
        if last_event_id and mid <= last_event_id:
            continue
        if no_replay and not last_event_id:
            created = int(m.get("created_at") or 0)
            if created > 0 and created < started_at:
                continue
        out.append(m)
    return out


def ack_message(base_url: str, agent_id: str, session_id: str, msg_id: str, timeout: float = 10.0) -> None:
    url = f"{base_url.rstrip('/')}/api/messages/{urllib.parse.quote(msg_id, safe='')}/ack"
    payload: dict[str, str] = {}
    if agent_id:
        payload["agent_id"] = agent_id
    elif session_id:
        payload["agent_id"] = session_id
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
) -> tuple[str, bool]:
    headers = {
        "Accept": "text/event-stream",
        "Cache-Control": "no-cache",
    }
    if last_event_id:
        headers["Last-Event-ID"] = last_event_id
    req = urllib.request.Request(url, headers=headers, method="GET")
    timeout = STREAM_READ_TIMEOUT_SEC
    if deadline is not None:
        rem = deadline - time.monotonic()
        if rem <= 0:
            raise TimeoutError
        timeout = min(timeout, max(1.0, rem))

    event_name = ""
    event_id = ""
    data_lines: list[str] = []
    connected = False

    with urllib.request.urlopen(req, timeout=timeout) as resp:
        while True:
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError
            raw_line = resp.readline()
            if not raw_line:
                return last_event_id, connected
            line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
            if line == "":
                if event_name == "connected":
                    connected = True
                    if not last_event_id and data_lines:
                        try:
                            conn_obj = json.loads("\n".join(data_lines))
                            if isinstance(conn_obj, dict):
                                cursor = str(conn_obj.get("cursor") or "").strip()
                                if cursor:
                                    last_event_id = cursor
                        except ValueError:
                            pass
                elif event_name == "message" and data_lines:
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
                            return last_event_id, connected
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


def persist_local_agent_id(agent_id: str, session_id: str) -> None:
    """Best-effort local mapping for statusline.sh (0 ms, offline-safe)."""
    if not agent_id or not session_id:
        return
    if "/" in session_id or "\\" in session_id or session_id in (".", ".."):
        return
    brain_dir = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity-cli", "brain", session_id)
    if not os.path.isdir(brain_dir):
        return
    target = os.path.join(brain_dir, ".agent_id")
    tmp = f"{target}.tmp.{os.getpid()}"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(agent_id + "\n")
        os.replace(tmp, target)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass


def watch(args: argparse.Namespace) -> int:
    persist_local_agent_id(args.agent_id, args.session_id)
    deadline = (time.monotonic() + args.max_wait) if args.max_wait > 0 else None
    # 2s skew allowance so messages created right as watch_messages.py starts are caught.
    started_at = int(time.time()) - 2
    last_event_id = args.after_id or ""
    received_any = False
    seen_ids: set[str] = set()
    backoff = 1.0
    attempt = 0

    def handle_msg(msg: dict) -> bool:
        nonlocal received_any, last_event_id
        msg_id = str(msg.get("id") or "")
        if msg_id:
            if msg_id in seen_ids:
                return False
            seen_ids.add(msg_id)
            if len(seen_ids) > 512:
                seen_ids.clear()
                seen_ids.add(msg_id)
            if msg_id > last_event_id:
                last_event_id = msg_id
        received_any = True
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
        if attempt > 0 and not last_event_id:
            # Fallback catch-up only when we never received a server cursor or
            # message ID (e.g. initial connect failed before event: connected).
            for m in fetch_unread_catchup(
                args.url,
                args.agent_id,
                args.session_id,
                args.repo,
                started_at,
                last_event_id,
                args.no_replay,
            ):
                if handle_msg(m):
                    return 0
        # Once we have a monotonic server cursor / Last-Event-ID, omit
        # deliver_unread=false so the server atomically replays any messages
        # strictly after last_event_id on reconnect (zero extra HTTP call, zero clock skew).
        stream_no_replay = args.no_replay and not last_event_id
        stream_url = build_stream_url(args.url, args.agent_id, args.session_id, args.repo, stream_no_replay)
        attempt += 1
        try:
            last_event_id, connected = stream_once(stream_url, last_event_id, deadline, handle_msg)
            if received_any and args.once:
                return 0
            if connected or received_any:
                backoff = 1.0
        except TimeoutError:
            if deadline is not None and time.monotonic() >= deadline:
                return 124
            # Idle/half-open socket timeout: reconnect immediately and run unread catch-up.
            backoff = 1.0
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
    ap.add_argument("--no-replay", action="store_true", help="Skip pre-start unread messages (still catches up post-start messages on reconnect)")
    ap.add_argument("--ack", action="store_true", help="Automatically ack received messages")
    ap.add_argument("--max-wait", type=float, default=0.0,
                    help="Max seconds to wait before exit 124 (0 = wait indefinitely)")
    args = ap.parse_args(argv)
    args.agent_id = args.agent_id.strip()
    args.session_id = args.session_id.strip()
    args.repo = args.repo.strip()
    if not args.agent_id and not args.session_id:
        ap.error("--agent-id or --session-id (or TREEDB_AGENT_ID/TREEDB_SESSION_ID) is required")
    return args


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        sys.exit(watch(parse_args()))
    except KeyboardInterrupt:
        sys.exit(130)
