#!/usr/bin/env python3
"""Live evaluation probe for treedb-repo-mcp servers.

Runs read-only health, telemetry, latency, symbol, lexical/hybrid, and phrase-explain
checks against a running treedb-repo-mcp server and emits an actionable scorecard.

Examples:
  eval_probe.py --url http://192.168.0.185:7337/mcp
  eval_probe.py --url http://192.168.0.185:7337/mcp --json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def base_url_from_mcp(mcp_url: str) -> str:
    u = mcp_url.rstrip("/")
    if u.endswith("/mcp"):
        return u[:-4]
    return u


def http_get_json(url: str, timeout: float = 15.0) -> tuple[int, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw)
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", errors="replace")}
    except Exception as e:
        return 0, {"error": str(e)}


def mcp_call(mcp_url: str, tool: str, args: dict[str, Any], timeout: float = 30.0) -> tuple[float, Any, str | None]:
    t0 = time.perf_counter()
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": args},
    }).encode("utf-8")
    req = urllib.request.Request(
        mcp_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "X-Agent-Id": "treedb-mcp-evaluator",
            "X-Session-Id": "eval-probe",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            env = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return (time.perf_counter() - t0) * 1000.0, None, str(e)
    ms = (time.perf_counter() - t0) * 1000.0
    if "error" in env:
        return ms, None, str(env["error"])
    res = env.get("result", {})
    content = res.get("content") or []
    text = content[0].get("text", "") if content else ""
    if res.get("isError"):
        return ms, None, text
    try:
        return ms, json.loads(text), None
    except json.JSONDecodeError:
        return ms, text, None


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate a live treedb-repo-mcp server.")
    parser.add_argument(
        "--url",
        default=os.environ.get("TREEDB_MCP_URL", "http://192.168.0.185:7337/mcp"),
        help="Streamable HTTP MCP URL (default: $TREEDB_MCP_URL or http://192.168.0.185:7337/mcp)",
    )
    parser.add_argument("--repo", default="", help="Optional single repo name to focus live query probes on")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON scorecard")
    ns = parser.parse_args()

    mcp_url = ns.url.strip()
    base = base_url_from_mcp(mcp_url)
    actions: list[dict[str, str]] = []

    h_code, health = http_get_json(base + "/health")
    d_code, dash = http_get_json(base + "/api/dashboard")
    e_code, err_events = http_get_json(base + "/api/events?errors_only=true&limit=10")
    z_code, zero_events = http_get_json(base + "/api/events?zero_hits=true&limit=10")

    if h_code != 200:
        actions.append({"severity": "P0", "kind": "BUG", "detail": f"GET /health failed (HTTP {h_code}): {health}"})
    if d_code != 200:
        actions.append({"severity": "P1", "kind": "UX", "detail": f"GET /api/dashboard unavailable (HTTP {d_code})"})
    if e_code == 404:
        actions.append({"severity": "P2", "kind": "UX", "detail": "GET /api/events not yet mounted on server"})

    repos = dash.get("repos", []) if isinstance(dash, dict) else []
    for r in repos:
        name = r.get("name", "?")
        if r.get("health") == "error":
            actions.append({
                "severity": "P0",
                "kind": "BUG",
                "detail": f"repo {name} health=error: {r.get('health_reason', '')}",
            })
        elif r.get("lag_commits", 0) > 5:
            actions.append({
                "severity": "P1",
                "kind": "PERF",
                "detail": f"repo {name} is {r.get('lag_commits')} commits behind HEAD",
            })
        if r.get("embedding_state") == "error":
            actions.append({
                "severity": "P0",
                "kind": "BUG",
                "detail": f"repo {name} GPU embedding backfill error: {r.get('embedding_error', '')}",
            })

    ov = dash.get("overview", {}) if isinstance(dash, dict) else {}
    if ov.get("p95_latency_ms_24h", 0) > 400:
        actions.append({
            "severity": "P1",
            "kind": "PERF",
            "detail": f"24h p95 latency is {ov.get('p95_latency_ms_24h')}ms (>400ms threshold)",
        })
    if ov.get("error_rate_pct_24h", 0) > 5.0:
        actions.append({
            "severity": "P0",
            "kind": "BUG",
            "detail": f"24h MCP error rate is {ov.get('error_rate_pct_24h'):.1f}% (>5% threshold)",
        })

    # Live non-mutating MCP probes
    probes: list[dict[str, Any]] = []
    ms, lr, err = mcp_call(mcp_url, "list_repos", {})
    probes.append({"probe": "list_repos", "ms": round(ms, 1), "ok": err is None, "error": err})

    # Pick target repos for live probes
    mounted_names = [r.get("name") for r in repos if r.get("name")]
    if ns.repo:
        probe_repos = [ns.repo]
    else:
        probe_repos = mounted_names[:4]

    for rname in probe_repos:
        # 1. search_code passage probe
        q = "TreeDB" if "treedb" in rname.lower() or "gomap" in rname.lower() else "electron"
        ms, sc, err = mcp_call(mcp_url, "search_code", {
            "repo": rname, "query": q, "response_mode": "passage", "top_k": 3, "explain": True,
        })
        hits = len(sc.get("hits", [])) if isinstance(sc, dict) else 0
        mode = sc.get("mode", "") if isinstance(sc, dict) else ""
        notes = sc.get("notes") if isinstance(sc, dict) else None
        probes.append({
            "probe": f"search_code({rname})",
            "ms": round(ms, 1),
            "ok": err is None and hits > 0,
            "hits": hits,
            "mode": mode,
            "notes": notes,
            "error": err,
        })
        if err:
            actions.append({"severity": "P0", "kind": "BUG", "detail": f"search_code({rname}) failed: {err}"})
        elif hits == 0:
            actions.append({"severity": "P1", "kind": "QUALITY", "detail": f"search_code({rname}, q={q!r}) returned 0 hits"})

        # 2. find_symbol probe on code repos
        if any(k in rname.lower() for k in ("gomap", "treedb-repo-mcp")):
            sym = "Open" if "gomap" in rname.lower() else "NewMulti"
            ms, fs, err = mcp_call(mcp_url, "find_symbol", {
                "repo": rname, "name": sym, "defs_only": True, "top_k": 3,
            })
            shits = len(fs.get("hits", [])) if isinstance(fs, dict) else 0
            probes.append({
                "probe": f"find_symbol({rname}, {sym})",
                "ms": round(ms, 1),
                "ok": err is None and shits > 0,
                "hits": shits,
                "error": err,
            })
            if err or shits == 0:
                actions.append({"severity": "P1", "kind": "QUALITY", "detail": f"find_symbol({rname}, {sym}) hits={shits} err={err}"})
            elif ms > 50:
                actions.append({"severity": "P1", "kind": "PERF", "detail": f"find_symbol({rname}, {sym}) took {ms:.1f}ms (>50ms)"})

    scorecard = {
        "target": mcp_url,
        "health_http": h_code,
        "dashboard_http": d_code,
        "events_api_http": e_code,
        "overall_health": dash.get("overall_health") if isinstance(dash, dict) else "unknown",
        "backfill_queue": dash.get("backfill_queue") if isinstance(dash, dict) else [],
        "overview_24h": ov,
        "repos": repos,
        "recent_error_events": err_events.get("events", []) if isinstance(err_events, dict) and e_code == 200 else [],
        "recent_zero_hit_events": zero_events.get("events", []) if isinstance(zero_events, dict) and z_code == 200 else [],
        "live_probes": probes,
        "actions": actions,
    }

    if ns.as_json:
        print(json.dumps(scorecard, indent=2))
        return 0

    print(f"# TreeDB MCP Live Evaluation Scorecard ({mcp_url})")
    print(f"- Overall Health: `{scorecard['overall_health']}` | Backfill Queue: `{scorecard['backfill_queue']}`")
    print(
        f"- 24h Telemetry: queries={ov.get('queries_24h', 0)}, errors={ov.get('errors_24h', 0)} "
        f"({ov.get('error_rate_pct_24h', 0):.1f}%), zero_hits={ov.get('zero_hit_queries_24h', 0)}, "
        f"fallbacks={ov.get('fallback_queries_24h', 0)}, p50={ov.get('p50_latency_ms_24h', 0)}ms, "
        f"p95={ov.get('p95_latency_ms_24h', 0)}ms"
    )
    print("\n## Mounted Repositories")
    for r in repos:
        print(
            f"- **{r['name']}**: health=`{r['health']}` emb=`{r.get('embedding_state')}` "
            f"({r.get('embedding_progress_pct', 0):.1f}%) files={r.get('files_indexed', 0)} "
            f"syms={r.get('symbol_count', 0)} lag={r.get('lag_commits', 0)} "
            f"disk={r.get('disk_mib', 0):.1f}MiB"
            + (f" — `{r.get('health_reason')}`" if r.get("health_reason") else "")
        )
    print("\n## Live Probes")
    for p in probes:
        status = "PASS" if p["ok"] else "FAIL"
        extra = f" hits={p.get('hits')} mode={p.get('mode')}" if "hits" in p else ""
        if p.get("error"):
            extra += f" err={p['error']}"
        print(f"- [{status}] {p['probe']} ({p['ms']}ms){extra}")
    print("\n## Action Items")
    if not actions:
        print("- None — all checks green.")
    else:
        for a in actions:
            print(f"- **[{a['severity']} {a['kind']}]** {a['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
