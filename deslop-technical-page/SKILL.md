---
name: deslop-technical-page
description: Diagnose and rewrite public technical web pages, engineering documentation, READMEs, and benchmark landing pages that are factually accurate but read like AI-generated or tracker-assembled prose ("technical slop"). Strip leaked sprint/issue/harness jargon, feature-soup openings, coined buzzwords, performative honesty labels, em-dash chains, and cryptic or overflowing tables while preserving 100% of verified metrics, denominators, caveats, config contracts, and HTML/Markdown twin parity through independent fresh-context review gates.
---

# De-Slop Technical Page

Turn tracker-assembled or AI-flavoured technical pages into clear, direct engineering writing that an outside practitioner understands on first read—without losing a single measurement, denominator, configuration requirement, or scope caveat.

Treat **reader comprehension**, **natural prose rhythm**, **source-pinned factual fidelity**, and **rendered surface parity** as four separate gates. A page whose facts can be reconstructed with effort still fails as public writing; a smooth rewrite that drops a denominator or overflows a desktop table still fails as engineering documentation.

## When To Use & Scope Boundary

Use this skill when creating, auditing, or rewriting:
- Product, feature, or architecture pages on technical websites (`.astro`, `.tsx`, `.mdx`, HTML).
- Benchmark landing pages and evaluation summaries aimed at external engineers.
- Public `README.md` files, setup guides, and `.md` / `llms.txt` / `llms-full.txt` documentation twins.

Scope boundaries:
- **Scientific manuscripts, theorem papers, physics derivations, multi-era theory primers, and formal technical reports:** use `rewrite-scientific-prose` instead (`W01`–`W60`, including [theory-unification-and-primers.md](../rewrite-scientific-prose/references/theory-unification-and-primers.md) for multi-paper cold-reader primers, mathematical premises, preparation ensembles, and quantifier order; repository `README.md` landing guides for scientific projects may compose both skills' vocabulary boundaries).
- **Visual design systems, CSS architecture, and interactive dashboard UX:** compose with `frontend-skill` or `ui-iterative-ux-polish` when visual layout or component styling also needs redesign; do not bypass a repository's design-system component catalog with ad-hoc route-local CSS.
- **Write boundary:** respect audit-only requests. When authorized to edit, keep changes strictly within owned files and preserve all repository build, test, and performance gates (any material build/runtime performance regression blocks mergeability until resolved or explicitly accepted).

## Step 1: Freeze Source & Build a Fact / Denominator / Twin Ledger

Before rewriting a sentence, inspect the current page and its authoritative upstream technical sources (architecture docs, benchmark `RESULTS.md`, CLI flags, config parsers, and test suites). Record a private working ledger outside the published page:

1. **Audience & entry question:** Who lands on this page (e.g., a systems engineer evaluating a tool in 30 seconds), what problem they already recognize, and what action they want to take next.
2. **Quantitative & denominator inventory:** Every metric, latency percentile/range, sample size (`n=...`), baseline comparator, hardware/workload context, and **what the numerator and denominator actually count** (e.g., precision on reported findings vs. ground-truth recall; exact-head threads vs. all-push PR totals; valid tool calls vs. inline output spills).
3. **Held-back, negative, and unpublished boundaries:** Failed optimization candidates, trade-offs where a comparator wins, experimental flags that lost on normal workloads, and harnesses/sweeps that are merged in code vs. published live.
4. **Operational contracts:** Exact CLI flags, config file prerequisites, required keys, safe rollout defaults (`shadow` before `comment`, read-only sandboxes), and copyable prompts.
5. **Coupled consumers & surface twins:**
   - Markdown / LLM twins (`.md` route twins, `llms.txt`, `llms-full.txt`, OpenGraph/meta descriptions).
   - Other pages importing shared data or table exports from the same module (preserve or version shared exports so sibling pages do not break).
   - Existing unit/catalog/link/browser tests (heading rules such as statement-only headings with zero `?`, cross-domain link rules, table markup schemas, and column header width checks).

If the current page summary contradicts the pinned upstream source or omits a qualifying denominator, resolve the conflict in favor of the verified upstream evidence and record the correction in the ledger.

## Step 2: Diagnose Technical-Page Slop (`D01`–`D16`)

Read [the technical-page slop catalogue](references/deslop-catalogue.md) and scan the page for `D01`–`D16`:

| ID | Failure pattern | Core repair |
| --- | --- | --- |
| `D01` | Feature-soup / mechanism-first hero | State what breaks today, what the tool does in plain words, and where it runs before flags or p50 numbers. |
| `D02` | Leaked sprint, issue, and harness taxonomy | Replace `Wave 2`, `Phase A`, `Gen-2`, `Track 3`, `#556`, `arm2`, `PREGATHER=1` in prose with the engineering change; move provenance to footers or a `Source` column. |
| `D03` | Coined internal buzzwords & modifier stacks | Give a plain functional description before any internal stage or config name; drop private metaphors. |
| `D04` | Performative rigor & honesty meta-labels | Delete `"Honest negative result"`, `"Honest scope"`, and filler `"strictly"` / `"deterministic"`; state invariants and limits directly. |
| `D05` | Mechanical AI section cadence | Replace uniform `A · B · C` spec-ticker kickers and `—verbing` em-dash tails with short role labels and varied, active sentences. |
| `D06` | Lab-notebook table shorthand & desktop overflow | Define column units in prose before the table, rewrite cryptic cells in plain phrases, and verify `0px` horizontal table overflow on `1024–1440px` desktops. |
| `D07` | Missing causal bridge between metric and mechanism | Explain what changed, what stayed fixed, and *why* the intervention moved cost, latency, or accuracy. |
| `D08` | Mixed promotional and evidentiary registers | Keep tone calm and factual throughout; present trade-offs and unpublished sweeps in clear, direct prose. |
| `D09` | Unmotivated configuration and prompt dumps | State what file/setup the snippet extends, which safe mode to start in, and what the non-obvious keys control. |
| `D10` | Split-brain human vs. machine twins | Keep HTML, `.md` twins, `llms-full.txt`, and meta descriptions structurally and factually aligned. |
| `D11` | Design-system, heading, and layout-coverage gaps | Follow catalog components and statement-only heading rules; cover the route in automated browser layout/copy tests. |
| `D12` | Over-smoothing precision and denominator loss | Never round a range (`52–253 ms` → `<100 ms`), drop `n=5`, conflate precision with recall, or delete required config keys. |
| `D13` | Teaser meta-announcements & overloaded titles | State concrete claims and numbers directly instead of teasing *"results confirm where we lead"*; strip implementation-spec clutter from titles so every word earns its keep. |
| `D14` | Garden-path / right-delayed subjects | Put the subject and core noun up front (`System X is a <Category> that...`) instead of withholding what the subject is until the end of a participial or prepositional chain. |
| `D15` | Category/type-mismatched comparisons | Match types on both sides of comparative verbs (*engine vs. engine*, *index vs. index*, *pass vs. pass*) rather than comparing a system against a background verb/process. |
| `D16` | Negative constructions & contrived dummy props | Ban *"Rather than X, System Y..."* / strawman-then-*"instead"* detours and fake multi-prop word problems (`[k_1, k_2]`); explain positively what the system does. |

## Step 3: Rebuild the Page Hierarchy & Connected Prose

Restructure paragraphs, kickers, headings, walkthrough steps, and tables around the external reader's sequence of questions—not the project's chronological issue tracker:

1. **Orient the reader in the first screen (`D01`):**
   - Open with the concrete engineering failure or bottleneck the reader already knows, then state what the tool does differently and how it deploys (e.g., local editor MCP vs. self-hosted org daemon).
   - Keep the hero free of unexplained stage names, internal repo filenames, and parenthetical benchmark lists. Let the headline metrics strip or first evidence section carry exact ranges with their scope.
2. **Enforce a clean public/internal vocabulary boundary (`D02`, `D03`):**
   - Ask of every capitalized noun, flag, or `#NNN` token: *"Would a capable engineer who has never read our repo issues know what this means here?"*
   - If it is an internal sprint label (`Wave 5`, `Phase B`, `Gen-2`, `arm4`), replace it with the actual technical mechanism or test condition (*"Cold 3-run repeat verification"*, *"Three-pass review with a false-positive check"*).
   - Keep reproducibility first-class by placing GitHub issue, commit, and harness links in section link rows or a compact `Source` column rather than using `#556` as an English noun.
3. **Write connected prose with natural rhythm (`D04`, `D05`, `D07`, `D08`):**
   - Give kickers a short orientation job (2–4 plain words naming the section's topic) rather than repeating a 3-item spec ticker above every `<h2>`.
   - Use informative statement or action headings (`BRAND_GUIDE` style: lead with the outcome, task, or trade-off; avoid rhetorical `?` headings).
   - Replace `—verbing` participial tails with finite clauses or separate sentences that show cause and effect. Vary sentence length to reflect logical hierarchy.
   - Delete self-congratulatory framing (`"Honest caveat"`, `"Strictly deterministic"`, `"Zero-variance"`). Saying *"TreeDB never runs your test suite during review"* or *"Three-way sharding cost 2.6×–3.7× more on 4–7 file PRs"* earns trust by stating the fact directly.
4. **Make tables readable on first scan and fit desktop rails (`D06`, `D11`):**
   - Introduce every non-obvious column metric or counting unit in the paragraph above the table so cells do not rely on undefined lab shorthand.
   - Consolidate redundant columns (aiming for 3–5 well-proportioned columns with readable `>= 80px` headers) so comparison tables fit inside `1024px`, `1280px`, and `1440px` desktop rails without horizontal scrollbars, while allowing narrow mobile viewports (`390px`) either stacked mobile headings or clean inner-container scrolling without page-level overflow.
   - When another route imports an existing table export whose prose depends on historical phase labels, keep that shared export intact (or update both routes together if in scope) and export a clean page-specific table for the de-slopped page.
5. **Ground setup snippets and synchronize `.md` / `llms` twins (`D09`, `D10`):**
   - Before each config or prompt block, state its prerequisites (e.g., extending an existing config with at least one registered repo, required admin/HTTP flags, starting in `shadow` mode before `comment`, sandbox ownership for custom commands).
   - Update `.md` twins and `llms-full.txt` builders in the same edit so agents and humans read the same facts, tables, and scope limits.

## Step 4: Review Through Four Independent Gates

Never declare a page de-slopped from author self-review alone. Freeze the edited files and run the four gates in [the independent review gates protocol](references/review-gates.md):

1. **Gate 1 — Comprehension (Fresh Reader, Candidate Only):** Test the hero + walkthrough in isolation first, then the full page, using a fresh read-only subagent given **only** the revised text and target audience (no source docs, no ledger, no list of fixes). Fail if the reader must guess what problem the product solves, what an internal term means, what a benchmark compares, or what is excluded from scope.
2. **Gate 2 — Prose Flow & Scannability (Fresh Reader, Candidate Only):** Read continuously at normal reading speed across headings, paragraphs, transitions, and table cells. Fail if tracker shorthand, coined buzzwords, performative `"honest"` labels, repetitive ticker kickers, em-dash chains, or cryptic table cells remain.
3. **Gate 3 — Source-Pinned Fidelity (Fresh Reader, Frozen Source + Candidate):** Audit every claim, number, range, unit, denominator (`precision` vs. `recall`, `exact-head` vs. `all-push`, `local config` vs. `MCP tool calls`, `verified non-error MCP calls` vs. `>20 KiB` client output spills), config key, prompt instruction, and unpublished scope boundary against the frozen upstream docs and, when rewriting an existing page, the pre-edit baseline page (`D12`; for net-new pages, record the pre-edit baseline as inapplicable).
4. **Gate 4 — Surface, Twin Parity & Layout Verification:**
   - **Rendered web targets:** Run production build, typecheck, and unit/link/catalog tests; check parity across any HTML, `.md` twin, `llms.txt`, and `llms-full.txt` surfaces that exist in the repository (recording absent surfaces as inapplicable); and run headless browser checks at mobile (`390px`) and desktop (`1024px`, `1280px`, `1440px`) in light and dark modes confirming `0px` document overflow and `0px` unintended desktop table overflow. When authorized to edit, add permanent browser route coverage if missing (for audit-only requests, report missing coverage instead of editing test files).
   - **Standalone Markdown / README targets:** Verify Markdown heading rules, relative/external links, fenced code blocks, and table scannability; record web-build, `.md` twin, and browser viewport sub-checks as explicitly inapplicable.

If fresh subagents are unavailable in the active harness, perform separate single-purpose passes and disclose that same-agent fallback in the final report.

## Step 5: Iterate, Validate & Report

- Repair every critical or major finding from Gates 1–4. Whenever an edit materially changes wording, claims, numbers, or table cells, re-freeze and re-run the affected comprehension, prose, factual, and surface gates on the exact final candidate.
- Stop when the entry point orients an outside engineer immediately, prose reads cleanly at normal speed, every number and denominator matches the frozen source, and all build/parity/viewport checks pass.
- In your final report, list:
  1. Target files and twins updated (with commit/PR identity if applicable).
  2. Key `D01`–`D16` defects repaired and shared-consumer invariants preserved.
  3. Gate 1–4 review outcomes (recording fresh-subagent vs. same-agent mode and exact viewport/test commands run).
  4. Any genuine upstream ambiguities or out-of-scope follow-ups left untouched.
