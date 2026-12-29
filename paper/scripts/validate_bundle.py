#!/usr/bin/env python3
"""Validate evaluation-bundle CSVs against their schemas and the measurement gate.

Usage:
    python3 paper/scripts/validate_bundle.py             # all known bundle files
    python3 paper/scripts/validate_bundle.py PATH.csv    # one specific file

Checks, per file:
  * the header matches the expected schema (order-independent, prefix-tolerant);
  * provenance columns are present and consistent (data_status/synthetic/n_runs);
  * run_id covers 1..n_runs within each condition;
  * no reporting row is synthetic=true (which would keep the gate closed).

Exit code is non-zero if any checked file fails. This validator checks
structure and provenance flags only; it cannot certify that numbers came from
real hardware.
"""
import csv
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)  # the paper/ directory (scripts live in paper/scripts/)
DATA = os.path.join(PAPER, "measured", "evaluation-data")

# base column name -> allowed optional prefixes are stripped before matching
_PREFIXES = ("measured_", "simulated_")

# Expected schemas keyed by filename. Condition keys identify a distinct
# experimental cell over which run_id must run 1..n_runs.
SCHEMAS = {
    "absolute_results_30run.csv": {
        "required": {"data_status", "synthetic", "scenario",
                     "platform_scenario", "treatment", "run_id",
                     "run_status",
                     "peak_pss_mb", "allocation_rate_mb_s", "gc_p99_ms",
                     "fault_rate_s", "input_p99_ms", "controller_cpu_pct"},
        "condition": ("scenario", "platform_scenario", "treatment"),
    },
    "heap_sweep_30run.csv": {
        "required": {"data_status", "synthetic", "n_runs", "platform",
                     "initial_alloc_mb", "run_id", "peak_pss_mb", "gc_p99_ms"},
        "condition": ("platform", "initial_alloc_mb"),
    },
    "interop_30run.csv": {
        "required": {"data_status", "synthetic", "n_runs", "platform",
                     "treatment", "benchmark", "run_id", "allocation_rate_mb_s",
                     "peak_pss_mb", "native_abi_ok"},
        "condition": ("platform", "treatment", "benchmark"),
    },
    "endurance_adverse_30run.csv": {
        "required": {"data_status", "synthetic", "n_runs", "platform",
                     "treatment", "stress", "run_id", "duration_s",
                     "input_p99_ms"},
        "condition": ("platform", "treatment", "stress"),
    },
}


def norm(col):
    for p in _PREFIXES:
        if col.startswith(p):
            return col[len(p):]
    return col


def truthy(v):
    return str(v).strip().lower() in {"true", "1", "yes"}


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def validate(path, schema):
    problems, notes = [], []
    rows = load(path)
    if not rows:
        return ["empty file (header only)"], []
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        return ["CSV row width differs from header"], []
    have = {norm(c) for c in rows[0].keys()}
    missing = schema["required"] - have
    if missing:
        problems.append(f"missing columns: {sorted(missing)}")

    def get(row, key):
        for p in ("",) + _PREFIXES:
            if p + key in row:
                return row[p + key]
        return None

    synth = sum(1 for r in rows if truthy(get(r, "synthetic")))
    if synth:
        problems.append(f"{synth}/{len(rows)} rows are synthetic=true "
                        f"(measurement gate stays closed)")
    measured = sum(1 for r in rows
                   if str(get(r, "data_status") or "").startswith("measured"))
    if measured != len(rows):
        notes.append(f"{len(rows)-measured} rows are not data_status=measured")
    bad_status = [get(r, "run_status") for r in rows
                  if ("run_status" in have or "run_status" in schema["required"])
                  and str(get(r, "run_status") or "").lower()
                  not in {"completed", "failed", "censored"}]
    if bad_status:
        problems.append(f"{len(bad_status)} rows have an invalid run_status")

    # run_id coverage per condition
    cond_runs = defaultdict(set)
    cond_n = {}
    for r in rows:
        key = tuple(get(r, k) for k in schema["condition"])
        rid = get(r, "run_id")
        ids = cond_runs[key]
        try:
            value = int(rid)
            if value < 1:
                raise ValueError
        except (ValueError, TypeError):
            problems.append(f"condition {key}: invalid run_id {rid!r}")
        else:
            if value in ids:
                problems.append(f"condition {key}: duplicate run_id {value}")
            ids.add(value)
        n = get(r, "n_runs")
        if n not in (None, "") or "n_runs" in schema["required"]:
            try:
                value = int(n)
                if value < 1:
                    raise ValueError
            except (ValueError, TypeError):
                problems.append(f"condition {key}: invalid n_runs {n!r}")
            else:
                if key in cond_n and cond_n[key] != value:
                    problems.append(f"condition {key}: inconsistent n_runs")
                cond_n[key] = value
    for key, ids in cond_runs.items():
        n = cond_n.get(key, max(ids) if ids else 0)
        # Positive, unique IDs cover a contiguous range iff their count and
        # maximum match n. Avoid allocating a potentially enormous set.
        if not ids or len(ids) != n or max(ids) != n:
            problems.append(f"condition {key}: run_id coverage != 1..{n}")
    notes.append(f"{len(rows)} rows, {len(cond_runs)} conditions")
    return problems, notes


def main(argv):
    if len(argv) > 1:
        targets = [(os.path.basename(p), p) for p in argv[1:]]
    else:
        targets = [(name, os.path.join(DATA, name)) for name in SCHEMAS]

    any_fail, any_checked = False, False
    for name, path in targets:
        schema = SCHEMAS.get(os.path.basename(name))
        if not os.path.exists(path):
            if len(argv) > 1:
                print(f"[MISS] {name}: not found")
                any_fail = True
            continue
        if schema is None:
            print(f"[SKIP] {name}: no schema registered")
            continue
        any_checked = True
        problems, notes = validate(path, schema)
        tag = "FAIL" if problems else "OK"
        any_fail = any_fail or bool(problems)
        print(f"[{tag}] {name}  ({'; '.join(notes)})")
        for p in problems:
            print(f"       - {p}")

    if not any_checked and len(argv) == 1:
        print("no bundle files present yet; drop CSVs into "
              "paper/measured/evaluation-data/ (see paper/docs/EXPERIMENT_SCHEMAS.md)")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
