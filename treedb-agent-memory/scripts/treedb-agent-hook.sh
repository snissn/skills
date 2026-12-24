#!/bin/sh
# Zero-token harness lifecycle hook for treedb-repo-mcp Owner Dashboard presence.
#
# Supports:
#   - Antigravity (hooks.json: SessionStart, PreInvocation, PostToolUse, Stop)
#   - Codex       (hooks.json: SessionStart, UserPromptSubmit, PostToolUse, Stop)
#   - Claude Code (settings.json hooks: SessionStart, UserPromptSubmit, PostToolUse, Stop)
#
# Design guarantees:
#   - 0 LLM tokens, 0 agent behavior change (always returns {}, or {"decision":""}
#     for Stop on clients other than Claude Code).
#   - Non-blocking (<15ms): immediately prints hook JSON and detaches HTTP POST in
#     the background with closed stdio + tight curl timeouts (0.4s connect / 0.8s max).
#   - Local throttling (default 45s) for repeated working/PostToolUse events so
#     CPU/network overhead is near zero; state transitions (working <-> idle/failed)
#     fire immediately.
#   - Autonomous-run semantics: on Antigravity Stop, checks `fullyIdle`:
#       * fullyIdle=false (background tasks / scheduled CI timer still running) -> stays "working"
#       * fullyIdle=true  (truly finished / waiting for user)                  -> transitions to "idle" (or "failed")
#     On Claude Code Stop, `background_tasks` and `session_crons` keep the session
#     "working" in the same way, except the TreeDB plugin's own message monitor.
#   - Secret-safe: never transmits raw user prompts or tool arguments; only sends
#     structural metadata (agent_id, session_id, host, client, repo, branch, status, last_tool).
#
# Configuration via env:
#   TREEDB_MCP_URL           Base server URL (default: http://192.168.0.185:7337)
#   TREEDB_HOOK_CLIENT       Optional client label override ("antigravity", "codex", "claude-code")
#   TREEDB_HOOK_EVENT        Optional event override (e.g. "PreInvocation", "PostToolUse", "Stop")
#   TREEDB_AGENT_ID          Optional explicit agent_id override
#   TREEDB_HOOK_THROTTLE_SEC Seconds between same-state heartbeats (default: 45)
#   TREEDB_HOOK_SYNC         Set to "1" in tests to wait for background POST before exit

EVENT_HINT="${TREEDB_HOOK_EVENT:-}"

# Always satisfy hook stdout contract immediately (before any work).
# Claude Code only accepts "block" as a decision, so it always gets an empty object.
IS_CLAUDE=0
case "${TREEDB_HOOK_CLIENT:-}" in
  claude*) IS_CLAUDE=1 ;;
  "") [ -z "${CLAUDE_CODE_SESSION_ID:-}" ] || IS_CLAUDE=1 ;;
esac
if [ "$EVENT_HINT" = Stop ] && [ "$IS_CLAUDE" = 0 ]; then
  printf '{"decision":""}\n'
else
  printf '{}\n'
fi

# Capture stdin to a short-lived temp file so large PostToolUse payloads never
# hit shell ARG_MAX limits and the background worker can read after parent exits.
TMP_PAYLOAD=$(mktemp "${TMPDIR:-/tmp}/treedb-hook-payload.XXXXXX" 2>/dev/null || true)
if [ -n "$TMP_PAYLOAD" ]; then
  cat >"$TMP_PAYLOAD" 2>/dev/null || true
fi

URL="${TREEDB_MCP_URL:-http://192.168.0.185:7337}"
URL="${URL%/mcp}"
URL="${URL%/}"
THROTTLE_SEC="${TREEDB_HOOK_THROTTLE_SEC:-45}"
CLIENT_HINT="${TREEDB_HOOK_CLIENT:-}"
AGENT_HINT="${TREEDB_AGENT_ID:-}"
HOST_SHORT=$(hostname -s 2>/dev/null || hostname 2>/dev/null || printf 'local')

run_worker() {
  python3 - "$URL" "$EVENT_HINT" "$CLIENT_HINT" "$AGENT_HINT" "$HOST_SHORT" "$THROTTLE_SEC" "$TMP_PAYLOAD" <<'PY'
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

base_url, event_hint, client_hint, agent_hint, host_short, throttle_raw, payload_path = sys.argv[1:8]
try:
    throttle_sec = max(0, int(throttle_raw))
except ValueError:
    throttle_sec = 45

data = {}
if payload_path:
    try:
        with open(payload_path, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read()
        if raw.strip():
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                data = parsed
    except Exception:
        data = {}
    finally:
        try:
            os.unlink(payload_path)
        except OSError:
            pass

event = (
    event_hint
    or data.get("hookEventName")
    or data.get("hook_event_name")
    or ""
).strip()

session_id = (
    data.get("conversationId")
    or data.get("session_id")
    or data.get("sessionId")
    or ""
).strip()

cwd = (data.get("cwd") or "").strip()
if not cwd:
    ws = data.get("workspacePaths") or data.get("workspace_paths") or []
    if isinstance(ws, list) and ws:
        cwd = str(ws[0])

# Infer client/harness
client = client_hint.strip()
if not client:
    tp = str(data.get("transcriptPath") or data.get("transcript_path") or "").lower()
    if "antigravity" in tp or "conversationId" in data or "hookEventName" in data:
        client = "antigravity"
    elif "codex" in tp:
        client = "codex"
    elif "claude" in tp:
        client = "claude-code"
    else:
        client = "agent-hook"

# Infer last_tool (PostToolUse / PreToolUse)
last_tool = ""
tc = data.get("toolCall") or data.get("tool_call")
if isinstance(tc, dict):
    last_tool = str(tc.get("name") or "").strip()
if not last_tool:
    last_tool = str(data.get("tool_name") or data.get("toolName") or "").strip()

# Determine task/run status with autonomous-run semantics:
# - PreInvocation / UserPromptSubmit / SessionStart / PostToolUse -> working
# - Stop:
#     * Antigravity sets `fullyIdle: false` whenever background tasks or
#       scheduled timers (e.g. CI/PR polling) are still active -> stay "working"!
#     * Only transition to "idle" (or "failed") when truly idle.
ev_low = event.lower()
status = "working"
if ev_low == "stop":
    fully_idle = data.get("fullyIdle")
    term_reason = str(data.get("terminationReason") or data.get("termination_reason") or "").upper()
    err_text = str(data.get("error") or "").strip()
    background = data.get("background_tasks")
    pending = isinstance(background, list) and any(
        isinstance(task, dict)
        and "treedb-peer-messages" not in str(task.get("command") or "")
        for task in background
    )
    if fully_idle is False or pending or data.get("session_crons"):
        status = "working"
    elif term_reason == "ERROR" or err_text:
        status = "failed"
    else:
        status = "idle"
elif ev_low in ("sessionend", "session_end"):
    status = "offline"

# Claude Code sets agent_id on events raised inside a subagent. Those refresh
# last-seen but say nothing about the parent session, so keep its last status.
subagent_event = client.startswith("claude") and bool(data.get("agent_id"))

# Derive repo (owner/repo) and branch from git cwd if available (fast local lookup).
repo = ""
branch = ""
if cwd and os.path.isdir(cwd):
    try:
        out = subprocess.check_output(
            ["git", "-C", cwd, "config", "--get", "remote.origin.url"],
            stderr=subprocess.DEVNULL,
            timeout=0.4,
            text=True,
        ).strip()
        m = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?$", out)
        if m:
            repo = m.group(1)
    except Exception:
        pass
    try:
        br = subprocess.check_output(
            ["git", "-C", cwd, "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.DEVNULL,
            timeout=0.4,
            text=True,
        ).strip()
        if br and br != "HEAD":
            branch = br
    except Exception:
        pass

# Build stable, cwd-independent agent_id per conversation/session so changing
# working directories never creates duplicate agent rows (repo/branch are sent
# as mutable metadata fields).
prefix = {
    "antigravity": "agy",
    "codex": "codex",
    "claude-code": "claude",
}.get(client, client)
agent_id = agent_hint.strip()
if not agent_id:
    short_sid = re.sub(r"[^a-zA-Z0-9]", "", session_id)[:8].lower()
    if short_sid:
        agent_id = f"{prefix}-{short_sid}"
    else:
        host_slug = re.sub(r"[^a-zA-Z0-9-]", "", host_short.lower())[:12] or "local"
        agent_id = f"{prefix}-{host_slug}"

# Local throttle + incremental transcript token/cache + subagent cursor per agent_id:
# skip redundant same-state heartbeats within THROTTLE_SEC, but ALWAYS fire
# immediately on state transition (working <-> idle/failed) or repo change.
state_dir = os.environ.get("TREEDB_HOOK_STATE_DIR", "/tmp/treedb-agent-hook")
transcript_path = str(data.get("transcriptPath") or data.get("transcript_path") or "").strip()
model_name = str(data.get("modelName") or data.get("model") or "").strip()
if model_name.lower() == "auto":
    model_name = ""

prev = {}
state_file = ""
now = time.time()
try:
    os.makedirs(state_dir, exist_ok=True)
    safe_key = re.sub(r"[^a-zA-Z0-9._-]", "_", agent_id)
    state_file = os.path.join(state_dir, f"{safe_key}.json")
    if os.path.exists(state_file):
        with open(state_file, "r", encoding="utf-8") as f:
            prev = json.load(f)
    if subagent_event:
        status = prev.get("status") or "working"
    same_state = (
        prev.get("status") == status
        and prev.get("repo") == repo
        and prev.get("branch") == branch
    )
    if same_state and throttle_sec > 0 and (now - float(prev.get("ts", 0))) < throttle_sec:
        sys.exit(0)
except Exception:
    prev = {}

# Incrementally scan newly appended bytes of the harness transcript for:
#  - LLM token & prompt-cache usage (0 extra tokens; O(delta) seek() in <2ms)
#  - Exact model ID (even when hook stdin reports modelName="auto")
#  - Parent <-> child subagent relationships (Antigravity invoke_subagent / Codex parent_thread_id)
tok_in = int(prev.get("tok_in", 0) or 0)
tok_cache_read = int(prev.get("tok_cache_read", 0) or 0)
tok_cache_write = int(prev.get("tok_cache_write", 0) or 0)
tok_out = int(prev.get("tok_out", 0) or 0)
llm_calls = int(prev.get("llm_calls", 0) or 0)
llm_cache_hits = int(prev.get("llm_cache_hits", 0) or 0)
t_offset = int(prev.get("t_offset", 0) or 0)
detected_model = str(prev.get("model", "") or "")
parent_session_id = str(prev.get("parent_session_id", "") or "")
subagent_children = list(prev.get("subagent_children") or [])
pending_roles = list(prev.get("pending_roles") or [])
# Claude Code writes one line per content block and repeats the response's usage
# on each. Remember what was counted per message ID so repeats replace it.
claude_usage = dict(prev.get("claude_usage") or {})
# State schema v=3 rebuilds totals once for sessions counted before claude_usage.
if prev.get("t_path", "") != transcript_path or int(prev.get("v", 0) or 0) < 3:
    tok_in = tok_cache_read = tok_cache_write = tok_out = llm_calls = llm_cache_hits = t_offset = 0
    detected_model = ""
    parent_session_id = ""
    subagent_children = []
    pending_roles = []
    claude_usage = {}

def _unquote_arg(v):
    s = str(v or "").strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        try:
            return str(json.loads(s)).strip()
        except Exception:
            return s.strip('"')
    return s

def _add_child(children, child_sid, role):
    cid = str(child_sid or "").strip()
    if not cid or cid == session_id:
        return
    r = str(role or "").strip()[:80]
    for item in children:
        if str(item.get("session_id", "")).lower() == cid.lower():
            if not item.get("role") and r:
                item["role"] = r
            return
    if len(children) < 64:
        entry = {"session_id": cid}
        if r:
            entry["role"] = r
        children.append(entry)

if transcript_path and os.path.isfile(transcript_path):
    try:
        fsize = os.path.getsize(transcript_path)
        if fsize < t_offset:
            tok_in = tok_cache_read = tok_cache_write = tok_out = llm_calls = llm_cache_hits = t_offset = 0
            subagent_children = []
            pending_roles = []
            claude_usage = {}
        if fsize > t_offset:
            with open(transcript_path, "rb") as tf:
                tf.seek(t_offset)
                # Cap per-heartbeat read to 8 MiB so huge transcripts stay fast.
                chunk = tf.read(8 * 1024 * 1024)
            # Only advance offset up to the last complete newline.
            last_nl = chunk.rfind(b"\n")
            if last_nl >= 0:
                t_offset += last_nl + 1
                chunk = chunk[: last_nl + 1]
                for raw_line in chunk.splitlines():
                    if (
                        b"token" not in raw_line
                        and b"usage" not in raw_line
                        and b"subagent" not in raw_line
                        and b"session_meta" not in raw_line
                        and b"parent_thread_id" not in raw_line
                    ):
                        continue
                    try:
                        obj = json.loads(raw_line.decode("utf-8", errors="ignore"))
                    except Exception:
                        continue
                    if not isinstance(obj, dict):
                        continue

                    # 0a. Antigravity subagent creation output: "Created the following subagent:\n{ \"conversationId\": \"...\" }"
                    content = obj.get("content")
                    if isinstance(content, str) and "Created the following subagent:" in content:
                        m = re.search(r'"conversationId"\s*:\s*"([^"]+)"', content)
                        if m:
                            role = pending_roles.pop(0) if pending_roles else ""
                            _add_child(subagent_children, m.group(1), role)
                        continue

                    # 0b. Codex session_meta parent_thread_id for spawned subagents
                    if obj.get("type") == "session_meta" and not parent_session_id:
                        pl = obj.get("payload")
                        if isinstance(pl, dict):
                            for src_key in ("source", "thread_source"):
                                src_val = pl.get(src_key)
                                if isinstance(src_val, dict):
                                    s_raw = json.dumps(src_val)
                                    pm = re.search(r'"parent_thread_id"\s*:\s*"([^"]+)"', s_raw)
                                    if pm:
                                        parent_session_id = pm.group(1)
                                        break
                        continue

                    # 1. Antigravity PLANNER_RESPONSE: input_tokens (uncached) + cache_read_tokens + output_tokens + exact model + invoke_subagent calls
                    if obj.get("type") == "PLANNER_RESPONSE" or (
                        "cache_read_tokens" in obj and "input_tokens" in obj
                    ):
                        m_val = str(obj.get("model") or "").strip()
                        if m_val and m_val.lower() != "auto":
                            detected_model = m_val
                        tcalls = obj.get("tool_calls")
                        if isinstance(tcalls, list):
                            for tc in tcalls:
                                if isinstance(tc, dict) and tc.get("name") == "invoke_subagent":
                                    targs = tc.get("args")
                                    role = ""
                                    if isinstance(targs, dict):
                                        role = _unquote_arg(targs.get("Role") or targs.get("role") or targs.get("TypeName") or "")
                                    if len(pending_roles) < 32:
                                        pending_roles.append(role)
                        uncached = int(obj.get("input_tokens") or 0)
                        cached = int(obj.get("cache_read_tokens") or 0)
                        cwrite = int(obj.get("cache_write_tokens") or obj.get("cache_creation_input_tokens") or 0)
                        out_t = int(obj.get("output_tokens") or 0)
                        if uncached > 0 or cached > 0 or out_t > 0:
                            tok_in += uncached + cached + cwrite
                            tok_cache_read += cached
                            tok_cache_write += cwrite
                            tok_out += out_t
                            llm_calls += 1
                            if cached > 0:
                                llm_cache_hits += 1
                        continue
                    # 2. Codex event_msg token_count (cumulative total_token_usage)
                    payload = obj.get("payload")
                    if isinstance(payload, dict) and payload.get("type") == "token_count":
                        info = payload.get("info")
                        if isinstance(info, dict):
                            tot = info.get("total_token_usage")
                            last_u = info.get("last_token_usage")
                            if isinstance(tot, dict):
                                ci = int(tot.get("input_tokens") or 0)
                                cr = int(tot.get("cached_input_tokens") or 0)
                                cw = int(tot.get("cache_write_input_tokens") or 0)
                                co = int(tot.get("output_tokens") or 0)
                                if ci > 0 or cr > 0 or co > 0:
                                    prev_cr = tok_cache_read
                                    tok_in = max(ci, cr)
                                    tok_cache_read = cr
                                    tok_cache_write = cw
                                    tok_out = co
                                    llm_calls += 1
                                    last_cached = int(last_u.get("cached_input_tokens") or 0) if isinstance(last_u, dict) else 0
                                    if last_cached > 0 or cr > prev_cr:
                                        llm_cache_hits += 1
                        continue
                    # 3. Claude Code assistant message.usage
                    msg = obj.get("message")
                    usage = msg.get("usage") if isinstance(msg, dict) else obj.get("usage")
                    if isinstance(usage, dict) and (
                        "cache_read_input_tokens" in usage or "input_tokens" in usage
                    ):
                        uncached = int(usage.get("input_tokens") or 0)
                        cached = int(usage.get("cache_read_input_tokens") or 0)
                        cwrite = int(usage.get("cache_creation_input_tokens") or 0)
                        out_t = int(usage.get("output_tokens") or 0)
                        if uncached > 0 or cached > 0 or out_t > 0:
                            msg_id = str(msg.get("id") or "") if isinstance(msg, dict) else ""
                            old = claude_usage.pop(msg_id, None) if msg_id else None
                            old_u, old_r, old_w, old_o = old or (0, 0, 0, 0)
                            tok_in += uncached + cached + cwrite - old_u - old_r - old_w
                            tok_cache_read += cached - old_r
                            tok_cache_write += cwrite - old_w
                            tok_out += out_t - old_o
                            llm_calls += 0 if old else 1
                            llm_cache_hits += int(cached > 0) - int(old_r > 0)
                            if msg_id:
                                claude_usage[msg_id] = [uncached, cached, cwrite, out_t]
                                # Lines of one response sit close together.
                                while len(claude_usage) > 32:
                                    claude_usage.pop(next(iter(claude_usage)))
    except Exception:
        pass

if not model_name and detected_model:
    model_name = detected_model

if state_file:
    try:
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "v": 3,
                    "ts": now,
                    "status": status,
                    "repo": repo,
                    "branch": branch,
                    "t_path": transcript_path,
                    "t_offset": t_offset,
                    "tok_in": tok_in,
                    "tok_cache_read": tok_cache_read,
                    "tok_cache_write": tok_cache_write,
                    "tok_out": tok_out,
                    "llm_calls": llm_calls,
                    "llm_cache_hits": llm_cache_hits,
                    "model": detected_model,
                    "parent_session_id": parent_session_id,
                    "subagent_children": subagent_children,
                    "pending_roles": pending_roles[-16:],
                    "claude_usage": claude_usage,
                },
                f,
            )
    except Exception:
        pass

body = {
    "agent_id": agent_id,
    "session_id": session_id,
    "host": host_short,
    "client": client,
    "repo": repo,
    "branch": branch,
    "status": status,
}
if model_name:
    body["model"] = model_name
if last_tool:
    body["last_tool"] = last_tool
if parent_session_id:
    body["parent_session_id"] = parent_session_id
if subagent_children:
    body["subagent_children"] = subagent_children
if tok_in > 0 or tok_out > 0 or tok_cache_read > 0:
    body["token_input_total"] = tok_in
    body["token_cache_read"] = tok_cache_read
    if tok_cache_write > 0:
        body["token_cache_write"] = tok_cache_write
    body["token_output_total"] = tok_out
    body["token_total"] = tok_in + tok_out
    if llm_calls > 0:
        body["llm_calls"] = llm_calls
        body["llm_cache_hits"] = llm_cache_hits

req = urllib.request.Request(
    f"{base_url}/api/agents/heartbeat",
    data=json.dumps(body).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=0.8) as resp:
        resp.read(64)
except Exception:
    pass
PY
}

if [ "${TREEDB_HOOK_SYNC:-0}" = "1" ]; then
  run_worker </dev/null >/dev/null 2>&1 || true
else
  ( run_worker ) </dev/null >/dev/null 2>&1 &
fi
exit 0
