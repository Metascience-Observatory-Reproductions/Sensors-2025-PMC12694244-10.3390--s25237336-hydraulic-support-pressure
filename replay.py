"""Regenerate the "Pressing Aver." column of Table 3 of Qin et al. (2025), Sensors 25:7336,
with NumPy's legacy Mersenne Twister seeded with 42, and compare every cell with the paper.

    np.random.seed(42)
    pressing = np.random.uniform(40, 50, 10)

Reads table3_core_indicators.csv (the published table, transcribed), writes compare.csv
(published, generated, diff = published - generated) and exits non-zero unless every cell
equals the generated value rounded to three decimals.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COL = "Pressing Aver."

# the recipe
np.random.seed(42)
pressing = np.random.uniform(40, 50, 10)

# the same draws written out: uniform(low, high) is low + (high - low) * random_sample()
u = np.random.RandomState(42).random_sample(10)
assert np.array_equal(pressing, 40 + 10 * u), "uniform(40, 50) differs from 40 + 10 * random_sample"

rows = list(csv.DictReader(open(HERE / "table3_core_indicators.csv", encoding="utf-8")))
assert len(rows) == 10

out, ok = [], 0
for r, g in zip(rows, pressing):
    text = r[COL]
    pub = float(text)
    g = float(g)
    # the column is printed to three decimals with trailing zeros dropped (47.32 = 47.320)
    same = round(g, 3) == round(pub, 3)
    ok += same
    d = pub - g
    out.append({"Bracket ID": r["Bracket ID"], "Time": r["Time"],
                "published": text, "generated": repr(g), "diff": "0" if d == 0 else f"{d:.2e}"})
    print(f"  row {r['Bracket ID']:>2}: published {text:>7}  generated {g:.6f}  rounded {g:.3f}"
          + ("" if same else "   MISMATCH"))

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"\n{ok} of {len(rows)} Table 3 'Pressing Aver.' cells reproduced at three decimals "
      f"by np.random.seed(42); np.random.uniform(40, 50, 10).")
sys.exit(0 if ok == len(rows) else 1)
