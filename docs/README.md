# sage-mm docs

> Supporting documentation for the SAGE-MM manuscript (`paper/`). Today it holds one reference audit that tells authors and reviewers whether every entry in `paper/sagemm.bib` is real, correct and rendered consistently.

![SAGE-MM reference audit dashboard: 38 bib entries checked, 34 OK, 4 fixed, 0 nonexistent or retracted](figures/reference-audit-dashboard.svg)

<sub>📊 Reference-audit dashboard (<a href="figures/make_figures.py"><code>figures/make_figures.py</code></a>): KPIs quoted from the audit §1; breakdowns 산출 from its §3 rows. Per-entry status: <a href="reference_audit_2026-12-31.md#status-board--every-entry-grouped-by-outcome">status board</a>.</sub>

## At a glance

| Item | Value | Source |
|---|---|---|
| Documents | **1** (reference audit) | this folder |
| Date covered | 2026-12-31 | file name / audit header |
| Bib entries checked | **38** (22 cited + 16 uncited) | audit §1 |
| Fixed | **4** entries | audit §1, §2 |
| Nonexistent / retracted | **0 / 0** | audit §1 |
| Status | ✅ 38 / 38 verified; ⚠️ 9 author-decision notes (산출) | audit §1, §4 |

## Structure map

```mermaid
flowchart LR
    BIB["paper/sagemm.bib<br/>38 entries"] --> AUD["docs/reference_audit_2026-12-31.md"]
    TEX["paper/main.tex + body.tex<br/>22 cite keys"] --> AUD
    AUD --> FIX["§2 four corrected entries"]
    AUD --> NOTES["§4 author-decision notes"]
    FIX --> BUILD["§5 rebuild<br/>paper/output/main.pdf"]
```

## Document catalog

| Document | What it contains | Date | Read it when |
|---|---|---|---|
| [reference_audit_2026-12-31.md](reference_audit_2026-12-31.md) | Live Crossref / OpenAlex / USENIX / IEEE / ACM check of all 38 bib entries, before/after tables for 4 fixes, author notes, Tectonic build verification | 2026-12-31 | before submission or revision, or when a reviewer questions a citation |
| [figures/reference-audit-dashboard.svg](figures/reference-audit-dashboard.svg) | One-picture dashboard of the audit (KPI cards, outcome donut, cited vs uncited bars, identifier counts); regenerate with [`make_figures.py`](figures/make_figures.py) | 2027-01-02 | for a 10-second status check, or to reuse in slides |

## Where to start

1. **Quick status** — the *At a glance* table and pie chart at the top of the audit.
2. **What changed** — §2.1–§2.4, one before/after table per corrected entry.
3. **Still open** — §4 lists the points left for an author decision (e.g., AGC year 2025 vs 2026).
4. **Look up one reference** — expand the §3 table and search for the bib key.
5. **Check the build** — §5 gives the build command and PDF checks.
