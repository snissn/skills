# Packet <ID> (Wave <N> · WP5-S<M>): <Concise Title>

## 1. Scientific Mandate & Goal

Read and obey the Executor Rules in `/Users/michaelseiler/dev/snissn/astra-work/AGENTS.md`.

<State the concrete constructive physics derivation or model-killing gate on our active unified model. Focus on load-bearing geometry, internal consistency, parameter reduction, and falsifiable physical criteria — never on whether pure geometry "forces" an axiom without a chosen action.>

**Active scope & standards:**
- **Strictly measurement-independent (MI):** Every quantum-correlation test assumes freely chosen settings and exact zero marginal signalling. Do NOT include measurement-dependence (MD) protocols, MD controls, or legacy local-MD (`E0`/`E1`/`E2`) boilerplate.
- **Consistent ontology:** Point-free real continuous bosonic fields + discrete integer CAR fermion occupations ($n_k \in \{0,1\}$) + equivariant Bell jumps + guiding wavefunctional (with continuous Bohm–Dirac trajectories as the fixed-$N$ narrow-wavepacket limit).
- **Clean prose & math:** Use `\[...\]` for inline math and `$$...$$` for display math in all Markdown deliverables. Never put equations in fenced code blocks or backticks. Never use informal chat shorthand ("Track 1 / Track 2", "Two Plays on One Stage").
- **Workspace hygiene:** Do NOT run `git` commands, do NOT edit `planning/PROGRESS.md` or `planning/WP5-LIVING-DIGEST.md`, and do NOT touch sibling repositories outside this packet directory and your detached synthesis file.

---

## 2. Pinned Predecessors (Verify All 70 Files & All 5 Manifest Roots)

Verify the exact SHA-256 of every non-`TASK.md` member (14 files each = 70 files total) and the exact sorted 14-file manifest root of each predecessor before computing new deliverables:

1. `<P1>`: `<abs-path-to-packet-P1>/` — expected 64-char SHA-256 root `<64-hex>` (`<hex>  <filename>\n`)
2. `<P2>`: `<abs-path-to-packet-P2>/` — expected 64-char SHA-256 root `<64-hex>` (`<hex>  <filename>\n`)
3. `<P3>`: `<abs-path-to-packet-P3>/` — expected 64-char SHA-256 root `<64-hex>` (`<hex>  <filename>\n`)
4. `<P4>`: `<abs-path-to-packet-P4>/` — expected 64-char SHA-256 root `<64-hex>` (`<hex>  <filename>\n`)
5. `<P5>`: `<abs-path-to-packet-P5>/` — expected 64-char SHA-256 root `<64-hex>` (`<hex>  <filename>\n`)

---

## 3. Exact 14-File Deliverable Structure

Produce exactly **14 files** (excluding `TASK.md`) inside `<abs-path-to-packet-ID>/`, plus the detached synthesis `<abs-path-to-repo>/planning/SYNTHESIS-WAVE<N>-DRAFT.md`:

1. `<id>_<module1>.py`, `<id>_<module1>.json`, `01_<module1>.md`:
   - <Concrete constructive calculation / model-killing test 1>
2. `<id>_<module2>.py`, `<id>_<module2>.json`, `02_<module2>.md`:
   - <Concrete constructive calculation / model-killing test 2>
3. `<id>_<module3>.py`, `<id>_<module3>.json`, `03_<module3>.md`:
   - <Concrete constructive calculation / model-killing test 3>
4. `<id>_<verdict>.py`, `<id>_<verdict>.json`, `04_<verdict>.md`:
   - Authenticate all 70 predecessor members and 5 manifest roots.
   - Evaluate explicit verification / model-killing gates **K1–K4**:
     - **K1:** <Criterion 1>
     - **K2:** <Criterion 2>
     - **K3:** <Criterion 3>
     - **K4:** <Criterion 4 — scope honesty, reproducibility, zero MD framing>
   - State the binding verdict and exact modeling scope honestly.
5. `REPORT.md` & `SUMMARY.txt`: Concise executive report and plain-text summary indexing all four chapters and receipts.

---

## 4. Dual-Python Reproducibility & Independent Referee Audit

- Run every `.py` script in fresh processes under BOTH pinned interpreters:
  - `/usr/bin/python3`
  - `/opt/homebrew/bin/python3.14`
  at both `PYTHONHASHSEED=1` and `PYTHONHASHSEED=78991` (16 clean runs total).
- Every stdout stream must be byte-identical to its archived `.json` with empty stderr.
- Compute the sorted 14-file SHA-256 manifest root (excluding `TASK.md`, format `<hex>  <filename>\n`) and write `planning/SYNTHESIS-WAVE<N>-DRAFT.md`.
- Dispatch an independent read-only referee subagent to verify all predecessor hashes, 5 roots, 14 packet hashes, 16 dual-Python replays, independent mathematical/numerical checks, and formatting/scope compliance.
- End with `SYNTHESIS-WAVE<N> | STOP`.
