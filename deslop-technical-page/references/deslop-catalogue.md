# Technical-Page Slop Diagnostic Catalogue (`D01`–`D16`)

Use `D01`–`D16` to diagnose why an accurate technical web page, README, architecture guide, or benchmark report feels dense, defensive, or AI-assembled ("technical slop"). Record exact passages, reader effects, and repairs in your private working ledger. Do not cite `D01`–`D16` codes inside published prose.

---

## `D01` · Feature-Soup / Mechanism-First Opening

- **Detection prompt:** Does the hero or first paragraph name internal tool functions, flags, latency percentiles, benchmark corpora, or multi-pass stage names before telling an outside engineer what problem goes wrong today and what this system actually does?
- **Reader effect:** An engineer evaluating the page in 15 seconds has to reverse-engineer the product category from a pile of internal mechanisms.
- **Before:**
  > *"TreeDB combines a commit-pinned structural context workflow (`review_context` plus batched caller excerpts, `52–253 ms` p50 across `treedb-repo-mcp`, `grafana`, and `sentry`), a CI-complementary 3-pass pipeline with an Adversarial Static Defender, and `[STALE CODE]`-checked invariant memory—running locally in your IDE or autonomously across your GitHub org."*
- **After:**
  > *"Diff-only review bots miss callers in untouched files and post speculative warnings on clean pull requests. Before your model takes its first turn, TreeDB pulls changed functions, untouched callers across repositories, test coverage gaps, and code-linked architectural notes from a local commit-exact index—then checks every candidate finding against the head commit before posting. Run it interactively in your editor over MCP or as a self-hosted GitHub App across your organization."*
- **Fidelity guardrail:** Move exact latency ranges (`52–253 ms` median across the three benchmarked repos) into the headline metrics strip and benchmark section rather than deleting them.

---

## `D02` · Leaked Internal Tracker, Sprint, and Harness Taxonomy

- **Detection prompt:** Do headlines, kickers, metric callouts, narrative sentences, or primary table row titles use internal issue numbers (`#536`, `#556`, `#588`), sprint waves (`Wave 2`, `Wave 5`, `Phase A`, `Phase B`, `Gen-2`, `Track 3`), harness arm IDs (`arm0`, `arm2/arm3`, `arm6/arm7`), environment toggles (`PREGATHER=1`), or internal validator scripts (`review_cost.py exit 0`, `review_page.go`) as if external readers know them?
- **Reader effect:** Every sentence forces the reader to mentally strip private project history to find the technical idea underneath.
- **Before:**
  > *"Phase A (`#588` @ `300a998`): `-39.7%` USD actual provider spend cut via `16 KiB` `view=evidence` + Turn-1 parallel kickoff (`review_cost.py` exit `0`)."*
- **After:**
  > *"Fetching the `16 KiB` `outline` and `evidence` views in parallel on turn 1 cut total model requests by `33.3%` and billed provider spend by `39.7%` (`$0.06443` → `$0.03885`) while catching all required defects."* (with commit/issue provenance linked in the section footer or a compact `Source` column).
- **Fidelity guardrail:** Never discard reproducibility! Keep exact GitHub links to issues, commits, and benchmark scripts in section action rows, footnotes, or a dedicated `Source` column. And if an out-of-scope sibling page imports a shared table whose surrounding text explicitly references `"Phase A (#588)"`, preserve that shared export for the sibling page and export a clean table for the rewritten page.

---

## `D03` · Coined Internal Buzzwords & Modifier Stacks

- **Detection prompt:** Does the text invent Title-Case brand names for straightforward mechanisms (`Living Invariant Twin`, `Adversarial Static Defender`, `Agent Remediation Packets`) or stack 4–6 modifiers onto one noun (`CI-complementary Gen-2 3-pass pipeline`, `commit-pinned structural context workflow`) before giving an operational explanation?
- **Reader effect:** Sounds like enterprise vapourware or prompt-engineered jargon; obscures concrete mechanisms that are actually impressive once stated plainly.
- **Before:**
  > *"Living Invariant Twin & `[STALE CODE]` + CI-complementary Gen-2 3-pass pipeline with an Adversarial Static Defender."*
- **After:**
  > *"Architectural notes linked to files and symbols (checked automatically when those files change), paired with a three-pass review that runs alongside CI without executing tests—ending in a verification pass that tries to disprove each candidate finding against the head commit."*
- **Fidelity guardrail:** Once a stage, config key, or verdict enum has a clear functional meaning, retain the exact config/protocol identifier (`pipeline_mode = "multipass"`, `UPHOLD_VERIFIED_STATIC`, `[STALE CODE]`) so operators can configure and grep for it.

---

## `D04` · Performative Rigor & Honesty Meta-Labels

- **Detection prompt:** Does the page congratulate itself for honesty or determinism (`Honest negative result`, `Honest scope & trust boundaries`, `Honest caveat`, `Strictly zero test execution`, `scored strictly against`, `deterministically computes`, `zero-variance`)?
- **Reader effect:** Calling your own writing "honest" or padding every sentence with "strictly" and "deterministic" reads as defensive AI boilerplate. Real technical credibility comes from stating measurements, controls, and negative outcomes plainly.
- **Before:**
  > *"### Turn-0 Pre-Gather vs. 3-Shard Parallel (honest negative result)"*
  > *"Kicker: Honest scope & trust boundaries"*
- **After:**
  > *"### Pre-gathering context before turn 1 vs. 3-way file sharding"*
  > *"Kicker: Scope & current limits"*
- **Fidelity guardrail:** Keep every substantive negative result, scope exclusion, and invariant intact—remove only the self-congratulatory wrapper words.

---

## `D05` · Mechanical AI Section Cadence (Ticker Kickers & Em-Dash Tails)

- **Detection prompt:** Does almost every section open with a 3-item `A · B · C` spec ticker kicker (`Zero-reindex overlays · 52–253 ms p50 workflow · 7 paged views`), followed by a heading, followed by a long sentence ending in an em-dash participial clause (`—running locally...`, `—auditing cross-file invariants...`, `—scored strictly against...`)?
- **Reader effect:** Creates a monotonous, machine-stamped rhythm where every section sounds identical regardless of subject matter.
- **Repair:**
  - Shorten kickers to one crisp 2–4 word section role (`Context assembly`, `Three-pass verification`, `Live cross-repo catch`, `Latency & model comparison`, `Cost & cache behavior`, `Setup`, `Scope & limits`).
  - Break `—verbing` tails into direct active verbs or clear two-sentence cause-and-effect pairs. Vary sentence length naturally.

---

## `D06` · Lab-Notebook Shorthand & Desktop Horizontal Overflow in Tables

- **Detection prompt:** Do public tables contain undefined ratios (`152/160 (#490 104/104) · 0 spills`), nested telegraph abbreviations (`34.7 pair (-27.8%) · 25.0 #490 (-34.2%)`, `incl.`, `route-dep.`), or 6–8 wide columns that force horizontal scrollbars inside desktop page rails (`1024px`–`1440px`)?
- **Reader effect:** Readers skip tables whose headers and cells look like raw terminal dumps or require horizontal scrolling on a laptop screen.
- **Repair:**
  - Define every non-obvious unit or ratio in the prose introducing the table (for example, state clearly what counts as a valid MCP tool call and what constitutes a `>16 KiB` inline output spill).
  - Use 4–5 well-proportioned columns with self-explanatory headers (`>= 80px` wide so headers never crush into vertical text) and write cells in concise English phrases while preserving every number.
  - Check rendered `.table-wrap` geometry at `1024px`, `1280px`, and `1440px` to verify `scrollWidth <= clientWidth` (`0px` horizontal overflow).

---

## `D07` · Missing Causal Bridge Between Metric and Mechanism

- **Detection prompt:** Does the text announce a benchmark win (`-39.7% USD`, `50–70% → 10% FP`) without explaining what mechanism caused it and what control stayed fixed?
- **Reader effect:** Numbers without causal mechanisms look cherry-picked or disconnected from the architecture just described.
- **Repair:** Connect the mechanism to the measurement in one clear step: e.g., explain *why* append-only prefix caching means each extra exploration turn re-bills the accumulated conversation prefix (so the final 8 turns drove `33.1%` of cache reads while the initial context payload was only `5.5%`), which explains why cutting exploration turns via turn-1 `outline` + `evidence` cut billed spend by `39.7%` whereas shrinking initial payload alone failed.

---

## `D08` · Mixed Promotional and Evidentiary Registers

- **Detection prompt:** Does the prose alternate between sales superlatives and dense parenthetical disclaimers, or bury unrun/unpublished benchmarks in jargon-heavy footnotes?
- **Reader effect:** Undermines trust; readers cannot tell what is production-verified today versus what is only unit-tested harness code.
- **Repair:** Use one calm, matter-of-fact engineering register across both strengths and limits. State clearly what runs continuously in production today and which benchmark sweeps are checked in and unit-tested but not yet published live.

---

## `D09` · Unmotivated Configuration and Prompt Dumps

- **Detection prompt:** Are TOML/YAML/JSON configs, CLI commands, or copyable prompts dropped into cards without stating prerequisites, required companion flags, safe rollout order, or operator responsibilities?
- **Reader effect:** Copy-pasting fails on first run (e.g., missing a required existing `[[repos]]` entry, forgetting `--http 127.0.0.1:7337`, or enabling live PR comments before inspecting shadow runs).
- **Repair:** Precede every snippet with 1–3 crisp operational sentences stating: (1) what file or environment it extends, (2) required companion flags/keys, and (3) the recommended rollout path (e.g., start in `mode = "shadow"`, verify findings in the dashboard/API, then switch to `mode = "comment"`; enforce your own read-only sandbox when using custom `runner = "command"`).

---

## `D10` · Split-Brain Human vs. Machine Twins

- **Detection prompt:** Did the HTML/component page get rewritten while its `.md` twin (`/page.md` / `Accept: text/markdown`), `llms.txt`, `llms-full.txt`, or `<meta name="description">` kept old tracker jargon, omitted tables, or diverged on numbers and caveats?
- **Reader effect:** Coding agents, curl users, and search previews ingest stale or contradictory specifications.
- **Repair:** Update the `.md` generator, `llms.txt` (when maintained), `llms-full.txt` inputs, and page `<title>` / `description` alongside the HTML component so all published surfaces expose the same hierarchy, tables, commands, and caveats.

---

## `D11` · Design-System, Heading, and Layout-Coverage Gaps

- **Detection prompt:** Does the rewrite use rhetorical questions in headings/captions/summaries where the site guide mandates informative statements, add route-local `<style>` overrides outside the component catalog, produce malformed table AST cells, or leave the page out of automated browser layout and copy-button checks?
- **Reader effect:** Visual drift, broken copy buttons, literal markup artifacts in rendered tables, or silent layout regressions on future edits.
- **Repair:** Use only registered catalog components, write statement/action headings with zero `?`/`？`, follow the repository's exact table cell schema, and add the route to automated headless-browser checks (`390px` + `1440px` light/dark layout, copy buttons, and `1024/1280/1440px` desktop table fit).

---

## `D12` · Over-Smoothing Precision and Denominator Loss

- **Detection prompt:** Did smoothing a sentence accidentally alter a technical claim—such as rounding `52–253 ms` to `"sub-100 ms"`, turning **precision on posted findings** (`14/14` verified on `n=5` live PRs, recall unmeasured) into `"100% accuracy / caught all bugs"`, merging a local-config clean-PR result (`50–70% → 10%` where MCP tools were deferred behind `ToolSearch`) with an active-MCP `0%` clean-PR control run, confusing **valid MCP tool calls** (`70/70`, `152/160`) with `"verified citations"`, or dropping required config lines?
- **Reader effect:** Introduces factual errors into public benchmarks or breaks operator setups.
- **Repair:** Check every edited number, unit, denominator, comparator, and config key line-by-line against your Step 1 Fact Ledger and enforce an independent **Gate 3 Source-Pinned Fidelity** review before publishing.

---

## `D13` · Soap-Opera Teasers & Overloaded Modifier Titles

- **Detection prompt:** Do summaries, abstracts, or section intros announce that results exist without stating them (*"we prove five bounds characterizing performance"*, *"benchmarks confirm both where we lead and where baselines retain advantages"*), or do titles stuff implementation mechanics and small-print metric lists ahead of the core claim?
- **Reader effect:** Wastes the reader's attention on throat-clearing trailers instead of delivering the actual engineering finding; clutters titles with implementation adjectives that belong in Sentence 1 of the body.
- **Repair:** Put the system's core category and defendable claim in the title (trimming 4-noun stacks and repeating parallel prepositions like *"in Theory and in Practice"* when separating distinct proof pillars); build what the system *is* positively before contrasting it with competitors; fuse proof/benchmark methods directly into `<System>`-subject result sentences rather than burning a separate method-trailer sentence; name architectural regimes (*in-RAM*, *value-separated and inline out-of-RAM*) rather than unexplained test byte sizes that look cherry-picked; and delete any clause whose removal changes nothing factual.

---

## `D14` · Garden-Path & Right-Delayed Sentences

- **Detection prompt:** Do titles or sentences withhold the core noun/subject until the very end (*"Outperforming Baselines with Batched Logging and Block Compression in a B-Tree"*, *"Validated continuously across 50 suites, System X..."*), or wedge 40+ words of modifiers between a grammatical subject and its verb?
- **Reader effect:** Forces the reader to hold unanchored modifiers in working memory and reparse the sentence upon reaching the final noun or verb.
- **Repair:** Lead with **Subject + Core Category + Active Verb** (*"System X is a B-tree engine that..."*) and keep verbs adjacent to their subjects.

---

## `D15` · Category / Type-Mismatched Comparisons

- **Detection prompt:** Does a comparative verb (*outperforms*, *beats*, *replaces*) compare an **engine or data structure** on the left against a **process, verb, or sub-step** on the right (*"a storage engine that outperforms background compaction"*), or introduce a baseline without stating why that comparator tests the claim?
- **Reader effect:** Reads as logically sloppy even when the underlying benchmark is sound.
- **Repair:** Match grammatical and technical types on both sides of every comparison and across every attached qualifier (*engine vs. engine*, *structure vs. structure*, *operation vs. operation*; never claiming to outperform a software binary *"in theory"*), state the comparison axis where needed, and briefly explain why the chosen baseline represents the competing design class.

---

## `D16` · Negative Constructions, Strawman Foils & Contrived Dummy Props

- **Detection prompt:** Do paragraphs open by explaining an unchosen design or anti-pattern only to pivot with *"Instead, System X..."* or *"Rather than bolting / repeating / treating A as B, System X..."*, or invent contrived word-problem scenarios with dummy algebraic symbols (`[k_1, k_2]`) that merely repeat earlier trade-offs?
- **Reader effect:** Forces the reader to learn and discard a design you did not build before discovering what you actually built, and clutters prose with disposable symbols that never do mathematical work.
- **Repair:** Excise the strawman opener and contrived word problem; state directly what the system builds and why it solves the problem, keeping external architecture comparisons in dedicated comparison tables or related-work sections.
