# Reproducing data in "Synaptotagmin 7 docks synaptic vesicles to support facilitation and Doc2α-triggered asynchronous release" with a random number generator

**Summary**

- 355 of the 593 data cells in the source-data spreadsheets of Figures 1, 2 and 8 equal `a + b·u` to all stored digits (13–15 significant digits), where `u` are consecutive draws of MATLAB's default random stream (`rng('default')`, Mersenne Twister, seed 5489) and `a`, `b` are round numbers such as `170 + 27·u`. 60 of the 355 are Figure 8B cells that repeat Figure 2.
- The paper presents these sheets as the data behind the figures: "All data, summary statistics, and p-values are listed in Figure 2—source data 1." It does not say that any of the values were simulated.
- 53 more cells equal the same draws plus a whole-number (or multiple of 0.1) offset. 184 cells match no generator tested. These are not counted as reproduced.
- The sheets' own means, SEMs and quartiles (92 of 92) recompute from these columns. Some generated columns are exact linear functions of one another (Figure 1D syt7KO = 59 − 2 × Figure 2 WT fast EPSC τ), because they use the same draws.

## Paper

Zhenyong Wu, Grant F Kusick, Manon MM Berns, Sumana Raychaudhuri, Kie Itoh, Alexander M Walter, Edwin R Chapman, Shigeki Watanabe. "Synaptotagmin 7 docks synaptic vesicles to support facilitation and Doc2α-triggered asynchronous release". eLife 12:RP90632 (2024). DOI: [10.7554/eLife.90632](https://doi.org/10.7554/eLife.90632). Europe PMC: [PMC10972563](https://europepmc.org/article/PMC/PMC10972563).

## Dataset

Three supplementary spreadsheets, each one sheet (`Sheet1`), transcribed in `eLife-2024-PMC10972563-10.7554--elife.90632-syt7-doc2a-source-data.csv`:

- **Figure 1—source data 1**: `% AR` per field of view for WT, Doc2αKO, syt7KO and EGTA-AM (65 cells), the bouton counts of Figure 1C, and summary rows.
- **Figure 2—source data 1**: EPSC amplitude, fast and slow EPSC charge, fast and slow EPSC τ for the same four groups (363 cells).
- **Figure 8—source data 1**: slow EPSC charge including the syt7 / Doc2α DKO group, and total tonic charge (165 cells).

What the paper says they are (Results): "syt7 KOs showed no phenotype – the amplitude and kinetics of EPSCs were nearly identical to those of WT (Figure 2B–D)". Figure 1 legend: "All data, summary statistics, test statistics, and p-values are listed in Figure 1—source data 1." Figure 8 legend: "Data from all conditions except Doc2α/syt7 DKO are the same as shown in Figures 2 and 4". Data availability: "All data generated during this study are included in the manuscript and supporting files; full data tables underlying all figures are in the source data."

The article describes simulation only for the mathematical model of Figure 7 ("All code for the mathematical model is available in Figure 7—source code 1."); the XML has no mention of synthetic, hypothetical or seeded values for the Figure 1, 2 or 8 data.

## Finding

```matlab
rng('default');                 % Mersenne Twister, seed 5489
u = rand(3100, 1);              % every column below reads a run of this one stream
fig1_WT      = 40  - 10  * u(96:110);
fig1_syt7KO  = 43  - 14  * u(6:20);
fig2_slowQ_WT = 3.5 + 5.6 * u(246:265);
fig2_slowT_WT = 170 + 27  * u(24:41);
```

- Each column is uniform on `[a, a+b)` with its own `a`, `b` and stream position (table below). Blocks overlap (Figure 1D syt7KO and Figure 2 WT fast τ use the same 15 draws), so one uninterrupted program does not account for them.
- 355 cells reproduce at the printed precision (`diff` in `compare.csv`).
- Derived columns: none found among the generated cells. The sheets' summary rows (mean, SEM, ...) use the full-precision cells (`checks.py`, observation 3).
- Run `python replay.py`; the last line is `355 of 355 cells reproduced.` With Octave, `octave --no-gui --quiet replay.m` ends `355 of 355 cells reproduced in MATLAB/Octave.`

| sheet column | sheet rows | stream positions | `a + b·u` |
|---|---|---|---|
| Fig 1D WT | 2–16 | 95–109 | 40 − 10u |
| Fig 1D syt7KO | 2–16 | 5–19 | 43 − 14u |
| Fig 1D Doc2αKO | 2–12; 13–16 | 56–66; 71–74 | 13 + 6u; 12 + 3u |
| Fig 1D EGTA-AM | 2–5, 7–16 | 41–44, 46–55 | 8 + 7u |
| Fig 2 amplitude EGTA-AM | 3–10, 12–22 | 125–132, 134–144 | 0.6 + 0.4u |
| Fig 2 fast charge syt7KO | 3–21 | 225–243 | 10.1 + 9.9u |
| Fig 2 fast charge EGTA-AM | 12 of 20 cells | 145–164 | 9 + 8u |
| Fig 2 (and 8B) slow charge WT / syt7KO / EGTA-AM | 3–22 | 245–264 / 335–354 / 315–334 | 3.5 + 5.6u / 3.5 + 4.5u / 1 + 1.7u |
| Fig 2 fast τ WT / Doc2αKO / syt7KO | 3–20 / 3–17 / 3–21 | 5–22 / 74–88 / 89–107 | 8 + 7u / 7 + 7u / 8.5 + 6.2u |
| Fig 2 slow τ WT / Doc2αKO | 3–20 / 3–17 | 23–40 / 59–73 | 170 + 27u / 175 + 25u |
| Fig 2 slow τ syt7KO | 3–7, 13–21 | 108–112, 118–126 | 180 + 20u |
| Fig 2 slow τ EGTA-AM | 11 of 20 cells | 127–146 | 185 + 25u |
| Fig 8B slow charge DKO | 9 of 14 cells | 67; 71–82 | 1.5 + 2.6u |
| Fig 8D tonic charge EGTA-AM | N14, N15, N17 | 29–32 | 0.1 + 4.1u |
| Fig 8D tonic charge DKO | O9–O12 | 3044–3047 | 0.1 + 4.1u |

## Published vs generated values

Built from `compare.csv`; generated values are rounded to the printed digits. Figure 1D (% AR):

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">WT</th><th colspan="2">Doc2αKO</th><th colspan="2">syt7KO</th><th colspan="2">EGTA-AM</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>38.7009379152627</td><td>38.7009379152627</td><td>18.7584637510965</td><td>18.7584637510965</td><td>41.6344343300083</td><td>41.6344343300083</td><td>10.6709091996511</td><td>10.6709091996511</td></tr>
<tr><td>3</td><td>34.3117633912781</td><td>34.3117633912781</td><td>15.0423143599968</td><td>15.0423143599968</td><td>39.1010249358613</td><td>39.1010249358613</td><td>13.358617517043</td><td>13.358617517043</td></tr>
<tr><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>
<tr><td>16</td><td>32.5184840717629</td><td>32.5184840717629</td><td>14.7877908695617</td><td>14.7877908695617</td><td>29.5671060304994</td><td>29.5671060304994</td><td>11.488548363875</td><td>11.488548363875</td></tr>
</table>

Figure 2, slow EPSC charge, pC (repeated in Figure 8B):

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">WT</th><th colspan="2">syt7KO</th><th colspan="2">EGTA-AM</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>7.58985283199054</td><td>7.58985283199054</td><td>3.97797355217899</td><td>3.97797355217899</td><td>1.77145610483576</td><td>1.77145610483576</td></tr>
<tr><td>4</td><td>6.23621025330004</td><td>6.23621025330004</td><td>5.17584383024992</td><td>5.17584383024992</td><td>1.73506555643189</td><td>1.73506555643188</td></tr>
<tr><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>
<tr><td>22</td><td>4.05278876047122</td><td>4.05278876047122</td><td>6.64147484081139</td><td>6.64147484081139</td><td>1.28418629685492</td><td>1.28418629685492</td></tr>
</table>

## Supporting observations

Run `python checks.py` and `python offsets.py`; observation 6 is item 9 of `checks.py`.

1. **Same draws, different columns.** Three pairs of columns are exact linear functions of each other with residuals below 2e-13: Fig 1D syt7KO (rows 2–16) = 59 − 2 × Fig 2 WT fast τ (rows 3–17); Fig 1D Doc2αKO rows 5–12 = −29 + 0.24 × Fig 2 Doc2αKO slow τ rows 3–10; Fig 1D WT rows 2–14 = 53.7097 − 1.6129 × Fig 2 syt7KO fast τ rows 9–21.
2. **Sample sizes.** Fig 1D columns hold 15, 17, 15, 18 cells, as in the Figure 1 legend. In Figure 2 the slow-EPSC-charge columns hold 20 cells for WT and syt7KO; the legend gives n = 18 and 19, and every other WT and syt7KO column has 18 and 19.
3. **Summary rows.** All 92 printed Mean, SEM, Minimum, Maximum, Median, quartile and Range values equal the recomputation from all cells of their column. The slow-charge WT mean is 6.588 with 20 cells (6.5885) and would be 6.6532 with 18.
4. **Dunnett's test.** 24 of 26 printed p-values agree with the recomputation. Fig 8B syt7KO prints 0.4288 (legend: 0.43) where the same columns give 0.152, the value printed in Figure 2; Fig 8D Doc2αKO prints 0.0002 where the recomputation gives about 1e-11.
5. **Round offsets** (`offsets.py`, `offsets.csv`). In the columns above, other cells equal `a + b·u` at the same positions plus a round number: Fig 2 slow τ syt7KO Y8–Y12 each −20; Fig 1D EGTA-AM M6 +4, Doc2αKO K17 +6; Fig 2 amplitude EGTA-AM F11 +0.27; slow τ EGTA-AM Z6, Z7, Z10–Z13, Z17, Z19, Z21 = −20, −10, −10, −20, −50, −30, −10, +10, +10; fast charge EGTA-AM 8 cells of +1 to +8; DKO G4, G6, G7, G11 and tonic N16 (−1 to +0.1). Fig 2 fast τ EGTA-AM (U3–U22) is `3.5·u + 8.5` plus a whole number in all 20 cells (−5 to +4), and Fig 1D M17–M19 are `5·u + 10`, `+ 17`, `+ 14` at positions 38–40. These 53 cells are near-misses and are not claimed.
6. **Stored precision.** The 355 reproduced cells store 13–15 significant digits (320 store 15). Other columns of the same sheets store at most 8 (Fig 2 fast charge WT and Doc2αKO, slow charge Doc2αKO, amplitude syt7KO; Fig 8D WT) or, for amplitude WT and Doc2αKO, short terminating decimals such as 0.92987060546875 = 30470/32768.
7. **Other source data.** `scan_sources.py` (output in `screen/scan_sources.txt`) finds no run of 6 cells equal to an affine function of 3000 stream positions in the other 12 source-data files. `rngdetect screen` (CPU, without `--deep`) of 12 columns that `replay.py` does not fully reproduce (`screen/inputs_out/`) returned no hit.

## Not explained

- 184 data cells match nothing: Fig 2 amplitude WT, Doc2αKO, syt7KO (52), fast charge WT and Doc2αKO (33), slow charge Doc2αKO (15); Fig 8D WT, Doc2αKO, syt7KO and most of EGTA-AM and DKO (68, rows other than N14–N17, O9–O12); Fig 8B Doc2αKO (15); Fig 1D K18 (20.196414232158). Fig 8B G15 is 2.209 away from a grid value.
- Why the offsets are round, and which cells carry them.
- Why block starts are irregular and overlap, and one sits near position 3044.
- Fig 8B syt7KO and Fig 8D Doc2αKO p-values (observation 4).

## Open checks

- The authors' raw recordings, any earlier version of these sheets, and the plotted points of the figures were not compared; no preprint was downloaded.

## Technical notes

Positions are 0-based draws of `RandomState(5489).random_sample()`, identical to MATLAB's `rand` after `rng('default')`; Octave reproduces it by loading `mt19937_seed5489_state.txt`. Tolerance is half a unit of the last stored digit plus 4e-15 × max(1, |value|).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-10).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | elife-90632-fig1-data1.xlsx [Sheet1], column 'WT' | `np.random.seed(5489)`, then `40 + -10 * np.random.random_sample(110)` | `rng('default')`, then `40 + -10 * rand(110, 1)` | 95–109 | 15 of 15 |
| F1B2 | elife-90632-fig1-data1.xlsx [Sheet1], column 'syt7KO' | `np.random.seed(5489)`, then `43 + -14 * np.random.random_sample(20)` | `rng('default')`, then `43 + -14 * rand(20, 1)` | 5–19 | 15 of 15 |
| F1B3 | elife-90632-fig1-data1.xlsx [Sheet1], column 'Doc2αKO' | `np.random.seed(5489)`, then `13 + 6 * np.random.random_sample(67)` | `rng('default')`, then `13 + 6 * rand(67, 1)` | 56–66 | 11 of 11 |
| F1B4 | elife-90632-fig1-data1.xlsx [Sheet1], column 'EGTA-AM' | `np.random.seed(5489)`, then `8 + 7 * np.random.random_sample(56)` | `rng('default')`, then `8 + 7 * rand(56, 1)` | 46–55 | 10 of 10 |
| F2B1 | elife-90632-fig2-data1.xlsx [Sheet1], column 'Slow EPSC charge, pC' | `np.random.seed(5489)`, then `3.5 + 5.6 * np.random.random_sample(265)` | `rng('default')`, then `3.5 + 5.6 * rand(265, 1)` | 245–264 | 20 of 20 |
| F2B2 | elife-90632-fig2-data1.xlsx [Sheet1], column 'syt7KO' | `np.random.seed(5489)`, then `3.5 + 4.5 * np.random.random_sample(355)` | `rng('default')`, then `3.5 + 4.5 * rand(355, 1)` | 335–354 | 20 of 20 |
| F2B3 | elife-90632-fig2-data1.xlsx [Sheet1], column 'EGTA-AM' | `np.random.seed(5489)`, then `1 + 1.7 * np.random.random_sample(335)` | `rng('default')`, then `1 + 1.7 * rand(335, 1)` | 315–334 | 20 of 20 |
| F2B4 | elife-90632-fig2-data1.xlsx [Sheet1], column 'EGTA-AM' | `np.random.seed(5489)`, then `0.6 + 0.4 * np.random.random_sample(145)` | `rng('default')`, then `0.6 + 0.4 * rand(145, 1)` | 125–144 | 19 of 19 |
| F2B5 | elife-90632-fig2-data1.xlsx [Sheet1], column 'syt7KO' | `np.random.seed(5489)`, then `10.1 + 9.9 * np.random.random_sample(244)` | `rng('default')`, then `10.1 + 9.9 * rand(244, 1)` | 225–243 | 19 of 19 |
| F2B6 | elife-90632-fig2-data1.xlsx [Sheet1], column 'syt7KO' | `np.random.seed(5489)`, then `8.5 + 6.2 * np.random.random_sample(108)` | `rng('default')`, then `8.5 + 6.2 * rand(108, 1)` | 89–107 | 19 of 19 |
| F2B7 | elife-90632-fig2-data1.xlsx [Sheet1], column 'Fast EPSC τ, ms' | `np.random.seed(5489)`, then `8 + 7 * np.random.random_sample(23)` | `rng('default')`, then `8 + 7 * rand(23, 1)` | 5–22 | 18 of 18 |
| F2B8 | elife-90632-fig2-data1.xlsx [Sheet1], column 'Slow EPSC τ, ms' | `np.random.seed(5489)`, then `170 + 27 * np.random.random_sample(41)` | `rng('default')`, then `170 + 27 * rand(41, 1)` | 23–40 | 18 of 18 |
| F2B9 | elife-90632-fig2-data1.xlsx [Sheet1], column 'Doc2αKO' | `np.random.seed(5489)`, then `7 + 7 * np.random.random_sample(89)` | `rng('default')`, then `7 + 7 * rand(89, 1)` | 74–88 | 15 of 15 |
| F2B10 | elife-90632-fig2-data1.xlsx [Sheet1], column 'Doc2αKO' | `np.random.seed(5489)`, then `175 + 25 * np.random.random_sample(74)` | `rng('default')`, then `175 + 25 * rand(74, 1)` | 59–73 | 15 of 15 |
| F3B1 | elife-90632-fig8-data1.xlsx [Sheet1], column 'Slow EPSC charge, pC' | `np.random.seed(5489)`, then `3.5 + 5.6 * np.random.random_sample(265)` | `rng('default')`, then `3.5 + 5.6 * rand(265, 1)` | 245–264 | 20 of 20 |
| F3B2 | elife-90632-fig8-data1.xlsx [Sheet1], column 'syt7KO' | `np.random.seed(5489)`, then `3.5 + 4.5 * np.random.random_sample(355)` | `rng('default')`, then `3.5 + 4.5 * rand(355, 1)` | 335–354 | 20 of 20 |
| F3B3 | elife-90632-fig8-data1.xlsx [Sheet1], column 'EGTA-AM' | `np.random.seed(5489)`, then `1 + 1.7 * np.random.random_sample(335)` | `rng('default')`, then `1 + 1.7 * rand(335, 1)` | 315–334 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `eLife-2024-PMC10972563-10.7554--elife.90632-syt7-doc2a-source-data.csv` | the three sheets, transcribed (`transcribe.py`, needs `openpyxl` and `sources/`) |
| `replay.py`, `replay.m`, `mt19937_seed5489_state.txt` | the recipe in NumPy and MATLAB/Octave |
| `compare.csv` | published, generated, diff for every reproduced cell |
| `offsets.py`, `offsets.csv` | cells that equal a generated value plus a round offset |
| `checks.py` | recomputed summaries, sample sizes, column relations, precision |
| `scan_sources.py`, `screen/` | search of all 15 source-data files; `rngdetect screen` output |
| `sources/` | downloaded source-data workbooks (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python offsets.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (funding-statement). "The funders had no role in study design, data collection and interpretation, or the decision to submit the work for publication."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
