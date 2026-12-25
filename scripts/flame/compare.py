"""The same calculation for a small laboratory flame, set against its measured speeds.

    python compare.py CASE [TIME] [OUT.png]

Methane and air (0.60 of the exact fuel), 1 bar, a 38 mm tube with swirl vanes that opens into a 76 mm tube, 8.4 m/s on average.
Measured: mean speed along the axis over the average speed in the tube, read off Fig. 2-12 of the thesis named in README.md (to about 0.05),
as the mean of the upper and the lower half. Distances in radii of the wide tube, from the step.
"""
import json
import sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator

from look import load, times

RADII = np.arange(.05, 1, .1)
MEASURED = {
    0.0: [-.115, -.06, .245, .98, 1.41, .43, -.025, -.075, -.095, -.08], 0.5: [-.065, -.10, -.125, -.015, .585, 1.265, 1.085, .29, -.13, -.435],
    1.0: [.025, -.025, -.085, -.17, -.22, -.145, .225, .825, 1.055, .545], 1.5: [-.015, -.09, -.185, -.25, -.22, -.135, .235, .71, 1.175, 1.22]}


def compare(case, time=None):
    q = json.load(open(case + "/info.json")); d = load(case, time or times(case)[-1]); at = LinearNDInterpolator((d["x"], d["r"]), d["U"][:, 0] / q["speed"])
    return {x: at(np.full(10, max(x, .02) * q["wall"]), RADII * q["wall"]) for x in MEASURED}


if __name__ == "__main__":
    time = next((a for a in sys.argv[2:] if a[0].isdigit()), None); mine = compare(sys.argv[1], time); print("distance from the axis", RADII.round(2))
    for x, m in MEASURED.items():
        print(f"\nx = {x} R   measured  ", np.round(m, 2), "\n          calculated", np.round(mine[x], 2), f"  mean error {np.nanmean(np.abs(mine[x] - m)):.2f}")
    if sys.argv[-1].endswith(".png"):
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 4, figsize=(12, 3.4), sharey=True)
        for ax, (x, m) in zip(axes, MEASURED.items()): ax.plot(mine[x], RADII, "k-"); ax.plot(m, RADII, "o", color="#c44"); ax.axvline(0, lw=.5, color="k"); ax.set_title(f"x = {x} R"); ax.set_xlabel("speed / average speed")
        axes[0].set_ylabel("distance from the axis / R"); plt.tight_layout(); plt.savefig(sys.argv[-1], dpi=100)
