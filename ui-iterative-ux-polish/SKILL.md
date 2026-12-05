---
name: ui-iterative-ux-polish
description: Iteratively audit, redesign, and polish web apps and operational dashboards until they look genuinely normal, calm, and deeply usable. Use when a UI looks cramped, cluttered, broken, or unpolished and needs real headless-Chrome screenshots, DOM geometry audits, live-data preview loops, and multi-persona subagent usability sign-off across multiple iterations (never declaring victory after a single CSS tweak).
---

# UI Iterative UX Polish

Use this skill to transform cluttered, broken, or amateur web UIs and operational dashboards into calm, modern, production-grade interfaces through **evidence-driven multi-round iteration** — never declaring victory after a single pass.

## Core Principles (Why Single-Turn Edits Fail)

1. **Never edit blind:** Always capture real rendered screenshots (desktop `1440×900`, laptop `1280×800`, narrow `960×900`, plus every primary tab/state) AND computed DOM geometry metrics (`audit.json`) before and after every iteration.
2. **Never self-grade:** Launch **3 independent read-only persona subagents** (Design Director, Target Operator/User, Readability & Tables/Accessibility Auditor) to inspect the actual PNG screenshots + `audit.json` and enforce strict numeric exit criteria.
3. **Iterate until unanimous 3/3 PASS:** Re-use the same 3 persona subagents across Round 0 (baseline FAIL) → Round 1 → Round 2 → Round 3 until **all 3 personas independently sign off PASS** with zero P0/P1 defects.
4. **Live-data fast loop:** When polishing an embedded or server-backed UI (e.g., Go `//go:embed` dashboard), use `scripts/preview_proxy.mjs` to serve your local HTML/CSS/JS while proxying `/api/*` to the live server so each iteration takes seconds with 100% real production data.

## Workflow

### Step 1: Check Repo Guardrails & Capture Baseline (`Round 0`)

1. Check existing frontend/HTML tests first for repo-specific constraints (e.g. forbidden CSS like `@keyframes`, `transition:`, `-webkit-line-clamp`, or required DOM IDs).
2. Run the zero-dependency Chrome CDP auditor against the live URL (or local preview):

```sh
node <SKILL_DIR>/scripts/ui_audit.mjs \
  <URL> <OUT_DIR>/audit_r0 \
  1440x900,1280x800,960x900 \
  <comma_separated_tabs_optional>
```

3. Inspect both `<OUT_DIR>/audit_r0/audit.json` and the PNG screenshots (`fold_1440x900.png`, `fold_1280x800.png`, `full_1440x900.png`, `tab_*.png`) directly with multimodal `read_file`. Check `consoleErrors` and `failedRequests` immediately — silent JS errors often hide empty panels.

### Step 2: Launch 3-Persona Round 0 Critique

Spawn 3 parallel read-only subagents (`research` or read-only `graph-reviewer`) using the prompt templates in [references/personas-and-rubric.md](references/personas-and-rubric.md):

1. **Persona 1 — Principal Design Director:** Surface calm, visual hierarchy, border/shadow restraint, single brand accent, chrome-to-content ratio, KPI symmetry, typography.
2. **Persona 2 — Target Operator / End User:** First-10-second triage, default landing view IA, above-the-fold signal on `1280×800`, scroll fatigue, hidden/clipped actions, live vs empty states.
3. **Persona 3 — Readability, Tables & Accessibility Auditor:** Horizontal table overflow (`overflowPx === 0`), pill soup reduction, numeric alignment (`tabular-nums`), card text truncation, contrast (`>= 4.5:1`), zero console errors.

Each persona MUST return: (a) Top 5 P0/P1 defects, (b) concrete prescriptive fixes, and (c) **exact numeric exit criteria** they will grade against in Round 2+.

### Step 3: Execute Iterative Fix Loop (`Round 1 -> Round N`)

For each iteration:

1. **Synthesize** all 3 personas' P0/P1 findings into one coherent redesign contract (do not patch symptoms piecemeal).
2. **Apply structural fixes** (design tokens, chrome consolidation, fixed-layout `<colgroup>` tables, row pagination caps with `Show more`, nominal pill-to-dot demotion, card clamping/truncation, JS bug fixes).
3. **Preview with real live data** using the zero-dependency proxy (no rebuild/restart needed per tweak):

```sh
node <SKILL_DIR>/scripts/preview_proxy.mjs <LOCAL_HTML_PATH> <UPSTREAM_ORIGIN> 7399 &
PROXY_PID=$!
trap "kill $PROXY_PID 2>/dev/null || true" EXIT
sleep 1
node <SKILL_DIR>/scripts/ui_audit.mjs http://127.0.0.1:7399/dashboard <OUT_DIR>/audit_r1 1440x900,1280x800,960x900 <tabs>
```

4. **Self-inspect** `audit_rN/audit.json` + screenshots first to catch obvious regressions (e.g., null DOM refs, header overlap) before spending a persona round.
5. **Re-audit with the SAME 3 persona subagents** (reusing their conversation IDs via `send_message` so they grade strictly against their own Round 0 exit criteria).
6. **Repeat** until **all 3 personas return `PASS`**. Never stop at 2/3 PASS or waive a P1 failure.

### Step 4: Hard Verification & Ship

1. Run the repository's unit/HTML/contract test suite (`go test`, `npm test`, etc.).
2. Verify all numeric invariants in the final `audit.json`:
   - `docOverflowX === 0` and `overflowingTables.length === 0` at `1440×900` and `1280×800`
   - `wrappedButtonsCount === 0`, `squishedCellsCount === 0`, `clippedInputs.length === 0`
   - `consoleErrors.length === 0` and `failedRequests.length === 0`
   - Default view height bounded (`<= 4.0` scroll pages on operational dashboards) and pill soup reduced (`> 70%` vs baseline)
3. Terminate persona subagents cleanly, open PR / pass CI / deploy, and report before-vs-after metrics with clickable paths.

## Bundled Scripts & References

- `scripts/ui_audit.mjs` — Zero-dependency Node + Chrome CDP screenshot and DOM geometry auditor (requires Node 22+ native `WebSocket` and local Chrome/Chromium).
- `scripts/preview_proxy.mjs` — Local HTML preview proxy that forwards `/api/*` to a live backend for 3-second iteration cycles.
- [references/personas-and-rubric.md](references/personas-and-rubric.md) — Exact 3-persona prompt templates, numeric exit criteria matrix, and common UI failure-to-fix catalog.
