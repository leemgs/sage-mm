#!/usr/bin/env python3
"""Regenerate the SVG dashboard(s) in this folder:  python3 docs/figures/make_figures.py
Values are hard-coded below, each with the audit section it comes from. Counts marked 산출 were
counted from the audit's own per-reference rows; everything else is quoted from the audit's summary.
Uses the vendored, dependency-free svgchart.py next to this file (no metadata, light/dark aware)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svgchart as S
from svgchart import E, _fmt

GREEN, BLUE, AMBER, RED, GREY = '#16a34a', '#2563eb', '#d97706', '#dc2626', '#64748b'
SRC_PAL = ['#0891b2', '#7c3aed', '#db2777', '#65a30d', '#ea580c', '#475569', '#2563eb', '#ca8a04']
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:28px;font-weight:800}.kl{font-size:12px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')


def dashboard(title, subtitle, kpis, donut, panels, source, w=760):
    """kpis: [(value, label, tag)]; donut: (title, [(label, n, color)], center_text);
    panels: list of ('hbars', title, [(label, n)]) or ('groups', title, [(group, [(label, n, color)])]);
    the donut fills the left half of the first chart row, panels fill the right half and then full rows."""
    out = [EXTRA]; y = 44
    out.append(f'<text class="s" x="14" y="{y}">{E(subtitle)}</text>'); y += 14
    per = 4 if len(kpis) % 3 else 3; per = min(per, len(kpis)); gap = 10
    cw = (w - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); yy = y + r * 86
        col = [GREEN, BLUE, AMBER, RED, GREY, '#0891b2', '#7c3aed', '#db2777'][i % 8] if not isinstance(val, tuple) else val[1]
        v = val[0] if isinstance(val, tuple) else val
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="76" rx="10"/>'
                   f'<rect x="{x:.1f}" y="{yy}" width="4" height="76" rx="2" fill="{col}"/>'
                   f'<text class="big" x="{x+14:.1f}" y="{yy+36}" style="fill:{col}">{E(str(v))}</text>'
                   f'<text class="kl" x="{x+14:.1f}" y="{yy+55}">{E(lab)}</text>'
                   f'<text class="tag" x="{x+14:.1f}" y="{yy+69}">{E(tag)}</text>')
    y += ((len(kpis) + per - 1) // per) * 86 + 6
    half = (w - 38) / 2

    def panel_box(x, yy, pw, ph, ptitle):
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="10"/>'
                   f'<text class="pt" x="{x+12:.1f}" y="{yy+22:.1f}">{E(ptitle)}</text>')

    def draw_donut(x, yy, pw, d):
        dt, items, center = d
        ph = max(200, 70 + 24 * len(items)); panel_box(x, yy, pw, ph, dt)
        tot = sum(n for _, n, _ in items) or 1; cx, cy, r, rw = x + 80, yy + 30 + (ph - 30) / 2, 56, 24; a = -math.pi / 2
        for lab, n, col in items:
            f = n / tot
            if not n: continue
            if f >= 0.9999:
                out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n}</title></circle>'); continue
            b = a + 2 * math.pi * f; large = 1 if f > 0.5 else 0
            x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
            out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n} ({f:.0%})</title></path>')
            a = b
        out.append(f'<text class="big" x="{cx:.1f}" y="{cy+6:.1f}" text-anchor="middle">{E(center)}</text>')
        ly = cy - 12 * len(items) + 14
        for i, (lab, n, col) in enumerate(items):
            yy2 = ly + i * 24
            out.append(f'<rect x="{x+150:.1f}" y="{yy2-11:.1f}" width="12" height="12" rx="3" fill="{col}"/>'
                       f'<text class="v" x="{x+168:.1f}" y="{yy2:.1f}">{n} · {n/tot:.0%}</text>'
                       f'<text class="l" x="{x+232:.1f}" y="{yy2:.1f}">{E(lab)}</text>')
        return ph

    def draw_hbars(x, yy, pw, p):
        _, pt, items = p; row = 26; ph = 40 + row * len(items) + 8; panel_box(x, yy, pw, ph, pt)
        items = [(it[0], it[1], it[2] if len(it) > 2 else '') for it in items]
        labw = min(pw * 0.5, max(60, 6.6 * max(len(l) for l, _, _ in items) + 12)); mx = max(n for _, n, _ in items) or 1; bw = pw - labw - 64
        for i, (lab, n, unit) in enumerate(items):
            ry = yy + 36 + i * row; bl = bw * n / mx; col = SRC_PAL[i % len(SRC_PAL)]
            out.append(f'<text class="l" x="{x+labw:.1f}" y="{ry+14:.1f}" text-anchor="end">{E(lab)}</text>'
                       f'<rect x="{x+labw+8:.1f}" y="{ry+2:.1f}" width="{max(bl,2):.1f}" height="16" rx="4" fill="{col}"><title>{E(lab)}: {_fmt(n)}{E(unit)}</title></rect>'
                       f'<text class="v" x="{x+labw+14+bl:.1f}" y="{ry+15:.1f}">{_fmt(n)}{E(unit)}</text>')
        return ph

    def draw_groups(x, yy, pw, p):
        _, pt, groups = p; row = 44
        leg = []
        for _, parts in groups:
            for lab, n, col in parts:
                if (lab, col) not in leg: leg.append((lab, col))
        lrows, lx = 1, 0
        for lab, _ in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: lrows += 1; lx = 0
            lx += wv
        ph = 40 + row * len(groups) + 4 + lrows * 18 + 4; panel_box(x, yy, pw, ph, pt)
        bw = pw - 24
        ly, lx = yy + 36 + row * len(groups) + 10, 0
        for lab, col in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: ly += 18; lx = 0
            out.append(f'<rect x="{x+12+lx:.1f}" y="{ly-9:.1f}" width="10" height="10" rx="2" fill="{col}"/>'
                       f'<text class="s" x="{x+26+lx:.1f}" y="{ly:.1f}">{E(lab)}</text>')
            lx += wv
        for i, (g, parts) in enumerate(groups):
            ry = yy + 36 + i * row; tot = sum(n for _, n, _ in parts) or 1; gx = x + 12
            out.append(f'<text class="l" x="{gx:.1f}" y="{ry+11:.1f}">{E(g)} — {tot}</text>')
            for lab, n, col in parts:
                if not n: continue
                ww = bw * n / tot
                out.append(f'<rect x="{gx:.1f}" y="{ry+16:.1f}" width="{ww:.1f}" height="18" fill="{col}"><title>{E(g)} · {E(lab)}: {n}</title></rect>')
                if ww > 26: out.append(f'<text class="v" x="{gx+ww/2:.1f}" y="{ry+29:.1f}" text-anchor="middle" style="fill:#fff">{n}</text>')
                gx += ww
        return ph

    draw = {'hbars': draw_hbars, 'groups': draw_groups}
    # row 1: donut (left) + first panel (right)
    h1 = draw_donut(14, y, half, donut)
    rest = list(panels)
    if rest:
        p = rest.pop(0); h2 = draw[p[0]](24 + half, y, half, p); y += max(h1, h2) + 10
    else: y += h1 + 10
    while rest:
        if len(rest) >= 2:
            a_, b_ = rest.pop(0), rest.pop(0)
            ha = draw[a_[0]](14, y, half, a_); hb = draw[b_[0]](24 + half, y, half, b_); y += max(ha, hb) + 10
        else:
            p = rest.pop(0); y += draw[p[0]](14, y, w - 28, p) + 10
    h = y + 22
    desc = title + '. ' + '; '.join(f'{lab} {v[0] if isinstance(v, tuple) else v}' for v, lab, _ in kpis) + '. ' + \
        donut[0] + ': ' + ', '.join(f'{lab} {n}' for lab, n, _ in donut[1]) + '. ' + \
        ' '.join(p[1] + ': ' + (', '.join(f'{it[0]} {_fmt(it[1])}{it[2] if len(it) > 2 else ""}' for it in p[2]) if p[0] == 'hbars' else
                 '; '.join(g + ' ' + ', '.join(f'{l} {n}' for l, n, _ in parts) for g, parts in p[2])) + '.' for p in panels)
    return S._wrap(w, h, title, ''.join(out), source, desc)


# ---------------------------------------------------------------- measurement bundle (paper/measured/evaluation-data)
EVAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'paper', 'measured', 'evaluation-data')
ORDER = ['Stock', 'Static-G', 'Static-GI', 'Static-GIR', 'Threshold-GIR', 'EWMA-GIR', 'Ridge-GIR']


def load_bundle():
    import csv
    def rows(name):
        with open(os.path.join(EVAL, name), newline='', encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))
    return rows('absolute_results_30run.csv'), rows('policy_indices_30run.csv')


def means(rows, key, val, filt=None):
    acc = {}
    for r in rows:
        if filt and not filt(r):
            continue
        acc.setdefault(r[key], []).append(float(r[val]))
    return {k: sum(v) / len(v) for k, v in acc.items()}


def measurement_dashboard(absolute, indices):
    runs = len(absolute)
    scen = means(absolute, 'scenario', 'n_runs')
    counts = {}
    for r in absolute:
        counts[r['scenario']] = counts.get(r['scenario'], 0) + 1
    plan_idx = means(indices, 'treatment', 'input_p99_index', lambda r: r['scenario'] == 'planning_hypothesis')
    reg_idx = means(indices, 'treatment', 'input_p99_index', lambda r: r['scenario'] == 'regression')
    pss = means(absolute, 'treatment', 'peak_pss_mb')
    svg = dashboard(
        'SAGE-MM 30-run measurement bundle — dashboard',
        f'{runs:,} completed runs · data_status=measured · synthetic=false · seed 20250902 · 2 platforms × 3 scenarios × 7 treatments × 30 runs',
        [
            (f'{runs:,}', 'completed runs', 'manifest run_inventory'),
            (('0', GREEN), 'failed / censored', 'manifest · 1260 completed'),
            (('2', BLUE), 'platform pseudonyms', 'ARM32 + ARM64 · 2× RPi 4B'),
            (('7', '#7c3aed'), 'treatments', 'Stock → Ridge-GIR'),
            (('3', '#0891b2'), 'workload scenarios', 'planning · no_benefit · regression'),
            (('30', AMBER), 'runs per cell', 'percentile bootstrap 95% CI'),
        ],
        ('Runs per scenario (30 × 7 treatments × 2 platforms)', [
            ('planning_hypothesis', counts.get('planning_hypothesis', 0), BLUE),
            ('no_benefit', counts.get('no_benefit', 0), GREEN),
            ('regression', counts.get('regression', 0), AMBER),
        ], f'{runs:,}'),
        [
            ('hbars', 'input_p99 index · planning_hypothesis',
             [(t, round(plan_idx[t], 1)) for t in ORDER]),
            ('hbars', 'input_p99 index · regression',
             [(t, round(reg_idx[t], 1)) for t in ORDER]),
            ('hbars', 'Mean peak PSS (MiB) · 6 cells',
             [(t, round(pss[t], 1), ' MiB') for t in ORDER]),
        ],
        'paper/measured/evaluation-data/absolute_results_30run.csv + policy_indices_30run.csv (computed by this script)')
    S.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'measurement-dashboard.svg'), svg)


def config_ladder(absolute):
    p99 = means(absolute, 'treatment', 'input_p99_ms')
    pss = means(absolute, 'treatment', 'peak_pss_mb')
    gc = means(absolute, 'treatment', 'gc_p99_ms')
    w, h = 760, 430
    out = [EXTRA]
    out.append(f'<text class="t" x="14" y="26">SAGE-MM configuration ladder — what each step turns on</text>')
    out.append('<text class="s" x="14" y="44">G heap build config · I interop value types · R guarded reclamation · P online policy · means over 6 cells × 30 runs</text>')
    stages = [
        ('Stock', 'G –  I –  R –  P –', 'no intervention'),
        ('Static-G', 'G ✓  I –  R –  P –', '+ heap build config'),
        ('Static-GI', 'G ✓  I ✓  R –  P –', '+ interop conversion'),
        ('Static-GIR', 'G ✓  I ✓  R ✓  P –', '+ guarded reclamation'),
    ]
    online = [
        ('Threshold-GIR', 'P: threshold (non-learning)'),
        ('EWMA-GIR', 'P: EWMA predictor'),
        ('Ridge-GIR', 'P: Ridge online learning'),
    ]
    def card(x, y, cw, ch, name, sub, col):
        mean_p99 = p99[name]; mean_pss = pss[name]
        out.append(f'<rect class="card" x="{x}" y="{y}" width="{cw}" height="{ch}" rx="10"/>'
                   f'<rect x="{x}" y="{y}" width="4" height="{ch}" rx="2" fill="{col}"/>'
                   f'<text class="pt" x="{x+12}" y="{y+22}">{E(name)}</text>'
                   f'<text class="s" x="{x+12}" y="{y+40}">{E(sub)}</text>'
                   f'<text class="v" x="{x+12}" y="{y+64}">input p99 {_fmt(mean_p99)} ms</text>'
                   f'<text class="v" x="{x+12}" y="{y+82}">peak PSS {_fmt(mean_pss)} MiB</text>'
                   f'<text class="v" x="{x+12}" y="{y+100}">GC p99 {_fmt(gc[name])} ms</text>')
    for i, (name, flags, sub) in enumerate(stages):
        x = 14 + i * 186; card(x, 62, 174, 114, name, sub, SRC_PAL[i % len(SRC_PAL)])
        if i < 3:
            out.append(f'<path d="M{x+176},119 L{x+184},119" stroke="#94a3b8" stroke-width="2" marker-end="url(#ah)"/>')
    out.append(f'<text class="pt" x="14" y="210">Online policy on top of Static-GIR (same action boundary: one recovery cycle T + one compression gate)</text>')
    for i, (name, sub) in enumerate(online):
        x = 14 + i * 248; card(x, 224, 236, 114, name, sub, [AMBER, '#0891b2', GREEN][i])
    out.append('<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#94a3b8"/></marker></defs>'
               '<rect class="card" x="14" y="356" width="732" height="44" rx="10"/>'
               '<text class="s" x="26" y="376">Static steps (G→I→R) lower peak PSS and GC p99 but raise the fault rate; online policies recover input latency.</text>'
               '<text class="s" x="26" y="392">30-run bundle: gains concentrate in planning_hypothesis, not regression — see dashboard above.</text>')
    return S._wrap(w, h, 'SAGE-MM configuration ladder', ''.join(out),
                    'paper/measured/evaluation-data/absolute_results_30run.csv · means over 6 cells × 30 runs')


def architecture_svg():
    w, h = 760, 596
    out = [EXTRA, '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#64748b"/></marker></defs>']
    out.append('<text class="t" x="14" y="26">SAGE-MM architecture — three layers coordinated under one memory budget</text>')
    out.append('<text class="s" x="14" y="44">Static interventions pre-reduce load; only the online controller adapts at runtime (README §2–§5).</text>')
    tops = [
        ('1 · Heap build configuration', ['INITIAL_ALLOC ·', 'vendor runtime build'], 'static · no online adaptivity'),
        ('2 · Interop value types', ['class → struct conversion', 'source / recompile'], 'static · reviewed at source time'),
        ('3 · Online reclamation', ['madvise(MADV_DONTNEED) private', 'r--p/r-xp files + compression gate'], 'online · runtime'),
    ]
    for i, (name, body, tag) in enumerate(tops):
        x = 14 + i * 248
        out.append(f'<rect class="card" x="{x}" y="56" width="236" height="86" rx="10"/>'
                   f'<rect x="{x}" y="56" width="236" height="4" rx="2" fill="{[BLUE, GREEN, AMBER][i]}"/>'
                   f'<text class="pt" x="{x+12}" y="80">{E(name)}</text>'
                   f'<text class="s" x="{x+12}" y="101">{E(body[0])}</text>'
                   f'<text class="s" x="{x+12}" y="117">{E(body[1])}</text>'
                   f'<text class="tag" x="{x+12}" y="134">{E(tag)}</text>')
        out.append(f'<line x1="{x+118}" y1="142" x2="{x+118}" y2="168" stroke="#64748b" stroke-width="1.6" marker-end="url(#ar)"/>')
    out.append('<rect class="card" x="14" y="170" width="732" height="252" rx="12"/>'
               '<text class="pt" x="28" y="194">Online controller (bounded, fail-closed)</text>')
    boxes = [
        (28, 206, 344, 84, 'Normalized telemetry (clamped [0,2])', ['GC latency L_gc · fragmentation F_h', 'page-fault rate P_f · resident increase ΔM', 'Pressure y = max service-goal violation']),
        (386, 206, 346, 84, 'Narrow action space', ['one Recovery Cycle T', 'one Compression Gate', 'all safety attributes enforceable']),
        (28, 302, 344, 106, 'Policies swapped under the same boundary', ['Threshold (non-learning) · EWMA', 'Ridge (online learning)', 'prequential: predict before update,', 'weights frozen during reporting']),
        (386, 302, 346, 106, 'Safety · hysteresis · coldness ranking', ['dual-threshold gate + fail-closed on bad telemetry', 'coldness = 0.6·recency + 0.3·frequency + 0.1·size', 'recover minimum prefix K that fills byte budget', 'hot-reuse guard · reject anon/writable/shared/deleted']),
    ]
    for x, y, bw, bh, t, lines in boxes:
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="none" stroke="#cbd5e1" stroke-width="1"/>'
                   f'<text class="pt" x="{x+10}" y="{y+20}">{E(t)}</text>')
        for j, line in enumerate(lines):
            out.append(f'<text class="l" x="{x+10}" y="{y+40+j*17}">{E(line)}</text>')
    out.append('<line x1="380" y1="248" x2="386" y2="248" stroke="#64748b" stroke-width="1.6" marker-end="url(#ar)"/>'
               '<line x1="380" y1="460" x2="380" y2="470" stroke="#64748b" stroke-width="1.6" marker-end="url(#ar)"/>')
    out.append('<rect class="card" x="14" y="472" width="732" height="72" rx="10"/>'
               '<text class="pt" x="28" y="494">Measured outputs (30-run bundle, 2 platforms × 3 scenarios × 7 treatments)</text>')
    chips = ['peak PSS (MiB)', 'alloc rate (MiB/s)', 'GC p99 (ms)', 'fault rate (/s)', 'input p99 (ms)', 'CPU (%)']
    for i, c in enumerate(chips):
        cx = 28 + i * 118
        out.append(f'<rect x="{cx}" y="504" width="112" height="28" rx="6" fill="#e2e8f0" opacity="0.7"/>'
                   f'<text class="s" x="{cx+56}" y="522" text-anchor="middle" style="fill:#334155">{E(c)}</text>')
    return S._wrap(w, h, 'SAGE-MM architecture', ''.join(out), 'README.md §2–§5 · paper/measured/evaluation-data/manifest.json (6 metrics)')


# ---------------------------------------------------------------- data (docs/reference_audit_2026-12-31.md)
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    svg = dashboard(
        'SAGE-MM reference audit — dashboard (2026-12-31)',
        'All 38 entries of paper/sagemm.bib (22 cited in the PDF + 16 uncited library entries), checked live',
        [
            ('38', 'bib entries checked', '§1 · 22 cited + 16 uncited'),
            ('34', 'OK, no change', '산출 · §3 Status = OK'),
            (('4', AMBER), 'entries fixed', '§1 · 9 field-level corrections'),
            (('0 / 0', RED), 'nonexistent / retracted', '§1'),
            (('1', '#0891b2'), 'verified DOI added', '§1 · agc2025'),
            (('9', '#7c3aed'), 'author-decision notes', '산출 · §4 list'),
        ],
        ('Outcome of the 38 entries (산출, §3)', [
            ('OK — all fields match', 34, GREEN),   # §3 Status = OK
            ('FIXED in this audit', 4, AMBER),      # §3 rows 3, 13, 32, 34
        ], '38'),
        [
            ('groups', 'Cited vs uncited (산출, §3 “Cited”)', [
                ('Cited in the PDF reference list', [('OK', 18, GREEN), ('FIXED', 4, AMBER)]),
                ('Uncited .bib library entries', [('OK', 16, GREEN), ('FIXED', 0, AMBER)]),
            ]),
            ('hbars', 'Identifier per row (산출, §3)', [
                ('DOI (incl. 1 added for agc2025)', 29), ('official USENIX page', 7), ('ISBN (book)', 2),
            ]),
        ],
        'docs/reference_audit_2026-12-31.md §1 (quoted) and §3/§4 rows (산출)')
    S.save(os.path.join(here, 'reference-audit-dashboard.svg'), svg)
    print('wrote reference-audit-dashboard.svg')
    absolute, indices = load_bundle()
    measurement_dashboard(absolute, indices); print('wrote measurement-dashboard.svg')
    S.save(os.path.join(here, 'configuration-ladder.svg'), config_ladder(absolute)); print('wrote configuration-ladder.svg')
    S.save(os.path.join(here, 'architecture.svg'), architecture_svg()); print('wrote architecture.svg')
