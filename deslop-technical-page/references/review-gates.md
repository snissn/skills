# Independent Four-Gate Review Protocol

An author who just rewrote a technical page already holds the private context that missing premises rely on. Always freeze the candidate files first (recording exact file paths and checksums or git diff state) and evaluate **Gate 1 (Comprehension)**, **Gate 2 (Prose Flow & Scannability)**, **Gate 3 (Source-Pinned Fidelity)**, and **Gate 4 (Surface, Twin Parity & Layout Verification)** separately.

When subagents are available, use fresh read-only reviewers (`EnableWriteTools=false`, `EnableSubagentTools=false`). Do **not** pass your working ledger, `D01`–`D16` diagnosis, prior drafts, or desired verdict into Gate 1 or Gate 2; give Gate 3 only the frozen upstream sources, baseline page, and revised candidate without telling it whether to pass or fail.

---

## Gate 1: Comprehension (Fresh Reader, Candidate Only)

Give a fresh read-only reviewer **only** the revised page (rendered text or `.astro` + data module / `.md` twin) and a 1-line audience description (e.g., *"Audience: an experienced software engineer who uses GitHub PRs and AI coding tools, has never worked on this repository, and does not know its internal issue tracker"*).

Run two sub-checks in order:

### 1A. Isolated First-Screen Entry Check (Hero + Walkthrough + Metrics Strip Only)
Ask the reviewer to answer strictly from the opening screen, flagging anything that required guessing or outside knowledge:
1. What concrete problem with existing tools or workflows motivates this page?
2. What does the system actually do, in plain operational steps, and when does it run?
3. Where does it deploy or integrate (e.g., local editor, CI, self-hosted server, cloud)?
4. Are there any terms, acronyms, stage names, or numbers in the hero/walkthrough/metrics strip whose meaning or scope is unclear at first encounter?

### 1B. Full-Page Technical Comprehension Check
Give the reviewer the full candidate and ask them to answer with quoted passage evidence (allowing `"not explained"`):
1. How do the major architectural pieces fit together from input to output?
2. For each benchmark or empirical table: what was varied, what baseline or control stayed fixed, what do the columns measure, and why did the winning approach improve cost, latency, or quality?
3. Which approaches failed or performed poorly, and when (if ever) should someone use them?
4. What do I need to have in place before running the setup snippets, and what is the safe way to roll them out?
5. What does this system explicitly **not** do, not yet support deeply, or not yet have published benchmark sweeps for?

**Fail Gate 1** if an outside engineer has to guess the product's mechanism, cannot tell what a table column or ratio counts, or misinterprets a scoped measurement as an unconditional guarantee.

---

## Gate 2: Prose Flow & Scannability (Fresh Reader, Candidate Only)

Have a fresh read-only reviewer read the entire candidate continuously from top to bottom—including kickers, headings, transitions, table headers/cells, captions, and link labels—at normal reading speed.

Ask the reviewer to quote exact locations and explain the reading friction wherever they encounter:
1. **Leftover internal shorthand (`D02`):** unexplained issue numbers (`#556`), sprint/wave/phase/track/arm labels, internal script filenames, or raw environment flags used as prose nouns.
2. **Unpacked noun stacks or coined buzzwords (`D03`):** Title-Case metaphors or 4+ word modifier chains that force mental translation.
3. **Performative meta-labels (`D04`):** phrases congratulating the text for being `"honest"`, `"strictly"`, `"deterministic"`, or `"zero-variance"`.
4. **Synthetic AI rhythm (`D05`):** repetitive `A · B · C` ticker kickers on every section, back-to-back `—verbing` em-dash tails, or abrupt dictionary-style `"X is Y"` resets instead of connected sentences that build on active context.
5. **Cryptic table cells (`D06`):** nested parenthetical codes, undefined abbreviations, or overstuffed cells that cannot be parsed in a single scan.
6. **Soap-opera teasers, garden-path sentences, type-mismatched comparisons, or negative strawman constructions (`D13`–`D16`):** sentences that announce results exist without stating them, withhold the subject or core noun until the end of a clause, compare an engine/structure against a process/verb, or teach a rejected design only to pivot with *"Instead..."* / *"Rather than..."*.

**Fail Gate 2** if recurring slop patterns, stiff transitions, or cryptic table cells remain—even if a careful reader could reconstruct the facts in Gate 1.

---

## Gate 3: Source-Pinned Fidelity (Fresh Reader, Frozen Source + Candidate)

Give a fresh read-only reviewer:
- The **frozen upstream technical sources** (e.g., pinned architecture docs, benchmark `RESULTS.md`, config schemas) and, when rewriting an existing page, the **pre-edit baseline page** (for net-new pages, compare against the frozen upstream sources alone and record the pre-edit baseline as inapplicable), plus
- The **frozen revised candidate** (both HTML/data source and any `.md` / `llms` twins if present),
with neutral instructions to hunt for any factual, scope, denominator, or configuration drift (`D12`).

Require explicit verification of:
1. **Numbers, ranges, and units:** latencies (`p50`/median vs. mean), byte/token sizes (`KB` vs. `KiB`), dollar figures, multipliers, percentages, and sample sizes (`n=...`).
2. **Denominators and claim types:**
   - Precision on reported findings vs. recall against a fixed ground-truth bug set.
   - Exact-head PR findings vs. cumulative all-push thread totals.
   - Local repo-aware config effects (when MCP tools were not invoked) vs. active MCP tool runs.
   - Valid/verified tool calls vs. citation counts vs. `>16 KiB` inline output spills.
3. **Controls, caveats, and negative/held results:** hardware/environment context, cold-index amortization caveats, provider-route price variance, held-back failed iterations, negative sharding trade-offs, and unpublished qualification sweeps.
4. **Operational & setup contracts:** exact CLI flags, tool counts and schema byte budgets, config keys and comments (prerequisites, required booleans, auth modes, webhook + polling interaction, `shadow` → `comment` rollout, custom-runner sandbox ownership), verdict enums, and copyable prompts.

**Fail Gate 3** on any ungrounded claim, dropped caveat, shifted denominator, broken config snippet, or factual discrepancy between the HTML page and its `.md` twin.

---

## Gate 4: Surface, Twin Parity & Layout Verification

Run deterministic verification matched to the deliverable type:

### 4A. Rendered Web Targets (Astro / React / Next / Static + Worker Sites)
1. **Build, typecheck & test suite:** Run the repository's production build, typecheck, and test suite (`npm run build && npm run typecheck && npm test` or equivalent), verifying component catalog compliance, statement-only heading checks (zero `?`/`？` where required), product-domain link boundaries, and table cell markup checks.
2. **HTML ↔ `.md` ↔ `llms.txt` ↔ `llms-full.txt` parity:** For every Markdown or LLM reference surface that exists in the repository (`.md` route twin, `llms.txt`, `llms-full.txt`), confirm parity of sections, tables, setup blocks, and scope caveats with the HTML page without stale terminology; record absent surfaces as inapplicable.
3. **Headless browser geometry & interaction (`390px`, `1024px`, `1280px`, `1440px`, light & dark):**
   - At mobile (`390px`) and wide desktop (`1440px`) in both light and dark themes: verify HTTP `200`, zero console/network errors, single `<h1>`, copy-button clipboard accuracy, and zero document horizontal overflow (`document.documentElement.scrollWidth <= document.documentElement.clientWidth`).
   - Across desktop widths (`1024px`, `1280px`, `1440px`): verify every comparison `.table-wrap` / table container on the page fits without horizontal scrollbars (`el.scrollWidth <= el.clientWidth`), and every visible `<th>` column header maintains readable width (`>= 80px`, no vertical letter-stacking) on both the target page and any sibling page consuming shared tables.
   - When authorized to edit, add permanent route and desktop table-fit assertions to the repository's browser check script if missing; for audit-only requests, report missing coverage instead of modifying test files.

### 4B. Standalone Markdown / README Targets (No Web Build or `.md` Twin)
1. Verify heading hierarchy and repository heading conventions (e.g., informative statements rather than rhetorical questions).
2. Check all relative file paths, anchor fragments, and fenced code block language tags.
3. Inspect Markdown tables for column count (prefer `<= 5` concise columns) and plain-text terminal/GitHub readability.
4. Record web-build, `.md`/`llms.txt` twin parity, and browser viewport sub-checks as **inapplicable (standalone Markdown target)** in the final report.

---

## Neutral Reviewer Prompt Template (Gates 1–3 Combined or Separate)

When delegating to a fresh read-only subagent, keep Gate 1+2 free of upstream sources if running a pure reader test, or run two independent read-only subagents in parallel (**Reader Reviewer** for Gate 1 + Gate 2 with candidate only; **Fidelity Reviewer** for Gate 3 with frozen sources + candidate):

- **Reader Reviewer (Gates 1 & 2 — candidate files ONLY):**
  > *"Read ONLY `<candidate files>` (do not read any other repository docs, diffs, or skill files). Assume you are an experienced external software engineer seeing this page for the first time with zero knowledge of the team's internal issue tracker.*
  > *1. **Gate 1A (Opening screen — hero, walkthrough, and headline metrics ONLY):** (a) What problem with existing tools motivates this page? (b) What does the system do in plain operational steps, and when does it run? (c) Where does it deploy or integrate? (d) Flag any term, stage name, acronym, or number whose meaning or scope is unclear on first encounter.*
  > *2. **Gate 1B (Full page):** With short quotes (allowing 'not explained'), state: (a) how the major pieces fit together from input to output; (b) for each benchmark/table, what varied, what baseline/control stayed fixed, what the columns count, and why the winning approach helped; (c) which approaches failed or lost and when (if ever) to use them; (d) what prerequisites and safe rollout steps setup requires; and (e) what the system explicitly does NOT do or does not yet have published benchmarks for.*
  > *3. **Gate 2 (Prose flow & scannability):** Read top-to-bottom at normal reading speed and quote any leftover tracker/sprint/arm jargon, unpacked buzzwords, performative 'honest'/'strictly' labels, repetitive ticker kickers, em-dash chains, or cryptic table cells.*
  > *Return explicit `PASS` or `FAIL` verdicts for Gate 1 and Gate 2 with line-pinned findings."*

- **Fidelity Reviewer (Gate 3 — frozen sources + candidate files):**
  > *"Compare `<frozen upstream sources (+ pre-edit baseline files when rewriting an existing page)>` against `<candidate HTML + any .md / llms twin files>`. Check every number, range, unit, sample size, denominator (precision vs. recall, exact-head vs. all-push, local config vs. active MCP, verified non-error MCP calls vs. client inline output spills), negative/held result, unpublished benchmark boundary, CLI/TOML config requirement, prompt step, and HTML-vs-twin parity. Return an explicit `PASS` or `FAIL` verdict for Gate 3 with line-pinned citations for any discrepancy."*
