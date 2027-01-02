<p align="center">
  <img src="assets/repo-logo.svg" alt="sage-mm logo" width="100%">
</p>

# SAGE-MM

📊 **Visual guide:** [docs/README.md](docs/README.md) — 30-run measurement dashboard, configuration ladder, architecture diagram and reference audit.

## Title

**SAGE-MM: Coordinating Heap, Interop, and Code-Page Reclamation on Memory-Constrained Devices**

- Author: Geunsik Lim (Sungkyunkwan University, Suwon, South Korea)

- Submission Target: *Software: Practice and Experience* (Wiley)

## Abstract

Severely memory-constrained embedded devices running managed (.NET/CoreCLR) runtimes handle the **managed heap**, **native interop**, and **file-based execution code mapping** together within a single process budget. However, these layers are conventionally tuned independently of each other; while reasonable locally, this is vulnerable overall. (e.g., growing the nursery reduces GC frequency but increases resident memory, while aggressively reclaiming code pages reduces resident memory but causes page faults and latency to spike during app switching.)

SAGE-MM is a design that **cooperatively coordinates** these three layers under a single memory budget. Its components are (1) build-time managed heap configuration, (2) reviewed source-time interop conversion, and (3) online reclamation scheduling including runtime host compression gates. The design combines existing proven mechanisms through **constrained action space, normalized telemetry, hysteresis, and threshold fallback**.

The public implementation provides a controller and native mapping helpers, while actual deployment requires vendor runtime integration and device instrumentation. The evaluation records device identification information, runtime/firmware revision, workload and treatment configuration, standalone execution times, and raw measurement sources. Performance metrics (peak PSS, allocation rate, GC tail pause, page fault rate, input tail latency, controller CPU) are reported individually for each measurement condition, and failed or terminated runs are retained in the inventory. **Empirical claims are limited to the scope of the provided experiment manifest and do not assume benefits for unmeasured configurations.**

## Key Ideas

### 1. Problem Statement — The Vulnerability of Independent Tuning
The effectiveness of individual mechanisms (larger nurseries, value types, `madvise`-based reclamation, lightweight online predictors) is already established. The core question is whether they can be **coordinated without compromising each other under a single process memory budget**. In other words, it is not about creating a new GC, but **cross-layer integration/control research**.

### 2. Distinguishing Action Boundaries Based on Lifecycle and Adaptability

| Mechanism | Lifecycle | Online Adaptability? |
|---|---|---|
| Heap build configuration (`INITIAL_ALLOC`) | Vendor runtime build | No |
| Value type interop conversion (class → struct) | Source/recompile | No |
| Reclamation & compression control | Runtime, online | **Yes** |

The first two (static interventions) **pre-reduce** the load that the controller will handle, and only the third adapts at runtime. Therefore, calling all three "adaptive components" is an overstatement.
### 3. Narrow and Safe Online Controller

- **Normalized Telemetry**: GC latency $L_{gc}$, fragmentation $F_h$, page fault rate $P_f$, and resident increase $\Delta M$ are normalized to dimensionless and clamped to $[0,2]$.

Pressure $y$ is defined as the maximum value of service goal violation (preventing unit mixing).

- **Narrow Action Space**: Adjust only one **Recovery Cycle $T$** and one **Compression Gate** →

Ensures all safety attributes can be specified and enforced.

- **3 Policies**: Threshold (non-learning), EWMA, Ridge (online learning). Can be swapped under the same boundary, telemetry, and cooldown.

- **Prequential Learning**: Calculates predictions before updates and freezes weights during reporting. Separates tuning and reporting traces.

- **Hysteresis & Fail-Closed**: Dual threshold gate to prevent compression starvation,

Prioritizing safety by maintaining previous values, enabling compression, and suppressing recovery in case of incorrect telemetry.

### 4. Conservative Page Recovery

- Ranks modules by **coldness score** (Recency 0.6 + Frequency 0.3 + Size 0.1) and recovers only the minimum prefix $K$ that fills the byte budget (not a fixed number).

- Native helpers accept only private `r--p`/`r-xp` file mappings, rejecting anonymous, writable, shared, and deleted mappings. `madvise(MADV_DONTNEED)` is not unmapped, so it may fail again upon re-access. Recently accessed modules are excluded via a hot-reuse guard.

### 5. Design for Falsifiable Evaluation

- **RQ1**: Does heap configuration by architecture change GC/compression costs?

- **RQ2**: Does value type conversion + guarded retrieval safely reduce the footprint without faults?

- **RQ3**: Does online scaling improve robustness compared to fixed/threshold/EWMA?

- 16 full-factor experiments (G, I, R, C), held-out policy comparisons, adversity workload stress, 8-hour endurance runs. Minimum 30 independent resets per case, bootstrap confidence interval reporting, failure/mid-run preservation.

### 6. Core Principles — Honest Measurement Contracts

- Specify that the demo signals in the public kit are not production instruments.

- Only conditions with a measurement manifest appear in the results table (no extrapolation).

- Missing metrics are left as missing rather than being replaced with zeros. The script does not insert predicted improvements or assumed safety results.


## Repository layout

```
sage-mm/
├── paper/
│   ├── main.tex                 # standard build (article class, IEEEtranDOI bibliography style)
│   ├── main-wiley.tex           # Wiley NJD build (classes vendored in wiley/)
│   ├── abstract.tex, keywords.tex, body.tex, bio.tex   # shared manuscript body
│   ├── graphical_abstract.tex, sagemm.bib, IEEEtranDOI.bst, COVER_LETTER_SPE.md
│   ├── measured/
│   │   ├── evaluation-data/     # 30-run measurement bundle, manifest, provenance, failures, checksums, templates/
│   │   └── measured-*.tex, measurement-state.tex, measured-summary.json   # generated by make_results.py
│   ├── scripts/
│   │   ├── build.sh, build-wiley.sh
│   │   ├── make_results.py      # bundle -> tables, figures, readiness gate
│   │   ├── validate_bundle.py   # schema / provenance checks
│   │   ├── make_example_supervisor.py   # synthetic example CSV for the supervisor arm (not device data)
│   │   └── collect/             # collector skeletons for the extension experiments (+ test_collect.py)
│   ├── wiley/                   # Wiley NJD v2 class kit (see wiley/README.md)
│   └── output/                  # shipped PDFs: main.pdf, graphical_abstract.pdf/.png
├── zenodo/                      # sage-mm-dataset.zip and its README (deposit DOI)
├── hwaseohyeop/                 # three .docx documents (화서협 운영규칙 v20261220), not used by the build
└── assets/repo-logo.svg
```

## Building the PDF

```bash
bash paper/scripts/build.sh
```

This regenerates the results fragments from
`paper/measured/evaluation-data/`, compiles `paper/main.tex` with `pdflatex`
+ `bibtex` (standard `article` class, `IEEEtranDOI` bibliography style), and writes the result to
**`paper/output/main.pdf`** (plus the graphical abstract to `paper/output/`).

Requirements (Debian/Ubuntu): Python 3 and a TeX Live install providing `pdflatex`
and `bibtex`, e.g.

```bash
sudo apt-get install -y --no-install-recommends \
  texlive-latex-base texlive-latex-recommended texlive-latex-extra \
  texlive-science texlive-fonts-recommended texlive-publishers
```

`pdftoppm` (poppler-utils) is optional and only used to export the graphical
abstract as PNG.

The Wiley *Software: Practice and Experience* house-style version is built with
`bash paper/scripts/build-wiley.sh` (writes `paper/output/main-wiley.pdf`); it
additionally needs `soul.sty` and the STIX2/Lato fonts. See
[`paper/wiley/README.md`](paper/wiley/README.md).

### Results and the measurement gate

`paper/scripts/make_results.py` reads the 30-run bundle under
`paper/measured/evaluation-data/`: it computes each table cell as the mean with
a two-sided 95% **percentile bootstrap** CI (10,000 resamples) directly from the
per-run values in `absolute_results_30run.csv`, and renders the normalized
policy-index table and the three figures from `policy_indices_30run.csv`. The
manuscript is marked submission-ready only when the bundle holds genuine
measurements (`data_status=measured`, `synthetic=false`, `n>0`); otherwise the
build stays fail-closed with a NOT-FOR-SUBMISSION watermark. Edit the CSV bundle
and rerun the build to refresh every table, figure, and the readiness gate.

The Python scripts use only the standard library, except
`make_example_supervisor.py` (NumPy).

### Revision analysis (SPE 3924450 Major Revision)

The same generator now also produces the revision fragments used in the
manuscript: `measured-ladder-favorable.tex` / `measured-ladder-adverse.tex`
(absolute effect of each consecutive configuration step with bootstrap CIs),
`measured-ledger.tex` (absolute Stock vs Ridge-GIR performance in every
workload and platform), `measured-fault-latency.tex` (regression of input p99
on page-fault rate and GC p99 per regime, supervisor on/off fault price,
scatter figure) and `measured-macros.tex` (noise-floor and correlation numbers
used in the prose). They are computed from the unchanged measurement bundle.

### Checking the bundle

```bash
python3 paper/scripts/validate_bundle.py            # all known bundle files
python3 paper/scripts/validate_bundle.py PATH.csv   # one file
(cd paper/measured/evaluation-data && sha256sum -c checksums.sha256)
python3 -m pytest -q paper/scripts/collect          # collector CSV-shape test
python3 -m unittest discover -s paper/scripts -p 'test_validate_bundle.py' # synthetic validator tests
```

### Extension experiments

`paper/scripts/collect/collect_heap_sweep.sh`, `collect_interop.sh` and
`collect_endurance.sh` write CSVs with the headers of the files in
`paper/measured/evaluation-data/templates/`. Their `run_one_condition` hook is a
`TODO` that must be replaced with real on-device measurement; as shipped every run
is recorded as `censored=true, censor_reason=run_failed`. Settings are read from
the environment: `PLATFORM` (required), `SEED`, `N_RUNS`, plus `ALLOCS` (heap sweep) and
`TREATMENT`, `STRESSES` (endurance); the output path is the optional first argument.
See [`paper/scripts/collect/README.md`](paper/scripts/collect/README.md).

## Data availability

The measurement bundle is packaged in `zenodo/sage-mm-dataset.zip` and deposited on
Zenodo under DOI **10.5281/zenodo.22918517** (see [`zenodo/README.md`](zenodo/README.md)).
