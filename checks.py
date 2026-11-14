"""Consistency checks on the published sheets that need no random-number generator.

Reads only the transcription CSV. Prints numbered observations; run `python checks.py`.
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROWS = list(csv.DictReader(open(HERE / (HERE.name + ".csv"), newline="", encoding="utf-8")))
FIG1, FIG2, FIG8 = "Fig 1", "Fig 2", "Fig 8"


def isnum(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def col(fig, measure, group, lo=0, hi=10**9):
    """Data cells (no row label, numeric) of one column, as {row: value}."""
    return {int(r["row"]): float(r["value"]) for r in ROWS
            if (r["figure"], r["measure"], r["group"]) == (fig, measure, group) and r["label"] == ""
            and isnum(r["value"]) and lo <= int(r["row"]) <= hi}


def summary(fig, measure, group, label):
    for r in ROWS:
        if (r["figure"], r["measure"], r["group"], r["label"]) == (fig, measure, group, label):
            return r["value"]
    return None


def sig4(x):
    return float(f"{x:.4g}")


def text_of(fig, measure, group, row):
    return next(r["value"] for r in ROWS if (r["figure"], r["measure"], r["group"], r["row"]) == (fig, measure, group, str(row)) and r["label"] == "")


print("1. Columns that are exact linear functions of each other (no generator involved)")
PAIRS = [
    ("Fig 1D syt7KO rows 2-16 vs Fig 2 WT fast EPSC τ rows 3-17", (FIG1, "D (% AR)", "syt7KO", 2, 16), (FIG2, "Fast EPSC τ, ms", "WT", 3, 17)),
    ("Fig 1D Doc2αKO rows 5-12 vs Fig 2 Doc2αKO slow EPSC τ rows 3-10", (FIG1, "D (% AR)", "Doc2αKO", 5, 12), (FIG2, "Slow EPSC τ, ms", "Doc2αKO", 3, 10)),
    ("Fig 1D WT rows 2-14 vs Fig 2 syt7KO fast EPSC τ rows 9-21", (FIG1, "D (% AR)", "WT", 2, 14), (FIG2, "Fast EPSC τ, ms", "syt7KO", 9, 21)),
]
for name, A, B in PAIRS:
    x = np.array(list(col(*A).values()))
    y = np.array(list(col(*B).values()))
    slope, icpt = np.polyfit(y, x, 1)
    res = np.abs(x - (icpt + slope * y)).max()
    print(f"   {name}: {len(x)} pairs, y = {icpt:.6g} + ({slope:.6g}) x, largest residual {res:.1e}, "
          f"correlation {np.corrcoef(x, y)[0, 1]:+.12f}")
# the control: unrelated columns of the same sheets
x = np.array(list(col(FIG1, "D (% AR)", "WT", 2, 16).values()))
y = np.array(list(col(FIG2, "Fast EPSC τ, ms", "WT", 3, 17).values()))
print(f"   control, Fig 1D WT vs Fig 2 WT fast EPSC τ (15 pairs): correlation {np.corrcoef(x, y)[0, 1]:+.3f}")

print("2. Sample sizes: cells per column against the n in the figure legends")
LEG = {  # n quoted in the legends of Fig 1C, Fig 2B and Fig 8A
    (FIG1, "D (% AR)"): {"WT": 15, "Doc2αKO": 17, "syt7KO": 15, "EGTA-AM": 18},
    (FIG2, None): {"WT": 18, "Doc2αKO": 15, "syt7KO": 19, "EGTA-AM": 20},
    (FIG8, "Slow EPSC charge, pC"): {"WT": 18, "Doc2αKO": 15, "syt7 / Doc2α DKO": 14, "EGTA-AM": 20},
}
MEAS2 = ["EPSC amplitude, nA", "Fast EPSC charge, pC", "Slow EPSC charge, pC", "Fast EPSC τ, ms", "Slow EPSC τ, ms"]
for g, n in LEG[(FIG1, "D (% AR)")].items():
    c = len(col(FIG1, "D (% AR)", g))
    print(f"   Fig 1D {g}: {c} cells, legend n = {n}")
for m in MEAS2:
    cells = {g: len(col(FIG2, m, g)) for g in LEG[(FIG2, None)]}
    diff = {g: f"{cells[g]} vs legend {n}" for g, n in LEG[(FIG2, None)].items() if cells[g] != n}
    print(f"   Fig 2 {m}: {cells}" + (f"  <- differs: {diff}" if diff else ""))
cells8 = {g: len(col(FIG8, "Slow EPSC charge, pC", g)) for g in LEG[(FIG8, "Slow EPSC charge, pC")]}
print(f"   Fig 8 slow EPSC charge: {cells8}; legend n: {LEG[(FIG8, 'Slow EPSC charge, pC')]}")

print("3. Summary rows of the sheets recomputed from the cells above them (4 significant digits as printed)")
tot = ok = 0
def check_stat(fig, measure, group, label, value, what):
    global tot, ok
    pub = summary(fig, measure, group, label)
    tot += 1
    good = pub is not None and abs(float(pub) - sig4(value)) <= 1e-12 * max(1, abs(float(pub)))
    ok += good
    if not good:
        print(f"   NOT MATCHING {fig} {measure} {group} {label}: sheet {pub}, recomputed {value:.6g} ({what})")
GROUPS = {FIG1: ["WT", "Doc2αKO", "syt7KO", "EGTA-AM"], FIG2: ["WT", "Doc2αKO", "syt7KO", "EGTA-AM"],
          FIG8: ["WT", "Doc2αKO", "syt7KO", "EGTA-AM", "syt7 / Doc2α DKO"]}
BLOCKS = [(FIG1, "D (% AR)")] + [(FIG2, m) for m in MEAS2] + [(FIG8, "Slow EPSC charge, pC"), (FIG8, "Total tonic charge, nC")]
PRISM = {"Minimum": lambda x: x.min(), "Maximum": lambda x: x.max(), "Median": np.median, "Mean": np.mean,
         "SEM": lambda x: x.std(ddof=1) / np.sqrt(len(x)),
         "25% Percentile": lambda x: np.percentile(x, 25, method="weibull"),
         "75% Percentile": lambda x: np.percentile(x, 75, method="weibull"),
         "Range": lambda x: x.max() - x.min()}
for fig, m in BLOCKS:
    for g in GROUPS[fig]:
        x = np.array(list(col(fig, m, g).values()))
        for lab, fn in PRISM.items():
            if summary(fig, m, g, lab) is not None:
                check_stat(fig, m, g, lab, fn(x), "all cells of the column")
print(f"   {ok} of {tot} printed summary values (Mean, SEM, Minimum, Maximum, Median, quartiles, Range) equal the value "
      f"recomputed from all cells of their column (Prism-style quartiles, (n+1)p)")

print("4. Dunnett's test (each group against WT), recomputed from the columns of the same sheet")
np_agree = np_total = 0
for fig, m in BLOCKS:
    gs = GROUPS[fig]
    data = {g: np.array(list(col(fig, m, g).values())) for g in gs}
    res = stats.dunnett(*[data[g] for g in gs[1:]], control=data["WT"])
    for g, p in zip(gs[1:], res.pvalue):
        pub = summary(fig, m, g, "Dunnett's test, P value") or summary(fig, m, g, "Dunnett's test P value")
        if pub is None:
            continue
        agree = (p < 1e-4) if pub.startswith("<") else (p >= 1e-4 and abs(float(pub) - p) < 2e-4)
        np_total += 1
        np_agree += agree
        print(f"   {fig} {m} {g}: sheet {pub}, recomputed {p:.4g}" + ("" if agree else "   <- differs"))
print(f"   {np_agree} of {np_total} printed p-values agree with the recomputation (within 2e-4, or '<0.0001' for p < 1e-4)")

print("5. Fig 8B repeats Fig 2's slow EPSC charge columns")
for g in ["WT", "Doc2αKO", "syt7KO", "EGTA-AM"]:
    a = col(FIG2, "Slow EPSC charge, pC", g)
    b = col(FIG8, "Slow EPSC charge, pC", g)
    print(f"   {g}: {len(a)} cells in Fig 2, {len(b)} in Fig 8, identical: {list(a.values()) == list(b.values())}")

print("6. Which rows the WT and syt7KO slow-EPSC-charge means use (Fig 2 sheet)")
for g, n in (("WT", 18), ("syt7KO", 19)):
    x = np.array(list(col(FIG2, "Slow EPSC charge, pC", g).values()))
    print(f"   {g}: sheet Mean {summary(FIG2, 'Slow EPSC charge, pC', g, 'Mean')}; mean of all {len(x)} cells {x.mean():.4f}; "
          f"mean of the first {n} cells {x[:n].mean():.4f}; SEM sheet {summary(FIG2, 'Slow EPSC charge, pC', g, 'SEM')}, "
          f"SEM of all {len(x)} {x.std(ddof=1) / np.sqrt(len(x)):.4f}")

print("7. Stored precision of the cells of each column")
print(f"   {'figure / measure / group':62s} {'cells':>5s} {'>=14 sig. digits':>17s} {'<=8 sig. digits':>16s} {'k/32768':>12s}")
def sig_digits(t):
    d = t.replace("-", "").replace(".", "").lstrip("0")
    return len(d.rstrip("0")) if d else 0
seen = []
for r in ROWS:
    k = (r["figure"], r["measure"], r["group"])
    if k not in seen and r["measure"].startswith(("D", "EPSC", "Fast", "Slow", "Total")):
        seen.append(k)
for k in seen:
    t = [r["value"] for r in ROWS if (r["figure"], r["measure"], r["group"]) == k and r["label"] == "" and isnum(r["value"])]
    hi = sum(sig_digits(x) >= 14 for x in t)
    lo = sum(sig_digits(x) <= 8 for x in t)
    dy = sum(abs(float(x) * 32768 - round(float(x) * 32768)) < 1e-6 for x in t)
    print(f"   {' / '.join(k):62s} {len(t):5d} {hi:17d} {lo:16d} {dy:12d}")

print("8. Data cells of the three sheets by status (needs compare.csv and offsets.csv from replay.py and offsets.py)")
try:
    rep = {(r["figure"], r["cell"]) for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
    offs = {(r["figure"], r["cell"]): r["kind"] for r in csv.DictReader(open(HERE / "offsets.csv", encoding="utf-8"))}
except FileNotFoundError:
    rep, offs = None, None
if rep is not None:
    tally = {}
    for r in ROWS:
        if r["label"] != "" or not isnum(r["value"]) or not r["measure"].startswith(("D (", "EPSC", "Fast", "Slow", "Total")):
            continue
        k = (r["figure"], r["cell"])
        st = ("reproduced" if k in rep else "generated + round offset" if offs.get(k) in ("exact", "round offset")
              else "generated + other offset" if k in offs else "not matched")
        tally.setdefault(r["figure"], {}).setdefault(st, 0)
        tally[r["figure"]][st] += 1
    for fig, t in tally.items():
        print(f"   {fig}: {sum(t.values())} data cells: " + ", ".join(f"{v} {k}" for k, v in t.items()))
    print(f"   all: {sum(sum(t.values()) for t in tally.values())} data cells, "
          + ", ".join(f"{sum(t.get(s, 0) for t in tally.values())} {s}" for s in
                      ["reproduced", "generated + round offset", "generated + other offset", "not matched"]))

print("9. Significant digits stored in the cells that replay.py reproduces (needs compare.csv)")
try:
    from collections import Counter
    sd = Counter(sig_digits(r["published"]) for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    print("   " + ", ".join(f"{n} cells with {d} digits" for d, n in sorted(sd.items())))
except FileNotFoundError:
    print("   compare.csv not found; run replay.py first")
