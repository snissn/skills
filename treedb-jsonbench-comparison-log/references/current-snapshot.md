# Current TreeDB JSONBench Comparison Snapshot (Updated 2026-12-01 — Merged Main `fdb99c1b1` / `b4dff791d` vs Same-Host ClickHouse `v26.11.6.4-stable`)

This snapshot reflects **merged `snissn/gomap` `main` (`fdb99c1b1eb9f09154f782aeed07491388772c34`, PR `#6016`)** paired with **merged `snissn/JSONBench` `main` (`b4dff791d76758c4f09d7b12605d9640a6359d07`, PR `#48`)**, benchmarked **same-host** against **ClickHouse `v26.11.6.4-stable`** (`ClickHouse local version 26.11.6.4 (official build)`) on quiet `host111` (AMD Ryzen 7 9700X 8C/16T, 29 GiB RAM, NVMe, Go 1.26.4) under unmodified default `QueryReadyColumnPreparationOptions{}` (`1 GiB` memory bound).

## Size basis

TreeDB is compared using **durable bytes excluding command WAL** (`durable_storage_bytes_wal_excluded`). Count `leaf_vlog/`, `value_vlog/`, `index.db`, column assets / typed-column parts, manifests and control metadata. Exclude only command WAL under `wal/` (`4.20 MB` / `4.00 MiB` at both 1M and 10M).

## 1M Same-Host Comparison (`host111`, `1,000,000` loaded rows, `cold_per_query`, `-compact-after-load`)

| Metric / Query | ClickHouse `26.11.6.4` (`TRIES=3`, med / 1st) | TreeDB `no_aggregate_metadata` (100% `QRBG` scan) | TreeDB `auto_aggregate_metadata` (`q1`/`q3` sidecars + `QRBG`) | Auto vs ClickHouse |
|---|---:|---:|---:|---:|
| **Durable storage (excl. WAL)** | `97.37 MiB` (`102.10 MB`) | `113.92 MiB` (`119.45 MB`) | `114.13 MiB` (`119.67 MB`, **`+0.21 MiB`**) | `1.17x` size |
| **QRP Est. Peak / Enc. Peak / Prep** | — | `86.40 MiB` / `25.48 MiB` / `0.204 s` | `86.40 MiB` / `25.48 MiB` / `0.200 s` | — |
| **q1** | `15.0 ms` (`15.0 ms`) | `2.47 ms` | **`0.22 ms`** *(0 scanned)* | **68.2x faster** |
| **q2** | `51.0 ms` (`50.0 ms`) | `5.30 ms` | **`5.16 ms`** | **9.9x faster** |
| **q3** | `34.0 ms` (`34.0 ms`) | `4.08 ms` | **`0.18 ms`** *(0 scanned)* | **188.9x faster** |
| **q4** | `13.0 ms` (`14.0 ms`) | `5.67 ms` | **`5.67 ms`** | **2.3x faster** |
| **q5** | `14.0 ms` (`14.0 ms`) | `6.89 ms` | **`7.27 ms`** | **1.9x faster** |
| **qexpr** | `17.0 ms` (`17.0 ms`) | `2.62 ms` | **`2.53 ms`** | **6.7x faster** |

## 10M Same-Host Comparison (`host111`, `9,999,994` loaded rows + 6 skipped malformed, `cold_per_query`, `-compact-after-load`, default `1 GiB` bound)

| Metric / Query | ClickHouse `26.11.6.4` (`TRIES=3`, med / 1st) | TreeDB `no_aggregate_metadata` (100% `QRBG` scan) | TreeDB `auto_aggregate_metadata` (`q1`/`q3` sidecars + `QRBG`) | Auto vs ClickHouse |
|---|---:|---:|---:|---:|
| **Durable storage (excl. WAL)** | `988.34 MiB` (`1,036.35 MB`) | `1,069.07 MiB` (`1,121.00 MB`) | `1,070.61 MiB` (`1,122.62 MB`, **`+1.54 MiB`**) | **`1.08x` size** |
| **QRP Est. Peak / Enc. Peak / Prep** | — | **`841.61 MiB`** / `219.62 MiB` / `2.067 s` | **`841.61 MiB`** / `219.62 MiB` / `2.069 s` | Default `1 GiB` PASS |
| **q1** | `28.0 ms` (`25.0 ms`) | `14.34 ms` | **`3.17 ms`** *(0 scanned)* | **8.8x faster** |
| **q2** | `116.0 ms` (`115.0 ms`) | `37.81 ms` | **`40.02 ms`** | **2.9x faster** |
| **q3** | `54.0 ms` (`66.0 ms`) | `26.95 ms` | **`0.64 ms`** *(0 scanned)* | **84.4x faster** |
| **q4** | `65.0 ms` (`69.0 ms`) | `42.27 ms` | **`41.24 ms`** | **1.6x faster** |
| **q5** | `62.0 ms` (`62.0 ms`) | `48.25 ms` | **`45.90 ms`** | **1.4x faster** |
| **qexpr** | `39.0 ms` (`42.0 ms`) | `15.57 ms` | **`15.39 ms`** | **2.5x faster** |

- **10M Default Admission Restoration (`snissn/gomap#6016`):** Streaming `.tca` writer (`ColumnAssetStreamReadWriter` + `EmitToReadWriterAt`) + pointer-free range-partitioned `K`-way loser-tree `QRGD` merger (`QRGDFlagLexSorted` with `O(log N)` zero-alloc binary-search `findValue`) dropped 10M `combined_estimated_peak_in_flight_bytes` from `2.89 GB` (rejected under `1 GiB`) to **`841.61 MiB`** (`882,493,628 B`), with `2.067 s` prep time and `219.62 MiB` peak encoded buffer.
- **Selective `auto_aggregate_metadata` (`snissn/JSONBench#48`):** Retaining only low-cardinality `event_count` (`q1`) and `feed_event_hour_count` (`q3`) and dropping `post_time_us_minmax` (`q5`) cut 10M sidecar overhead by **35.3x** (`+54.41 MiB -> +1.54 MiB`), accelerated `q1`/`q3` to `3.17 ms`/`0.64 ms` (`0` scanned rows), and kept `q5` at `45.90 ms` (`1.60x` faster than the old `73.57 ms` `post_time_us_minmax` sidecar).

## Correctness Gates & Merged Provenance
- **Merged PRs (Sprint `#6013`):**
  - `snissn/gomap#6016` -> `main` @ `fdb99c1b1eb9f09154f782aeed07491388772c34` (closes `#6014`; 18/18 CI checks PASS including `CI/CI Gate`, exact-head Codex clean, 0 unresolved threads).
  - `snissn/JSONBench#48` -> `main` @ `b4dff791d76758c4f09d7b12605d9640a6359d07` (closes `#6015`; `go test -race -count=1 ./...` PASS against `gomap@fdb99c1b1eb9`, exact-head Codex clean, CodeRabbit clean, 0 unresolved threads).
- **Prior Roadmap PRs (`#6001`):** `snissn/gomap#6010` (`5b9434ca0bb1`), `snissn/JSONBench#47` (`2717698e6687`).
- **Query Hashes:** 24/24 exact SHA-256 query hash matches (`q1..q5,qexpr`) across 1M & 10M and both metadata modes, `0` query errors.
