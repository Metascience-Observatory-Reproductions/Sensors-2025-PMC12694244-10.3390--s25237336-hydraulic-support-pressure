# Reproducing data in "Abnormal Pressure Event Recognition and Dynamic Prediction Method for Fully Mechanized Mining Working Face Based on GRU-AM" with a random number generator

**Summary**

- All 10 cells of the column "Pressing Aver." in Table 3 (rows for Bracket ID 1-10) equal, at the three decimals printed, the first ten values of `np.random.seed(42); np.random.uniform(40, 50, 10)`.
- The same values come from the MATLAB recipe `rng(42); 40 + 10 * rand(10, 1)` (checked in GNU Octave).
- Table 3 is captioned "Working face mine pressure monitoring core indicator data table (2 July 2025)" and the text calls it the model's input parameters. The paper does not say these values were simulated or randomly generated.
- The other nine columns of Table 3 were screened as well and did not match any generator, nor did two derived columns built from "Pressing Aver.".
- A chance match of ten three-decimal values to a fixed generator is of the order of 1e-40 (about 5e-32 after allowing for every generator, seed and position searched); see `checks.py`, item 4.

## Paper

Kai Qin, Longyong Shu, Zhidang Chen, Yan Zhao, Yunpeng Li. "Abnormal Pressure Event Recognition and Dynamic Prediction Method for Fully Mechanized Mining Working Face Based on GRU-AM". *Sensors* 2025, 25(23), 7336.
DOI: [10.3390/s25237336](https://doi.org/10.3390/s25237336). Europe PMC: [PMC12694244](https://europepmc.org/article/PMC/PMC12694244).

## Table

Table 3 has ten rows (Bracket ID 1-10) and ten columns: Bracket ID, Time, Bracket Resistance, Resistance Increase Rate, Time-Weighted Average Resistance Value, Working Face Advancement, Pressing Aver., Non-Pressing Aver., Number of Cuts, End-of-Cycle Resistance. It is transcribed in `table3_core_indicators.csv` with the paper's column names.

What the paper says about it:

- Caption: "Working face mine pressure monitoring core indicator data table (2 July 2025)."
- Section 3.2, Data Pretreatment: "The field data was the support resistance pressure data collected over 203 working cycles between 1 July 2025, and 21 August 2025." and "This yielded a total of 91,180 samples." It continues: "The input parameters of the model are shown in Table 3 above."
- Section 3.1, Data Sources and Sensor Parameters, describes the #25216 working face in Yulin City with 199 hydraulic supports and a 1-minute sampling interval, and the monitoring systems that supplied the data.
- Data Availability Statement: "Data are contained within this article."
- The text never otherwise discusses Table 3's columns, and does not mention simulated, synthetic or randomly generated values. Its only mentions of randomness concern model training (random search of hyperparameters, "random seeds were kept strictly identical").

## Finding

Recipe (NumPy; the same stream as MATLAB `rng(42)`):

```python
import numpy as np
np.random.seed(42)
pressing = np.random.uniform(40, 50, 10)   # = 40 + 10 * random_sample(10)
```

- Column "Pressing Aver.", rows 1-10, equals `round(pressing, 3)` in every row. Seven cells print three decimals; three (rows 3, 5, 6: 47.32, 41.56, 41.56) print two, because the third decimal of the generated value is 0.
- The range of the draws is 40 to 50 (the published values lie between 40.581 and 49.507). The draws are stream positions 0-9, the very start of the seed-42 stream.
- Rows 5 and 6 both print 41.56; the generated values are 41.560186 and 41.559945, which both round to 41.560.
- No other column of Table 3 reproduces, and the two derived columns tried (End-of-Cycle Resistance minus "Pressing Aver.", and the ratio to the unrounded generated value) do not either (see Not explained).
- The paper does not say these values were simulated.

Run `python replay.py`; it ends with:

```
10 of 10 Table 3 'Pressing Aver.' cells reproduced at three decimals by np.random.seed(42); np.random.uniform(40, 50, 10).
```

and `octave --no-gui --quiet replay.m` ends with `10 of 10 Table 3 'Pressing Aver.' cells reproduced in MATLAB/Octave at three decimals.`

## Published vs generated values

(Built from `compare.csv`.)

<table>
<tr><th rowspan="2">Bracket ID</th><th rowspan="2">Time</th><th colspan="3">Pressing Aver.</th></tr>
<tr><th>published</th><th>generated (rounded to 3 decimals)</th><th>diff, unrounded (published - generated)</th></tr>
<tr><td>1</td><td>03:47:52</td><td>43.745</td><td>43.745</td><td>-4.01e-04</td></tr>
<tr><td>2</td><td>07:44:39</td><td>49.507</td><td>49.507</td><td>-1.43e-04</td></tr>
<tr><td>3</td><td>10:28:52</td><td>47.32</td><td>47.320</td><td>6.06e-05</td></tr>
<tr><td>4</td><td>15:35:52</td><td>45.987</td><td>45.987</td><td>4.15e-04</td></tr>
<tr><td>5</td><td>18:47:52</td><td>41.56</td><td>41.560</td><td>-1.86e-04</td></tr>
<tr><td>6</td><td>19:37:53</td><td>41.56</td><td>41.560</td><td>5.48e-05</td></tr>
<tr><td>7</td><td>22:56:53</td><td>40.581</td><td>40.581</td><td>1.64e-04</td></tr>
<tr><td>8</td><td>03:55:54</td><td>48.662</td><td>48.662</td><td>2.39e-04</td></tr>
<tr><td>9</td><td>04:34:52</td><td>46.011</td><td>46.011</td><td>-1.50e-04</td></tr>
<tr><td>10</td><td>06:08:53</td><td>47.081</td><td>47.081</td><td>2.74e-04</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. Printed precision: 7 of 10 cells print three decimals, 3 print two; all 10 equal `round(generated, 3)`.
2. The repeated value 41.56 (rows 5 and 6) comes from two different draws (0.15601864 and 0.15599452) that differ by 0.000241 and round alike.
3. All published values lie in [40, 50): minimum 40.581, maximum 49.507.
4. Back-of-envelope chance level: if each cell were an independent value uniform on [40, 50), the chance that it equals a fixed generated value to three decimals is 1e-4, so 1e-40 for all ten cells, or about 5e-32 allowing for the 32,038 streams and 16,000 positions of the saved screen's index. This assumes independence and uniformity and is only an order of magnitude.
5. In all 10 rows, End-of-Cycle Resistance exceeds "Pressing Aver." (by 0.026 to 0.714), and "Pressing Aver." exceeds "Non-Pressing Aver." in all 10 rows.
6. "Non-Pressing Aver." repeats 37.25 three times (rows 1, 6, 7). It was screened and does not match any generator.
7. "Time": rows 1-7 increase from 03:47:52 to 22:56:53; rows 8-10 (03:55:54, 04:34:52, 06:08:53) are earlier clock times than row 1, consistent with the table running past midnight, under a caption naming one date. "Number of Cuts" is non-decreasing from 7 to 11.
8. The saved `rngdetect screen` output in `screen/` (18 columns screened, 1 hit: "Pressing Aver." = `numpy_legacy:uniform`, seed 42, positions 0-9; derived columns: 0 hits).

## Not explained

- The other columns of Table 3 (Bracket Resistance, Resistance Increase Rate, Time-Weighted Average Resistance Value, Working Face Advancement, Non-Pressing Aver., End-of-Cycle Resistance) do not match any indexed generator, seed or position (`screen/table3_screen_input.csv.*.json`). With ten values each, the screen has limited power for columns with few distinct values or a narrow range.
- End-of-Cycle Resistance is slightly higher than "Pressing Aver." in every row. Neither their difference nor the ratio to the unrounded generated value is an affine image of ten consecutive seed-42 draws at stream positions 0-1990 (best miss 0.30 of the column's range; rounding alone allows 0.0007). How the two columns relate is not explained.
- All 13 tables of the paper were screened (Europe PMC table screen) and only Table 3 gave a finding; the other tables were not read by hand for derived relationships.
- Why the values equal this stream is not established. Possible explanations stated neutrally: placeholder or example values left in the table, an undisclosed illustrative table, or a column filled by a script.

## Open checks

- Whether the authors' raw monitoring data (203 working cycles, 91,180 samples) contain "Pressing Aver." values for 2 July 2025 that differ from the table. No data beyond the article were available.
- Whether the journal's review file for this paper discusses Table 3. The review report was not accessible when fetched (access denied), so nothing was compared.
- Whether the article's figures use Table 3's values. Figures 2-15 are plots of model output; none was checked against Table 3.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | Table 3, column 'Pressing Aver.' | `np.random.seed(42)`, then `40 + 10 * np.random.random_sample(10)` | `rng(42)`, then `40 + 10 * rand(10, 1)` | 0–9 | 10 of 10 |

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
| `table3_core_indicators.csv` | Table 3 as published, transcribed with the paper's column names |
| `replay.py` | regenerates "Pressing Aver." with NumPy, compares every cell, writes `compare.csv` |
| `replay.m`, `mt19937_seed42_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | consistency checks that need no generator, and a summary of `screen/` |
| `compare.csv` | published, generated and diff for each cell |
| `screen/` | saved `rngdetect screen` output for Table 3 and two derived columns |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (funding statement). "This research was funded by the Tiandi Science and Technology Innovation and Entrepreneurship Fund Special Project of China Coal Technology Engineering Group, grant numbers 2024-2-TD-CYD004 and 2024-TD-MS001."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
