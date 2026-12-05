# Persona Prompt Templates & Numeric UX Rubric

## 1. Persona Prompt Templates (Round 0 Critique)

Pass each read-only subagent the paths to `fold_1440x900.png`, `fold_1280x800.png`, `full_1440x900.png`, key `tab_*.png` screenshots, and `audit.json`.

### Persona 1 — Principal Design Director
> You are a Principal Design Director (Linear / Vercel / Datadog craft bar). Inspect the screenshots and `audit.json` via `read_file`. Be brutally honest about why this UI does not look normal yet. Return:
> 1. Top 5 P0/P1 visual & design-system defects (borders/shadows, color clashes, chrome height, KPI proportions, typography).
> 2. Prescriptive design tokens & layout rules (surface ladder, hairline borders, single brand accent, typography scale, nav/KPI height budget).
> 3. Pass/Fail verdict + exact numeric exit criteria for Round 2 sign-off.

### Persona 2 — Target Operator / End User
> You are a busy operator/user who opens this app 20x/day to triage status and act fast. Inspect the screenshots and `audit.json` via `read_file`. Return:
> 1. Top 5 P0/P1 workflow & IA failures (default landing view, above-the-fold signal at `1280×800`, scroll fatigue, hidden/clipped actions, empty/broken panels, redundant nav).
> 2. Target Information Architecture: default view, tab structure, default row caps before "Show more", and exact first-800px viewport budget.
> 3. Pass/Fail verdict + exact operational exit criteria for Round 2 sign-off.

### Persona 3 — Readability, Dense Tables & Accessibility Auditor
> You are a Readability, Dense Tables & Accessibility Auditor. Inspect the screenshots and `audit.json` via `read_file`. Return:
> 1. Top 5 P0/P1 table/readability/a11y failures (horizontal overflows, pill soup, unbounded cards, numeric alignment/wrapping, contrast, console errors).
> 2. Table-by-table column consolidation & fixed-width (`<colgroup>`) rules so `overflowingTables.length === 0` at `1440px` and `1280px`.
> 3. Pass/Fail verdict + exact numeric exit criteria for Round 2 sign-off.

## 2. Standard Numeric Exit Criteria Matrix (Operational Dashboards)

| Metric | Failure Signal | Target Gate |
| --- | --- | --- |
| `docOverflowX` | `> 0` | `0` at `1440×900`, `1280×800`, `960×900` |
| `overflowingTables` | Any table clipping `Actions` | `0` tables at `1440×900` and `1280×800` |
| `wrappedButtonsCount` | Buttons wrapping to 2+ lines | `0` |
| `squishedCellsCount` | Cells `< 46px` wide with text | `0` at `1440×900` and `1280×800` |
| `consoleErrors` / `failedRequests` | Any 404 / JS exception | `0` |
| Top chrome + nav height | `> 130px` or wrapping at `1280px` | `<= 112px`, single-line at `1280px` |
| KPI strip height & symmetry | Ragged `6+2` wrap, `> 160px`, or `...` clipped subtitles | `<= 100px` single ribbon (or symmetric 4×2), `0` clipped subtitles |
| Default landing page height | `> 10` scroll pages (monolithic `All` dump) | Focused default tab, `<= 4.0` scroll pages |
| Pill soup (`totalPills`) | Nominal states wearing colored pills (`> 250`) | `> 70%` reduction vs baseline (`<= 80` on default view) |

## 3. High-Frequency Failure-to-Fix Catalog

- **Neo-brutalist fatigue** (`2px #000` borders, hard `3px 3px 0` offset shadows, competing accents) → Warm alabaster `#F8F7F4` canvas + `#FFFFFF` surfaces + `1px solid #E5E4DE` hairlines + `0 1px 2px rgba(24,24,27,0.04)` + **one** brand accent.
- **Clipped right-hand `Actions` columns** → `table-layout: fixed; width: 100%` + explicit `<colgroup>` `%` widths summing to `100%` + `.trunc` (`overflow: hidden; text-overflow: ellipsis; white-space: nowrap`) on paths/IDs + consolidate redundant columns (`Health` -> inline dot in name col; `Disk` + `Files/Syms` -> stacked right-aligned `tabular-nums`).
- **Pill soup** → Replace nominal pills (`green`, `ready`, `pinned`, `normal`, `done`, `active`, `live`) with a `7px` colored `.sdot` + plain text; reserve bordered pills strictly for anomalies (`stale`, `urgent`, `error`, `drifted`, `overloaded`).
- **60-page vertical scroll walls** → Default landing view to focused operational triage tab (never `All`), cap tables to `15–20` rows with a `Show all N` bar, collapse sub-items (`<details>`), and truncate long text to `150–180` chars with click-to-expand.
- **Silent empty panels** → Always inspect `consoleErrors` + rendered table rows in screenshots; never swallow missing fetch helpers silently.
- **Viewport test pollution** → Clear `localStorage` view state before capturing each viewport in `ui_audit.mjs` so `1280×800` audits the true default landing view.
