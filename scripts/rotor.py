"""Write the engine's rotor as an STL block into both READMEs, where GitHub shows it as a 3D part to turn.

The drum and the blade rows come from the drawing in engine.py; blade angles and counts are illustrative.
Every facet carries its real normal, pointing outwards: GitHub hides facets seen from behind and draws those without a normal in black.
"""
from math import cos, pi, radians, sin, sqrt

from draw import ROOT
from engine import ROTORS, casing, hub

LENGTH, RADIUS, SIDES = 96, 30, 16
DRUM = [0, .05, .22, .41, .53, .91, .96, 1]
START, END = "<!-- rotor:start -->", "<!-- rotor:end -->"


def spot(s, r, angle):
    return s * LENGTH - LENGTH / 2, r * RADIUS * cos(angle), r * RADIUS * sin(angle) + RADIUS + 2


def facets():
    turn = [2 * pi * i / SIDES for i in range(SIDES + 1)]
    for a, b in zip(turn, turn[1:]):
        for s, t in zip(DRUM, DRUM[1:]):
            p, q, u, v = spot(s, hub(s), a), spot(s, hub(s), b), spot(t, hub(t), b), spot(t, hub(t), a)
            yield p, q, u
            yield p, u, v
        yield spot(0, 0, 0), spot(0, hub(0), b), spot(0, hub(0), a)
        yield spot(1, 0, 0), spot(1, hub(1), a), spot(1, hub(1), b)
    # Every second compressor row, so that the blades can be wide enough to look like blades.
    for row, (s, _) in enumerate(ROTORS[:10:2] + ROTORS[10:]):
        compressor = row < 5
        count, lean, half = (15, 1, .027 * LENGTH) if compressor else (18, -1, .02 * LENGTH)    # turbines lean the other way
        for k in range(count):
            angle, edge = 2 * pi * (k + row * .37) / count, []
            for r, stagger in ((hub(s) * .98, 20), (casing(s) * .965, 52)):
                ds, da = half * cos(radians(stagger)) / LENGTH, lean * half * sin(radians(stagger)) / (r * RADIUS)
                edge.append((spot(s - ds, r, angle - da), spot(s + ds, r, angle + da)))
            (p, q), (v, u) = edge
            yield from ((p, q, u), (p, u, v), (p, u, q), (p, v, u))         # both faces of a thin blade


def number(value, digits):
    return (f"{value:.{digits}f}".rstrip("0").rstrip(".") or "0").replace("-0.", "-.").removeprefix("0") if abs(value) >= .5 * 10 ** -digits else "0"


def stl():
    out = ["solid rotor"]
    for a, b, c in facets():
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
        size = sqrt(sum(x * x for x in n))
        out.append("facet normal " + " ".join(number(x / size, 2) for x in n) + "\nouter loop")
        out += ["vertex " + " ".join(number(x, 1) for x in p) for p in (a, b, c)]
        out.append("endloop\nendfacet")
    return "\n".join(out + ["endsolid rotor"])


if __name__ == "__main__":
    block = stl()
    for name in ("README.md", "README.zh.md"):
        head, rest = (ROOT / name).read_text(encoding="utf-8").split(START)
        (ROOT / name).write_text(f"{head}{START}\n\n```stl\n{block}\n```\n\n{END}{rest.split(END)[1]}", encoding="utf-8")
    print(block.count("endfacet"), "facets,", len(block) // 1024, "KB")
