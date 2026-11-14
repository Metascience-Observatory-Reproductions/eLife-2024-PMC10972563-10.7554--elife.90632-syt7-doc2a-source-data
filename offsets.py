"""Cells that equal a generated value plus a round offset (NOT counted as reproduced).

In several columns, the cells that replay.py reproduces sit next to cells that equal
`a + b * u[pos]` + a whole number (or a multiple of 0.1): same stream positions, same b, but
the published value is shifted by a round amount. This script lists every cell of those columns
(also the ones replay.py reproduces, with offset 0) and writes offsets.csv:
    block, cell, published, generated (the exact a + b*u), offset = published - generated
`kind` is "exact" (offset within the stored precision of 0), "round offset" (a multiple of `grid`
to 1e-8) or "other". Nothing here changes replay.py's result: a near-miss is not a reproduction.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / (HERE.name + ".csv")

# id, figure, measure, group, rows, row0, start, a, b, grid of the offsets
COLUMNS = [
    ("F1-Doc2a-2", "Fig 1", "D (% AR)", "Doc2αKO", "13-17", 13, 71, 12, 3, 1),
    ("F1-EGTA",    "Fig 1", "D (% AR)", "EGTA-AM", "2-16", 2, 41, 8, 7, 1),
    ("F1-EGTA-b",  "Fig 1", "D (% AR)", "EGTA-AM", "17-19", 17, 38, 0, 5, 1),
    ("F2-amp-EGTA", "Fig 2", "EPSC amplitude, nA", "EGTA-AM", "3-22", 3, 125, 0.6, 0.4, 0.01),
    ("F2-fq-EGTA", "Fig 2", "Fast EPSC charge, pC", "EGTA-AM", "3-22", 3, 145, 9, 8, 1),
    ("F2-ft-EGTA", "Fig 2", "Fast EPSC τ, ms", "EGTA-AM", "3-22", 3, 147, 8.5, 3.5, 1),
    ("F2-st-syt7", "Fig 2", "Slow EPSC τ, ms", "syt7KO", "3-21", 3, 108, 180, 20, 10),
    ("F2-st-EGTA", "Fig 2", "Slow EPSC τ, ms", "EGTA-AM", "3-22", 3, 127, 185, 25, 5),
    ("F8-sq-DKO",  "Fig 8", "Slow EPSC charge, pC", "syt7 / Doc2α DKO", "4-16", 4, 70, 1.5, 2.6, 0.1),
    ("F8-sq-DKO-b", "Fig 8", "Slow EPSC charge, pC", "syt7 / Doc2α DKO", "3", 3, 67, 1.5, 2.6, 0.1),
    ("F8-tc-EGTA", "Fig 8", "Total tonic charge, nC", "EGTA-AM", "14-17", 14, 29, 0.1, 4.1, 0.1),
]


def rows_of(spec):
    out = []
    for part in spec.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    return out


def main():
    u = np.random.RandomState(5489).random_sample(3100)
    pub = {}
    with open(DATA, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["label"] == "":
                pub[(r["figure"], r["measure"], r["group"], int(r["row"]))] = (r["cell"], r["value"])
    out = []
    print(f"{'block':12s} {'cells':>5s} {'exact':>5s} {'round offset':>12s} {'other':>5s}  offsets (published - generated) of the non-exact cells")
    for bid, fig, measure, group, rows, row0, start, a, b, grid in COLUMNS:
        kinds = []
        shifts = []
        for row in rows_of(rows):
            key = (fig, measure, group, row)
            if key not in pub:
                continue
            cell, text = pub[key]
            p = float(text)
            g = float(a + b * u[start + row - row0])
            d = p - g
            dec = len(text.split(".")[1]) if "." in text else 0
            if abs(d) <= 0.5 * 10.0 ** -dec + 4e-15 * max(1.0, abs(p)):
                kind = "exact"
            elif abs(d / grid - round(d / grid)) < 1e-8 / grid:
                kind = "round offset"
                shifts.append(f"{cell}:{d:+.4g}")
            else:
                kind = "other"
                shifts.append(f"{cell}:{d:+.4g}?")
            kinds.append(kind)
            out.append({"block": bid, "figure": fig, "cell": cell, "measure": measure, "group": group, "row": row,
                        "published": text, "generated": repr(g), "offset": f"{d:.6g}", "kind": kind})
        print(f"{bid:12s} {len(kinds):5d} {kinds.count('exact'):5d} {kinds.count('round offset'):12d} {kinds.count('other'):5d}  "
              + " ".join(shifts))
    with open(HERE / "offsets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
