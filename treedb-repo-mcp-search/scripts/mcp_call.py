#!/usr/bin/env python3
"""Zero-dependency CLI client for treedb-repo-mcp over Streamable HTTP or Unix socket.

Safe by default: read-only tools plus `register_repo` and `register_turn` work out of
the box; destructive/admin tools (`remove_repo`, `sync_now`) require `--allow-write`.

Examples:
  mcp_call.py --url http://192.168.0.185:7337/mcp repos
  mcp_call.py --url http://192.168.0.185:7337/mcp call find_symbol --arg repo=snissn/gomap --arg name=Open
  mcp_call.py --url http://192.168.0.185:7337/mcp call register_repo --arg github_repo=owner/repo --arg pinned=false
  mcp_call.py --url http://192.168.0.185:7337/mcp turn --repo snissn/gomap --status working --summary "Checked compaction"
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import socket
import sys
import urllib.parse
from typing import Any


WRITE_TOOLS = {"sync_now", "remove_repo"}


class UnixHTTPConnection(http.client.HTTPConnection):
    def __init__(self, socket_path: str, timeout: float = 30.0) -> None:
        super().__init__("unix", timeout=timeout)
        self._socket_path = socket_path

    def connect(self) -> None:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.connect(self._socket_path)
        self.sock = sock


def parse_scalar_or_json(raw: str) -> Any:
    """Parse JSON literals (bool, int, float, list, object, null); keep plain strings as str."""
    trimmed = raw.strip()
    if trimmed == "":
        return ""
    if trimmed in ("true", "false", "null") or trimmed[0] in "[{\"" or (
        trimmed[0] in "-0123456789"
    ):
        try:
            return json.loads(trimmed)
        except json.JSONDecodeError:
            pass
    return raw


def parse_args_kv(items: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"invalid --arg {item!r}: expected key=value")
        key, val = item.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"invalid --arg {item!r}: empty key")
        out[key] = parse_scalar_or_json(val)
    return out


def http_request(
    *,
    url: str | None,
    socket_path: str | None,
    method: str,
    path: str,
    body: bytes | None = None,
    timeout: float = 30.0,
    extra_headers: dict[str, str] | None = None,
) -> tuple[int, bytes]:
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if extra_headers:
        for k, v in extra_headers.items():
            if v:
                headers[k] = v

    if socket_path:
        conn: http.client.HTTPConnection = UnixHTTPConnection(socket_path, timeout=timeout)
        target_path = path
    elif url:
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme == "https":
            conn = http.client.HTTPSConnection(parsed.hostname, parsed.port or 443, timeout=timeout)
        elif parsed.scheme == "http":
            conn = http.client.HTTPConnection(parsed.hostname, parsed.port or 80, timeout=timeout)
        else:
            raise ValueError(f"unsupported URL scheme in {url!r}")
        base_path = parsed.path.rstrip("/")
        if path == "/mcp":
            target_path = parsed.path or "/mcp"
        else:
            if base_path.endswith("/mcp"):
                base_path = base_path[:-4]
            target_path = f"{base_path}{path}"
    else:
        raise ValueError("specify --url / TREEDB_MCP_URL or --socket / TREEDB_MCP_SOCKET")

    try:
        conn.request(method, target_path, body=body, headers=headers)
        resp = conn.getresponse()
        data = resp.read()
        return resp.status, data
    finally:
        conn.close()


def invoke_tool(
    *,
    url: str | None,
    socket_path: str | None,
    tool: str,
    args: dict[str, Any],
    timeout: float,
    raw_mode: bool,
    extra_headers: dict[str, str],
) -> int:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": args},
    }
    status, raw = http_request(
        url=url,
        socket_path=socket_path,
        method="POST",
        path="/mcp",
        body=json.dumps(payload).encode("utf-8"),
        timeout=timeout,
        extra_headers=extra_headers,
    )
    if status != 200:
        print(f"error: HTTP {status}: {raw.decode('utf-8', errors='replace')}", file=sys.stderr)
        return 1
    env = json.loads(raw.decode("utf-8"))
    if raw_mode:
        print(json.dumps(env, indent=2))
        res = env.get("result")
        is_err = isinstance(res, dict) and bool(res.get("isError"))
        return 0 if ("error" not in env and not is_err) else 1
    if "error" in env:
        print(json.dumps(env["error"], indent=2), file=sys.stderr)
        return 1
    result = env.get("result", {})
    content = result.get("content") or []
    if content and isinstance(content, list) and "text" in content[0]:
        text = content[0]["text"]
        if result.get("isError"):
            print(text, file=sys.stderr)
            return 1
        try:
            print(json.dumps(json.loads(text), indent=2))
        except json.JSONDecodeError:
            print(text)
        return 0
    print(json.dumps(result, indent=2))
    return 0 if not result.get("isError") else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query a multi-repo treedb-repo-mcp server over Streamable HTTP or Unix socket."
    )
    parser.add_argument(
        "--url",
        default=os.environ.get("TREEDB_MCP_URL", "http://192.168.0.185:7337/mcp"),
        help="Streamable HTTP MCP URL (default: $TREEDB_MCP_URL or http://192.168.0.185:7337/mcp)",
    )
    parser.add_argument(
        "--socket",
        default=os.environ.get("TREEDB_MCP_SOCKET", ""),
        help="Daemon Unix domain socket path (default: $TREEDB_MCP_SOCKET)",
    )
    parser.add_argument(
        "--agent-id",
        default=os.environ.get("TREEDB_AGENT_ID", ""),
        help="Optional agent identity forwarded as X-Agent-Id (default: $TREEDB_AGENT_ID)",
    )
    parser.add_argument(
        "--session-id",
        default=os.environ.get("TREEDB_SESSION_ID", ""),
        help="Optional session identity forwarded as X-Session-Id (default: $TREEDB_SESSION_ID)",
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("TREEDB_AGENT_HOST", socket.gethostname()),
        help="Optional host name forwarded as X-Agent-Host",
    )
    parser.add_argument(
        "--timeout", type=float, default=60.0, help="Request timeout in seconds (default: 60)"
    )
    parser.add_argument(
        "--raw", action="store_true", help="Print raw JSON-RPC response envelope instead of unwrapped tool payload"
    )
    parser.add_argument(
        "--allow-write",
        action="store_true",
        help="Explicitly permit destructive/admin tools (remove_repo, sync_now)",
    )

    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("health", help="GET /health")
    sub.add_parser("repos", help="Call list_repos to inspect mounted repositories and GPU backfill state")
    sub.add_parser("tools", help="List available MCP tools (tools/list)")

    turn_p = sub.add_parser("turn", help="Log an agent turn via register_turn for the Owner Dashboard")
    turn_p.add_argument("--repo", default="", help="Repository name (e.g. snissn/gomap)")
    turn_p.add_argument("--status", default="working", choices=["working", "blocked", "done", "failed", "idle"])
    turn_p.add_argument("--task-ref", default="", help="Optional issue/PR/task reference")
    turn_p.add_argument("--branch", default="", help="Optional git branch")
    turn_p.add_argument("--head-sha", default="", help="Optional git HEAD SHA")
    turn_p.add_argument("--summary", required=True, help="Concise 1-2 sentence summary (no secrets)")
    turn_p.add_argument("--next-action", default="", help="Optional next step")

    call_p = sub.add_parser("call", help="Invoke an MCP tool (tools/call)")
    call_p.add_argument("tool", help="MCP tool name (e.g. list_repos, register_repo, search_code, find_symbol)")
    call_p.add_argument("--json", dest="json_args", default="", help="JSON object of tool arguments")
    call_p.add_argument(
        "--arg",
        action="append",
        default=[],
        help="Tool argument as key=value (repeatable; JSON literals auto-decoded)",
    )

    ns = parser.parse_args()
    url = ns.url.strip() or None
    sock = ns.socket.strip() or None
    if sock:
        url = None
    if not url and not sock:
        print("error: pass --url / TREEDB_MCP_URL or --socket / TREEDB_MCP_SOCKET", file=sys.stderr)
        return 2

    extra_headers = {
        "X-Agent-Id": ns.agent_id.strip(),
        "X-Session-Id": ns.session_id.strip(),
        "X-Agent-Host": ns.host.strip(),
    }

    try:
        if ns.cmd == "health":
            status, raw = http_request(
                url=url, socket_path=sock, method="GET", path="/health", timeout=ns.timeout, extra_headers=extra_headers
            )
            text = raw.decode("utf-8", errors="replace")
            if status != 200:
                print(f"error: GET /health returned HTTP {status}: {text}", file=sys.stderr)
                return 1
            try:
                print(json.dumps(json.loads(text), indent=2))
            except json.JSONDecodeError:
                print(text)
            return 0

        if ns.cmd == "repos":
            return invoke_tool(
                url=url, socket_path=sock, tool="list_repos", args={}, timeout=ns.timeout, raw_mode=ns.raw, extra_headers=extra_headers
            )

        if ns.cmd == "turn":
            aid = ns.agent_id.strip() or f"cli-{socket.gethostname()}"
            sid = ns.session_id.strip() or f"cli-{os.getpid()}"
            args: dict[str, Any] = {
                "agent_id": aid,
                "session_id": sid,
                "host": ns.host.strip(),
                "status": ns.status,
                "summary": ns.summary,
            }
            if ns.repo:
                args["repo"] = ns.repo
            if ns.task_ref:
                args["task_ref"] = ns.task_ref
            if ns.branch:
                args["branch"] = ns.branch
            if ns.head_sha:
                args["head_sha"] = ns.head_sha
            if ns.next_action:
                args["next_action"] = ns.next_action
            return invoke_tool(
                url=url, socket_path=sock, tool="register_turn", args=args, timeout=ns.timeout, raw_mode=ns.raw, extra_headers=extra_headers
            )

        if ns.cmd == "tools":
            payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
            status, raw = http_request(
                url=url,
                socket_path=sock,
                method="POST",
                path="/mcp",
                body=json.dumps(payload).encode("utf-8"),
                timeout=ns.timeout,
                extra_headers=extra_headers,
            )
            if status != 200:
                print(f"error: HTTP {status}: {raw.decode('utf-8', errors='replace')}", file=sys.stderr)
                return 1
            env = json.loads(raw.decode("utf-8"))
            if "error" in env:
                print(json.dumps(env, indent=2), file=sys.stderr)
                return 1
            print(json.dumps(env if ns.raw else env.get("result", env), indent=2))
            return 0

        if ns.cmd == "call":
            if ns.tool in WRITE_TOOLS and not ns.allow_write:
                print(
                    f"error: tool {ns.tool!r} mutates/deletes daemon state; re-run with --allow-write to permit it",
                    file=sys.stderr,
                )
                return 2
            args = {}
            if ns.json_args:
                loaded = json.loads(ns.json_args)
                if not isinstance(loaded, dict):
                    raise ValueError("--json must decode to a JSON object")
                args.update(loaded)
            if ns.arg:
                args.update(parse_args_kv(ns.arg))
            return invoke_tool(
                url=url,
                socket_path=sock,
                tool=ns.tool,
                args=args,
                timeout=ns.timeout,
                raw_mode=ns.raw,
                extra_headers=extra_headers,
            )
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
