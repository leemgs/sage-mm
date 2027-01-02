# sage-mm docs

> Supporting documentation for the SAGE-MM manuscript (`paper/`). It holds the **30-run measurement bundle guide** (what was measured, how the seven treatments differ, and where the gains actually appear) and the **reference audit** (whether every entry in `paper/sagemm.bib` is real, correct and rendered consistently).

![SAGE-MM 30-run measurement bundle dashboard: 1,260 completed runs, 0 failed, 2 platforms, 3 scenarios, 7 treatments, 30 runs per cell](figures/measurement-dashboard.svg)

<sub>📊 Measurement dashboard ([<code>figures/make_figures.py</code>](figures/make_figures.py)): values computed directly from `paper/measured/evaluation-data/absolute_results_30run.csv` and `policy_indices_30run.csv` each time the script runs.</sub>

## At a glance

| Item | Value | Source |
|---|---|---|
| Documents | **2 guides** (measurement evidence + reference audit) | this folder |
| Measurement runs | **1,260** started · **1,260** completed · **0** failed · **0** censored | `evaluation-data/manifest.json` |
| Design | 2 platform pseudonyms × 3 scenarios × 7 treatments × 30 runs | `absolute_results_30run.csv` |
| Status flags | `data_status=measured` · `synthetic=false` · seed `20250902` | `manifest.json` / CSV header |
| Metrics per run | **6** (peak PSS, allocation rate, GC p99, fault rate, input p99, controller CPU) | CSV columns |
| Platform | 2× Raspberry Pi 4 Model B · BCM2711 · 4 GB RAM · 512 MiB cgroup, no swap | `manifest.json` device manifest |
| Runtime | .NET 8 (CoreCLR) 8.0.11 · Tizen 10.0 unified (ARM32 + ARM64) | `manifest.json` |
| Bib entries checked | **38** (22 cited + 16 uncited) · **34 OK** · **4 fixed** · **0** nonexistent/retracted | [reference audit](reference_audit_2026-12-31.md) §1 |

## How the pieces fit

```mermaid
flowchart LR
    CFG["config / treatments<br/>7 arms × 2 platforms × 3 scenarios"] --> RUN["30 independent runs per cell<br/>seed 20250902"]
    RUN --> ABS["absolute_results_30run.csv<br/>1,260 rows"]
    RUN --> IDX["policy_indices_30run.csv<br/>630 rows (normalized to Stock)"]
    ABS --> DASH["figures/measurement-dashboard.svg"]
    IDX --> DASH
    ABS --> LADDER["figures/configuration-ladder.svg"]
    BIB["paper/sagemm.bib<br/>38 entries"] --> AUDIT["reference_audit_2026-12-31.md"]
    AUDIT --> ADASH["figures/reference-audit-dashboard.svg"]
```

## What the seven treatments are

| Treatment | Heap config (G) | Interop (I) | Reclamation (R) | Online policy (P) |
|---|:---:|:---:|:---:|:---|
| `Stock` | – | – | – | – |
| `Static-G` | ✓ | – | – | – |
| `Static-GI` | ✓ | ✓ | – | – |
| `Static-GIR` | ✓ | ✓ | ✓ | – |
| `Threshold-GIR` | ✓ | ✓ | ✓ | Threshold (non-learning) |
| `EWMA-GIR` | ✓ | ✓ | ✓ | EWMA predictor |
| `Ridge-GIR` | ✓ | ✓ | ✓ | Ridge (online learning, prequential) |

![SAGE-MM configuration ladder: Stock to Static-GIR to three online policies, with measured input p99, peak PSS and GC p99 per step](figures/configuration-ladder.svg)

## Measured ledger (means over 6 platform × scenario cells, 30 runs each)

| Treatment | Peak PSS (MiB) | Alloc rate (MiB/s) | GC p99 (ms) | Fault rate (faults/s) | Input p99 (ms) | Controller CPU (%) |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 279.71 | 44.14 | 45.01 | 89.37 | 89.75 | 0.00 |
| Static-G | 279.19 | 44.50 | 42.88 | 106.33 | 93.18 | 0.00 |
| Static-GI | 272.02 | 40.65 | 42.26 | 108.43 | 91.49 | 0.00 |
| Static-GIR | 264.93 | 40.60 | 42.20 | 125.82 | 92.84 | 0.00 |
| Threshold-GIR | 263.83 | 40.68 | 41.35 | 116.40 | 91.18 | 0.67 |
| EWMA-GIR | 262.95 | 40.66 | 41.08 | 114.14 | 90.35 | 0.92 |
| Ridge-GIR | 262.53 | 40.67 | 40.94 | 114.18 | 89.62 | 1.47 |

<sub>산출 from the 1,260 rows of `absolute_results_30run.csv`. The bundle reports per-condition mean ± 95% percentile-bootstrap CI (10,000 resamples) in `summary_30run.csv`; the table above is the unweighted mean of the per-cell means and is for orientation only.</sub>

### Where the gains appear — and where they do not

The normalized `input_p99_index` (Stock = 100) splits sharply by scenario:

| Scenario | Stock | Static-G | Static-GI | Static-GIR | Threshold-GIR | EWMA-GIR | Ridge-GIR |
|---|---:|---:|---:|---:|---:|---:|---:|
| `planning_hypothesis` | 100.0 | 90.8 | 87.3 | 91.1 | 84.8 | 82.8 | **81.0** |
| `no_benefit` | 100.0 | 99.8 | 99.8 | 99.4 | 100.6 | 100.2 | 98.6 |
| `regression` | 100.0 | 121.4 | 119.1 | 120.6 | 120.2 | 119.6 | 120.6 |

- **`planning_hypothesis`**: every non-stock arm lowers tail input latency; Ridge-GIR reaches **81.0** (−19.0%).
- **`no_benefit`**: no arm moves the index more than ±1.4 points — the honest "no free lunch" cell.
- **`regression`**: static and online arms alike land at **119–121**, i.e. tail input latency is *worse* than Stock. Together with the higher mean fault rate (119.6→141.3 index for the static arms, falling back to ~128 with online policies), this is why the manuscript limits its claims to the measured manifest and does not extrapolate.
- Static steps (G→I→R) buy footprint (peak PSS 279.7 → 264.9 MiB; allocation rate 44.1 → 40.6 MiB/s) at the cost of more page faults; the online policy layer claws part of that back (fault index 141.3 → 128.4, controller CPU ≤ 1.47%).

![SAGE-MM architecture: heap build config, interop value types and online reclamation feeding one bounded controller with normalized telemetry, narrow action space, three swappable policies and safety guards](figures/architecture.svg)

## Architecture in one paragraph

Three layers share one process memory budget: (1) **build-time heap configuration** (`INITIAL_ALLOC`), (2) **reviewed source-time interop conversion** (class → struct), and (3) **online reclamation** of private `r--p`/`r-xp` file mappings with `madvise(MADV_DONTNEED)` plus a host compression gate. Only layer 3 adapts at runtime. Its controller normalizes GC latency, fragmentation, page-fault rate and resident increase to [0,2], takes pressure `y` as the maximum service-goal violation, and adjusts just one recovery cycle `T` and one compression gate. Three policies (Threshold, EWMA, Ridge) share the same boundary, telemetry and cooldown; coldness ranking is `0.6·recency + 0.3·frequency + 0.1·size` and only the minimum prefix `K` that fills the byte budget is recovered, behind a hot-reuse guard and a fail-closed hysteresis gate. Details in the root [README](../README.md) §2–§5.

## Reference audit (2026-12-31)

![SAGE-MM reference audit dashboard: 38 bib entries checked, 34 OK, 4 fixed, 0 nonexistent or retracted](figures/reference-audit-dashboard.svg)

<sub>📊 Reference-audit dashboard: KPIs quoted from the audit §1; breakdowns 산출 from its §3 rows. Per-entry status: [status board](reference_audit_2026-12-31.md#status-board--every-entry-grouped-by-outcome).</sub>

## Document catalog

| Document | What it contains | Date | Read it when |
|---|---|---|---|
| [reference_audit_2026-12-31.md](reference_audit_2026-12-31.md) | Live Crossref / OpenAlex / USENIX / IEEE / ACM check of all 38 bib entries, before/after tables for 4 fixes, author notes, Tectonic build verification | 2026-12-31 | before submission or revision, or when a reviewer questions a citation |
| [figures/measurement-dashboard.svg](figures/measurement-dashboard.svg) | Measurement bundle KPIs, runs per scenario, scenario-split input-latency index, peak PSS by treatment | 2027-01-03 | for a 10-second check of the measured evidence |
| [figures/configuration-ladder.svg](figures/configuration-ladder.svg) | What each of the 7 treatments turns on, with measured input p99, peak PSS, GC p99 | 2027-01-03 | explaining the treatment arms or the ablation order |
| [figures/architecture.svg](figures/architecture.svg) | Three-layer architecture and bounded online controller (telemetry → action → policy → guards) | 2027-01-03 | first look at how SAGE-MM is put together |
| [figures/reference-audit-dashboard.svg](figures/reference-audit-dashboard.svg) | One-picture dashboard of the bib audit (KPI cards, outcome donut, cited vs uncited bars, identifier counts) | 2027-01-02 | for a 10-second status check, or to reuse in slides |

All SVGs are regenerated by [`figures/make_figures.py`](figures/make_figures.py):

```bash
python3 docs/figures/make_figures.py     # writes 4 SVGs, reads the CSVs under paper/measured/evaluation-data/
```

## Where to start

1. **Quick status** — the *At a glance* table and the measurement dashboard above.
2. **How the arms differ** — the treatment table and configuration ladder.
3. **What the numbers say** — the ledger and the scenario split (`planning_hypothesis` vs `regression`).
4. **How it works** — the architecture diagram and the README §2–§5.
5. **References** — the [reference audit](reference_audit_2026-12-31.md) §3 table and §4 author notes.
