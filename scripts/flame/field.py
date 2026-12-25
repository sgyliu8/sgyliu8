"""The calculated flow of the burner as one small picture for the page.

    python field.py OUT.webp WEAK STRONG OVER            the three case folders written by case.py, after XiFoam has run

For each case: temperature (red, 500 to 1600 °C), speed along the axis (green, -100 to 155 m/s) and away from it (blue, -64 to 64 m/s)
in the section from the narrow end of the cone to the end of the chamber, from the axis to the wall. The three lie below each other.
docs/field.js reads it back. Prints for each case how far the flame reaches and how fast the gas flows back along the axis.
"""
import json
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator

from look import load, times

WIDE, HIGH = 352, 66                                         # points along and away from the axis: 3 mm apart


def section(case, last=1):
    q = json.load(open(f"{case}/info.json")); steps = times(case)[-last:]; all_ = [load(case, t) for t in steps]; d = all_[0]
    x, r = np.linspace(-q["cone"], q["long"], WIDE), np.linspace(0, q["wall"], HIGH)
    # mirrored below the axis, so that the axis itself lies inside the points
    far = d["r"] < .02; at = np.r_[np.c_[d["x"], d["r"]], np.c_[d["x"], -d["r"]][far]]
    value = np.mean([np.c_[a["T"] - 273.15, a["U"][:, 0], a["U"][:, 1], a["b"]] for a in all_], 0)
    v = np.r_[value, (value * [1, 1, -1, 1])[far]]
    X, R = np.meshgrid(x, r); f = LinearNDInterpolator(at, v)(X, R); gap = np.isnan(f[..., 0]); f[gap] = NearestNDInterpolator(at, v)(X[gap], R[gap])
    edge = np.where(x < 0, q["tip"] + (q["mouth"] - q["tip"]) * (x + q["cone"]) / q["cone"], np.interp(x, [0, .75 * q["long"], q["long"]], [q["wall"], q["wall"], q["neck"]]))
    return x, r, f, R > edge + .004, q, steps                 # a little more than the gas, so that the page can read right up to the wall


def main(out, *cases):
    rows = []
    for case in cases:
        x, r, f, hole, q, steps = section(case)
        rgb = np.stack([(f[..., 0] - 500) / 1100, (f[..., 1] + 100) / 255, (f[..., 2] + 64) / 128], -1).clip(0, 1) * 255; rgb[hole] = 0
        rows.append(rgb.round().astype(np.uint8)[::-1])                                       # the axis at the bottom
        burnt = np.where((f[1, :, 3] < .5) & ~hole[1])[0]; inner = np.where(hole | (np.arange(HIGH)[:, None] * r[-1] / (HIGH - 1) > .1), 99, f[..., 1]); k = np.unravel_index(inner.argmin(), inner.shape)
        print(case, "t", steps[-1], "| flame in the middle at", round(x[burnt[0]], 3), "m | slowest within 0.1 m of the axis", round(inner.min(), 1), "m/s at x", round(x[k[1]], 3))
    Image.fromarray(np.vstack(rows)).save(out, lossless=True, quality=100, method=6)


if __name__ == "__main__":
    main(*sys.argv[1:])
