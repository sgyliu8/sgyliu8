"""The lubricating-oil system below the engine: tank, pumps, coolers, twin filter, and the pipes to both bearings.

The page loads this file only for the topic "bearings and oil". All of it stands below the floor (z < -2.6) but for the pipes.
Way of the oil: tank, main pump, temperature valve, cooler, filter, header, bearing; then down a wide sloping pipe back to the tank.
Layout along x: return side of the tank -3.6 .. baffle -1.95 .. suction side .. .9 | valve 1.12 | twin filter 1.67 | coolers 2.47, 3.07
One object for each kind, three materials at most. Roundings are part of the outlines, so there is only this one version.
The page's file grows with the number of points, not of faces. So edges that may look round share their points, and nothing is
drawn where another part hides it. Long bodies end in the open and not inside their neighbour: the baked shadow lives in the points.

    python oil.py OUT.glb      builds it all, bakes the soft shadows, writes the file
"""
import sys
from math import acos, ceil, cos, hypot, pi, radians, sin, tan

import bpy
from mathutils import Matrix, Vector

import kit
from housing import AFT, FORE, Bin, T, nut, plate, rounded, solid, spin, turned

for _name, _look in dict(oil=("#b8871f", 0, .18, {}), oilpipe=("#c6cbce", 1, .27, {}), motor=("#6f8596", 0, .42, {}), tank=("#c9ccc8", 0, .46, {})).items():
    kit.MATERIALS.setdefault(_name, _look)

NEAR, FAR, DOWN = Matrix.Rotation(pi / 2, 4, "X"), Matrix.Rotation(-pi / 2, 4, "X"), Matrix.Rotation(pi, 4, "X")     # a part standing on +Z now points along -Y, +Y, -Z
SPIN = lambda a: Matrix.Rotation(a, 4, "Z")

# Places -------------------------------------------------------------------------------------------
LEFT, RIGHT, SIDE, FLOOR, TOP, WALL = -3.60, .90, .95, -4.66, -3.34, .03      # the tank
LEVEL = -3.74                                                # of the oil, 70 % full
WINDOW = (-2.98, -4.47, .52, -3.56)                          # x, z of two corners
BAFFLE, BASKET = -1.95, (-2.60, 0, .215)                     # x of the plate; x, y, radius of the strainer
MAIN, STANDBY, DC, ROW = .22, -.42, -1.00, .05               # x of the pumps, their common y
LOW, FRONT = -3.205, -.74                                    # z, y of the pipe that collects from the pumps
HEAD, ALONG = -2.52, -.50                                    # z, y of the header under the engine
DECK, FEED = -4.63, -4.52                                    # floor beside the tank; z of the pipe from the coolers to the filter
VALVE, FILTER, COOLERS = 1.12, 1.67, (2.47, 3.07)            # x
HIGH_PORT, LOW_PORT, FACE = -3.62, -4.30, -.40               # z of the cooler ports, y of the plate that carries them
RB, RM, RR, RD, RL = .050, .054, .042, .110, .0145           # radii of the pipes: pump branch, header, riser, drain, lift line
NECK = lambda r: .043 + .06 * r                              # length of a flange from its face to the end of its neck
BACK = .518                                                  # y of the long return pipe
back_z = lambda x: -2.50 - .16 * (4.22 - x) / 7.32           # it falls towards the tank


# Bodies: (points, faces, material of each face), like in housing.py -----------------------------------

def loft(loops, mat, ends=(1, 1), endless=False):
    """Closed loops of equal length joined to a skin. `ends` 0: open, where another part hides it. `endless`: the last loop meets the first."""
    k, n = len(loops[0]), len(loops)
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n if endless else n - 1) for j in range(k)]
    mats = [mat] * len(faces)
    if not endless:
        faces += [tuple(range(k - 1, -1, -1)), tuple(range((n - 1) * k, n * k))]; mats += [mat if e else None for e in ends]
    return solid([tuple(p) for l in loops for p in l], faces, mats)


def soft(points, per):
    """A closed outline with round corners, always `per` steps for a right angle (a hair less, against rounding errors)."""
    return [(p[0], p[1]) for p in rounded(points, per - .01)]


def sides(r):
    """As many as the circle needs to look round from close: the flats stay within .0012 of it."""
    return max(8, 2 * round(pi / acos(max(-1, 1 - .0012 / r)) / 2))


def turn(profile, mat, ends=(1, 1), endless=False, n=0):
    """A round body about +Z from its outline [(radius, z[, material of what follows])]."""
    v, f, m = spin(profile, n or sides(max(p[0] for p in profile)), mat, endless)
    if not endless:
        m[-2:] = [q if e else None for q, e in zip(m[-2:], ends)]
    return v, f, m


def block(a, b, mat="tank", c=.007, on=None):
    """A box between two corners with its edges broken: 24 points, soft in the light.
    `on`: the side (axis, 0 or 1) with which it stands on its neighbour; that side is not drawn."""
    a, b = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]; c = min(c, *[(q - p) * .4 for p, q in zip(a, b)])
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; side = on or (3, 0)
    v = [tuple((b[k] if s[k] else a[k]) - (0 if k == axis or (k, s[k]) == side else (c if s[k] else -c)) for k in range(3)) for s in corners for axis in range(3)]
    at, f = lambda s, axis: corners.index(tuple(s)) * 3 + axis, []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for e in (0, 1):
            if (i, e) != side:
                f.append([at([e if q == i else (g if q == j else h) for q in range(3)], i) for g, h in ((0, 0), (1, 0), (1, 1), (0, 1))])
            for h in (0, 1):                                 # the broken edge along k, between the faces i and j
                if side not in ((i, e), (j, h)):
                    p, q = ([e if t == i else (h if t == j else s) for t in range(3)] for s in (0, 1)); f.append([at(p, i), at(p, j), at(q, j), at(q, i)])
    f += [[at(s, 0), at(s, 1), at(s, 2)] for s in corners if on is None or s[side[0]] != side[1]]
    middle, out = (Vector(a) + Vector(b)) / 2, []
    for q in f:                                              # a convex body: every face looks away from the middle
        p = [Vector(v[i]) for i in q]; out.append(tuple(q) if (p[1] - p[0]).cross(p[2] - p[0]).dot(p[0] - middle) > 0 else tuple(reversed(q)))
    used = sorted({i for q in out for i in q}); new = {i: k for k, i in enumerate(used)}
    return [v[i] for i in used], [tuple(new[i] for i in q) for q in out], [mat] * len(out)


def slab(xs, ys, zs, mat):
    """A box with extra lines on its faces, so that the baked shadow stays in the corners and does not smear over the wall."""
    grid, index, v, f = (xs, ys, zs), {}, [], []

    def at(p):
        if p not in index:
            index[p] = len(v); v.append(p)
        return index[p]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for end in (0, -1):
            for a0, a1 in zip(grid[j], grid[j][1:]):
                for b0, b1 in zip(grid[k], grid[k][1:]):
                    q = []
                    for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                        p = [0, 0, 0]; p[i], p[j], p[k] = grid[i][end], a, b; q.append(at(tuple(p)))
                    f.append(tuple(q if end else q[::-1]))
    return solid(v, f, mat)


def aim(p, d):
    """Sets a part that stands on +Z at the point p, pointing along d."""
    return T(*p) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4()


def route(points, bend, step=18.):
    """The middle line of a pipe: straight runs, and true arcs of radius `bend` at the corners."""
    pts = [Vector(p) for p in points]; out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = (a - b), (c - b); room = min(u.length, v.length) * .499; u.normalize(); v.normalize()
        way = pi - u.angle(v)
        if way < .01:
            out.append(b); continue
        cut = min(bend * tan(way / 2), room); r = cut / tan(way / 2); middle = b + (u + v).normalized() * (r / cos(way / 2))
        e1, k = (b + u * cut - middle) / r, max(1, ceil(way / radians(step) - .01))
        out += [middle + (e1 * cos(way * i / k) - u * sin(way * i / k)) * r for i in range(k + 1)]
    return out + [pts[-1]]


class Soft(tuple):
    """A solid without hard edges: thin rods and small bolts, whose six sides are shaded as one round one."""


def pipe(line, r, n=0, mat="oilpipe", ends=(0, 0), bury=(0, 0)):
    """A round pipe along a line. The ends stay open where they sit in another body; `bury`: how deep they sit in it."""
    p, loops, u, n = [Vector(q) for q in line], [], None, n or sides(1.1 * r)
    if bury[0]:
        p.insert(1, p[0] + (p[1] - p[0]).normalized() * bury[0])
    if bury[1]:
        p.insert(-1, p[-1] + (p[-2] - p[-1]).normalized() * bury[1])
    way = [(b - a).normalized() for a, b in zip(p, p[1:])]; way = [way[0]] + way + [way[-1]]
    for q, a, b in zip(p, way, way[1:]):
        d = (a + b).normalized()
        u = (u or Vector((.31, .52, .79))); u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        loops.append([q + (u * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * r for j in range(n)])
    return loft(loops, mat, ends) if n > 7 else Soft(loft(loops, mat, ends))


def torus(big, small, m, mat):
    return Soft(turn([(big + small * cos(2 * pi * i / m), small * sin(2 * pi * i / m)) for i in range(m)], mat, endless=True))


def stud(size, lo, hi, mat="dark", ends=(0, 1)):
    """A small bolt from lo to hi. One that goes through two flanges is a single piece: its middle stays hidden."""
    six = [(size * cos(pi / 3 * i), size * sin(pi / 3 * i)) for i in range(6)]
    return Soft(loft([[(x, y, z) for x, y in six] for z in (lo, hi)], mat, ends))


# Small parts that come again and again ----------------------------------------------------------------

def circle(b, at, count, r, size, phase=.5, hard=False, lo=-.004, hi=None, ends=(0, 1)):
    """Bolts on a pitch circle, standing on the plane of `at`. hard: nuts with real edges, for the big ones."""
    for i in range(count):
        b.add(nut(size, 1, False) if hard else stud(size, lo, .8 * size if hi is None else hi, ends=ends), at, SPIN(2 * pi * (i + phase) / count), T(r, 0, 0))


def flange(b, p, d, r, count=8, mat="oilpipe", reach=0.):
    """A weld-neck flange: the face at p looks along d. The bolts go on through its neighbours, `reach` beyond the face."""
    big, t = 1.3 * r + .032, .015 + .06 * r; at, e, s = aim(p, d), .004, .36 * (.3 * r + .023)
    b.add(turn([(r, -NECK(r)), (r + .009, -t), (big - e, -t), (big, e - t), (big, -e), (big - e, 0)], mat, (0, 0), n=sides(1.1 * r)), at)
    circle(b, at, count, (big + r + .009) / 2, s, lo=-t - .8 * s, hi=reach + .8 * s if reach else .002 - t, ends=(1, reach > 0))


def pair(b, p, d, r, count=8, mat="oilpipe"):
    flange(b, p, d, r, count, mat, .015 + .06 * r); flange(b, p, -Vector(d), r, 0, mat)


def tee(b, p, d, main, r, mat="oilpipe"):
    """The weld collar where a pipe of radius r leaves one of radius `main`."""
    big = min(r + .014, main * 1.03); b.add(turn([(big, 0), (big, main + .003), (r, main + .018)], mat, (0, 0), n=sides(1.1 * r)), aim(p, d))


def wheel(b, at, r, mat="dark"):
    """A hand wheel on its stem."""
    b.add(torus(r, .11 * r, 5, mat), at)
    b.add(turn([(.2 * r, -.18 * r), (.2 * r, .16 * r)], mat), at)
    for i in range(3):
        b.add(pipe([(.1 * r, 0, 0), (r, 0, 0)], .08 * r, 4, mat), at, SPIN(2 * pi * i / 3))


def gauge(b, p, r, stem, case="dark", face="tank", d=(0, -1, 0)):
    """A pressure gauge at p that looks along d, on a stem that comes from the point `stem`."""
    at, t = aim(p, d), .0012; p, d = Vector(p), Vector(d)
    b.add(turn([(.9 * r, -.42 * r), (r, -.34 * r), (r, .06 * r), (.86 * r, .06 * r), (.84 * r, 0, face)], case), at)
    q = lambda a, lo, hi, w, z: ([(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z) for x, y in ((lo, -w), (hi, -w), (hi, w), (lo, w))], [(0, 1, 2, 3)], ["dark"])
    for i in range(7):
        b.add(q(radians(-45 + 45 * i), .60 * r, .78 * r, .025 * r, t), at)
    b.add(q(radians(118), -.16 * r, .66 * r, .035 * r, 2 * t), at)
    way = [stem, p - d * .2 * r - Vector((0, 0, .5 * r))] if abs(stem[0] - p.x) < 1e-3 else route([stem, (p.x, p.y, stem[2]), p], .02, 45)
    b.add(pipe(way, .17 * r, 8, case))


def motor(r, h, ribs=24, gaps=2):
    """An electric motor on +Z: flange, cooling ribs along the housing, and the cowl over the fan with its grille."""
    low, high, star = .05, .74 * h, []
    foot = turn([(1.17 * r, 0), (1.17 * r, .017), (1.17 * r - .004, .021), (1.04 * r, .024), (1.02 * r, low), (.86 * r, low + .001)], "motor", (0, 0))
    for i in range(ribs):                                    # the ribs end in the open, just short of flange and cowl
        star += [(q * r * cos(a), q * r * sin(a)) for q, a in ((s, 2 * pi / ribs * (i + k)) for s, k in ((.87, -.30), (1, -.17), (1, .17), (.87, .30)))]
    cowl = [(1.08 * r, high), (1.08 * r, h - .15 * r), (1.02 * r, h - .04 * r), (.90 * r, h)]
    for a in (.76, .46)[:gaps]:                              # the grille: rings with dark gaps
        cowl += [(a * r, h, "dark"), ((a - .13) * r, h - .010, "motor")]
    return [foot, loft([[(x, y, z) for x, y in star] for z in (low + .002, high - .002)], "motor", (0, 0)), turn(cowl, "motor")]


def terminal(b, at, r, z, angle, size=1., cable=None):
    """The terminal box on the side of a motor: a box, its lid, a cable gland and the cable."""
    m, s = at @ T(0, 0, z) @ SPIN(radians(angle)), size
    b.add(block((.8 * r, -.045 * s, 0), (r + .052 * s, .045 * s, .10 * s), "motor", .007, (0, 0)), m).add(block((r + .052 * s, -.051 * s, -.006 * s), (r + .068 * s, .051 * s, .106 * s), "motor", .005), m)
    if cable:
        for y in (-.041, .041):
            for up in (.006, .094):
                b.add(stud(.006 * s, -.002, .004), m, T(r + .068 * s, y * s, up * s), AFT)
        foot = Vector((r + .026 * s, 0, 0)); b.add(turn([(.017 * s, -.022 * s), (.017 * s, .002)], "dark", (1, 0)), m, T(*foot))
        b.add(pipe(route([foot, foot + Vector((0, 0, -.07 * s)), foot + Vector((.03, 0, cable))], .05, 30), .0095 * s, 6, "dark"), m)


# The tank ---------------------------------------------------------------------------------------------

def tank(b, oil):
    x0, z0, x1, z1 = WINDOW; corner = .15
    frame = lambda e, per=6: soft([(x0 - e, z0 - e, corner + e), (x1 + e, z0 - e, corner + e), (x1 + e, z1 + e, corner + e), (x0 - e, z1 + e, corner + e)], per)
    hole, near, edge = frame(0), frame(.10), []; k = len(hole) // 4       # edge: the outline of the wall, one point for each point of the opening
    for c, (ex, ez) in enumerate(((LEFT, FLOOR + .023), (RIGHT, FLOOR + .023), (RIGHT, TOP - .013), (LEFT, TOP - .013))):
        (ax, az), (bx, bz) = hole[c * k], hole[c * k + k - 1]; p, q, m = Vector((ex, az) if c % 2 == 0 else (ax, ez)), Vector((bx, ez) if c % 2 == 0 else (ex, bz)), Vector((ex, ez))
        edge += [tuple(p.lerp(m, j * 2 / (k - 1)) if j * 2 < k else m.lerp(q, j * 2 / (k - 1) - 1)) for j in range(k)]
    y0, y1 = -SIDE, -SIDE + WALL
    b.add(loft([[(x, y, z) for x, z in l] for l, y in ((edge, y0), (near, y0), (hole, y0), (hole, y1), (edge, y1))], "tank", endless=True))
    b.add(loft([[(x, y, z) for x, z in frame(e)] for e, y in ((-.002, y1), (-.002, y0 - .016), (.005, y0 - .022), (.046, y0 - .022), (.052, y0 - .016), (.052, y0 + .004))], "machined", endless=True))
    path = frame(.026, 12); path.append(path[0]); far = [0]
    for p, q in zip(path, path[1:]):
        far.append(far[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    count = 36
    for i in range(count):
        s = far[-1] * (i + .5) / count; j = max(q for q in range(len(path) - 1) if far[q] <= s); f = (s - far[j]) / (far[j + 1] - far[j])
        b.add(stud(.0135, -.004, .010), T(path[j][0] + f * (path[j + 1][0] - path[j][0]), y0 - .022, path[j][1] + f * (path[j + 1][1] - path[j][1])), NEAR)
    # the other walls; the inner faces carry lines near the corners
    xs = [LEFT, LEFT + .16, BAFFLE - .14, BAFFLE, BAFFLE + .14, RIGHT - .16, RIGHT]; zs = [FLOOR, FLOOR + .15, LEVEL, TOP - .13, TOP]; ys = [y1, y1 + .14, SIDE - .17, SIDE - WALL]
    b.add(slab(xs, [SIDE - WALL, SIDE], zs, "tank"))
    for x in (LEFT, RIGHT - WALL):
        b.add(slab([x, x + WALL], ys, zs, "tank"))
    lid, sole = .035, .03                                    # the top and the bottom plate stand out a little, where the walls are welded on
    b.add(block((LEFT - lid, -SIDE - lid, TOP - .012), (RIGHT + lid, SIDE + lid, TOP + .022), c=.008)); b.add(slab([LEFT + WALL, LEFT + .2, RIGHT - .2, RIGHT - WALL], ys, [TOP - .016, TOP - .013], "tank"))
    b.add(block((LEFT - sole, -SIDE - sole, FLOOR - .004), (RIGHT + sole, SIDE + sole, FLOOR + .022))); b.add(slab(xs[1:-1], ys, [FLOOR + .0225, FLOOR + WALL], "tank"))
    # ribs: under the window, on both ends and along the back
    for i in range(7):
        x = -2.98 + .583 * i; b.add(block((x - .012, y0 - .055, FLOOR + .023), (x + .012, y0 - .001, z0 - .054), c=.005, on=(1, 1)))
    for i in range(6):
        x = LEFT + .10 + (RIGHT - LEFT - .20) * i / 5; b.add(block((x - .012, SIDE + .001, FLOOR + .023), (x + .012, SIDE + .055, TOP - .013), c=.005, on=(1, 0)))
    for x, s in ((LEFT, -1), (RIGHT, 1)):
        for y in (-.88, -.02, .43, .88):
            b.add(block((x + s * .001, y - .012, FLOOR + .023), (x + s * .055, y + .012, TOP - .013), c=.005, on=(0, s < 0)))
    # inside: the baffle leaves a way round its front end, and the strainer basket hangs under the return pipe
    b.add(slab([BAFFLE - .011, BAFFLE + .011], [-.44, -.2, SIDE - .2, SIDE - .032], [FLOOR + .025, FLOOR + .2, LEVEL + .10], "tank")); b.add(block((BAFFLE - .035, -.46, FLOOR + .025), (BAFFLE + .035, -.438, LEVEL + .10), c=.005))
    for y in (-.2, .4):
        b.add(plate([(0, 0), (.16, 0), (0, .16)], -.007, .007, "tank"), T(BAFFLE + .01, y, FLOOR + .029), NEAR)
    x, y, r = BASKET; low, high, rods = -4.34, TOP - .15, 26
    b.add(turn([(r - .006, high - .02), (r + .03, high - .02), (r + .03, high), (r - .006, high)], "machined", endless=True), T(x, y, 0))
    b.add(turn([(r - .01, low - .010), (r + .006, low - .004), (r + .006, low + .024)], "machined"), T(x, y, 0))
    for i in range(rods):
        a = 2 * pi * i / rods; p = (x + r * cos(a), y + r * sin(a)); b.add(pipe([(*p, low + .025), (*p, high - .021)], .006, 3, "machined"))
    for i in range(1, 5):
        b.add(torus(r + .004, .005, 3, "machined"), T(x, y, low + (high - low) * i / 5))
    for a in (30, 150, 270):
        p = (x + (r + .018) * cos(radians(a)), y + (r + .018) * sin(radians(a))); b.add(pipe([(*p, high), (*p, TOP - .02)], .010, 5, "machined"))
    on_top(b); at_front(b, oil); base(b); racks(b)
    # the oil: one closed body, a hair away from the walls
    g = .004; inside = [LEFT + WALL + g, LEFT + .2, x0 + .18, BAFFLE - .1, BAFFLE, BAFFLE + .1, x1 - .18, RIGHT - .2, RIGHT - WALL - g]
    oil.add(slab(inside, [y1 + g, y1 + .17, SIDE - .2, SIDE - WALL - g], [FLOOR + WALL + g, z0 + .12, LEVEL - .06, LEVEL], "oil"))


def on_top(b):
    z = TOP + .022
    for x, y in ((-3.31, -.56), (-1.62, .47)):               # manholes
        b.add(turn([(.158, -.004), (.158, .030), (.200, .031), (.200, .046), (.194, .0515), (.200, .057), (.200, .071), (.194, .077), (.085, .084)], "tank", (0, 1)), T(x, y, z))
        circle(b, T(x, y, z + .076), 12, .179, .0135, hard=y < 0)
        for s in (-1, 1):
            b.add(pipe(route([(-.05, s * .118, .078), (-.05, s * .118, .118), (.05, s * .118, .118), (.05, s * .118, .078)], .016, 45), .0065, 6, "dark"), T(x, y, z))
    for x in (LEFT + .10, RIGHT - .10):                      # lifting lugs
        for y in (-.86, .86):
            n, hole = 12, .022; way = [2 * pi * i / n for i in range(n)]
            rim = [(max(-.055, min(.055, .08 * cos(a))), .062 + .045 * sin(a) if sin(a) > -.1 else 0) for a in way]; eye = [(hole * cos(a), .062 + hole * sin(a)) for a in way]
            b.add(loft([[(p, q, h) for p, h in l] for l, q in ((rim, -.011), (eye, -.011), (eye, .011), (rim, .011))], "tank", endless=True), T(x, y, z - .002))
    x, y = -.70, .62                                         # level transmitter
    b.add(turn([(.055, 0), (.055, .014), (.020, .016), (.020, .10), (.045, .104), (.045, .168), (.038, .175)], "machined", (0, 1)), T(x, y, z)); b.add(turn([(.026, -.05), (.026, .054)], "dark"), T(x, y, z + .137), NEAR)


def at_front(b, oil):
    y = -SIDE
    # level gauge: two cocks, a glass between them, a scale behind
    x, lo, hi = .735, -4.20, -3.47
    b.add(block((x - .040, y - .042, lo - .01), (x + .040, y - .030, hi + .01), "tank", .004))
    for i in range(13):
        z = lo + .06 + (hi - lo - .12) * i / 12; w = .012 if i % 2 else .020
        b.add(([(x + .037 - w, y - .0432, z - .002), (x + .037, y - .0432, z - .002), (x + .037, y - .0432, z + .002), (x + .037 - w, y - .0432, z + .002)], [(0, 1, 2, 3)], ["dark"]))
    for z in (lo, hi):
        b.add(turn([(.032, 0), (.032, .012), (.018, .016), (.018, .05)], "machined", (0, 0)), T(x, y, z), NEAR); b.add(block((x - .024, y - .092, z - .026), (x + .024, y - .046, z + .026), "machined", .006))
        b.add(stud(.015, .022, .032), T(x, y - .068, z), Matrix.Identity(4) if z == lo else DOWN)
        b.add(stud(.009, .02, .048, "machined"), T(x, y - .069, z), AFT); b.add(stud(.0055, -.012, .045, ends=(1, 1)), T(x + .046, y - .069, z))
    glass = lambda a, c, m: turn([(.0095, a), (.0095, c)], m)
    oil.add(glass(lo + .035, LEVEL, "oil"), T(x, y - .068, 0)); b.add(glass(LEVEL, hi - .035, "machined"), T(x, y - .068, 0))
    # drain valve at the lower corner
    x, z = -3.30, -4.49; at, big = T(x, y, z) @ NEAR, .078
    b.add(turn([(.070, -.004), (.070, .010), (.042, .013), (.042, .056)], "tank", (0, 0)), at)
    b.add(turn([(big, .055), (big, .084), (.046, .086), (.060, .115), (.060, .175), (.046, .204), (big, .206), (big, .235)], "machined"), at); b.add(turn([(big, .237), (big, .254), (big - .004, .258)], "tank"), at)
    circle(b, at @ T(0, 0, .258), 6, .062, .011); circle(b, at @ T(0, 0, .055) @ DOWN, 6, .062, .011)
    b.add(turn([(.034, .045), (.034, .085), (.046, .087), (.046, .104), (.014, .112), (.009, .152), (.009, .19)], "machined", (0, 1)), T(x, y - .145, z)); wheel(b, T(x, y - .145, z + .185), .062)
    # electric heater in the left end
    at = T(LEFT, -.45, -4.36) @ FORE
    b.add(turn([(.075, -.004), (.075, .05), (.115, .053), (.115, .080), (.111, .084)], "tank", (0, 1)), at); circle(b, at @ T(0, 0, .084), 8, .096, .0115); b.add(turn([(.062, .08), (.066, .09), (.066, .165), (.060, .172)], "machined", (0, 1)), at)


def beam(x0, x1, y, z0, z1, w=.055, t=.012):
    """A rolled steel beam along x."""
    out = [(-w, z0), (w, z0), (w, z0 + t), (.006, z0 + t), (.006, z1 - t), (w, z1 - t), (w, z1), (-w, z1), (-w, z1 - t), (-.006, z1 - t), (-.006, z0 + t), (-w, z0 + t)]
    return loft([[(x, y + a, z) for a, z in out] for x in (x0, x1)], "tank")


def base(b):
    lo, hi, end = -4.80, FLOOR - .004, 3.46
    for y in (-.80, .80):
        b.add(beam(LEFT - .10, end, y, lo, hi))
        for x in (-3.55, -1.30, 1.02, 3.32):                 # soles with their anchor bolts
            b.add(block((x - .09, y - .13, lo - .022), (x + .09, y + .13, lo + .001), c=.005)); b.add(stud(.021, 0, .018), T(x, y + (-.094 if y < 0 else .094), lo))
    for x in (-2.4, -.15, 1.0, 1.9, 2.8):                    # stiffeners in the web of the front beam
        b.add(plate([(x - .006, lo + .012), (x + .006, lo + .012), (x + .006, hi - .012), (x - .006, hi - .012)], .001, .05, "tank"), T(0, -.80, 0), NEAR)
    for x in (1.02, 2.1, end - .012):                        # cross beams
        b.add(block((x - .012, -.795, lo + .005), (x + .012, .795, hi), c=.003))
    x0, x1, y = RIGHT + .05, end, .93                        # the floor for coolers and filter is a drip tray
    b.add(slab([x0, x0 + .12, 1.7, 2.2, 3.3, x1], [-y, -.6, .1, .6, y], [DECK - .028, DECK], "tank"))
    for a, c in (((x0, -y), (x1, -y + .014)), ((x0, y - .014), (x1, y)), ((x1 - .014, -y + .014), (x1, y - .014))):
        b.add(block((*a, DECK - .004), (*c, DECK + .045), c=.004, on=(2, 0)))


def strap(b, p, r, foot):
    """A round strap over a pipe that runs along x, bolted to its saddle."""
    x, y, z = p; q, k = r + .006, 10 if r > .1 else 6
    b.add(pipe([(x, y - q, foot - .004), (x, y - q, z)] + [(x, y - q * cos(pi * i / k), z + q * sin(pi * i / k)) for i in range(1, k)] + [(x, y + q, z), (x, y + q, foot - .004)], .0070, 3, "dark"))
    for s in (-1, 1):
        b.add(stud(.0125, -.002, .010), T(x, y + s * q, foot))


def racks(b):
    """Portals that carry the header and the long return pipe, and one post for the front return."""
    under = -2.75
    for x, foot in ((-2.10, TOP + .02), (.62, TOP + .02), (3.39, DECK)):
        for y in (-.605, .79):
            b.add(block((x - .025, y - .025, foot + .015), (x + .025, y + .025, under - .063), c=.006, on=(2, 0))); b.add(block((x - .055, y - .055, foot - .002), (x + .055, y + .055, foot + .014), c=.004, on=(2, 0)))
            for s in (-1, 1):
                b.add(stud(.0115, -.002, .010), T(x + s * .040, y + s * .040, foot + .014))
        b.add(block((x - .025, -.66, under - .062), (x + .025, .845, under), c=.006))
        for y, z, r in ((ALONG, HEAD, RM), (BACK, back_z(x), RD)):
            top = z - .45 * r; b.add(block((x - .022, y - r - .022, under + .001), (x + .022, y + r + .022, top), c=.005, on=(2, 0))); strap(b, (x, y, z), r, top)
    x = -3.42; z = front_z(x); top = z - .45 * RD
    b.add(block((x - .028, -.028, TOP + .037), (x + .028, .028, top - .056), c=.006, on=(2, 0))); b.add(block((x - .07, -.07, TOP + .02), (x + .07, .07, TOP + .036), c=.004, on=(2, 0))); b.add(block((x - .022, -RD - .022, top - .055), (x + .022, RD + .022, top), c=.005))
    strap(b, (x, 0, z), RD, top)
    for x in (1.38, 2.72):                                   # saddles of the pipe between coolers and filter
        b.add(block((x - .02, FRONT - .07, DECK + .001), (x + .02, FRONT + .07, FEED - .02), c=.004, on=(2, 0))); strap(b, (x, FRONT, FEED), RM, FEED - .02)


# Pumps ------------------------------------------------------------------------------------------------

def below(b, at, k):
    """What hangs in the oil: the column with its couplings, the pump bowls and the suction bell. k: size."""
    f, r = FLOOR - TOP, .058 * k                             # from the top plate down to the floor
    b.add(turn([(r, f + .549), (r, -.322), (.088 * k, -.32), (.088 * k, -.28), (r, -.278), (r, -.03)], "machined", (0, 0), n=16), at)
    bell = [(.110, .192), (.132, .189), (.112, .213), (.088, .255), (.081, .30), (.107, .325), (.105, .372), (.081, .41), (.107, .435), (.105, .482), (.080, .515), (.090, .521), (.090, .545), (.058, .549)]
    b.add(turn([(q * k, f + z) for q, z in bell], "machined", (1, 0), n=20), at)       # suction bell and two stages


def head(b, at, k):
    """The pump head on the tank: base flange, discharge head, open lantern with the coupling in it, seat of the motor."""
    b.add(turn([(.187 * k, 0), (.187 * k, .020), (.182 * k, .025), (.122 * k, .027), (.106 * k, .042), (.106 * k, .162), (.126 * k, .174), (.126 * k, .186)], "motor", (0, 1)), at)
    circle(b, at @ T(0, 0, .025), 8, .158 * k, .0145 * k + .002, hard=True)
    for i in range(4):
        b.add(block((.084 * k, -.030 * k, .18), (.122 * k, .030 * k, .258), "motor", .004, on=(2, 0)), at, SPIN(pi / 4 + pi / 2 * i))
    b.add(turn([(.022, .187), (.052 * k, .199), (.052 * k, .238), (.022, .250)], "machined", (0, 0)), at)
    b.add(turn([(RB + .010, .07 * k), (RB + .010, .105 * k + .012), (RB, .105 * k + .02)], "motor", (0, 0)), at, T(0, 0, LOW - TOP - .02), NEAR)


def pump(b, x):
    at = T(x, ROW, TOP + .02); r = .152; seat = at @ T(0, 0, .255)
    head(b, at, 1.); below(b, at @ T(0, 0, -.02), 1.); b.add(motor(r, .455, 24), seat); circle(b, seat @ T(0, 0, .021), 8, 1.10 * r, .0115); terminal(b, seat, r, .13, -52, 1., -.36)
    b.add(block((.88 * r, -.030, .20), (1.012 * r, .030, .245), "machined", .003, (0, 0)), seat, SPIN(radians(-112)))      # name plate, blank
    flange(b, (x, ROW - .175, LOW), (0, -1, 0), RB, mat="machined", reach=.096 + .018)


def dc_pump(b):
    """The emergency pump runs from the battery. Its motor is smooth, with covers over the brushes and a hood on top."""
    k, r = .76, .112; at = T(DC, ROW, TOP + .02); seat = at @ T(0, 0, .255)
    head(b, at, k); below(b, at @ T(0, 0, -.02), k)
    b.add(turn([(1.17 * r, 0), (1.17 * r, .016), (1.13 * r, .020), (r, .026), (r, .225), (1.05 * r, .229), (1.05 * r, .300), (.98 * r, .307), (.86 * r, .316, "dark"), (.86 * r, .334), (1.12 * r, .334), (1.12 * r, .352), (1.02 * r, .376), (.7 * r, .392), (.2 * r, .398)], "motor", (0, 1)), seat)
    circle(b, seat @ T(0, 0, .020), 6, 1.10 * r, .0105)
    for i in range(8):
        b.add(block((.9 * r, -.029, .240), (1.055 * r, .029, .289), "dark", .003, (0, 0)), seat, SPIN(pi / 4 * (i + .5)))
    terminal(b, seat, r, .07, -52, .95, -.30)
    for s in (-1, 1):                                        # eye bolts
        b.add(torus(.016, .0045, 4, "dark"), seat, T(s * (r + .012), 0, .215), NEAR)
    flange(b, (DC, ROW - .150, LOW), (0, -1, 0), RR, 6, mat="machined", reach=.050 + .018)


LIFT = (-1.86, -1.50)                                        # x of the two jacking pumps
HUB = (-1.68, -.56, -2.99)                                   # the block where their pipes meet


def lift_pumps(b):
    """Two piston pumps for the high-pressure oil that floats the shaft while it turns slowly."""
    z = TOP + .150; b.add(block((-2.02, -.60, TOP + .018), (-1.34, -.04, TOP + .042), "motor", .006, on=(2, 0)))
    for x in LIFT:
        at = T(x, -.585, z) @ FAR; drive = at @ T(0, 0, .180)
        b.add(turn([(.034, 0), (.034, .018), (.053, .024), (.053, .092), (.064, .098), (.064, .112)], "machined", (1, 0)), at); circle(b, at @ T(0, 0, .022) @ DOWN, 6, .043, .0075)
        b.add(turn([(.066, .112), (.066, .160), (.080, .180)], "motor", (1, 0)), at); b.add(motor(.076, .33, 16, 1), drive); terminal(b, drive, .076, .10, -90, .72)
        for y in (-.33, -.20):
            for s in (-1, 1):
                b.add(block((x + s * .036, y - .018, TOP + .053), (x + s * .070, y + .018, z - .045), "motor", .004, on=(2, 0)))
            b.add(block((x - .092, y - .018, TOP + .043), (x + .092, y + .018, TOP + .052), "motor", .003, on=(2, 0)))
        b.add(block((x - .020, -.545, z + .042), (x + .020, -.505, z + .074), "machined", .004, on=(2, 0))); b.add(block((x - .024, -.549, z - .075), (x + .024, -.501, z - .040), "machined", .004)); b.add(pipe([(x, -.525, TOP + .043), (x, -.525, z - .075)], .018, 10, "machined"))
    x, y, q = HUB; b.add(block((x - .065, y - .028, q - .036), (x + .065, y + .028, q + .036), "machined", .006)); b.add(block((x - .016, y - .012, TOP + .043), (x + .016, y + .012, q - .037), "motor", .004, on=(2, 0)))
    b.add(turn([(.017, .036), (.017, .066), (.010, .070), (.010, .10)], "machined", (0, 1)), T(x - .032, y, q)); b.add(stud(.015, .066, .078), T(x - .032, y, q))      # relief valve
    gauge(b, (x + .030, y - .010, q + .098), .036, (x + .030, y, q + .03), "dark", "machined")


# Mist fan ----------------------------------------------------------------------------------------------

def mist(b):
    """Keeps the air in the tank slightly below the pressure outside: a drum that holds back the mist, a fan, and the vent."""
    x, y, z, r = -2.37, ALONG, TOP + .02, .145
    b.add(turn([(r + .038, 0), (r + .038, .018), (r + .034, .022), (r, .026), (r, .300), (r + .033, .304), (r + .033, .318), (r + .027, .3235), (r + .033, .329), (r + .033, .340), (r + .029, .344), (r - .025, .350), (r - .09, .376)], "tank", (0, 1)), T(x, y, z))
    circle(b, T(x, y, z + .022), 8, r + .020, .0115); circle(b, T(x, y, z + .344), 10, r + .014, .0125, hard=True)
    b.add(torus(.020, .005, 5, "dark"), T(x, y, z + .396), NEAR)
    axis = z + .205; eye = -2.665                            # drum, suction pipe, fan and motor stand in one line
    b.add(turn([(.052, r - .03), (.052, r + .010), (.045, r + .018), (.045, .188)], "tank", (0, 0)), T(x, y, axis), FORE); flange(b, (eye + .062, y, axis), (-1, 0, 0), .045, 6, "tank")
    b.add(turn([(.078, -.022), (.078, -.004), (.074, .004)], "motor", (1, 0)), T(eye, y, axis), AFT); b.add(turn([(.045, 0), (.045, .044)], "tank", (0, 0)), T(eye, y, axis), AFT)
    casing, k = [], 18                                       # the spiral: from the tongue round to the duct that leads up
    for i in range(k + 1):
        a = radians(52 + 308 * i / k); q = .092 + .054 * i / k; casing.append((q * cos(a), q * sin(a)))
    casing += [(.146, .165), (.057, .165)]
    skin = lambda e: [(p * (1 - e / .12), max(q * (1 - e / .12), q - e)) for p, q in casing]
    b.add(loft([[(eye - d, y - p, axis + q) for p, q in skin(e)] for d, e in ((0, .008), (.007, 0), (.088, 0), (.095, .008))], "motor"))
    back = T(eye - .095, y, axis) @ FORE; b.add(motor(.074, .285, 16, 1), back); terminal(b, back, .074, .085, 180, .70)
    b.add(block((eye - .335, y - .075, z), (eye - .115, y + .075, z + .016), "motor", .004, on=(2, 0)))
    for s in (-1, 1):
        for d in (-.300, -.150):
            b.add(block((eye + d - .016, y + s * .034, z + .017), (eye + d + .016, y + s * .062, axis - .045), "motor", .004, on=(2, 0)))
    vent = Vector((eye - .0475, y - .1015, axis + .165)); b.add(block((vent.x - .062, vent.y - .062, vent.z - .004), (vent.x + .062, vent.y + .062, vent.z + .016), "motor", .004, on=(2, 0)))
    line = [vent + Vector((0, 0, .017)), vent + Vector((0, 0, .20)), vent + Vector((0, -.22, .20))]
    b.add(pipe(route(line[:2] + [line[2] + Vector((0, NECK(.036), 0))], .075), .036, mat="tank")); flange(b, line[2], (0, -1, 0), .036, 6, "tank", .001); b.add(turn([(.074, 0), (.036, 0, "dark"), (.030, -.05)], "tank", (0, 1)), aim(line[2], (0, -1, 0)))


# Coolers and filter -------------------------------------------------------------------------------------

def cooler(b, x):
    """A plate cooler: thin plates hang on a bar between two heavy ones, pulled together by long bolts. Oil on the left, water on the right."""
    w, thin, lo, hi, back = .245, .192, DECK + .035, -3.44, FACE + .62
    sheet = lambda w, e, per: soft([(x - w + e, lo + e, .05), (x + w - e, lo + e, .05), (x + w - e, hi - e, .05), (x - w + e, hi - e, .05)], per)
    for y in (FACE, back):
        b.add(loft([[(p, y + d, q) for p, q in sheet(w, e, 3)] for d, e in ((0, .006), (.006, 0), (.036, 0), (.042, .006))], "motor"))
    count, y0, loops = 16, FACE + .042, []; step = (back - y0) / count
    for i in range(count):                                   # the folded rims of the plates, with a dark seal between them
        loops += [[(p, y0 + step * (i + d), q) for p, q in sheet(thin, e, 1)] for d, e in ((.06, .027), (.66, .018))]
    pack = loft(loops, "steel", (0, 0)); k = len(loops[0]); pack[2][:] = [m and ("dark" if (i // k) % 2 else m) for i, m in enumerate(pack[2])]; b.add(pack)
    end = back + .30                                         # carrying bar on top, guide bar below, and the post that holds their far ends
    b.add(block((x - .020, FACE - .01, hi - .002), (x + .020, end, hi + .05), "motor", .005)); b.add(block((x - .016, FACE + .03, lo - .030), (x + .016, end, lo + .002), "motor", .004)); b.add(block((x - .045, end - .012, DECK + .001), (x + .045, end + .030, hi + .062), "motor", .006, on=(2, 0)))
    for s in (-1, 1):
        for z in (lo + .10, lo + .37, hi - .37, hi - .10):   # long bolts at both sides
            q = x + s * (w - .023); b.add(pipe([(q, FACE - .040, z), (q, back + .16, z)], .0105, 6, "dark", (1, 1))); b.add(nut(.021, 1, False), T(q, FACE, z), NEAR); b.add(stud(.021, 0, .018), T(q, back + .042, z), FAR)
        b.add(block((x + s * .17 - .04, FACE - .05, DECK + .001), (x + s * .17 + .04, FACE + .06, DECK + .037), "motor", .005, on=(2, 0))); b.add(stud(.014, 0, .011), T(x + s * .17, FACE - .028, DECK + .036))
    for z in (HIGH_PORT, LOW_PORT):                          # cooling water: painted stubs, their flanges open
        p = (x + .115, FACE - .19, z); at = aim(p, (0, -1, 0)); b.add(pipe([(p[0], FACE - .001, z), (p[0], FACE - .19 + NECK(.048), z)], .048, mat="motor")); flange(b, p, (0, -1, 0), .048, 0, "motor")
        b.add(turn([(.0904, 0), (.046, 0, "dark"), (.040, -.07)], "steel", (0, 1), n=16), at); circle(b, T(p[0], FACE, z) @ NEAR, 8, .073, .0115)
        for i in range(8):                                   # bolt holes
            a, r = pi / 4 * (i + .5), .0085; b.add(([(.0725 * cos(a) + r * cos(pi / 3 * j), .0725 * sin(a) + r * sin(pi / 3 * j), .0008) for j in range(6)], [tuple(range(6))], ["dark"]), at)


POTS, KNOB, JOIN = (1.435, 1.905), (-4.20, -3.78), (-4.38, -3.60)       # x of the two pots; z of the lower and upper changeover valve, and of their outer flanges


def twin_filter(b):
    """Two pots, one working and one clean. One lever turns both three-way valves, so the oil never stops."""
    y, r = -.10, .150
    for x in POTS:
        at = T(x, y, 0)
        b.add(turn([(.050, -4.475), (.115, -4.450), (r, -4.38), (r, -3.652), (r + .034, -3.647), (r + .034, -3.620), (r + .028, -3.614), (r + .034, -3.608), (r + .034, -3.584), (r + .029, -3.579), (r - .010, -3.576), (r - .045, -3.543), (.030, -3.522)], "tank"), at)
        circle(b, at @ T(0, 0, -3.579), 10, r + .016, .0145, hard=True)
        b.add(turn([(.014, -3.523), (.014, -3.487), (.023, -3.480), (.023, -3.458), (.010, -3.446), (.010, -3.43)], "machined", (0, 1)), at); b.add(pipe([(x, y, -3.468), (x + .055, y, -3.462)], .006, 5, "dark", (0, 1))); b.add(turn([(.018, -4.55), (.018, -4.474)], "machined", (1, 0)), at)        # vent cock, drain
        for a in (90, 210, 330):                             # legs
            m = at @ SPIN(radians(a)); b.add(block((r - .022, -.020, DECK + .013), (r + .008, .020, -4.30), "tank", .004, on=(2, 0)), m); b.add(block((r - .035, -.032, DECK - .002), (r + .045, .032, DECK + .012), "tank", .003, on=(2, 0)), m); b.add(stud(.011, 0, .009), m, T(r + .028, 0, DECK + .011))
        for z in KNOB:                                       # the pipes to the valves
            p, d = Vector((x, y, z)), Vector((FILTER - x, ALONG - y, 0)).normalized()
            b.add(turn([(.062, r - .02), (.062, r + .010), (.046, r + .022), (.046, .42)], "tank", (0, 0), n=16), aim(p, d))
    for z, s in zip(KNOB, (-1, 1)):                          # valve bodies: s is the side of the pipe
        at = T(FILTER, ALONG, z) @ (Matrix.Identity(4) if s > 0 else DOWN)
        b.add(turn([(.064, -.086), (.070, -.080), (.070, .070), (.052, .098), (.052, .137)], "machined", (1, 0)), at); flange(b, (FILTER, ALONG, JOIN[s > 0]), (0, 0, s), .050, 8, "machined", .018)
        circle(b, at @ T(0, 0, -.086) @ DOWN, 6, .052, .0095)
    z = sum(KNOB) / 2; b.add(turn([(.0135, KNOB[0] + .087), (.0135, z - .026, "dark"), (.029, z - .024, "dark"), (.029, z + .024, "dark"), (.0135, z + .026), (.0135, KNOB[1] - .087)], "machined", (0, 0)), T(FILTER, ALONG, 0))
    grip = [Vector((FILTER - .02, ALONG - .02, z)), Vector((FILTER - .10, ALONG - .13, z)), Vector((FILTER - .16, ALONG - .205, z + .035))]
    b.add(pipe(route(grip, .05, 30), .0105, 8, "dark")); b.add(turn([(.010, -.022), (.021, -.013), (.024, 0), (.021, .013), (.010, .022)], "dark"), T(*grip[-1]))
    gauge(b, (FILTER + .115, ALONG - .06, -3.44), .062, (FILTER + .045, ALONG, -3.51)); b.add(stud(.020, .045, .070, "machined"), T(FILTER, ALONG, -3.51), AFT)


# Valves -------------------------------------------------------------------------------------------------

def wafer(b, p, d, r, lever=True, thick=.034):
    """A flap held between two flanges: a valve with its lever, or a check valve with its weight."""
    big = 1.3 * r + .024; b.add(turn([(big, -thick / 2), (big, thick / 2)], "steel"), aim(p, d)); p = Vector(p)
    up = Vector((0, 0, 1)) if abs(d[2]) < .5 else Vector((0, -1, 0)); side = Vector(d).cross(up)
    if lever:
        b.add(turn([(.015, big - .01), (.015, big + .030), (.027, big + .032), (.027, big + .040)], "steel", (0, 1)), aim(p, up)); q = p + up * (big + .047)
        b.add(pipe([q - side * .02, q + side * .035, q + side * .15 + up * .02], .009, 5, "dark", (1, 1)))
    else:
        q = p + side * (big + .018); b.add(pipe([p + side * (big - .01), q + side * .012], .011, 8, "steel", (0, 1))); b.add(pipe([q - up * .03, q + up * .085], .008, 5, "dark", (1, 1))); b.add(turn([(.025, -.014), (.025, .014)], "dark"), aim(q + up * .085, up))


def temperature_valve(b):
    """Three ways: hot oil comes from the left and goes on to the cooler, or down past it. The diaphragm on top sets the share."""
    p = Vector((VALVE, FRONT, LOW)); at = T(*p)
    for d in ((-1, 0, 0), (1, 0, 0), (0, 0, -1)):
        flange(b, p + Vector(d) * .135, d, RM, 0, mat="steel"); b.add(turn([(.078, .02), (.070, .060), (RM, .090)], "steel", (0, 0)), aim(p, d))
    b.add(turn([(.050, -.080), (.084, -.034), (.090, 0), (.084, .034), (.072, .066), (.095, .082), (.095, .099), (.089, .104), (.095, .109), (.095, .122), (.091, .126), (.036, .129), (.030, .150)], "steel", (0, 1)), at)
    circle(b, at @ T(0, 0, .126), 8, .076, .0125, hard=True)
    for s in (-1, 1):                                        # yoke
        b.add(pipe(route([(s * .026, 0, .13), (s * .058, 0, .165), (s * .058, 0, .265), (s * .040, 0, .31)], .03, 30), .012, 8, "steel"), at)
    b.add(turn([(.0075, .14), (.0075, .205), (.020, .207), (.020, .232), (.0075, .234), (.0075, .31)], "steel", (0, 0)), at)
    b.add(turn([(.045, .296), (.095, .314), (.116, .331), (.135, .333), (.135, .344), (.129, .349), (.135, .354), (.135, .363), (.116, .368), (.088, .392), (.028, .404), (.028, .422)], "motor"), at)
    circle(b, at @ T(0, 0, .364), 10, .1245, .009)
    b.add(block((.055, -.036, .175), (.125, .030, .262), "motor", .006), at); b.add(turn([(.022, 0), (.022, .008), (.018, .010)], "steel", (0, 1)), at, T(.090, -.036, .222), NEAR)       # positioner
    b.add(pipe(route([(.115, .005, .255), (.115, .005, .300), (.175, .005, .300), (.175, .005, .440), (.0, .005, .440), (.0, .005, .42)], .022, 45), .0055, 5, "steel"), at)


def valves(b):
    for x in (MAIN, STANDBY):                                # behind each pump: a check valve, then a valve to shut it off
        y = ROW - .175; wafer(b, (x, y - .030, LOW), (0, -1, 0), RB, False, .058); wafer(b, (x, y - .078, LOW), (0, -1, 0), RB)
    wafer(b, (DC, ROW - .150 - .026, LOW), (0, -1, 0), RR, False, .050)
    for x in COOLERS:
        wafer(b, (x - .115, FRONT, -3.40), (0, 0, -1), RB)
    temperature_valve(b)


# Pipes ----------------------------------------------------------------------------------------------------

def polar(x, a, r):
    return Vector((x, -r * sin(radians(a)), r * cos(radians(a))))


front_z = lambda x: -2.56 - .05 * (x + 4.40) / 1.80
FRONT_IN, REAR_IN = (-4.785, 900 / 7), (4.42, 135.)          # where the supply enters the struts: x, angle
SEAT = {"front": 1.797, "rear": 1.877}                       # radius of the machined pads on the casing


def rise(x0, end, r):
    """Corners from the header at x0 up to the pad: sideways below the engine, up beside its support, along, and in through the strut."""
    p = polar(*end, r); return [Vector((x0, p.y, HEAD)), Vector((x0, p.y, p.z)), p, polar(*end, 1.70)]


# Corners of the lines. The pipes are bent along them, and the page lets the oil run along them.
TO_FRONT = [Vector((FILTER, ALONG, HEAD)), Vector((-4.47, ALONG, HEAD))] + rise(-4.47, FRONT_IN, 2.02)
TO_REAR = [Vector((FILTER, ALONG, HEAD)), Vector((4.26, ALONG, HEAD))] + rise(4.26, REAR_IN, 2.03)
FROM_FRONT = [(-4.785, 0, -1.74), (-4.785, 0, -2.0), (-4.40, 0, -2.012), (-4.40, 0, front_z(-4.40)), (BASKET[0], 0, front_z(BASKET[0])), (BASKET[0], 0, -3.90)]
FROM_REAR = [polar(4.42, 195, 1.80), polar(4.42, 195, 1.98), (4.22, BACK, -2.16), (4.22, BACK, back_z(4.22)), (-3.10, BACK, back_z(-3.10)), (-3.10, BACK, -3.95)]
BESIDE, OVER = -.588, -2.462                                 # y, z of the lift lines, clipped to the header
LIFT_FRONT = [(HUB[0] - .065, *HUB[1:]), (HUB[0] - .13, *HUB[1:]), (HUB[0] - .13, BESIDE, OVER), (-4.385, BESIDE, OVER), (-4.385, polar(0, FRONT_IN[1], 1.93).y, OVER), Vector((-4.385, 0, 0)) + polar(0, FRONT_IN[1], 1.93), polar(-4.69, FRONT_IN[1], 1.93), polar(-4.69, FRONT_IN[1], 1.74)]
LIFT_REAR = [(HUB[0] + .065, *HUB[1:]), (HUB[0] + .13, *HUB[1:]), (HUB[0] + .13, BESIDE, OVER), (4.345, BESIDE, OVER), (4.345, polar(0, 135, 1.90).y, OVER), polar(4.345, 135, 1.90), polar(4.345, 135, 1.80)]


def pad(b, x0, x1, angle, lo, hi, half):
    """A machined pad on the casing, where the pipes go through."""
    outline = lambda e: soft([(x0 + e, -half + e, half * .9), (x1 - e, -half + e, half * .9), (x1 - e, half - e, half * .9), (x0 + e, half - e, half * .9)], 4)
    b.add(loft([[(p, q, z) for p, q in outline(e)] for z, e in ((lo, 0), (hi - .006, 0), (hi, .006))], "oilpipe", (0, 1)), turned(angle))


def supply(b):
    n, up, down = NECK(RM), Vector((0, 0, 1)), Vector((0, 0, -1)); left, right, back = Vector((-1, 0, 0)), Vector((1, 0, 0)), Vector((0, 1, 0))
    spot = lambda x, y=FRONT, z=LOW: Vector((x, y, z))
    for x in (MAIN, STANDBY):                                # from the pumps into the collecting pipe
        y = ROW - .175 - .096; flange(b, (x, y, LOW), back, RB, 0); b.add(pipe([(x, y - NECK(RB), LOW), (x, FRONT, LOW)], RB, bury=(0, RM + .019))); tee(b, spot(x), back, RM, RB)
    b.add(turn([(.022, -RM * .9), (RM * .8, -.022), (RM, 0)], "oilpipe", (1, 0)), T(STANDBY - .10, FRONT, LOW), AFT); pair(b, spot(.50), right, RM)
    for a, c in ((STANDBY - .10, .50 - n), (.50 + n, VALVE - .135 - n)):
        b.add(pipe([spot(a), spot(c)], RM))
    a, c = (x - .115 for x in COOLERS); shut, gap = -3.40, .017
    for d in (left, right, down):                            # round the temperature valve
        flange(b, spot(VALVE) + d * .135, -d, RM, reach=.018)
    b.add(pipe(route([spot(VALVE + .135 + n), spot(c), spot(c, FRONT, shut + gap + NECK(RB))], .085, 22.5), RM - .002)); b.add(pipe([spot(a), spot(a, FRONT, shut + gap + NECK(RB))], RB, bury=(RM + .019, 0))); tee(b, spot(a), down, RM, RB)
    for x in (a, c):                                         # in at the upper port, out at the lower one
        flange(b, spot(x, FRONT, shut + gap), down, RB, reach=2 * gap + .018); flange(b, spot(x, FRONT, shut - gap), up, RB, 0)
        for z in (HIGH_PORT, LOW_PORT):
            flange(b, spot(x, FACE, z), back, RB)
        b.add(pipe(route([spot(x, FRONT, shut - gap - NECK(RB)), spot(x, FRONT, HIGH_PORT), spot(x, FACE - NECK(RB), HIGH_PORT)], .085, 22.5), RB))
    b.add(pipe(route([spot(c, FACE - NECK(RB), LOW_PORT), spot(c, FRONT, LOW_PORT), spot(c, FRONT, FEED), spot(VALVE, FRONT, FEED), spot(VALVE, FRONT, LOW - .135 - n)], .09, 22.5), RM - .002))       # coolers and bypass meet
    b.add(pipe(route([spot(a, FACE - NECK(RB), LOW_PORT), spot(a, FRONT, LOW_PORT), spot(a, FRONT, FEED)], .085, 22.5), RB, bury=(0, RM + .019))); tee(b, spot(a, FRONT, FEED), up, RM, RB)
    b.add(pipe(route([spot(FILTER, FRONT, FEED), spot(FILTER, ALONG, FEED), spot(FILTER, ALONG, JOIN[0] - NECK(RB))], .075, 22.5), RB, bury=(RM + .019, 0))); tee(b, spot(FILTER, FRONT, FEED), back, RM, RB); flange(b, spot(FILTER, ALONG, JOIN[0]), up, RB, 0)
    # out of the filter, up to the header
    flange(b, spot(FILTER, ALONG, JOIN[1]), down, RB, 0); tee(b, spot(FILTER, ALONG, HEAD), down, RM, RB)
    b.add(pipe([spot(FILTER, ALONG, JOIN[1] + NECK(RB)), spot(FILTER, ALONG, HEAD)], RB, bury=(0, RM + .019)))
    joint, m = (-3.62, 3.60), NECK(RR)                       # there the header narrows to the risers
    b.add(pipe([spot(joint[0] + n, ALONG, HEAD), spot(joint[1] - n, ALONG, HEAD)], RM))
    for x, d, line, end, seat, z in ((joint[0], left, TO_FRONT, FRONT_IN, SEAT["front"], -1.80), (joint[1], right, TO_REAR, REAR_IN, SEAT["rear"], -1.86)):
        pair(b, spot(x, ALONG, HEAD), d, RM); b.add(turn([(RM, n), (RM, n + .01), (RR, n + .07)], "oilpipe", (0, 0)), aim(spot(x, ALONG, HEAD), d))
        up_, inward = Vector((*line[3][:2], z)), -polar(0, end[1], 1); pair(b, up_, up, RR, 6); flange(b, polar(*end, seat), inward, RR, 6)
        b.add(pipe(route([spot(x, ALONG, HEAD) + d * (n + .07), line[1], line[2], up_ - up * m], .095, 22.5), RR)); b.add(pipe(route([up_ + up * m, line[3], line[4], polar(*end, seat + m)], .078, 22.5), RR))
        s = d.x; x, y = line[3][:2]; z = -2.182; b.add(turn([(RR + .007, -.016), (RR + .007, .016)], "dark", (0, 0)), T(x, y, z))       # clamped to the support beam of the engine
        b.add(block((x + s * .03, y - .012, z - .015), (x + s * .24, y + .075, z + .006), "dark", .004)); b.add(stud(.014, 0, .010), T(x + s * .20, y + .045, z + .006))
    pad(b, -4.862, -4.645, FRONT_IN[1], 1.70, SEAT["front"], .070); pad(b, 4.300, 4.500, REAR_IN[1], 1.76, SEAT["rear"], .070)
    # the emergency pump feeds the header past cooler and filter
    y = ROW - .150 - .050; flange(b, (DC, y, LOW), back, RR, 0); b.add(pipe(route([(DC, y - m, LOW), (DC, ALONG, LOW), (DC, ALONG, HEAD)], .09, 22.5), RR, bury=(0, RM + .019))); tee(b, (DC, ALONG, HEAD), down, RM, RR)
    gauge(b, (.76, FRONT - .02, LOW + .155), .052, (.76, FRONT, LOW + .04)); b.add(stud(.018, RM - .004, RM + .020, "oilpipe"), T(*spot(.76)))


def drains(b):
    m, up = NECK(RD), Vector((0, 0, 1))
    for line, slope, low, joints in ((FROM_FRONT, front_z, -2.335, ()), (FROM_REAR, back_z, -2.275, (2.10,))):
        line = [Vector(p) for p in line]; x, y = line[-1][:2]; entry = Vector((x, y, TOP + .125)); drop = Vector((*line[3][:2], low)); rear = line[0].x > 0
        seat = polar(4.42, 195, SEAT["rear"]) if rear else Vector((-4.785, 0, -SEAT["front"])); out = (line[1] - line[0]).normalized()
        flange(b, seat, -out, RD, 10); b.add(turn([(.155, SEAT["rear"] - .10 if rear else 1.69), (.155, seat.yz.length - .005), (.150, seat.yz.length)], "oilpipe", (0, 1)), T(seat.x, 0, 0), turned(195 if rear else 180))
        b.add(pipe(route([seat + out * m, line[1], line[2], drop + up * m], .16, 22.5), RD))
        stops = [drop - up * m, line[3]]                     # flanges in the long run
        for q in joints:
            q = Vector((q, y, slope(q))); d = (line[4] - line[3]).normalized(); pair(b, q, d, RD, 10); b.add(pipe(route(stops + [q - d * m], .16, 22.5), RD)); stops = [q + d * m]
        b.add(pipe(route(stops + [line[4], entry + up * m], .16, 22.5), RD)); pair(b, drop, up, RD, 10); pair(b, entry, up, RD, 10)
        b.add(turn([(RD + .040, .0), (RD + .040, .012), (RD, .014), (RD, entry.z - TOP - .02 - m)], "oilpipe", (0, 0)), T(x, y, TOP + .02)); b.add(pipe([(x, y, TOP - .03), line[5]], RD))      # into the tank
        q = 3.30 if rear else -3.80; at = T(q, y, slope(q))    # a window to see the oil run
        b.add(turn([(RD, -.075), (RD + .014, -.066), (RD + .014, .066), (RD, .075)], "oilpipe", (0, 0)), at, AFT)
        b.add(turn([(.060, .06), (.060, RD + .034), (.037, RD + .034, "dark"), (.034, RD + .022)], "oilpipe", (0, 1)), at, NEAR); circle(b, at @ NEAR @ T(0, 0, RD + .034), 6, .0485, .0075)


def lift_lines(b):
    for line in (LIFT_FRONT, LIFT_REAR):
        line = [Vector(p) for p in line]; b.add(pipe(route(line, .05, 30), RL))
        for p, d in ((line[0], line[1] - line[0]), (line[-1] + (line[-2] - line[-1]).normalized() * (.057 if line[0].x > line[1].x else .077), line[-2] - line[-1])):       # unions
            b.add(nut(.026, 1, False), aim(p, d)); b.add(turn([(.020, .015), (.020, .034), (RL, .037)], "oilpipe", (0, 0)), aim(p, d))
    for x in LIFT:                                           # from the pumps to the block
        s = .034 if x > HUB[0] else -.034; z = TOP + .150 + .074
        b.add(pipe(route([(x, -.525, z), (x, -.525, HUB[2] - .10), (HUB[0] + s, -.525, HUB[2] - .10), (HUB[0] + s, HUB[1], HUB[2] - .10), (HUB[0] + s, HUB[1], HUB[2] - .036)], .03, 30), RL * .85)); b.add(stud(.020, -.004, .016), T(x, -.525, z)); b.add(stud(.019, .032, .052), T(HUB[0] + s, *HUB[1:]), DOWN)
    for x in (-4.0, -3.15, -2.45, -.60, .30, 1.20, 2.15, 2.95, 3.95):         # clips that hold the lines to the header
        r = RM if -3.6 < x < 3.6 else RR; b.add(turn([(r + .005, -.012), (r + .005, .012)], "dark", (0, 0)), T(x, ALONG, HEAD), AFT)
        way = Vector((0, BESIDE - ALONG, OVER - HEAD)); b.add(block((-.012, -.024, r - .002), (.012, .024, way.length + .022), "dark", .004), T(x, ALONG, HEAD), Matrix.Rotation(way.angle(Vector((0, 0, 1))), 4, "X"))


# The moving oil ---------------------------------------------------------------------------------------------

def lines():
    """Lines for the page, through the middle of the pipes: a point at both ends of every bend and at least one for each unit of length."""
    def run(name, flow, points, r, bend=.09, step=90):
        p = route(points, bend, step); out = [p[0]]
        for a, c in zip(p, p[1:]):
            n = max(1, ceil((c - a).length / 1.05)); out += [a.lerp(c, i / n) for i in range(1, n + 1)]
        kit.current(name, flow, [q for i, q in enumerate(out) if i == 0 or (q - out[i - 1]).length > .004], part="oil", width=r)
    a, pot = COOLERS[0] - .115, POTS[0]
    pumped = [(MAIN, ROW, FLOOR + .19), (MAIN, ROW, LOW), (MAIN, FRONT, LOW), (a, FRONT, LOW), (a, FRONT, HIGH_PORT), (a, FACE + .20, HIGH_PORT), (a, FACE + .20, LOW_PORT), (a, FRONT, LOW_PORT), (a, FRONT, FEED), (FILTER, FRONT, FEED),
              (FILTER, ALONG, FEED), (FILTER, ALONG, KNOB[0]), (pot, -.10, KNOB[0]), (pot, -.10, KNOB[1]), (FILTER, ALONG, KNOB[1])]
    f, r = FRONT_IN, REAR_IN
    run("oil.supply.front", "oil supply", pumped + TO_FRONT[:-1] + [polar(*f, .36), polar(-4.74, f[1], .19)], RR)
    run("oil.supply.rear", "oil supply", pumped + TO_REAR[:-1] + [polar(*r, .60), polar(4.30, 135, .19)], RR)
    run("oil.return.front", "oil return", [(-4.74, 0, -.19), (-4.785, 0, -.36)] + FROM_FRONT[1:], RD, .16, 45)
    run("oil.return.rear", "oil return", [polar(4.30, 195, .19), polar(4.42, 195, .60)] + FROM_REAR[1:], RD, .16, 45)
    pumped = lambda i, s: [(LIFT[i], -.525, TOP + .15), (LIFT[i], -.525, HUB[2] - .10), (HUB[0] + s, HUB[1], HUB[2] - .10), (HUB[0] + s, *HUB[1:])]
    run("oil.lift.front", "oil lift", pumped(0, -.034) + LIFT_FRONT[1:-1] + [polar(-4.69, f[1], .40), polar(-4.70, 150, .30), (-4.74, 0, -.175)], RL, .05)
    run("oil.lift.rear", "oil lift", pumped(1, .034) + LIFT_REAR[1:-1] + [polar(4.345, 135, .62), polar(4.29, 150, .32), (4.29, 0, -.175)], RL, .05)
    spare = [(DC, ROW, FLOOR + .20), (DC, ROW, LOW), (DC, ALONG, LOW), (DC, ALONG, HEAD)]
    run("oil.emergency.front", "oil emergency", spare + TO_FRONT[1:-1] + [polar(*f, .36), polar(-4.74, f[1], .19)], RR)
    run("oil.emergency.rear", "oil emergency", spare + TO_REAR[1:-1] + [polar(*r, .60), polar(4.30, 135, .19)], RR)
    x, y, _ = BASKET
    run("oil.inside.main", "oil inside", [(x, y, -3.92), (x + .02, y - .05, -4.22), (x + .30, -.40, -4.30), (BAFFLE - .10, -.66, -4.26), (BAFFLE + .30, -.62, -4.28), (-.90, -.38, -4.40), (-.20, -.12, -4.52), (MAIN - .04, ROW - .02, -4.54), (MAIN, ROW, FLOOR + .19)], .05, .25, 30)
    run("oil.inside.rear", "oil inside", [(-3.10, BACK, -3.98), (-3.04, BACK - .06, -4.28), (-2.86, .05, -4.38), (-2.62, -.42, -4.36), (BAFFLE - .08, -.76, -4.36), (BAFFLE + .4, -.72, -4.36), (-.95, -.50, -4.44), (-.30, -.20, -4.54), (MAIN - .05, ROW - .05, -4.55), (MAIN, ROW, FLOOR + .19)], .05, .25, 30)


def finish(b):
    """One object for the whole kind. Soft solids lose their hard edges; big flat faces keep their own normal beside the small roundings."""
    o, smooth = b.emit(smooth=50), []
    for g, _ in b.items:
        smooth += [isinstance(g, Soft)] * len(g[0])
    for e in o.data.edges:
        if smooth[e.vertices[0]]:
            e.use_edge_sharp = False
    old = o.data; o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); bpy.data.meshes.remove(old); o.data.name = o.name
    return o


def build():
    light, kit.WEB = kit.WEB, False                          # there is only one version
    b = {k: Bin("oil.body" if k == "oil" else k.replace(" ", "."), "oil", k) for k in ("oil tank", "oil", "oil pump", "emergency pump", "lift pump", "mist fan", "oil cooler", "oil filter", "oil valve", "oil supply", "oil return", "lift line")}
    tank(b["oil tank"], b["oil"])
    pump(b["oil pump"], MAIN); pump(b["oil pump"], STANDBY); dc_pump(b["emergency pump"]); lift_pumps(b["lift pump"]); mist(b["mist fan"])
    for x in COOLERS:
        cooler(b["oil cooler"], x)
    twin_filter(b["oil filter"]); valves(b["oil valve"]); supply(b["oil supply"]); drains(b["oil return"]); lift_lines(b["lift line"])
    for one in b.values():
        o = finish(one)
        if one.kind == "oil":
            o.visible_shadow = False                         # else the walls and all that hangs in the oil would bake black
    lines(); kit.WEB = light


if __name__ == "__main__":
    kit.clear(); build()
    stand_in = kit.kind(kit.mesh("stand.in", [(0, 0, 50), (1, 0, 50), (0, 1, 50)], [(0, 1, 2)], "steel", "rotor"), "shaft")       # shade_ends() bakes the rotor first and stops without one
    kit.shade_ends(); bpy.data.objects.remove(stand_in); kit.export(sys.argv[1])
