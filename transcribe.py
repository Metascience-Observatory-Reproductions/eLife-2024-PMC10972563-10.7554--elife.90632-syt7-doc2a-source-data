"""Transcribe the three source-data spreadsheets of the paper into one long-format CSV.

Reads sources/elife-90632-fig{1,2,8}-data1.xlsx (the paper's own open-access supplementary
files, downloaded from eLife / the PMC Open Access bucket; they are not redistributed here) and
writes eLife-2024-PMC10972563-10.7554--elife.90632-syt7-doc2a-source-data.csv with the columns
    figure, cell, measure, group, row, label, value
`cell` is the spreadsheet cell (sheet "Sheet1"), `measure` and `group` are the paper's own column
headers, `row` the spreadsheet row, `label` the row label of summary rows (Mean, SEM, ...) and
`value` the cell exactly as stored (floats as repr(), text as is).
"""
import csv
import sys
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter as L

HERE = Path(__file__).resolve().parent
OUT = HERE / (HERE.name + ".csv")

# per sheet: (figure label, header rows, data rows, label column, panel names for columns)
SHEETS = {
    "elife-90632-fig1-data1.xlsx": dict(fig="Fig 1", measure_row=None, group_row=1, label_col="I"),
    "elife-90632-fig2-data1.xlsx": dict(fig="Fig 2", measure_row=1, group_row=2, label_col="B"),
    "elife-90632-fig8-data1.xlsx": dict(fig="Fig 8", measure_row=1, group_row=2, label_col=None),
}


def fmt(v):
    return repr(float(v)) if isinstance(v, float) else str(v)


def main():
    rows = []
    for fn, cfg in SHEETS.items():
        ws = openpyxl.load_workbook(HERE / "sources" / fn).active
        # measure of a column = the nearest non-empty header in the measure row at or to its left
        measure = {}
        last = ""
        for c in range(1, ws.max_column + 1):
            if cfg["measure_row"]:
                h = ws.cell(cfg["measure_row"], c).value
                if h is not None:
                    last = str(h)
            measure[c] = last
        for row in ws.iter_rows():
            for cell in row:
                v = cell.value
                if v is None:
                    continue
                r, c = cell.row, cell.column
                col = L(c)
                if fn.startswith("elife-90632-fig1"):
                    if r == 1:
                        continue                      # header row (group names, panel letters)
                    if col in "JKLM":
                        m, g = "D (% AR)", ws.cell(1, c).value
                    elif col in "BCDEF":
                        m, g = "C (No. of boutons)", ws.cell(2, c).value
                        if r == 2:
                            continue
                    else:
                        m, g = "", ""
                elif r <= cfg["group_row"]:
                    continue
                else:
                    m, g = measure[c], ws.cell(cfg["group_row"], c).value
                # row label: summary rows (Mean, SEM, ...) carry a text label in a label column; the
                # Fig 1C table is labelled by its bin in column B
                if fn.startswith("elife-90632-fig1"):
                    lc = "B" if col in "BCDEF" else "I"
                elif fn.startswith("elife-90632-fig8"):
                    lc = "B" if c <= 7 else "J"
                else:
                    lc = cfg["label_col"]
                label = ws[f"{lc}{r}"].value if lc and isinstance(ws[f"{lc}{r}"].value, str) else ""
                if col == lc and label:
                    continue                          # the label cell itself
                rows.append((cfg["fig"], f"{col}{r}", m or "", g if g is not None else "", r, label, fmt(v)))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure", "cell", "measure", "group", "row", "label", "value"])
        w.writerows(rows)
    print(f"{len(rows)} cells written to {OUT.name}")


if __name__ == "__main__":
    sys.exit(main())
