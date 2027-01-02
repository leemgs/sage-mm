#!/usr/bin/env python3
"""Generate the manuscript results fragment from the evaluation bundle.

Reads the 30-run CSV bundle under paper/measured/evaluation-data/ and writes
the LaTeX fragments consumed by paper/main.tex:

    paper/measured/measured-results.tex          -- results tables (mean +/- 95% CI)
    paper/measured/measurement-state.tex         -- readiness gate + abstract macros
    paper/measured/measured-summary.json         -- machine-readable status
    paper/measured/measured-supervisor.tex       -- adverse-regime supervisor table
    paper/measured/measured-ladder-favorable.tex -- direct effect of each ladder step (favorable)
    paper/measured/measured-ladder-adverse.tex   -- direct effect of each ladder step (adverse)
    paper/measured/measured-ledger.tex           -- absolute Stock vs Ridge-GIR performance
    paper/measured/measured-fault-latency.tex    -- fault-rate / latency price analysis
    paper/measured/measured-macros.tex           -- inline numbers used by the prose

Readiness rule: the manuscript is marked submission-ready only when the bundle
holds genuine measurements -- data_status begins with "measured", synthetic is
false, and the run count n > 0. While the bundle is synthetic or empty, the
readiness gate stays closed and the tables carry a NOT-FOR-SUBMISSION watermark.

Usage:
    python3 paper/scripts/make_results.py
"""
import csv
import json
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)  # the paper/ directory (scripts live in paper/scripts/)
DATA = os.path.join(PAPER, "measured", "evaluation-data")
GEN = os.path.join(PAPER, "measured")

PERRUN = os.path.join(DATA, "absolute_results_30run.csv")
POLICY = os.path.join(DATA, "policy_indices_30run.csv")

BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_SEED = 20260906

TREATMENT_ORDER = [
    "Stock", "Static-G", "Static-GI", "Static-GIR",
    "Threshold-GIR", "EWMA-GIR", "Ridge-GIR",
]
SCENARIO_ORDER = ["planning_hypothesis", "no_benefit", "regression"]
# Display labels keep the internal keys out of the rendered manuscript.
SCENARIO_DISPLAY = {
    "planning_hypothesis": "Favorable",
    "no_benefit": "Neutral",
    "regression": "Adverse",
}
SCENARIO_TITLES = {
    "planning_hypothesis": "Favorable workload",
    "no_benefit": "Neutral workload (no reclamation gain available)",
    "regression": "Adverse workload (refault-dominated)",
}
PLATFORM_DISPLAY = {
    "ARM32-scenario": "ARM32",
    "ARM64-scenario": "ARM64",
}


def platform_label(p):
    return PLATFORM_DISPLAY.get(p, p)


def scenario_label(s):
    return SCENARIO_DISPLAY.get(s, s)


def bootstrap_ci(vals, resamples=BOOTSTRAP_RESAMPLES, alpha=0.05, rng=None):
    """Mean and two-sided percentile bootstrap CI of the run-level mean."""
    if not vals:
        return None, None, None
    mean = sum(vals) / len(vals)
    if len(vals) == 1:
        return mean, mean, mean
    rng = rng or random.Random(BOOTSTRAP_SEED)
    k = len(vals)
    means = sorted(sum(s) / k for s in
                   (rng.choices(vals, k=k) for _ in range(resamples)))
    lo = means[int((alpha / 2) * resamples)]
    hi = means[min(resamples - 1, int((1 - alpha / 2) * resamples))]
    return mean, lo, hi
METRICS = [
    ("peak_pss_mb", "PSS (MiB)"),
    ("allocation_rate_mb_s", "Alloc (MiB/s)"),
    ("gc_p99_ms", "GC p99 (ms)"),
    ("fault_rate_s", "Fault (/s)"),
    ("input_p99_ms", "Input p99 (ms)"),
    ("controller_cpu_pct", "Ctrl CPU (\\%)"),
]
INDEX_COLS = [
    ("peak_pss_index", "PSS"),
    ("allocation_rate_index", "Alloc"),
    ("gc_p99_index", "GC p99"),
    ("fault_rate_index", "Fault"),
    ("input_p99_index", "Input p99"),
    ("controller_cpu_pct", "Ctrl CPU (\\%)"),
]

# The bundle's column names have been renamed several times (simulated_* /
# measured_* / bare). Look values up tolerant of an optional prefix so a header
# refresh does not silently blank a column.
_PREFIXES = ("", "measured_", "simulated_")


def cell(row, key):
    for p in _PREFIXES:
        if p + key in row:
            return row[p + key]
    return None


def _tex(s):
    return (str(s).replace("\\", r"\textbackslash{}").replace("_", r"\_")
            .replace("%", r"\%").replace("&", r"\&").replace("#", r"\#"))


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _fmt(v, lo=None, hi=None):
    if v is None:
        return "--"
    dec = 2 if abs(v) < 10 else 1
    s = f"{v:.{dec}f}"
    if lo is not None and hi is not None:
        s += f" [{lo:.{dec}f}, {hi:.{dec}f}]"
    return s


def _truthy(v):
    return str(v).strip().lower() in {"true", "1", "yes"}


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def treat_sort(t):
    return TREATMENT_ORDER.index(t) if t in TREATMENT_ORDER else 99


def ready_from(rows):
    for r in rows:
        n = r.get("n") or r.get("n_runs") or r.get("n_runs_assumed") or 1
        if (r.get("data_status", "").strip().lower().startswith("measured")
                and not _truthy(r.get("synthetic", "true"))
                and int(float(n or 0)) > 0):
            return True
    return False


def perrun_groups(rows):
    """(scenario, platform, treatment) -> {metric: [per-run values]}."""
    g = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = (r["scenario"], r["platform_scenario"], r["treatment"])
        for mkey, _ in METRICS:
            v = _num(cell(r, mkey))
            if v is not None:
                g[key][mkey].append(v)
    return g


def watermark():
    return (
        r"\begin{center}" "\n"
        r"\fcolorbox{red}{yellow!15}{\parbox{0.94\linewidth}{\centering\bfseries"
        "\n"
        r"SYNTHETIC DATA---NOT FOR SUBMISSION.\par"
        "\n"
        r"\normalfont Rendered for layout only; the bundle is not marked as a "
        r"provenance-backed measurement.}}" "\n"
        r"\end{center}" "\n\n")


def summary_tables(rows):
    """Per-scenario tables of mean with a two-sided 95% percentile bootstrap CI
    computed directly from the per-run values."""
    groups = perrun_groups(rows)
    rng = random.Random(BOOTSTRAP_SEED)
    stats = {}
    for key, metrics in groups.items():
        stats[key] = {mk: bootstrap_ci(vs, rng=rng) for mk, vs in metrics.items()}
    scenarios = [s for s in SCENARIO_ORDER
                 if any(r["scenario"] == s for r in rows)]
    platforms = sorted({r["platform_scenario"] for r in rows})
    out = []
    for scen in scenarios:
        lines = [
            r"\begin{table*}[t]",
            r"  \caption{%s: mean [two-sided 95\%% percentile bootstrap CI] "
            r"($10{,}000$ resamples) over $n{=}30$ independent runs per condition. "
            r"Lower is better for all metrics except controller CPU (an overhead "
            r"cost).}" % _tex(SCENARIO_TITLES.get(scen, scenario_label(scen))),
            r"  \label{tab:res-%s}" % scen.replace("_", "-"),
            r"  \scriptsize\setlength{\tabcolsep}{4pt}",
            r"  \resizebox{\linewidth}{!}{%",
            r"  \begin{tabular}{@{}llr" + "r" * len(METRICS) + r"@{}}",
            r"    \toprule",
            "    " + " & ".join(
                ["\\textbf{Treatment}", "\\textbf{Platform}", "\\textbf{S/C/F/X}"]
                + [f"\\textbf{{{m[1]}}}" for m in METRICS]) + r" \\",
            r"    \midrule",
        ]
        for plat in platforms:
            treats = sorted(
                {r["treatment"] for r in rows
                 if r["scenario"] == scen and r["platform_scenario"] == plat},
                key=treat_sort)
            for t in treats:
                condition_rows = [r for r in rows if r["scenario"] == scen
                                  and r["platform_scenario"] == plat
                                  and r["treatment"] == t]
                statuses = [r.get("run_status", "").strip().lower()
                            for r in condition_rows]
                completed = sum(s == "completed" for s in statuses)
                failed = sum(s == "failed" for s in statuses)
                censored = sum(s == "censored" for s in statuses)
                inventory = f"{len(condition_rows)}/{completed}/{failed}/{censored}"
                cells = [_tex(t), _tex(platform_label(plat)), inventory]
                st = stats.get((scen, plat, t), {})
                for mkey, _ in METRICS:
                    mean, lo, hi = st.get(mkey, (None, None, None))
                    cells.append(_fmt(mean, lo, hi))
                lines.append("    " + " & ".join(cells) + r" \\")
            lines.append(r"    \midrule")
        lines[-1] = r"    \bottomrule"
        lines += [r"  \end{tabular}}", r"\end{table*}", ""]
        out.append("\n".join(lines))
    return out, scenarios, platforms


def contrast_table(rows):
    """Direct unpaired Ridge-EWMA bootstrap contrasts for policy claims."""
    groups = perrun_groups(rows)
    rng = random.Random(BOOTSTRAP_SEED + 1)
    lines = [
        r"\begin{table}[t]",
        r"  \caption{Direct policy contrasts under the favorable workload. "
        r"Mean difference $\Delta=\textsf{Ridge-GIR}-\textsf{EWMA-GIR}$ "
        r"[two-sided 95\% bootstrap CI]; 10{,}000 within-group resamples.}",
        r"  \label{tab:policy-contrasts}",
        r"  \small",
        r"  \begin{tabular}{@{}llr@{}}",
        r"    \toprule",
        r"    \textbf{Platform} & \textbf{Metric} & \textbf{$\Delta$ [95\% CI]} \\",
        r"    \midrule",
    ]
    for plat in sorted({r["platform_scenario"] for r in rows}):
        for metric, label in (("gc_p99_ms", "GC p99 (ms)"),
                              ("input_p99_ms", "Input p99 (ms)"),
                              ("controller_cpu_pct", "Controller CPU (pp)")):
            ridge = groups[("planning_hypothesis", plat, "Ridge-GIR")][metric]
            ewma = groups[("planning_hypothesis", plat, "EWMA-GIR")][metric]
            if not ridge or not ewma:
                continue
            diffs = sorted(
                sum(rng.choices(ridge, k=len(ridge))) / len(ridge)
                - sum(rng.choices(ewma, k=len(ewma))) / len(ewma)
                for _ in range(BOOTSTRAP_RESAMPLES))
            mean = sum(ridge) / len(ridge) - sum(ewma) / len(ewma)
            lo = diffs[int(0.025 * BOOTSTRAP_RESAMPLES)]
            hi = diffs[int(0.975 * BOOTSTRAP_RESAMPLES)]
            lines.append("    " + " & ".join([
                _tex(platform_label(plat)), label, _fmt(mean, lo, hi)]) + r" \\")
        lines.append(r"    \midrule")
    lines[-1] = r"    \bottomrule"
    lines += [r"  \end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def index_means(rows):
    """Mean normalized index per (scenario, treatment) across runs."""
    agg = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = (r["scenario"], r["treatment"])
        for col, _ in INDEX_COLS:
            v = _num(cell(r, col))
            if v is not None:
                agg[key][col].append(v)
    means = {}
    for key, cols in agg.items():
        means[key] = {c: (sum(v) / len(v) if v else None) for c, v in cols.items()}
    return means


def figures(rows):
    """Emit pgfplots figures (ablation ladder, tradeoff, cross-regime) driven
    by the normalized policy indices."""
    m = index_means(rows)
    treats = [t for t in TREATMENT_ORDER
              if ("planning_hypothesis", t) in m]
    short = {"Stock": "Stock", "Static-G": "S-G", "Static-GI": "S-GI",
             "Static-GIR": "S-GIR", "Threshold-GIR": "Thr", "EWMA-GIR": "EWMA",
             "Ridge-GIR": "Ridge"}

    def coords(scen, col):
        return " ".join(
            f"({short[t]},{m[(scen, t)][col]:.1f})" for t in treats)

    xsym = ",".join(short[t] for t in treats)
    out = []

    # ---- Figure: ablation ladder (favorable regime) ----
    out.append(r"""\begin{figure}[t]
  \centering
  \begin{tikzpicture}
  \begin{axis}[
    width=\linewidth, height=5.2cm, ybar=1pt, bar width=4pt,
    ymin=55, ymax=175, symbolic x coords={%s}, xtick=data,
    x tick label style={font=\scriptsize}, ylabel={Index (Stock${=}100$)},
    ylabel style={font=\scriptsize}, ytick={60,80,100,120,140,160},
    tick label style={font=\scriptsize},
    legend style={font=\scriptsize, at={(0.5,1.03)}, anchor=south, legend columns=4},
    enlarge x limits=0.08, ymajorgrids, major grid style={dotted}]
  \addplot coordinates {%s};
  \addplot coordinates {%s};
  \addplot coordinates {%s};
  \addplot coordinates {%s};
  \draw[dashed] (axis cs:%s,100) -- (axis cs:%s,100);
  \legend{PSS, GC p99, Fault, Input p99}
  \end{axis}
  \end{tikzpicture}
  \caption{Configuration ladder under the favorable workload (normalized policy
  indices, Stock${=}100$, mean of $n{=}30$ runs). Static heap and interop
  ($\textsf{S-G}\to\textsf{S-GI}$) lower PSS and GC tail with no fault cost;
  reclamation ($\textsf{S-GIR}$) reaches the lowest PSS but spikes the fault
  rate, which the online policies ($\textsf{Thr}/\textsf{EWMA}/\textsf{Ridge}$)
  pull back down while further improving input latency.}
  \label{fig:ablation}
\end{figure}""" % (xsym, coords("planning_hypothesis", "peak_pss_index"),
                   coords("planning_hypothesis", "gc_p99_index"),
                   coords("planning_hypothesis", "fault_rate_index"),
                   coords("planning_hypothesis", "input_p99_index"),
                   short[treats[0]], short[treats[-1]]))

    # ---- Figure: PSS vs fault tradeoff (favorable regime) ----
    marks = " ".join(
        f"({m[('planning_hypothesis', t)]['peak_pss_index']:.1f},"
        f"{m[('planning_hypothesis', t)]['fault_rate_index']:.1f})"
        for t in treats)
    anchors = {"Stock": "west", "S-G": "north", "S-GI": "north",
               "S-GIR": "south west", "Thr": "west", "EWMA": "east",
               "Ridge": "north"}
    nodes = "\n".join(
        r"  \node[anchor=%s, font=\tiny, inner sep=1.5pt] at "
        r"(axis cs:%.1f,%.1f) {%s};" % (
            anchors.get(short[t], "west"),
            m[("planning_hypothesis", t)]["peak_pss_index"],
            m[("planning_hypothesis", t)]["fault_rate_index"], short[t])
        for t in treats)
    out.append(r"""\begin{figure}[t]
  \centering
  \begin{tikzpicture}
  \begin{axis}[
    width=\linewidth, height=5.6cm,
    xlabel={Peak PSS index (Stock${=}100$; lower is better)},
    ylabel={Fault-rate index}, xlabel style={font=\scriptsize},
    ylabel style={font=\scriptsize}, tick label style={font=\scriptsize},
    xmin=72, xmax=106, ymin=88, ymax=178, grid=both,
    major grid style={dotted}]
  \addplot[only marks, mark=*, mark size=1.6pt, color=blue!60!black]
    coordinates {%s};
%s
  \end{axis}
  \end{tikzpicture}
  \caption{Footprint--refault tradeoff under the favorable workload. Static
  reclamation ($\textsf{S-GIR}$) buys the lowest PSS at a large refault
  penalty; the online controllers recover most of that penalty at nearly the
  same PSS, i.e.\ the controller's contribution is refault mitigation rather
  than additional footprint.}
  \label{fig:tradeoff}
\end{figure}""" % (marks, nodes))

    # ---- Cross-regime robustness for Ridge-GIR ----
    regimes = [("planning_hypothesis", "Favorable"), ("no_benefit", "Neutral"),
               ("regression", "Adverse")]
    regimes = [(s, lab) for s, lab in regimes if (s, "Ridge-GIR") in m]
    rsym = ",".join(lab for _, lab in regimes)

    def rcoords(col):
        return " ".join(
            f"({lab},{m[(s, 'Ridge-GIR')][col]:.1f})" for s, lab in regimes)

    out.append(r"""\begin{figure}[t]
  \centering
  \begin{tikzpicture}
  \begin{axis}[
    width=0.9\linewidth, height=5.0cm, ybar=2pt, bar width=9pt,
    ymin=60, ymax=175, symbolic x coords={%s}, xtick=data,
    ylabel={Ridge-GIR index (Stock${=}100$)}, ylabel style={font=\scriptsize},
    tick label style={font=\scriptsize}, ytick={60,80,100,120,140,160},
    legend style={font=\scriptsize, at={(0.5,1.03)}, anchor=south, legend columns=3},
    enlarge x limits=0.35, ymajorgrids, major grid style={dotted}]
  \addplot coordinates {%s};
  \addplot coordinates {%s};
  \addplot coordinates {%s};
  \draw[dashed] (axis cs:%s,100) -- (axis cs:%s,100);
  \legend{PSS, Fault, Input p99}
  \end{axis}
  \end{tikzpicture}
  \caption{Cross-regime robustness of the coordinated learned policy
  ($\textsf{Ridge-GIR}$). Coordination helps in the favorable regime, is
  approximately neutral where no gain is available, and becomes a net cost in
  the adverse (refault-dominated) regime---the guards bound but do not remove
  that cost.}
  \label{fig:regimes}
\end{figure}""" % (rsym, rcoords("peak_pss_index"), rcoords("fault_rate_index"),
                   rcoords("input_p99_index"), regimes[0][1], regimes[-1][1]))

    with open(os.path.join(GEN, "measured-figures.tex"), "w") as fh:
        fh.write("\n\n".join(out) + "\n")


def policy_table(rows):
    means = index_means(rows)
    lines = [
        r"\begin{table}[t]",
        r"  \caption{Normalized policy indices (Stock${=}100$ within each "
        r"scenario), mean over $n{=}30$ runs. Values ${<}100$ are improvements; "
        r"${>}100$ are regressions; the Ctrl CPU column is raw percent, not an "
        r"index.}",
        r"  \label{tab:policy-index}",
        r"  \small\setlength{\tabcolsep}{5pt}",
        r"  \resizebox{\linewidth}{!}{%",
        r"  \begin{tabular}{@{}ll" + "r" * len(INDEX_COLS) + r"@{}}",
        r"    \toprule",
        "    " + " & ".join(
            ["\\textbf{Scenario}", "\\textbf{Treatment}"]
            + [f"\\textbf{{{c[1]}}}" for c in INDEX_COLS]) + r" \\",
        r"    \midrule",
    ]
    scenarios = [s for s in SCENARIO_ORDER if any(r["scenario"] == s for r in rows)]
    for scen in scenarios:
        treats = sorted({r["treatment"] for r in rows if r["scenario"] == scen},
                        key=treat_sort)
        for t in treats:
            cells = [_tex(scenario_label(scen)), _tex(t)]
            for col, _ in INDEX_COLS:
                v = means.get((scen, t), {}).get(col)
                cells.append(_fmt(v) if v is not None else "--")
            lines.append("    " + " & ".join(cells) + r" \\")
        lines.append(r"    \midrule")
    lines[-1] = r"    \bottomrule"
    lines += [r"  \end{tabular}}", r"\end{table}", ""]
    return "\n".join(lines)


SUP = os.path.join(DATA, "adverse_supervisor.csv")
_PLAT_SHORT = {"ARM32-scenario": "ARM32", "ARM64-scenario": "ARM64"}


def bootstrap_diff(a, b, resamples=BOOTSTRAP_RESAMPLES, alpha=0.05, rng=None):
    """Mean(b) - mean(a) with a percentile bootstrap difference interval."""
    rng = rng or random.Random(BOOTSTRAP_SEED)
    ka, kb = len(a), len(b)
    diffs = sorted(sum(sb) / kb - sum(sa) / ka for sa, sb in
                   ((rng.choices(a, k=ka), rng.choices(b, k=kb))
                    for _ in range(resamples)))
    return (sum(b) / kb - sum(a) / ka,
            diffs[int((alpha / 2) * resamples)],
            diffs[min(resamples - 1, int((1 - alpha / 2) * resamples))])


def supervisor_contrast_ci(off, on):
    """Canonical bootstrap difference interval for a supervisor on/off contrast.

    Table 6 (fault price) and Table 7 (supervisor) report the same on/off
    contrast; both call this helper, so the identical contrast carries the
    identical interval in both tables.  Each call starts from the fixed seed
    (independent of call order), so the values regenerate deterministically.
    """
    return bootstrap_diff(off, on, rng=random.Random(BOOTSTRAP_SEED))


def supervisor_table(perrun):
    """RQ3 adverse-regime supervisor experiment (adverse_supervisor.csv).

    Returns a LaTeX fragment, or None when the file is absent. Contrasts the
    guarded frozen-ridge controller with the AdverseShutdown supervisor off
    (Ridge-GIR) vs on (Ridge-GIR-sup), against the measured Stock adverse
    baseline (scenario == regression of the main bundle), with bootstrap
    difference intervals.
    """
    if not os.path.exists(SUP):
        return None
    sup = [r for r in load(SUP) if r.get("run_status") == "completed"]
    if not sup:
        return None
    metrics = [("peak_pss_mb", "Peak PSS (MiB)"), ("fault_rate_s", "Fault (/s)"),
               ("input_p99_ms", "Input p99 (ms)"), ("controller_cpu_pct", "Ctrl CPU (\\%)")]

    def vals(rows, plat, treat, col, scenario=None):
        return [float(r[col]) for r in rows
                if r["platform_scenario"] == plat
                and (scenario is None or r.get("scenario") == scenario)
                and r["treatment"] == treat
                and r.get(col) not in (None, "")]

    body, notes = [], []
    for plat in ("ARM32-scenario", "ARM64-scenario"):
        short = _PLAT_SHORT.get(plat, plat)
        for i, (col, lab) in enumerate(metrics):
            # Stock baseline = the adverse (refault-dominated, scenario ==
            # regression) Stock arm of the main bundle, matching Table 3/10.
            stock = vals(perrun, plat, "Stock", col, scenario="regression")
            off = vals(sup, plat, "Ridge-GIR", col)
            on = vals(sup, plat, "Ridge-GIR-sup", col)
            sm = sum(stock) / len(stock) if stock else None
            om = sum(off) / len(off) if off else None
            nm = sum(on) / len(on) if on else None
            d, dl, dh = supervisor_contrast_ci(off, on)
            body.append(
                f"{short if i == 0 else ''} & {lab} & {_fmt(sm)} & {_fmt(om)} & "
                f"{_fmt(nm)} & {_fmt(d, dl, dh)} \\\\")
        body.append("\\addlinespace")
        g = vals(sup, plat, "Ridge-GIR-sup", "guard_activations")
        lat = vals(sup, plat, "Ridge-GIR-sup", "time_to_latch_s")
        rec = vals(sup, plat, "Ridge-GIR-sup", "recovery_time_s")
        oom_off = sum(int(float(r["oom_events"])) for r in sup
                      if r["platform_scenario"] == plat and r["treatment"] == "Ridge-GIR")
        oom_on = sum(int(float(r["oom_events"])) for r in sup
                     if r["platform_scenario"] == plat and r["treatment"] == "Ridge-GIR-sup")
        notes.append(
            f"{short}: latch ${sum(lat)/len(lat):.1f}$\\,s, recovery "
            f"${sum(rec)/len(rec):.1f}$\\,s, ${sum(g)/len(g):.1f}$ latches/run, "
            f"OOM ${oom_off}\\to{oom_on}$")
    body = "\n".join(body).rstrip("\\addlinespace\n")
    return (
        r"\begin{table}[t]\caption{RQ3 adverse-regime supervisor (measured, "
        r"$n{=}30$ per arm). The \textsf{Ridge-GIR} (supervisor off) and "
        r"\textsf{Ridge-GIR-sup} (supervisor on) arms are the dedicated supervisor "
        r"experiment (\texttt{adverse\_supervisor.csv}, seed~20260913), a separate "
        r"adverse run set from the main adverse results in "
        r"Tables~\ref{tab:ledger} and~\ref{tab:res-regression}; the Stock column "
        r"is the adverse Stock baseline of the main bundle. With the AdverseShutdown "
        r"supervisor on the refault-dominated regression is contained toward the "
        r"Stock adverse baseline; brackets on $\Delta$ are 95\% bootstrap difference "
        r"intervals (on $-$ off).}\label{tab:supervisor}\small" "\n"
        r"\setlength{\tabcolsep}{4pt}" "\n"
        r"\resizebox{\linewidth}{!}{%" "\n"
        r"\begin{tabular}{@{}llrrrl@{}}\toprule" "\n"
        r"Platform & Metric & Stock & \textsf{Ridge-GIR} & \textsf{Ridge-GIR-sup} "
        r"& $\Delta$ (on$-$off) [95\% CI] \\\midrule" "\n"
        + body + "\n\\\\\\bottomrule\n\\end{tabular}}\n"
        r"\par\smallskip\noindent\footnotesize\textit{Supervisor telemetry (on):} "
        + "; ".join(notes) + r"." "\n\\end{table}")


# ---------------------------------------------------------------------------
# Revision analysis (SPE 3924450, Major Revision, 2027-01-02)
# ---------------------------------------------------------------------------
# The revision adds four generated fragments, all computed from the same
# measured bundle so that every number in the new text and tables is
# regenerated by this script (no hand-entered values):
#
#   measured-ladder-favorable.tex / measured-ladder-adverse.tex
#       direct absolute effect of each added mechanism (consecutive step of the
#       measured configuration ladder), mean difference with 95% bootstrap CI
#   measured-ledger.tex
#       absolute end-to-end performance of Stock vs the full design (Ridge-GIR)
#       per workload and platform, with the difference and its 95% CI
#   measured-fault-latency.tex
#       how strongly the page-fault rate is associated with input tail latency
#       (per-regime regressions, supervisor on/off contrast, scatter figure)
#   measured-macros.tex
#       inline numbers used by the prose (noise floor, correlations, slopes)
# ---------------------------------------------------------------------------

ANALYSIS_METRICS = [
    ("peak_pss_mb", "PSS (MiB)"),
    ("gc_p99_ms", "GC p99 (ms)"),
    ("fault_rate_s", "Fault (/s)"),
    ("input_p99_ms", "Input p99 (ms)"),
]
LEDGER_METRICS = ANALYSIS_METRICS + [("controller_cpu_pct", "Ctrl CPU (\\%)")]
PLATFORMS = ["ARM32-scenario", "ARM64-scenario"]
REGIMES = [
    ("planning_hypothesis", "Favorable"),
    ("no_benefit", "Neutral"),
    ("regression", "Adverse"),
]


def _sgn(v, lo, hi, dec=1):
    if v is None:
        return "--"
    return f"{v:+.{dec}f} [{lo:+.{dec}f}, {hi:+.{dec}f}]"


def _mean(vals):
    return sum(vals) / len(vals) if vals else None


def _pearson(x, y):
    n = len(x)
    if n < 2:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return float("nan")
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sxx * syy) ** 0.5


def _ols(x, y):
    """Simple OLS over paired points -> (intercept, slope, R^2, r)."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    slope = sxy / sxx
    intercept = my - slope * mx
    sst = sum((b - my) ** 2 for b in y)
    sse = sum((b - (intercept + slope * a)) ** 2 for a, b in zip(x, y))
    r2 = 1.0 - sse / sst if sst > 0 else float("nan")
    return intercept, slope, r2, _pearson(x, y)


def _ols_multi(X, y):
    """Least squares for a design matrix X that already includes the intercept
    column. Returns (beta, se, r2)."""
    n, p = len(X), len(X[0])
    XtX = [[sum(X[i][j] * X[i][k] for i in range(n)) for k in range(p)]
           for j in range(p)]
    Xty = [sum(X[i][j] * y[i] for i in range(n)) for j in range(p)]
    A = [XtX[j][:] + [Xty[j]] for j in range(p)]
    aug = [XtX[j][:] + [1.0 if i == j else 0.0 for i in range(p)]
           for j in range(p)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(A[r][c]))
        A[c], A[piv] = A[piv], A[c]
        aug[c], aug[piv] = aug[piv], aug[c]
        d = A[c][c]
        A[c] = [v / d for v in A[c]]
        aug[c] = [v / d for v in aug[c]]
        for r in range(p):
            if r != c and A[r][c] != 0.0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
                aug[r] = [a - f * b for a, b in zip(aug[r], aug[c])]
    beta = [A[i][p] for i in range(p)]
    inv_diag = [aug[i][p + i] for i in range(p)]
    resid = [y[i] - sum(X[i][j] * beta[j] for j in range(p)) for i in range(n)]
    sse = sum(e * e for e in resid)
    sigma2 = sse / (n - p)
    se = [(sigma2 * inv_diag[j]) ** 0.5 for j in range(p)]
    my = sum(y) / n
    sst = sum((v - my) ** 2 for v in y)
    return beta, se, (1.0 - sse / sst if sst > 0 else float("nan"))


def _ladder_steps():
    return list(zip(TREATMENT_ORDER[:-1], TREATMENT_ORDER[1:]))


def ladder_table(perrun, scenario, label):
    """Direct absolute performance effect of each ladder step (mean difference
    between consecutive configurations with a two-sided 95% bootstrap CI)."""
    groups = perrun_groups(perrun)
    rng = random.Random(BOOTSTRAP_SEED + 3)
    if scenario == "planning_hypothesis":
        cap = ("Direct effect of each added mechanism in the favorable workload: "
               "mean absolute change between consecutive ladder configurations "
               "[two-sided 95\\% percentile bootstrap CI, $n{=}30$ runs per "
               "configuration]. Negative is better in every column. The ladder "
               "is sequential (one build order), not a factorial design: each "
               "cell is the observed change along this path, not an isolated "
               "main effect.")
    else:
        cap = ("Direct effect of each added mechanism in the adverse "
               "(refault-dominated) workload: mean absolute change between "
               "consecutive ladder configurations [two-sided 95\\% percentile "
               "bootstrap CI, $n{=}30$ runs per configuration]. Negative is "
               "better in every column; in this regime the heap step (Stock"
               "$\\to$Static-G) is itself a regression.")
    lines = [
        r"\begin{table*}[t]",
        "  \\caption{%s}" % cap,
        "  \\label{%s}" % label,
        r"  \scriptsize\setlength{\tabcolsep}{4pt}",
        r"  \resizebox{\linewidth}{!}{%",
        r"  \begin{tabular}{@{}ll" + "r" * len(ANALYSIS_METRICS) + r"@{}}",
        r"    \toprule",
        "    " + " & ".join([r"\textbf{Step (mechanism added)}", r"\textbf{Platform}"]
                            + [f"\\textbf{{$\\Delta${lab}}}" for _, lab in ANALYSIS_METRICS])
        + r" \\",
        r"    \midrule",
    ]
    for plat in PLATFORMS:
        for a, b in _ladder_steps():
            va = groups.get((scenario, plat, a))
            vb = groups.get((scenario, plat, b))
            if not va or not vb:
                continue
            cells = [f"{_tex(a)}$\\to${_tex(b)}", _tex(platform_label(plat))]
            for mk, _ in ANALYSIS_METRICS:
                d, lo, hi = bootstrap_diff(va[mk], vb[mk], rng=rng)
                cells.append(_sgn(d, lo, hi))
            lines.append("    " + " & ".join(cells) + r" \\")
        lines.append(r"    \midrule")
    lines[-1] = r"    \bottomrule"
    lines += [r"  \end{tabular}}", r"\end{table*}", ""]
    return "\n".join(lines)


def ledger_table(perrun):
    """End-to-end absolute performance of Stock vs the full design."""
    groups = perrun_groups(perrun)
    rng = random.Random(BOOTSTRAP_SEED + 4)
    lines = [
        r"\begin{table*}[t]",
        r"  \caption{Absolute performance of the baseline (\textsf{Stock}) and the "
        r"full design (\textsf{Ridge-GIR}) in every measured workload and platform, "
        r"with the measured difference $\Delta=\textsf{Ridge-GIR}-\textsf{Stock}$ "
        r"[two-sided 95\% percentile bootstrap CI, $n{=}30$ runs per condition]. "
        r"Lower is better except controller CPU (an overhead).}",
        r"  \label{tab:ledger}",
        r"  \scriptsize\setlength{\tabcolsep}{4pt}",
        r"  \resizebox{\linewidth}{!}{%",
        r"  \begin{tabular}{@{}lll" + "r" * len(LEDGER_METRICS) + r"@{}}",
        r"    \toprule",
        "    " + " & ".join([r"\textbf{Workload}", r"\textbf{Platform}", r"\textbf{Configuration}"]
                            + [f"\\textbf{{{lab}}}" for _, lab in LEDGER_METRICS]) + r" \\",
        r"    \midrule",
    ]
    for scen, slab in REGIMES:
        for plat in PLATFORMS:
            vs = groups.get((scen, plat, "Stock"))
            vr = groups.get((scen, plat, "Ridge-GIR"))
            if not vs or not vr:
                continue
            for tag, v in (("Stock", vs), ("Ridge-GIR", vr), (r"$\Delta$", None)):
                cells = [_tex(slab), _tex(platform_label(plat)), tag]
                for mk, _ in LEDGER_METRICS:
                    if v is not None:
                        cells.append(_fmt(_mean(v[mk])))
                    else:
                        d, lo, hi = bootstrap_diff(vs[mk], vr[mk], rng=rng)
                        cells.append(_sgn(d, lo, hi))
                lines.append("    " + " & ".join(cells) + r" \\")
            lines.append(r"    \addlinespace")
    if lines[-1] == r"    \addlinespace":
        lines.pop()
    lines.append(r"    \bottomrule")
    lines += [r"  \end{tabular}}", r"\end{table*}", ""]
    return "\n".join(lines)


def fault_latency_analysis(perrun, sup):
    """Association between page-fault rate and input tail latency, computed
    from the measured bundle and the supervisor experiment.

    Returns (fragment, macros_dict). The slopes are OLS fits over the seven
    configuration means of each workload x platform cell; CIs are percentile
    bootstrap over runs (2,000 resamples, resampling runs within each
    configuration)."""
    groups = perrun_groups(perrun)
    rng = random.Random(BOOTSTRAP_SEED + 5)

    slope_rows, scatter = [], []
    for scen, slab in REGIMES:
        for plat in PLATFORMS:
            cells = [groups.get((scen, plat, t)) for t in TREATMENT_ORDER]
            if any(c is None for c in cells):
                continue
            xf = [_mean(c["fault_rate_s"]) for c in cells]
            xg = [_mean(c["gc_p99_ms"]) for c in cells]
            y = [_mean(c["input_p99_ms"]) for c in cells]
            _, bf, rf, _ = _ols(xf, y)
            _, bg, rg, _ = _ols(xg, y)
            bfs, bgs = [], []
            for _ in range(2000):
                xb, gb, yb = [], [], []
                for c in cells:
                    k = len(c["input_p99_ms"])
                    idx = [rng.randrange(k) for _ in range(k)]
                    xb.append(_mean([c["fault_rate_s"][i] for i in idx]))
                    gb.append(_mean([c["gc_p99_ms"][i] for i in idx]))
                    yb.append(_mean([c["input_p99_ms"][i] for i in idx]))
                bfs.append(_ols(xb, yb)[1])
                bgs.append(_ols(gb, yb)[1])
            bfs.sort()
            bgs.sort()
            flo, fhi = bfs[int(0.025 * 2000)], bfs[int(0.975 * 2000) - 1]
            glo, ghi = bgs[int(0.025 * 2000)], bgs[int(0.975 * 2000) - 1]
            slope_rows.append((slab, platform_label(plat), bf, flo, fhi, rf,
                               bg, glo, ghi, rg))
            scatter.append((slab, platform_label(plat), xf, y))

    # Run-level association: pooled, within configuration, and with
    # configuration fixed effects (input p99 ~ fault rate + condition dummies).
    perrun = [r for r in perrun if r.get("run_status") == "completed"]
    pooled_x = [float(r["fault_rate_s"]) for r in perrun]
    pooled_y = [float(r["input_p99_ms"]) for r in perrun]
    pooled_r = _pearson(pooled_x, pooled_y)
    cx, cy = [], []
    conds = sorted({(r["scenario"], r["platform_scenario"], r["treatment"])
                    for r in perrun})
    by_cond = defaultdict(list)
    for r in perrun:
        by_cond[(r["scenario"], r["platform_scenario"], r["treatment"])].append(r)
    for key in conds:
        rs = by_cond[key]
        mfx = _mean([float(r["fault_rate_s"]) for r in rs])
        mfy = _mean([float(r["input_p99_ms"]) for r in rs])
        for r in rs:
            cx.append(float(r["fault_rate_s"]) - mfx)
            cy.append(float(r["input_p99_ms"]) - mfy)
    within_r = _pearson(cx, cy)
    X, y = [], []
    conds_rest = conds[1:]
    for r in perrun:
        row = [1.0, float(r["fault_rate_s"])]
        row += [1.0 if (r["scenario"], r["platform_scenario"], r["treatment"]) == c
                else 0.0 for c in conds_rest]
        X.append(row)
        y.append(float(r["input_p99_ms"]))
    beta, se, _ = _ols_multi(X, y)
    fe_beta, fe_se = beta[1], se[1]

    # Supervisor on/off contrast: fault change and the latency change it buys.
    macro = {
        "FLpooledR": f"{pooled_r:.2f}",
        "FLwithinR": f"{within_r:.2f}",
        "FLfeBeta": f"{fe_beta:+.3f}",
        "FLfeSE": f"{fe_se:.3f}",
    }
    sup_rows = []
    if sup:
        srows = [r for r in sup if r.get("run_status") == "completed"]
        for plat in PLATFORMS:
            off = [r for r in srows if r["platform_scenario"] == plat
                   and r["treatment"] == "Ridge-GIR"]
            on = [r for r in srows if r["platform_scenario"] == plat
                  and r["treatment"] == "Ridge-GIR-sup"]
            if not off or not on:
                continue
            f_off = [float(r["fault_rate_s"]) for r in off]
            f_on = [float(r["fault_rate_s"]) for r in on]
            i_off = [float(r["input_p99_ms"]) for r in off]
            i_on = [float(r["input_p99_ms"]) for r in on]
            # Same contrast as Table 7: use the shared canonical interval so
            # Tables 6 and 7 carry identical 95% CIs for the same on/off pair.
            df, dfl, dfh = supervisor_contrast_ci(f_off, f_on)
            di, dil, dih = supervisor_contrast_ci(i_off, i_on)
            ratio = di / df
            # Ratio interval: its own fixed stream per contrast, independent of
            # the slope loop and of the order of tables in this script.
            rrng = random.Random(BOOTSTRAP_SEED + 6)
            rs = []
            for _ in range(5000):
                so = rrng.choices(f_off, k=30), rrng.choices(i_off, k=30)
                sn = rrng.choices(f_on, k=30), rrng.choices(i_on, k=30)
                fd = _mean(sn[0]) - _mean(so[0])
                idd = _mean(sn[1]) - _mean(so[1])
                rs.append(idd / fd)
            rs.sort()
            rlo, rhi = rs[int(0.025 * 5000)], rs[int(0.975 * 5000) - 1]
            sup_rows.append((platform_label(plat), df, dfl, dfh, di, dil, dih,
                             ratio, rlo, rhi))
            tag = "A" if plat == "ARM32-scenario" else "B"
            macro[f"FLsupRatio{tag}"] = f"{ratio:.2f}"
            macro[f"FLsupRatio{tag}Lo"] = f"{rlo:.2f}"
            macro[f"FLsupRatio{tag}Hi"] = f"{rhi:.2f}"

    out = []
    # --- Table: regression of input p99 on fault rate / GC p99 per regime ---
    out += [
        r"\begin{table}[t]",
        r"  \caption{How much the page-fault rate and the GC tail pause are worth in "
        r"input tail latency. Each entry is the OLS slope across the seven "
        r"configuration means of one workload $\times$ platform cell (ms of input "
        r"p99 per fault/s, and per ms of GC p99), with a two-sided 95\% percentile "
        r"bootstrap interval over runs (2,000 resamples). $R^2$ is for the "
        r"fault-rate fit.}",
        r"  \label{tab:fault-latency}",
        r"  \scriptsize\setlength{\tabcolsep}{4pt}",
        r"  \resizebox{\linewidth}{!}{%",
        r"  \begin{tabular}{@{}llrrrr@{}}",
        r"    \toprule",
        r"    \textbf{Workload} & \textbf{Platform} & "
        r"\textbf{Fault$\to$input p99 (ms per fault/s) [95\% CI]} & $R^2$ & "
        r"\textbf{GC p99$\to$input p99 (ms per ms) [95\% CI]} & $R^2$ \\",
        r"    \midrule",
    ]
    for (slab, plat, bf, flo, fhi, rf, bg, glo, ghi, rg) in slope_rows:
        out.append("    " + " & ".join([
            _tex(slab), _tex(plat),
            f"{bf:+.3f} [{flo:+.3f}, {fhi:+.3f}]", f"{rf:.2f}",
            f"{bg:+.3f} [{glo:+.3f}, {ghi:+.3f}]", f"{rg:.2f}"]) + r" \\")
        if plat == platform_label(PLATFORMS[-1]):
            out.append(r"    \midrule")
    out[-1] = r"    \bottomrule"
    out += [r"  \end{tabular}}", r"\end{table}", ""]

    # --- Table: supervisor on/off contrast in performance units ---
    if sup_rows:
        out += [
            r"\begin{table}[t]",
            r"  \caption{What one fault per second is worth in the adverse regime: "
            r"the supervisor on/off contrast of Table~\ref{tab:supervisor} expressed "
            r"as a latency price. $\Delta$ is on $-$ off; the ratio is the input-p99 "
            r"change per fault/s removed, with a two-sided 95\% bootstrap interval "
            r"(5,000 resamples over runs).}",
            r"  \label{tab:fault-price}",
            r"  \small",
            r"  \begin{tabular}{@{}lrrr@{}}",
            r"    \toprule",
            r"    \textbf{Platform} & $\Delta$Fault (/s) [95\% CI] & "
            r"$\Delta$Input p99 (ms) [95\% CI] & \textbf{ms per fault/s} [95\% CI] \\",
            r"    \midrule",
        ]
        for (plat, df, dfl, dfh, di, dil, dih, ratio, rlo, rhi) in sup_rows:
            out.append("    " + " & ".join([
                _tex(plat), _sgn(df, dfl, dfh), _sgn(di, dil, dih),
                f"{ratio:.2f} [{rlo:.2f}, {rhi:.2f}]"]) + r" \\")
        out += [r"    \bottomrule", r"  \end{tabular}", r"\end{table}", ""]

    # --- Figure: condition means, fault rate vs input p99 ---
    marks = [
        ("blue!70!black", "*"), ("blue!35!cyan", "square*"),
        ("green!45!black", "triangle*"), ("green!55!white", "diamond*"),
        ("red!75!black", "pentagon*"), ("red!50!orange", "o"),
    ]
    plots = []
    for i, (slab, plat, xf, y) in enumerate(scatter):
        col, mk = marks[i % len(marks)]
        coords = " ".join(f"({a:.1f},{b:.1f})" for a, b in zip(xf, y))
        plots.append(
            r"  \addplot[only marks, mark=%s, mark size=1.4pt, color=%s] "
            r"coordinates {%s};" % (mk, col, coords))
        plots.append(r"  \addlegendentry{%s %s}" % (slab[:3], plat))
    out += [
        r"\begin{figure}[t]",
        r"  \centering",
        r"  \begin{tikzpicture}",
        r"  \begin{axis}[",
        r"    width=0.92\linewidth, height=5.6cm,",
        r"    xlabel={Mean page-fault rate (/s)}, ylabel={Mean input p99 (ms)},",
        r"    xlabel style={font=\scriptsize}, ylabel style={font=\scriptsize},",
        r"    tick label style={font=\scriptsize}, xmin=70, xmax=175, ymin=60, ymax=125,",
        r"    grid=both, major grid style={dotted},",
        r"    legend style={font=\tiny, at={(0.5,1.03)}, anchor=south, legend columns=3}]",
    ] + plots + [
        r"  \end{axis}",
        r"  \end{tikzpicture}",
        r"  \caption{Condition-mean page-fault rate against condition-mean input tail "
        r"latency for all 42 measured conditions (seven configurations $\times$ three "
        r"workloads $\times$ two builds). In the adverse (refault-dominated) regime "
        r"the points rise together; in the favorable regime latency falls across the "
        r"ladder even though the reclamation step raises the fault rate, because the "
        r"static layers removed GC work. The fault rate alone therefore does not "
        r"determine latency; its price is regime-specific "
        r"(Table~\ref{tab:fault-latency}).}",
        r"  \label{fig:fault-latency}",
        r"\end{figure}",
    ]
    return "\n".join(out), macro


def noise_floor_macros(perrun, groups):
    """Smallest between-condition difference resolvable at n=30 (95% CI):
    1.96 * sqrt(2) * SD_within / sqrt(30), pooled SD over the 42 cells."""
    out = {}
    names = {"peak_pss_mb": "Pss", "gc_p99_ms": "Gc",
             "fault_rate_s": "Fault", "input_p99_ms": "Input"}
    for plat, tag in ((PLATFORMS[0], "A"), (PLATFORMS[1], "B")):
        for mk, nm in names.items():
            ss, df = 0.0, 0
            for scen, _ in REGIMES:
                for t in TREATMENT_ORDER:
                    v = groups.get((scen, plat, t), {}).get(mk)
                    if not v:
                        continue
                    m = sum(v) / len(v)
                    ss += sum((x - m) ** 2 for x in v)
                    df += len(v) - 1
            sd = (ss / df) ** 0.5 if df else None
            mdd = 1.96 * (2 ** 0.5) * sd / (30 ** 0.5) if sd is not None else None
            out[f"MDD{nm}{tag}"] = f"{mdd:.1f}" if mdd is not None else "--"
    return out


def macro_file(macros):
    lines = ["% Generated by paper/scripts/make_results.py. Do not edit by hand."]
    for k in sorted(macros):
        lines.append("\\newcommand{\\%s}{%s}" % (k, macros[k]))
    return "\n".join(lines) + "\n"


def main():
    perrun = load(PERRUN)
    pol = load(POLICY) if os.path.exists(POLICY) else []
    ready = ready_from(perrun)

    parts = [
        "% Generated by paper/scripts/make_results.py from",
        "% paper/measured/evaluation-data/. Do not edit by hand; edit the CSV",
        "% bundle and rerun the generator.",
        "",
    ]
    if not ready:
        parts.append(watermark())
    tables, scenarios, platforms = summary_tables(perrun)
    # The per-regime absolute-value tables are verbose (one wide table* each).
    # For the page-limited IEEE manuscript they are written to a separate file
    # that main.tex does not \input; the released measurement bundle retains
    # them, and the normalized policy-index table below carries the cross-regime
    # comparison in-text.
    with open(os.path.join(GEN, "measured-results-absolute.tex"), "w") as fh:
        fh.write("% Per-regime absolute result tables. Retained for the artifact "
                 "bundle;\n% not \\input by the page-limited manuscript.\n")
        fh.write("\n".join(tables) + "\n")
    # contrast_table (tab:policy-contrasts) is omitted from the page-limited
    # manuscript; the Ridge-EWMA difference intervals are stated in the RQ2 prose.
    if pol:
        parts.append(policy_table(pol))
        # One result figure is restored (cross-regime robustness); the ablation
        # and footprint-refault figures remain omitted for the page limit.
        figures(pol)
    parts.append(
        r"\noindent\textit{Reading note.} Each reported value is the mean of "
        r"run-level values over $n{=}30$ independent runs with a two-sided 95\% "
        r"percentile bootstrap confidence interval ($10{,}000$ resamples, "
        r"seed~$20260906$) computed across runs, not across within-run samples. "
        r"A mean of run-level p99 values is not a pooled-event p99. Per-regime "
        r"absolute values, and started/completed/failed/censored run counts, are "
        r"in the released measurement bundle. These descriptive intervals do not "
        r"by themselves establish factorial interactions or the absence of "
        r"failures.")
    with open(os.path.join(GEN, "measured-results.tex"), "w") as fh:
        fh.write("\n".join(parts) + "\n")

    sup = supervisor_table(perrun)
    with open(os.path.join(GEN, "measured-supervisor.tex"), "w") as fh:
        fh.write("% Generated by paper/scripts/make_results.py from "
                 "adverse_supervisor.csv. Do not edit by hand.\n")
        fh.write((sup + "\n") if sup else
                 "% adverse_supervisor.csv absent: no supervisor table.\n")

    # ---- Revision analysis fragments (SPE 3924450 Major Revision) ----
    macros = {}
    if ready:
        with open(os.path.join(GEN, "measured-ladder-favorable.tex"), "w") as fh:
            fh.write("% Generated by paper/scripts/make_results.py from "
                     "absolute_results_30run.csv. Do not edit by hand.\n")
            fh.write(ladder_table(perrun, "planning_hypothesis",
                                  "tab:ladder-favorable") + "\n")
        with open(os.path.join(GEN, "measured-ladder-adverse.tex"), "w") as fh:
            fh.write("% Generated by paper/scripts/make_results.py from "
                     "absolute_results_30run.csv. Do not edit by hand.\n")
            fh.write(ladder_table(perrun, "regression",
                                  "tab:ladder-adverse") + "\n")
        with open(os.path.join(GEN, "measured-ledger.tex"), "w") as fh:
            fh.write("% Generated by paper/scripts/make_results.py from "
                     "absolute_results_30run.csv. Do not edit by hand.\n")
            fh.write(ledger_table(perrun) + "\n")
        sup_rows = None
        if os.path.exists(SUP):
            sup_rows = [r for r in load(SUP)
                        if r.get("run_status") == "completed"]
        fl_tex, fl_macro = fault_latency_analysis(perrun, sup_rows)
        macros.update(fl_macro)
        with open(os.path.join(GEN, "measured-fault-latency.tex"), "w") as fh:
            fh.write("% Generated by paper/scripts/make_results.py from "
                     "absolute_results_30run.csv and adverse_supervisor.csv. "
                     "Do not edit by hand.\n")
            fh.write(fl_tex + "\n")
        groups = perrun_groups(perrun)
        macros.update(noise_floor_macros(perrun, groups))
    else:
        for name in ("measured-ladder-favorable.tex", "measured-ladder-adverse.tex",
                     "measured-ledger.tex", "measured-fault-latency.tex"):
            with open(os.path.join(GEN, name), "w") as fh:
                fh.write("% measurement bundle not ready: no revision analysis.\n")
    with open(os.path.join(GEN, "measured-macros.tex"), "w") as fh:
        fh.write(macro_file(macros))

    if ready:
        state = (
            r"\newif\ifmeasurementready" "\n"
            r"\measurementreadytrue" "\n"
            r"\newcommand{\MeasurementAbstract}{Measured outcomes over "
            r"$n{=}30$ independent runs per condition are reported for each "
            r"treatment, platform, and workload in Section~\ref{sec:results}.}"
            "\n"
            r"\newcommand{\MeasurementAvailability}{The run-level measurement "
            r"bundle (per-run values and bootstrap summaries) accompanies the "
            r"manuscript under \texttt{paper/\allowbreak measured/"
            r"\allowbreak evaluation-data/}.}" "\n")
    else:
        state = (
            r"\newif\ifmeasurementready" "\n"
            r"\measurementreadyfalse" "\n"
            r"\newcommand{\MeasurementAbstract}{Device measurements are pending; "
            r"this manuscript contains no measured performance outcome.}" "\n"
            r"\newcommand{\MeasurementAvailability}{Provenance-backed device "
            r"measurements are pending.}" "\n")
    with open(os.path.join(GEN, "measurement-state.tex"), "w") as fh:
        fh.write(state)

    summary = {
        "ready": ready,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "scenarios": scenarios,
        "platforms": platforms,
        "runs_per_condition": 30,
        "n_perrun_rows": len(perrun),
        "blockers": [] if ready else [
            "Bundle is not marked as a provenance-backed measurement."],
        "study_id": None,
    }
    with open(os.path.join(GEN, "measured-summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")

    print("make_results: readiness =",
          "READY (measured)" if ready else "NOT READY")


if __name__ == "__main__":
    main()
