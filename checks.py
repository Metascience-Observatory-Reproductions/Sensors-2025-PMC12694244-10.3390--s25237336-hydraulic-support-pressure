"""Consistency checks on Table 3 of Qin et al. (2025), Sensors 25:7336, that need no detection
tool: printed precision, repeated values, the other columns, and the saved rngdetect screen
output under screen/.  Run: python checks.py
"""

import csv
import glob
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table3_core_indicators.csv", encoding="utf-8")))
col = lambda name: [r[name] for r in rows]
num = lambda name: np.array([float(v) for v in col(name)])

pa_text = col("Pressing Aver.")
pa = num("Pressing Aver.")
gen = np.random.RandomState(42).uniform(40, 50, 10)
draws = np.random.RandomState(42).random_sample(10)

print("1. Printed precision of 'Pressing Aver.'")
dec = [len(t.split(".")[1]) if "." in t else 0 for t in pa_text]
two = [i for i, d in enumerate(dec) if d < 3]
print(f"   {sum(d == 3 for d in dec)} of 10 cells print three decimals; "
      f"{len(two)} print two (rows {', '.join(rows[i]['Bracket ID'] for i in two)}: "
      f"{', '.join(pa_text[i] for i in two)}).")
print("   generated values of those rows to three decimals: "
      + ", ".join(f"{gen[i]:.3f}" for i in two)
      + " -> third decimal 0, so the two-decimal cells are three-decimal values with the trailing zero dropped.")
print(f"   all 10 cells equal round(generated, 3): {all(round(float(g), 3) == p for g, p in zip(gen, pa))}")

print("\n2. The repeated value 41.56 (rows 5 and 6)")
print(f"   generated values: {gen[4]:.6f} and {gen[5]:.6f} (draws {draws[4]:.8f} and {draws[5]:.8f}); "
      f"they differ by {abs(gen[4] - gen[5]):.6f} and both round to {gen[4]:.3f}.")

print("\n3. Range of 'Pressing Aver.'")
print(f"   min {pa.min():.3f}, max {pa.max():.3f}; all within [40, 50): {bool(((pa >= 40) & (pa < 50)).all())}")

print("\n4. How unlikely a chance agreement is")
p_cell = 0.001 / 10   # a three-decimal value, uniform over a width-10 range, hits one printed value
n_cand = 32038 * 16000   # 32,038 streams x 16,000 positions in the index of the saved screen run (screen/*.json provenance)
print(f"   if each cell were an independent value uniform on [40, 50), the chance that it equals a fixed "
      f"generated value to three decimals is {p_cell:.0e}; for all 10 cells {p_cell ** 10:.0e}.")
print(f"   allowing for every stream and position the screen searched (about {n_cand:.1e}), "
      f"{p_cell ** 10 * n_cand:.0e}.")

print("\n5. 'End-of-Cycle Resistance' against 'Pressing Aver.'")
ec = num("End-of-Cycle Resistance")
d = ec - gen
print(f"   End-of-Cycle Resistance > Pressing Aver. in {int((ec > pa).sum())} of 10 rows; "
      f"difference (printed) {(ec - pa).min():.3f} to {(ec - pa).max():.3f}.")
s = np.random.RandomState(42).random_sample(2000)
best = 1.0
for tgt in (d, ec / gen):
    for off in range(0, 1991):
        A = np.c_[np.ones(10), s[off:off + 10]]
        c = np.linalg.lstsq(A, tgt, rcond=None)[0]
        best = min(best, float(np.abs(A @ c - tgt).max() / np.ptp(tgt)))
print(f"   neither the difference nor the ratio (End-of-Cycle / unrounded generated Pressing Aver.) is an "
      f"affine map of 10 consecutive seed-42 draws at any of positions 0-1990: the best fit misses by "
      f"{best:.2f} of the column's range (printed rounding alone allows {0.0005 / np.ptp(d):.4f}).")

print("\n6. 'Non-Pressing Aver.'")
npa = num("Non-Pressing Aver.")
vals, counts = np.unique(col("Non-Pressing Aver."), return_counts=True)
rep = [(v, c) for v, c in zip(vals, counts) if c > 1]
print(f"   repeated values: {', '.join(f'{v} x{c}' for v, c in rep)}; "
      f"Pressing Aver. > Non-Pressing Aver. in {int((pa > npa).sum())} of 10 rows.")

print("\n7. 'Time' and 'Number of Cuts'")
t = col("Time")
secs = [int(h) * 3600 + int(m) * 60 + int(x) for h, m, x in (v.split(":") for v in t)]
inc = next(i for i in range(1, 10) if secs[i] < secs[i - 1])
print(f"   times increase from {t[0]} (row 1) to {t[inc - 1]} (row {inc}); rows {inc + 1}-10 "
      f"({', '.join(t[inc:])}) are earlier clock times than row 1 (consistent with the table running past midnight), "
      f"under a caption naming one date.")
cuts = num("Number of Cuts").astype(int)
print(f"   Number of Cuts is non-decreasing: {bool((np.diff(cuts) >= 0).all())} ({cuts.min()} to {cuts.max()}).")

print("\n8. Saved rngdetect screen output (screen/)")
for p in sorted(glob.glob(str(HERE / "screen" / "*.json"))):
    j = json.load(open(p))
    hits = [f"'{h['family']}' = {h['generator']} seed {h['seed']}, positions {h['offset']}-{h['offset'] + h['n'] - 1}"
            for h in j["hits"]]
    print(f"   {Path(j['file']).name}: {j['n_sequences']} sequences screened, {len(hits)} hit(s)"
          + (": " + "; ".join(hits) if hits else ""))
