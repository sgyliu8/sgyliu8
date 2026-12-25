"""The wall of the first burner's chamber with cooling holes, for the page's view "Damping". It takes the place of the ribbed wall in
burner.glb and shares its axes and scale (exhibit_burner.py: 0.25 m to a unit, sawn along the axis, the visitor looks from -y).

The page switches on as many rows as there are holes: every row goes around the wall with 50 holes, 32 rows make 1600. "order" says from how
many rows on a piece is there. The holes are 2 mm wide and slant 30 degrees with the gas; they are drawn about three times as wide.
A second sheet lies 25 mm outside, with a third as many holes.

    python exhibit_liner.py OUT.glb
"""
import numpy as np

import exhibit_burner as burner
from kit import *
from exhibits import DARK, unit
from exhibit_burner import AXIS, BEND, COAT, END, METAL, WALL, Body, SIEVE, arr, nut, offset, polar, revolve, saw, shade, stream, EVERY

burner.SET = "liner"
ROWS, AROUND, FIRST, STEP = 32, 50, .022, .0243              # rows, holes in each, place of the first, distance of the rows
HOLE, SLANT = .0031, radians(30)                             # radius as drawn; angle between hole and wall
OUT, SKIN = METAL + .025, .0022                              # the second sheet: how far outside, how thick
place = lambda i: FIRST + STEP * i
MATERIALS.setdefault("edge", ("#b8ab97", .7, .45, {}))       # bare metal around the mouth of a hole


def at(x, d):
    """The wall's section at x, d outside the face to the gas: radius there, and the direction along the wall as (x, r)."""
    p = np.array(offset(d, 0, END)); r = np.interp(x, p[:, 0], p[:, 1]); k = np.clip(np.searchsorted(p[:, 0], x), 1, len(p) - 1)
    return float(r), unit(p[k] - p[k - 1])


def disc(part, x, b, d, long, wide, way, mat, k=14, inner=0., lift=.0004, **more):
    """An oval on the wall at (x, b), d outside; way: 1 seen from outside, -1 from the gas. On the saw cut only the half behind it is there.
    inner: an oval ring instead, from this share outwards."""
    half = abs(sin(b)) < 1e-6; s = 1 if b < 1 else -1        # +1: at the top, the half behind the cut lies to the back
    t = np.linspace(0, pi, k // 2 + 2) if half else 2 * pi * np.arange(k) / k; r, e = at(x, d); r += way * lift
    def ring_(f):
        q = x + f * long * np.cos(t); a = (s if half else 1) * f * wide * np.sin(t) / r; rr = r + (q - x) * e[1] / e[0]
        return np.stack([q, rr * np.sin(b + a), rr * np.cos(b + a)], -1)
    n = len(t); toward = way * (polar(0, b, 1.) * e[0] - arr(1, 0, 0) * e[1])
    if inner: part.add(np.concatenate([ring_(inner), ring_(1)]), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n - half)], toward=toward, mat=mat, **more)
    else: part.add(ring_(1), [tuple(range(n))], toward=toward, mat=mat, **more)


def wall():
    """Hot wall: a coat towards the gas, a sheet behind it, a flange to the burner in front, a rim at the outlet."""
    p = Body(); a, b, c = offset(0), offset(COAT), offset(METAL, -.026)
    revolve(p, a[::-1], mat="scorched"); revolve(p, c, mat="nickel"); end, last = c[-1], a[-1]; e = unit(np.array(end) - last); s = arr(e[1], -e[0])
    lip = [np.array(end) - s * .010, np.array(end) - s * .010 + e * .005, np.array(end) + e * .005, np.array(end)]
    revolve(p, lip, mat="nickel"); revolve(p, [end, last], mat="nickel"); revolve(p, [(-COAT, WALL + COAT), (-.026, WALL + COAT), (-.026, WALL + METAL)], mat="nickel")
    for up in (1, -1):
        saw(p, [np.array(a + b[::-1]) * [1, up]], "ceramic"); saw(p, [np.array([(-.026, WALL + COAT), *b[1:], *map(tuple, lip[2:0:-1]), tuple(lip[0]), *c[::-1]]) * [1, up]])
    revolve(p, [(-.0250, WALL + METAL), (-.0250, .2385), (-.0242, .2395), (-.0200, .2395), (-.0190, .2385), (-.0190, WALL + METAL + .004), (-.0150, WALL + METAL)], closed=True, cut="sawn", mat="steel")
    p.finish("wall", "hot wall")
    p = Body()
    for x, r, way in ((-.0310, .2310, -1), (-.0190, .2310, 1), (SIEVE - .0070, .2475, -1), (SIEVE + .0075, .2505, 1)): nut(p, polar(x, radians(7.5), r), (way, 0, 0), .0042, .0044)
    p.finish("nuts", "bolts", EVERY)


def rows():
    long = HOLE / sin(SLANT); back = lambda d: d / tan(SLANT)
    for i in range(ROWS):
        x = place(i); p = Body(); half = i % 2; angles = [radians((k + half / 2) * 360 / AROUND) for k in range(AROUND // 2 + 1 - half)]
        for b in angles:
            disc(p, x, b, 0, 1.32 * long, 1.45 * HOLE, -1, "edge", 14, inner=.70, lift=.0003); disc(p, x, b, 0, long, HOLE, -1, "hole", 14, lift=.0006)
            if x > .03: disc(p, x - back(METAL), b, METAL, long, HOLE, 1, "hole", 10, lift=.0005)
        if not half:                                         # where the saw runs through a hole: its slanting channel
            for up in (1, -1):
                (r0, _), (r1, _) = at(x, 0), at(x - back(METAL), METAL); q = np.array([(x - long, r0), (x + long, r0), (x - back(METAL) + long, r1), (x - back(METAL) - long, r1)])
                p.add(np.stack([q[:, 0], np.full(4, -.0005), up * q[:, 1]], -1), [(0, 1, 2, 3)], toward=(0, -1, 0), mat="hole")
        p.finish(f"row {i + 1:02d}", "cooling hole", order=i + 1)


def second():
    """The sheet outside. Its holes are straight: they throw the air at the back of the hot wall, and they decide how much air comes."""
    a, b = offset(OUT, -.010, .775), offset(OUT + SKIN, -.010, .775); p = Body()
    revolve(p, a[::-1], mat="steel"); revolve(p, b, mat="steel"); c = np.array(offset(METAL, 0, .775)[-1]); far, near = np.array(b[-1]), np.array(a[-1])
    e = unit(far - near); s = arr(e[1], -e[0]); cap = [tuple(far), tuple(far + s * SKIN), tuple(c + s * SKIN), tuple(c), tuple(near)]
    revolve(p, cap[:-1], mat="steel"); revolve(p, [cap[3], cap[4]], mat="steel")
    front = [(-.010, WALL + METAL), (-.0122, WALL + METAL), (-.0122, WALL + OUT + SKIN), (-.010, WALL + OUT + SKIN)]; revolve(p, front, closed=True, cut="sawn", mat="steel")
    for up in (1, -1): saw(p, [np.array([*a, cap[3], cap[2], cap[1], *b[::-1]]) * [1, up]])
    for x in (.12, .36, .58):                                # studs that keep the two sheets apart
        for q in (15, 55, 125, 165): revolve(p, [(at(x, METAL)[0], .0022), (at(x, OUT)[0], .0022)], (0, 360), 8, burner.along((x, 0, 0), polar(0, radians(q), 1)), mat="dark"); nut(p, polar(x, radians(q), at(x, OUT + SKIN)[0]), polar(0, radians(q), 1), .0038, .0036)
    p.finish("sheet", "outer sheet")
    for j in range(ROWS // 3):
        x = place(3 * j + 1); p = Body(); half = j % 2
        for k in range(AROUND // 2 + 1 - half): disc(p, x, radians((k + half / 2) * 360 / AROUND), OUT + SKIN, HOLE, HOLE, 1, "hole", 12)
        if not half:
            for up in (1, -1):
                r0, r1 = at(x, OUT)[0], at(x, OUT + SKIN)[0]; p.add(np.array([(x + h * HOLE, -.0005, up * r) for h, r in ((-1, r0), (1, r0), (1, r1), (-1, r1))]), [(0, 1, 2, 3)], toward=(0, -1, 0), mat="hole")
        p.finish(f"outer row {j + 1:02d}", "outer hole", order=3 * j + 2)


def jets():
    """Air through the holes that the saw has opened. "jet": straight from outside; "slow jet": out of the space between the sheets, which "thrown" fills."""
    y = -.0012; back = lambda d: d / tan(SLANT)
    for i in range(0, ROWS, 2):
        x = place(i)
        for name, up in (("top", 1), ("bottom", -1)):
            r = lambda x_, d: up * (at(min(max(x_, 0), END), d)[0]); inside = [(x, y, r(x, 0)), (x + .010, y, r(x + .010, 0) - up * .0056), (x + .024, y, r(x + .024, 0) - up * .0120), (x + .044, y, r(x + .044, 0) - up * .0175), (x + .066, y, r(x + .066, 0) - up * .0205)]
            start = x - back(METAL); through_ = [(start, y, r(start, METAL)), (x - back(METAL) / 2, y, r(x, METAL / 2))]
            stream(f"jet {name} {i}", "jet", [(start - .012, y, r(start, METAL) + up * .046), (start - .012, y, r(start, METAL) + up * .024), (start - .009, y, r(start, METAL) + up * .008), *through_, *inside], 40, order=i + 1)
            stream(f"slow {name} {i}", "slow jet", [(start - .020, y, r(start, METAL) + up * .013), (start - .010, y, r(start, METAL) + up * .008), *through_, *inside], 36, order=i + 1)
    for j in range(0, ROWS // 3, 2):
        x = place(3 * j + 1)
        for name, up in (("top", 1), ("bottom", -1)):
            r = lambda x_, d: up * at(min(max(x_, 0), END), d)[0]
            for way in (-1, 1): stream(f"thrown {name} {j} {way}", "thrown", [(x + way * .0006, y, r(x, OUT) + up * .036), (x + way * .0006, y, r(x, OUT) + up * .012), (x + way * .0006, y, r(x, OUT)), (x + way * .0010, y, r(x, METAL) + up * .008), (x + way * .0050, y, r(x, METAL) + up * .0026), (x + way * .016, y, r(x + way * .016, METAL) + up * .0030), (x + way * .028, y, r(x + way * .028, METAL) + up * .008)], 40, order=3 * j + 2)


def build():
    wall(); rows(); second(); jets()
    for m in bpy.data.materials: m.use_backface_culling = True


def shade_wall():
    """The dark ovals are pictures of holes, not bodies: they neither cast a shadow on the wall nor lie in one."""
    ovals = [(o, o["kind"]) for o in bpy.data.objects if "hole" in o.get("kind", "")]
    for o, _ in ovals: o["kind"] = "flame"
    shade()
    for o, k in ovals: o["kind"] = k


if __name__ == "__main__":
    clear(); build(); shade_wall(); export(sys.argv[1])
