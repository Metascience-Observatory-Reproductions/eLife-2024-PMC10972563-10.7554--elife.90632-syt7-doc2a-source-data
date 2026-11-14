"""Regenerate values of the published source-data sheets from MATLAB's default random stream.

Plain NumPy (no rngdetect): RandomState(5489).random_sample() is MATLAB's rng('default') / rand.
Every block below is `published = a + b * u[pos]`, with u the stream and `pos` counted from 0;
the row `row0` of the block takes u[start], the next row u[start + 1], and so on. The published
values are read from the transcription CSV. `compare.csv` gets one line per cell (published,
generated = the exact float, diff = published - generated). The script exits non-zero unless every
cell listed in BLOCKS equals the generated value at the precision printed in the sheet (within half
a unit of the last stored digit).

Cells of the same columns that differ from `a + b * u` by a round offset are NOT listed here; they
are analysed in checks.py.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / (HERE.name + ".csv")
SEED = 5489
N_DRAWS = 3100          # the highest position used is 3047

# id, figure, measure, group, rows, row0, start, a, b
BLOCKS = [
    # --- Fig 1D, % AR per field of view
    ("F1-WT",      "Fig 1", "D (% AR)", "WT",       "2-16",       2,   95,   40,  -10),
    ("F1-syt7KO",  "Fig 1", "D (% AR)", "syt7KO",   "2-16",       2,    5,   43,  -14),
    ("F1-Doc2a-1", "Fig 1", "D (% AR)", "Doc2αKO",  "2-12",       2,   56,   13,    6),
    ("F1-Doc2a-2", "Fig 1", "D (% AR)", "Doc2αKO",  "13-16",     13,   71,   12,    3),
    ("F1-EGTA",    "Fig 1", "D (% AR)", "EGTA-AM",  "2-5,7-16",   2,   41,    8,    7),
    # --- Fig 2, EPSC amplitude
    ("F2-amp-EGTA", "Fig 2", "EPSC amplitude, nA", "EGTA-AM", "3-10,12-22", 3, 125, 0.6, 0.4),
    # --- Fig 2, fast EPSC charge
    ("F2-fq-syt7",  "Fig 2", "Fast EPSC charge, pC", "syt7KO",  "3-21", 3, 225, 10.1, 9.9),
    ("F2-fq-EGTA",  "Fig 2", "Fast EPSC charge, pC", "EGTA-AM", "4,7,8,10-13,15,17-19,21", 3, 145, 9, 8),
    # --- Fig 2, slow EPSC charge (Fig 8B repeats the first four groups)
    ("F2-sq-WT",    "Fig 2", "Slow EPSC charge, pC", "WT",      "3-22", 3, 245, 3.5, 5.6),
    ("F2-sq-syt7",  "Fig 2", "Slow EPSC charge, pC", "syt7KO",  "3-22", 3, 335, 3.5, 4.5),
    ("F2-sq-EGTA",  "Fig 2", "Slow EPSC charge, pC", "EGTA-AM", "3-22", 3, 315, 1,   1.7),
    # --- Fig 2, fast EPSC tau
    ("F2-ft-WT",    "Fig 2", "Fast EPSC τ, ms", "WT",      "3-20", 3,  5,  8,   7),
    ("F2-ft-Doc2a", "Fig 2", "Fast EPSC τ, ms", "Doc2αKO", "3-17", 3, 74,  7,   7),
    ("F2-ft-syt7",  "Fig 2", "Fast EPSC τ, ms", "syt7KO",  "3-21", 3, 89,  8.5, 6.2),
    # --- Fig 2, slow EPSC tau
    ("F2-st-WT",    "Fig 2", "Slow EPSC τ, ms", "WT",      "3-20", 3,  23, 170, 27),
    ("F2-st-Doc2a", "Fig 2", "Slow EPSC τ, ms", "Doc2αKO", "3-17", 3,  59, 175, 25),
    ("F2-st-syt7",  "Fig 2", "Slow EPSC τ, ms", "syt7KO",  "3-7,13-21", 3, 108, 180, 20),
    ("F2-st-EGTA",  "Fig 2", "Slow EPSC τ, ms", "EGTA-AM", "3-5,8,9,14-16,18,20,22", 3, 127, 185, 25),
    # --- Fig 8B, slow EPSC charge (same cells as Fig 2 for four groups; the DKO column is new)
    ("F8-sq-WT",    "Fig 8", "Slow EPSC charge, pC", "WT",      "3-22", 3, 245, 3.5, 5.6),
    ("F8-sq-syt7",  "Fig 8", "Slow EPSC charge, pC", "syt7KO",  "3-22", 3, 335, 3.5, 4.5),
    ("F8-sq-EGTA",  "Fig 8", "Slow EPSC charge, pC", "EGTA-AM", "3-22", 3, 315, 1,   1.7),
    ("F8-sq-DKO",   "Fig 8", "Slow EPSC charge, pC", "syt7 / Doc2α DKO", "5,8-10,12-14,16", 5, 71, 1.5, 2.6),
    ("F8-sq-DKO-b", "Fig 8", "Slow EPSC charge, pC", "syt7 / Doc2α DKO", "3", 3, 67, 1.5, 2.6),
    # --- Fig 8D, total tonic charge
    ("F8-tc-EGTA",  "Fig 8", "Total tonic charge, nC", "EGTA-AM", "14,15,17", 14, 29, 0.1, 4.1),
    ("F8-tc-DKO",   "Fig 8", "Total tonic charge, nC", "syt7 / Doc2α DKO", "9-12", 9, 3044, 0.1, 4.1),
]


def rows_of(spec):
    out = []
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    return out


def decimals(text):
    return len(text.split(".")[1]) if "." in text and "e" not in text.lower() else 0


def main():
    u = np.random.RandomState(SEED).random_sample(N_DRAWS)       # MATLAB: rng('default'); u = rand(3100,1)
    pub = {}
    with open(DATA, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["label"] == "":
                pub[(r["figure"], r["measure"], r["group"], int(r["row"]))] = (r["cell"], r["value"])
    out, n_ok, n = [], 0, 0
    for bid, fig, measure, group, rows, row0, start, a, b in BLOCKS:
        k = 0
        rr = rows_of(rows)
        for row in rr:
            cell, text = pub[(fig, measure, group, row)]
            p = float(text)
            g = float(a + b * u[start + row - row0])
            d = p - g
            tol = 0.5 * 10.0 ** (-decimals(text)) + 4e-15 * max(1.0, abs(p))   # half the last stored digit + float slack
            k += abs(d) <= tol
            out.append({"block": bid, "figure": fig, "cell": cell, "measure": measure, "group": group, "row": row,
                        "published": text, "generated": repr(g), "diff": "0" if d == 0 else f"{d:.2e}"})
        n_ok += k
        n += len(rr)
        print(f"{bid}: {k} of {len(rr)} cells reproduced")
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"\n{n_ok} of {n} cells reproduced.")
    return 0 if n_ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
