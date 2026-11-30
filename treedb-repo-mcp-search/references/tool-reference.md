# TreeDB Multi-Repo MCP Tool Reference

All 16 MCP tools exposed by `treedb-repo-mcp` (v0.3.0+) over Streamable HTTP (`POST /mcp`) and stdio.

## Multi-Repo & Commit Pinning Parameters

- **`repo`** (`string`): Target a single mounted repository (e.g. `"snissn/gomap"`). On multi-repo servers with `default_repo` configured (such as `host185`, where `default_repo = "snissn/physics"`), single-repo tools fall back to `default_repo` when omitted; always pass `repo` explicitly for clarity.
- **`repos`** (`string[]`): Fan out search/symbol/memory queries across multiple mounted repositories in parallel.
- **`ref`** (`string`): Optional git commit SHA, branch, or `"HEAD"` for commit-exact fail-closed overlay search (`search`, `search_code`, `phrase_search`, `find_symbol`, `get_file_context`, `memory_recall`).
- **Telemetry Headers (HTTP)**: `X-Agent-Id`, `X-Session-Id`, `X-Agent-Host` attribute passive tool calls on `/dashboard`.

## Repository Lifecycle & Telemetry Tools

1. **`list_repos`** — Returns `multi_repo`, `default_repo`, `repo_count`, `overall_health`, `backfill_queue`, and per-repo summaries (`head_sha`, `indexed_sha`, `lag_commits`, `files_indexed`, `symbol_count`, `disk_mib`, `pinned`, `auto_managed`, `idle_days`, `queries_24h`, `embedding_state`, `embedding_progress_pct`).
2. **`register_repo`** — Dynamically clones (shallow mirror) and mounts an arbitrary GitHub repo (`github_repo: "owner/repo"`) or local `path`.
   - Params: `github_repo`, `path`, `name`, `pinned` (default `false`), `disable_github`, `added_by`, `wait_lexical_sec` (default `15`, max `60`).
   - Runs Stage 1 lexical + AST symbol indexing immediately (~5–30s) and enqueues Stage 2 GPU embedding backfill automatically; unpinned repos auto-evict after `repo_idle_ttl` (default `14d`).
3. **`remove_repo`** — Unmounts a repo, stops its watchers/pollers, and optionally deletes its managed mirror + TreeDB data dir (`repo` required, `force`, `delete_data`). Refuses pinned repos unless `force: true`.
4. **`register_turn`** — Persists one structured agent turn into `control.db` for the Owner Dashboard (`/dashboard`).
   - Required: `agent_id`, `session_id`, `summary`.
   - Optional: `host`, `repo`, `task_ref`, `branch`, `head_sha`, `status` (`working|blocked|done|failed|idle`), `tools_used`, `files_touched`, `next_action`.
   - Built-in secret scanning rejects credentials/tokens before persistence.

## Search, Symbol, Context, Memory, & Admin Tools

5. **`search`** — Unified search across `repo`, `issues`, `prs`, `comments` (`repo`, `repos`, `ref`, `query`, `sources`, `mode`, `vector_mode`, `operator`, `query_mode`, `fuzzy`, `exclude_bots`, `top_k`, `max_per_parent`, `response_mode`, `max_passage_runes`, `explain`).
6. **`search_code`** — Repo prose/code search with scalar filters (`top_dir`, `sub_dir`, `ext`, `lang`, `path`, `path_prefix`, `max_chunks_per_file`, `response_mode: "compact"|"passage"|"chunk"`).
7. **`search_github`** — GitHub issues/PRs/reviews/comments search (`scope`, `state`, `author`, `exclude_bots`, `label`, `comment_kind`, `number_min`, `number_max`, `updated_after`, `updated_before`, `max_per_thread`).
8. **`phrase_search`** — Native streaming Block-Max WAND exact/proximity phrase search (`phrase`, `slop`, `collection`, `top_dir`, `ext`, `exclude_bots`, `state`, `body_only`, `exact_literal`, `dedupe_content`, `top_k`, `max_per_parent`, `explain`).
9. **`find_symbol`** — AST symbol lookup (`name`, `kind`, `lang`, `top_dir`, `defs_only`, `top_k`, `repo`, `repos`, `ref`).
10. **`get_file_context`** — Fetch file chunks by `chunk_ordinal` (±1 neighbor) or `start_line`/`end_line` with explicit `status` and `skip_reason` (`repo`, `ref`, `path`).
11. **`get_github_thread`** — Reconstruct full issue/PR body + chronological comments/reviews (`repo`, `number`, `exclude_bots`, `offset`, `limit`).
12. **`memory_retain`** — Persist code-linked agent memory with secret scanning & immutable versioning (`repo`, `namespace`, `kind`, `title`, `body`, `tags`, `linked_paths`, `linked_symbols`, `linked_commit_sha`, `supersedes_id`, `ttl_seconds`).
13. **`memory_recall`** — Recall retained memories with automatic git code-drift warnings (`repo`, `repos`, `query`, `namespace`, `kind`, `tag`, `linked_path`, `ref`, `include_inactive`, `include_expired`, `top_k`).
14. **`memory_invalidate`** — Mark a memory inactive with `reason` or `superseded_by` (`repo`, `id`).
15. **`sync_now`** — Trigger immediate incremental repo/GitHub sync and/or maintenance (`target_repo`, `repo`, `github`, `maintain`).
16. **`status`** — Detailed daemon/index status (unified across all repos or scoped to `repo`).

## Lexical-First + Background GPU Backfill Behavior

When a newly mounted repo is in Stage 1 (`embedding_state: "pending"` or `"backfilling"`):
- Omitting `mode` or passing `mode: "hybrid"` automatically falls back to lexical search and appends `"embedding_backfill_in_progress: using lexical search until background GPU embeddings complete"` in `notes`.
- Passing `mode: "vector"` returns a clear error until backfill completes.
- Once Stage 2 finishes (`embedding_state: "ready"`), queries automatically use full `hybrid` RRF and `vector` search with zero restart.
