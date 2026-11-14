"""Look for affine functions of MATLAB's default stream in every column of every source-data workbook.

For each column of each sources/*.xlsx (the paper's 15 open-access source-data files; not committed)
and each run of 6 consecutive numeric cells with at least 8 stored digits, test whether the run equals
a + b * u[s:s+6] for some stream position s < 3000 (u = rand after rng('default'), i.e. seed 5489),
by correlation (> 0.99999) followed by a least-squares fit whose residual must stay below half a unit
of the last stored digit. Prints the hits per file; the three files of replay.py should hit, the
other twelve should not.  usage: python scan_sources.py   (needs openpyxl)
"""
import glob
import os
import sys
from pathlib import Path

import numpy as np
import openpyxl
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
W, NPOS = 6, 3000
u = np.random.RandomState(5489).random_sample(NPOS)
sw = sliding_window_view(u, W)
swc = sw - sw.mean(1, keepdims=True)
swc /= np.linalg.norm(swc, axis=1, keepdims=True)


def decimals(x):
    s = repr(float(x))
    return len(s.split(".")[1]) if "." in s and "e" not in s else 0


for f in sorted(glob.glob(str(HERE / "sources" / "*.xlsx"))):
    wb = openpyxl.load_workbook(f, data_only=True)
    hits, runs = [], 0
    for ws in wb:
        for col in ws.iter_cols():
            run = []
            groups = []
            for c in col:
                if isinstance(c.value, (int, float)) and not isinstance(c.value, bool):
                    run.append((c.row, float(c.value)))
                else:
                    groups.append(run)
                    run = []
            groups.append(run)
            for g in groups:
                for i in range(len(g) - W + 1):
                    w = np.array([x[1] for x in g[i:i + W]])
                    d = max(decimals(x) for x in w)
                    if d < 8 or np.ptp(w) == 0:
                        continue
                    runs += 1
                    wc = (w - w.mean()) / np.linalg.norm(w - w.mean())
                    for s in np.where(np.abs(swc @ wc) > 0.99999)[0]:
                        b, a = np.polyfit(sw[s], w, 1)
                        if np.abs(a + b * sw[s] - w).max() <= 0.5 * 10.0 ** -d * 1.01 + 1e-9:
                            hits.append(f"{ws.title}!{openpyxl.utils.get_column_letter(col[0].column)}{g[i][0]} (stream {s}, a={a:.6g}, b={b:.6g})")
    print(f"{os.path.basename(f)}: {runs} runs of {W} cells (>= 8 stored digits) tested, {len(hits)} hit(s)")
    if hits:
        print("    first hit:", hits[0])
