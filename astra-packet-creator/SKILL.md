---
name: astra-packet-creator
description: Coordinator-only skill for designing research waves, authoring packet TASK.md specifications, verifying 64-char SHA-256 predecessor pins, launching/harvesting Astra executor runs, and writing plain-English owner summaries with constructive GR-style model-building framing and zero MD. For packet creators/coordinators only — NOT for Astra packet executors, who read and execute an existing TASK.md.
---

# Astra Packet Creator (Coordinator Skill)

> **Role Boundary — Packet Creator vs. Packet Executor**
> - **Use this skill ONLY when you are the Coordinator / Packet Creator** designing waves, authoring `packet-<ID>-<slug>/TASK.md`, dispatching to `tmux`, harvesting completed runs, updating `planning/PROGRESS.md` and `planning/WP5-LIVING-DIGEST.md`, running `git`, and reporting to the owner.
> - **Do NOT load or reference this skill inside Astra Executor prompts or `TASK.md` files.** Astra workers are **readers and executors** of an already-authored `TASK.md` — they follow the repository `AGENTS.md` Core Rules and their assigned `TASK.md`, never create new packets, and never touch `git` or `planning/PROGRESS.md`.

## When To Use (Coordinator Only)

- Designing the next research wave and authoring `packet-<ID>-<slug>/TASK.md`.
- Verifying on-disk predecessor directories, manifest line formats, and 64-character SHA-256 roots before dispatch.
- Dispatching a `TASK.md` to an Astra executor pane (`tmux`) and harvesting its sealed outputs after `SYNTHESIS-WAVE<N> | STOP`.
- Updating `planning/PROGRESS.md`, `planning/WP5-LIVING-DIGEST.md`, committing/pushing completed packets, and reporting plain-English physics insights to the owner.

## Core Modeling & Framing Principles (To Encode Into Every `TASK.md`)

1. **Constructive GR-Style Model Building & Load-Bearing Geometry**
   - Judge models the way physicists judge General Relativity or Kaluza–Klein / Yang–Mills: by clarity, minimality, internal consistency, unified explanatory power, and falsifiable predictions.
   - Differential geometry does not "force" Einstein's equations without choosing an action; likewise, a good physical model *should* permit both unentangled product states (before interaction) and entangled states (after interaction). Never frame a packet around whether pure geometry "forces" entanglement without an action.
   - Conversely, avoid "wallpaper geometry" and textbook QFT homework on free parameters: every retained geometric layer must do **load-bearing work** (deriving gauge/Higgs terms, coset masses, generation counts, or constrained wavefunction-overlap Yukawas), and candidate models or redundant layers that fail hard physical gates must be **killed or pruned**.

2. **Strictly Measurement-Independent (MI) & Physically Natural Quantum Foundations**
   - Measurement dependence (MD) is retired as a Bell escape route. Every quantum-correlation test assumes freely chosen settings and exact zero marginal signalling. Never include MD protocols, MD bit-budget controls, or legacy local-MD (`E0`/`E1`/`E2`) boilerplate.
   - Ground Bell violations, loss of entanglement (decoherence via monogamy into continuous bosonic modes), and re-entanglement (e.g., inelastic radiative capture) in **natural physical interactions**, rather than relying solely on artificial multi-pulse control sequences.

3. **One Unified Ontology Across Monographs**
   - Foreground our consistent point-free ontology — *real continuous bosonic fields + discrete integer CAR fermion occupations ($n_k \in \{0,1\}$) + equivariant Bell creation/annihilation jumps + guiding wavefunctional* — with continuous Hypersurface Bohm–Dirac trajectories presented as its emergent fixed-$N$ narrow-wavepacket limit.

4. **Clean Academic Prose & Strict Math Delimiters**
   - Never use informal chat shorthand (such as "Track 1 / Track 2" or "Two Plays on One Stage") in `TASK.md`, packet reports, or monographs.
   - Require `\[...\]` for inline math and `$$...$$` for display math in all repository Markdown deliverables (`*.md`), with zero equations inside fenced code blocks or backticks.

## Pre-Flight Pinning Checklist (Run Before Writing `TASK.md`)

1. **Verify exact predecessor directory names on disk:**
   ```sh
   ls -d packet-<ID>*
   ```
2. **Verify exact 64-character SHA-256 manifest roots** (assert `len(root) == 64` in Python before launching!):
   ```sh
   grep -E '[0-9a-f]{64}' planning/SYNTHESIS-WAVE<N>-DRAFT.md
   ```
3. **Check manifest line format** for each predecessor:
   - Standard format: `<64-hex>  <filename>\n` (two ASCII spaces, sorted by filename).
   - Legacy waves: `<filename> <64-hex>\n` (one space — state explicitly in `TASK.md` if pinning a legacy packet).
4. **Pin two explicit Python interpreters** in `TASK.md` (never an unversioned Homebrew `python3` symlink):
   - `/usr/bin/python3`
   - `/opt/homebrew/bin/python3.14`

## Standard 14-File Packet Contract (What `TASK.md` Instructs the Executor to Produce)

Every `TASK.md` instructs the executor to produce **14 sealed files** (excluding `TASK.md`) inside `packet-<ID>-<slug>/`, plus detached `planning/SYNTHESIS-WAVE<N>-DRAFT.md`:

- **4 calculation/analysis modules** (12 files):
  - `<id>_<topic1>.py`, `<id>_<topic1>.json`, `01_<topic1>.md`
  - `<id>_<topic2>.py`, `<id>_<topic2>.json`, `02_<topic2>.md`
  - `<id>_<topic3>.py`, `<id>_<topic3>.json`, `03_<topic3>.md`
  - `<id>_<verdict>.py`, `<id>_<verdict>.json`, `04_<verdict>.md` (authenticates all 70 predecessor files & 5 roots and evaluates gates `K1`–`K4`)
- **2 executive summaries** (2 files): `REPORT.md` and `SUMMARY.txt`.
- **16-run dual-Python replay + independent read-only referee `ACCEPT`**, ending with `SYNTHESIS-WAVE<N> | STOP`.

See [the reusable TASK.md template](references/task-template.md) for the exact layout (notice it does **not** instruct the executor to load this creator skill).

## Safe Coordinator Launch, Harvest & Git Hygiene

- **Clean Executor Prompt (Do NOT mention `astra-packet-creator` to the executor!):**
  ```text
  Execute Wave <N> (Packet <ID>) in <repo>/packet-<ID>-<slug>/TASK.md. Read <repo>/AGENTS.md and TASK.md in full, build & verify all scripts and deliverables using dual Python (/usr/bin/python3 and /opt/homebrew/bin/python3.14) for byte-identical replay, run an independent read-only referee subagent audit, and end with SYNTHESIS-WAVE<N> | STOP. Do not run git commands or touch sibling repositories.
  ```
- **Double-Enter `tmux` verification:** Sleep 3s after `tmux send-keys ... Enter` and visually confirm the new prompt transitioned into `Working` or `I’ll`; if the prompt is still sitting in the input box, send one more `Enter`.
- **Git firewall:** Never run `git` inside executor panes, and never `git add` an in-progress packet directory. Only commit and push after `SYNTHESIS-WAVE<N> | STOP` + referee `ACCEPT`.

## Final Owner Report Format (Insight-First)

1. **Why we ran it** (1–2 sentences on the constructive question or model-killing gate).
2. **What survived vs. what got killed / honest catches** (plain-English physics meaning first).
3. **What it changes for our converged monographs** (how it advances Monograph I or II).
4. **Clickable file links** to `REPORT.md` and `planning/SYNTHESIS-WAVE<N>-DRAFT.md`.
