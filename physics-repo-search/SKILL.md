---
name: physics-repo-search
description: Search the live snissn/physics repository (markdown papers, notes, Lean proofs, Python code) and all GitHub issues, pull requests, reviews, and comments via the hosted multi-repo treedb-repo-mcp server on host185 (http://192.168.0.185:7337/mcp, dashboard http://192.168.0.185:7337/dashboard). Use when researching prior claims, theorems, provenance, issues, or PR discussions in snissn/physics instead of slow local grep or GitHub API pagination.
---

# Physics Repo MCP Search (`snissn/physics`)

Use this skill to query `snissn/physics` on the live **multi-repo** `treedb-repo-mcp` server hosted on `host185`.

For general multi-repo workflows (including auto-adding other GitHub repos via `register_repo`), full 16-tool schemas, and CLI usage, see `treedb-repo-mcp-search` ([tool reference](../treedb-repo-mcp-search/references/tool-reference.md)). For daemon operations or troubleshooting, use `treedb-repo-mcp-ops`.

## Live Endpoints & Architecture

- **Streamable HTTP MCP**: `http://192.168.0.185:7337/mcp` (`default_repo = "snissn/physics"`)
  - **Owner Activity Dashboard**: `http://192.168.0.185:7337/dashboard`
  - **Health / Status**: `http://192.168.0.185:7337/health`, `http://192.168.0.185:7337/status?repo=snissn/physics`
- **Multi-Repo Unix socket on `host185`**: `/home/mikers/treedb-mcp-work/multi.sock`
- **Config / Data**: `/home/mikers/treedb-mcp-work/repos.toml` (`snissn/physics` is pre-pinned at `/home/mikers/treedb-mcp-work/physics` and `/home/mikers/treedb-mcp-work/physics-db`)
- **Off-Box GPU Embeddings**: `BAAI/bge-m3` (1024d, 8,192 tokens, FP16 CUDA) runs on **`192.168.0.171` (RTX 5060 Ti)** via an auto-reconnecting SSH tunnel (`127.0.0.1:8089` on `host185`), keeping `host185`'s GPU 100% free for physics compute!

## Quick Commands

Always pass `repo=snissn/physics` explicitly (though omitting `repo` falls back to `default_repo = "snissn/physics"` for backward compatibility), use `response_mode=passage` for compact excerpts, use `ref=<sha|HEAD>` for commit-exact verification, and log substantive turns via `register_turn`:

```sh
export TREEDB_MCP_URL="http://192.168.0.185:7337/mcp"
MCP="$HOME/.codex/skills/treedb-repo-mcp-search/scripts/mcp_call.py"

# 1. Check status & mounted repos
"$MCP" repos
"$MCP" call status --arg repo=snissn/physics

# 2. Hybrid/lexical/vector search across physics repo + GitHub
"$MCP" call search --arg repo=snissn/physics --arg query="local measurement-dependent CHSH" --arg exclude_bots=true --arg response_mode=passage --arg top_k=8
"$MCP" call search_code --arg repo=snissn/physics --arg query="elastic electron" --arg top_dir=qm-foundations --arg ext=md --arg response_mode=passage --arg top_k=8

# 3. AST symbol lookup (Python/Go/etc.) & exact phrase search
"$MCP" call find_symbol --arg repo=snissn/physics --arg name=solve --arg defs_only=true --arg top_k=8
"$MCP" call phrase_search --arg repo=snissn/physics --arg phrase="elastic electron" --arg collection=repo --arg body_only=true --arg dedupe_content=true --arg top_k=5

# 4. Filtered GitHub issue/PR/comment search + full thread reconstruction
"$MCP" call search_github --arg repo=snissn/physics --arg query="Bell" --arg scope=all --arg state=open --arg exclude_bots=true --arg top_k=10
"$MCP" call get_github_thread --arg repo=snissn/physics --arg number=2760 --arg exclude_bots=true --arg limit=30

# 5. Reconstruct file context (optionally pinned to exact commit via --arg ref=HEAD)
"$MCP" call get_file_context --arg repo=snissn/physics --arg path="qm-foundations/PHASE-BELL-RESET-2026-09.md" --arg chunk_ordinal=0

# 6. Log substantive turn to Owner Dashboard (no secrets/tokens)
"$MCP" turn --repo snissn/physics --status working --summary "Verified CHSH provenance across qm-foundations" --next-action "Check PR#2760 comments"
```

## `snissn/physics` High-Signal Filter Hints

- **Top-level directories (`top_dir`)**: `qm-foundations`, `docs`, `ec-simulation`, `research-intake`, `.` (root files like `AGENTS.md`, `README.md`).
- **Common extensions (`ext`)**: `md`, `tex`, `py`, `lean`, `go`, `txt` (`.json`, `.jsonl`, `.csv`, `.npz`, `.f64le`, `.pdf` are excluded by default — inspect directly on disk).
- **GitHub noise control**: pass `exclude_bots=true` by default so automated review bots do not crowd out physics discussions.
- **Validation**: always check `snapshot.indexed_head_sha` and reconstruct full context with `get_file_context` or `git show origin/main:<path>` before making scientific or provenance claims.
