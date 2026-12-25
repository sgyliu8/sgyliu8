"""The high-pressure turbine (1 stage), the low-pressure turbine (4 stages), the rotor behind s = .425 and the exhaust.

Everything here is drawn in (x, angle, r): x along the engine, angle about the axis, r from the axis. A blade row is one
mesh and one ring rule. Rotor blades stand on discs with fir-tree roots; between the discs run spacers with seal fins
under the vanes' inner rings. The last two rows carry interlocking tip shrouds under a stepped seal ring."""
from math import sqrt

import bmesh
import kit
from kit import *

SPACER, ROOT = .53, .592                                     # radius of the rotor between the discs; bottom of the blade roots
DRUM = lambda x: hub(S(x)) - .10                             # rotor under the burners
RIM = .024                                                   # thickness of a blade platform


class Row:
    """One stage: the numbers of its vanes and rotor blades. Lengths in engine units, x is the middle of the rotor row."""

    def __init__(self, s, vanes, blades, chord, vane, flow, load, react, thick, taper=1., first=False, shroud=False, mat="ceramic"):
        self.x, self.nv, self.nb, self.c, self.first, self.shroud, self.mat = X(s), vanes, blades, chord, first, shroud, mat
        self.v0, self.v1 = vane                              # front and back edge of the vanes
        self.thick, self.taper = thick, taper
        self.rm = (hub(s) + casing(s)) / 2
        self.angles = lambda r: triangles("turbine", r, self.rm, flow, load, react)
        self.p0, self.p1 = self.x - chord / 2 - .015, self.x + chord / 2 + .013      # blade platform
        self.d0, self.d1 = self.p0 + .012, self.p1 - .012    # disc rim


def stages():
    return [
        Row(HP[0], 40, 52, .166, (.440, .582), .50, 1.45, .45, (.19, .13), first=True),
        Row(LP[0], 40, 54, .170, (2.142, 2.300), .52, 1.40, .45, (.18, .11), first=True),
        Row(LP[1], 40, 56, .172, (2.566, 2.752), .55, 1.35, .46, (.17, .09), .95),
        Row(LP[2], 40, 58, .176, (3.036, 3.222), .60, 1.20, .48, (.15, .055), .80, shroud=True, mat="cast"),
        Row(LP[3], 40, 56, .180, (3.506, 3.692), .68, 1.00, .50, (.14, .045), .72, shroud=True, mat="cast"),
    ]


# Shapes ------------------------------------------------------------------------------------------

class Solid:
    """Collects points and faces of one part."""

    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def loft(self, loops, caps=(True, True), strip=False, mat=0):
        """Skin over loops with equally many points; `strip` closes an aerofoil from nose to tail instead of with one big face."""
        b, k, count = len(self.v), len(loops[0]), len(self.f)
        for l in loops:
            self.v += l
        for j in range(len(loops) - 1):
            self.f += [(b + j * k + i, b + j * k + (i + 1) % k, b + (j + 1) * k + (i + 1) % k, b + (j + 1) * k + i) for i in range(k)]
        for on, j in zip(caps, (0, len(loops) - 1)):
            q = b + j * k
            if on and strip:
                n = k // 2
                self.f += [(q, q + 1, q + k - 1)] + [(q + i, q + i + 1, q + k - i - 1, q + k - i) for i in range(1, n - 1)] + [(q + n - 1, q + n, q + n + 1)]
            elif on:
                self.f.append(tuple(range(q, q + k)))
        self.m += [mat] * (len(self.f) - count)
        return self

    def done(self, name, mats, part, spins=False, smooth=32, soften=0.):
        mats = mats if isinstance(mats, (list, tuple)) else [mats]
        o = mesh(name, self.v, self.f, mats[0], part, None, spins)
        for m in mats[1:]:
            o.data.materials.append(material(m))
        o.data.polygons.foreach_set("material_index", self.m)
        outward(o)
        if soften and not kit.WEB:
            bevel(o, soften, 2, 40)
            applied = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear(); o.data = applied
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=radians(smooth))
        return o


pick = lambda hero, web: web if kit.WEB else hero            # ask kit.WEB each time: it changes after the import
at = lambda x, q, r: (x, -r * sin(q), r * cos(q))            # q in radians


def foil(chord, a_in, a_out, thick, n, tail=.010, nose=.30, bend=1.35):
    """One turbine section, (x, t) points around it: a round nose, a thin tail, more of the turning in the front half.
    Returns the points, the direction outwards at each, and how far each may be moved inwards."""
    m = 60
    turn = lambda k: tan(radians(a_in + (a_out - a_in) * (1 - (1 - k) ** bend)))
    line, length = [(0., 0.)], [0.]
    for i in range(m):
        d = turn((i + .5) / m) * chord / m
        line.append((line[-1][0] + chord / m, line[-1][1] + d)); length.append(length[-1] + sqrt((chord / m) ** 2 + d * d))
    total = length[-1]

    def on(u):                                               # point and direction of the middle line at the share u of its length
        g = u * total; i = max(1, next((j for j, l in enumerate(length) if l >= g - 1e-12), m))
        k = (g - length[i - 1]) / (length[i] - length[i - 1]); (x0, y0), (x1, y1) = line[i - 1], line[i]
        d = turn((i - 1 + k) / m); w = sqrt(1 + d * d)
        return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, 1 / w, d / w

    def half(u):
        if u < nose:
            return thick * total / 2 * sqrt(max(0, 1 - (1 - u / nose) ** 2)) ** .92
        k = (u - nose) / (1 - nose)
        return total * (thick / 2 * (1 - k ** 1.55 * (1.55 - .55 * k)) + tail * k)
    us = [nose * (1 - cos(pi / 2 * i / (n * .5))) for i in range(int(n * .5) + 1)]
    rest = n - len(us)
    us += [nose + (1 - nose) * (1 - .55 * (tail * 1.2)) * ((i + 1) / rest) ** .95 for i in range(rest)] + [1.]
    up, low, room = [], [], []
    for u in us:
        x, y, c, s = on(u); h = 0 if u == 1. else half(u)
        up.append((x - h * s, y + h * c)); low.append((x + h * s, y - h * c)); room.append(max(half(min(u, .999)), half(nose) if u < nose else 0))
    pts = up + low[-2:0:-1]; room = room + room[-2:0:-1]
    ax = chord / 2; ay = sum(p[1] for p in pts) / len(pts)   # stacked on the middle of the section
    pts = [(x - ax, y - ay) for x, y in pts]
    k, out = len(pts), []
    for i in range(k):
        (x0, y0), (x1, y1) = pts[i - 1], pts[(i + 1) % k]
        w = sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2) or 1
        out.append((-(y1 - y0) / w, (x1 - x0) / w))
    return pts, out, room


def grown(section, d):
    """The section moved outwards by d: fillets at the platforms (d > 0), the pocket in a blade tip (d < 0)."""
    pts, out, room = section
    return [(x + nx * max(d, -.6 * r), y + ny * max(d, -.6 * r)) for (x, y), (nx, ny), r in zip(pts, out, room)]


def aerofoil(solid, x0, sections, inner, outer, spans, fillet=(0, 0), pocket=0., mat=0):
    """A blade between the surfaces inner(x) and outer(x). sections(f) gives the profile at the share f of the height."""
    stations = [(i / spans, 0.) for i in range(spans + 1)]
    height = outer(x0) - inner(x0)
    if not kit.WEB:
        for end, big in enumerate(fillet):
            if big:
                cut = [(big * (1 - cos(pi / 2 * i / 4)), big * (1 - sin(pi / 2 * i / 4))) for i in range(5)]     # (height above the platform, how much wider)
                edge = big / height
                stations = [q for q in stations if (q[0] > edge * 1.2 if not end else q[0] < 1 - edge * 1.2)]
                extra = [((h / height if not end else 1 - h / height), d) for h, d in cut]
                stations = sorted(stations + extra)
    loops = []

    def place(points, f, drop=0.):
        loop = []
        for a, t in points:
            x = x0 + a; r = inner(x) + f * (outer(x) - inner(x)) - drop
            loop.append(at(x, t / r, r))
        return loop
    for f, d in stations:
        loops.append(place(grown(sections(f), d), f))
    if pocket and not kit.WEB:
        tip = sections(1.)
        loops += [place(grown(tip, -pocket), 1.), place(grown(tip, -pocket * 1.15), 1., .018)]
    solid.loft(loops, strip=True, mat=mat)


def prism(solid, x0, x1, edges, bottom, top, half, arcs=1, stations=2, mat=0):
    """A block between two radii, `half` radians wide to each side of the line edges(x): a blade platform or a shroud."""
    loops = []
    for i in range(stations):
        x = x0 + (x1 - x0) * i / (stations - 1); mid = edges(x)
        qs = [mid - half + 2 * half * j / arcs for j in range(arcs + 1)]
        loops.append([at(x, q, bottom(x)) for q in qs] + [at(x, q, top(x)) for q in reversed(qs)])
    solid.loft(loops, mat=mat)


def root(solid, x0, x1, top, low, width, mat=0):
    """A fir-tree root: three pairs of teeth, narrower towards the axis."""
    lobes = pick(3, 2); side = []; h = (top - low) / lobes
    for i in range(lobes):
        w = width / 2 * (1 - .23 * i * 3 / lobes); r = top - i * h
        if kit.WEB:
            side += [(w * .72, r), (w, r - h * .55)]
        else:
            side += [(w * .68, r), (w * .68, r - h * .18), (w, r - h * .48), (w, r - h * .66), (w * .62, r - h * .96)]
    side.append((side[-1][0] * .75, low))
    loop = [(-t, r) for t, r in side] + [(t, r) for t, r in reversed(side)]
    solid.loft([[at(x, t / r, r) for t, r in loop] for x in (x0, x1)], mat=mat)


def nut(solid, x, r, size, height, mat=0, stud=True):
    """A hexagon nut whose axis runs along the engine; negative height: it points against the flow."""
    ring_ = lambda x, a, k, turn=0: [(x, a * cos(2 * pi * i / k + turn), r + a * sin(2 * pi * i / k + turn)) for i in range(k)]
    if kit.WEB:
        solid.loft([ring_(x, size, 6), ring_(x + height, size, 6)], (False, True), mat=mat); return
    solid.loft([ring_(x, size, 6), ring_(x + .85 * height, size, 6), ring_(x + height, size * .86, 6)], mat=mat)
    if stud:
        solid.loft([ring_(x + .5 * height, size * .52, 10), ring_(x + 1.45 * height, size * .52, 10), ring_(x + 1.6 * height, size * .40, 10)], mat=mat)


def dot(solid, centre, normal, size, k=8, mat=0):
    """A small flat disc just above a surface: the mouth of a cooling hole."""
    n = Vector(normal).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); c = Vector(centre) + n * .0008
    first = len(solid.v)
    solid.v += [tuple(c + a * size * cos(2 * pi * i / k) + b * size * sin(2 * pi * i / k)) for i in range(k)]
    solid.f.append(tuple(range(first, first + k))); solid.m.append(mat)


def soft(profile, radius=.006, steps=3, closed=True):
    """Round the corners of a turned profile (hero only): the light catches them."""
    if kit.WEB:
        return profile
    out, k = [], len(profile)
    for i, p in enumerate(profile):
        a, b = Vector(profile[i - 1]), Vector(profile[(i + 1) % k]); p = Vector(p)
        if not closed and i in (0, k - 1):
            out.append(tuple(p)); continue
        u, v = a - p, b - p
        if u.length < 1e-6 or v.length < 1e-6 or abs(u.angle(v) - pi) < .25:
            out.append(tuple(p)); continue
        c = min(radius, .42 * u.length, .42 * v.length); u, v = p + u.normalized() * c, p + v.normalized() * c
        out += [tuple(u.lerp(p, t).lerp(p.lerp(v, t), t)) for t in [j / steps for j in range(steps + 1)]]
    return out


def track(f, x0, x1, n, up=0.):
    """Points along a contour f(s), moved outwards by `up`."""
    return [(x0 + (x1 - x0) * i / n, f(S(x0 + (x1 - x0) * i / n)) + up) for i in range(n + 1)]


def joined(objects, name):
    """Several parts of the same material and the same casing half as one object: one draw call in the browser."""
    out, halves = [], {}
    for o in objects:
        halves.setdefault(o["part"], []).append(o)
    for part, same in halves.items():
        b, spins, mats = bmesh.new(), same[0]["spins"], list(same[0].data.materials)
        for o in same:
            b.from_mesh(o.data)
        me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
        for m in mats:
            me.materials.append(m)
        me.shade_smooth(); me.set_sharp_from_angle(angle=radians(32))
        for o in same:
            bpy.data.objects.remove(o)
        one = bpy.data.objects.new(f"{name}.{part}", me); bpy.context.scene.collection.objects.link(one)
        one["part"], one["spins"] = part, spins
        out.append(one)
    return out


def segments(name, profile, count, phase, slant, mat, gap=.0035):
    """A standing ring made of `count` segments with thin joints along slant(x) (radians). In the browser: one plain ring."""
    if kit.WEB:
        return shell_lathe(name, profile, mat, segments=96)
    out, middle = [], sum(r for _, r in profile) / len(profile)
    for part, start, sweep in kit.SHELLS:
        solid, pitch, arcs = Solid(), 360 / count, 4
        lo, hi = radians(start), radians(start + sweep)
        first = phase - pitch * int((phase - start) / pitch + 2)
        for i in range(count + 4):
            a = radians(first + i * pitch); h = radians(pitch) / 2 - gap / 2 / middle
            edge = lambda x, k: min(hi, max(lo, a + slant(x) + h * k))
            if all(edge(x, 1) <= lo + 1e-4 or edge(x, -1) >= hi - 1e-4 for x, _ in profile):
                continue
            solid.loft([[at(x, edge(x, -1 + 2 * j / arcs), r) for x, r in profile] for j in range(arcs + 1)])
        out.append(solid.done(f"{name}.{part}", mat, part))
    return out


def place_vanes(o, count, phase, reach):
    """Vanes go round with the casing; none of them sticks out of the cut in the picture. In the browser the ring is complete."""
    return shell_ring(o, count, phase, 0 if kit.WEB else reach)


# Rows --------------------------------------------------------------------------------------------

def tip(row):
    """Outer end of the rotor blade: just below the casing, or the lower side of the shroud."""
    if not row.shroud:
        return lambda x: casing(S(x)) - .012
    return lambda x: casing(S(row.x)) - .062 + .16 * (x - row.x)


def rotor_row(i, row):
    n, spans = pick(22, 13), pick(12 if not row.shroud else 18, 6 if not row.shroud else 9)
    inner, outer = (lambda x: hub(S(x))), tip(row)
    cache = {}

    def section(f):
        if f not in cache:
            r = inner(row.x) + f * (outer(row.x) - inner(row.x)); a, b = row.angles(r)[:2]
            chord = row.c * (1 + (row.taper - 1) * f)
            cache[f] = foil(chord, a, b, row.thick[0] + (row.thick[1] - row.thick[0]) * f ** .8, n, nose=.27)
        return cache[f]
    b = Solid()
    aerofoil(b, row.x, section, inner, outer, spans, (.009, .008 if row.shroud else 0), 0 if row.shroud else .0065)
    # platform: its sides follow the blade's own curve a little, as the neighbours must fit
    pts = section(0.)[0]; k = len(pts) // 2
    mid = sorted(((pts[j][0] + pts[-j][0]) / 2, (pts[j][1] + pts[-j][1]) / 2) for j in range(1, k)); r0 = hub(S(row.x))

    def curve(x):
        a = min(max(x - row.x, mid[0][0]), mid[-1][0])
        j = max(1, next((j for j, p in enumerate(mid) if p[0] >= a), len(mid) - 1))
        (x0, y0), (x1, y1) = mid[j - 1], mid[j]
        return .75 * (y0 + (y1 - y0) * (a - x0) / ((x1 - x0) or 1)) / r0
    half = pi / row.nb - pick(.0016, .0) / r0
    prism(b, row.p0, row.p1, curve, lambda x: inner(x) - RIM * .62, inner, half, pick(3, 1), pick(12, 4))
    metal = Solid()
    if not kit.WEB:                                          # the lip under the platform and the root, bare metal
        prism(metal, row.p0 + .007, row.p1 - .007, curve, lambda x: inner(x) - RIM * 1.25, lambda x: inner(x) - RIM * .55, half * .97, 2, 10)
        root(metal, row.d0 - .005, row.d1 + .005, inner(row.x) - RIM, ROOT, .66 * 2 * pi * .63 / row.nb)
    else:
        root(b, row.d0 - .004, row.d1 + .004, inner(row.x) - RIM * .6, ROOT, .66 * 2 * pi * .63 / row.nb)
    phase = 5 + 1.7 * i
    if row.shroud and kit.WEB:
        shroud(b, row, outer)
    out = [kind(ring(b.done(f"turbine.blade{i}", row.mat, "rotor", True, soften=.0018), row.nb, phase), "blade")]
    if metal.v:
        out.append(kind(ring(metal.done(f"turbine.root{i}", "alloy", "rotor", True, soften=.0015), row.nb, phase), "blade"))
    if row.shroud and not kit.WEB:
        band = Solid(); shroud(band, row, outer)
        out.append(kind(ring(band.done(f"turbine.shroud{i}", row.mat, "rotor", True, soften=.0015), row.nb, phase), "blade"))
    if i == 0 and not kit.WEB:
        holes(row, section, inner, outer, phase)
    return out


def fins(row):
    """Axial places of the two fins on a shroud, and the radius of each fin's edge. The lands above them stay inside casing(s)."""
    return [(row.x + d, casing(S(row.x + d - .034)) - .0065) for d in (-.040, .040)]


def shroud(solid, row, outer):
    """A shroud segment with Z-shaped sides that lock into the neighbours, and two seal fins."""
    w = row.c * .5 + .004
    r1 = outer(row.x); half = pi / row.nb - pick(.0014, .0018) / r1
    zig = [(-w, .062), (-.020, .036), (.020, -.036), (w, -.062)]

    def side(x):
        a = x - row.x
        for (x0, t0), (x1, t1) in zip(zig, zig[1:]):
            if a <= x1 + 1e-9:
                return (t0 + (t1 - t0) * (a - x0) / (x1 - x0)) / r1
        return zig[-1][1] / r1
    top = lambda x: outer(x) + .016
    arcs = pick(4, 2)
    marks = [row.x + x for x, _ in zig] if kit.WEB else [row.x + x for x in (-w, -.055, -.020, 0, .020, .055, w)]

    def strip(marks, low, high):
        loops = []
        for x in marks:
            m = side(x); qs = [m - half + 2 * half * j / arcs for j in range(arcs + 1)]
            loops.append([at(x, q, low(x)) for q in qs] + [at(x, q, high(x)) for q in reversed(qs)])
        solid.loft(loops)
    strip(marks, lambda x: outer(x) - .001, top)
    for x, r in fins(row):
        foot, edge = .0085, .0025
        qs = [side(x) - half + 2 * half * j / arcs for j in range(arcs + 1)]
        ring_ = lambda q: [at(x - foot, q, top(x) - .002), at(x - edge - .002, q, r - .004), at(x - edge, q, r), at(x + edge, q, r), at(x + edge + .002, q, r - .004), at(x + foot, q, top(x) - .002)]
        solid.loft([ring_(q) for q in qs])


def holes(row, section, inner, outer, phase):
    """Film cooling: three rows of holes about the leading edge."""
    s = Solid()
    for share, shift in ((1, 0), (4, .5), (-4, .5)):
        for j in range(9):
            f = .08 + .84 * (j + shift) / 9.5
            pts, out, _ = section(round(f, 4)); a, t = pts[share]; na, nt = out[share]
            r = inner(row.x + a) + f * (outer(row.x + a) - inner(row.x + a)); q = t / r
            dot(s, at(row.x + a, q, r), (na, -nt * cos(q), -nt * sin(q)), .0036)
    kind(ring(s.done("turbine.holes", "dark", "rotor", True), row.nb, phase), "blade")


def vane_mesh(solid, i, row):
    n, spans = pick(22, 11), pick(10, 4)
    x0, chord = (row.v0 + row.v1) / 2, row.v1 - row.v0
    inner, outer = (lambda x: hub(S(x)) - .002), (lambda x: casing(S(x)) + .002)

    def section(f):
        r = inner(x0) + f * (outer(x0) - inner(x0)); a, b = row.angles(r)[2:]
        return foil(chord, 0 if row.first else a, b, .21 - .02 * (i > 1) - .03 * (i > 2), n, nose=.24, tail=.009)
    aerofoil(solid, x0, section, inner, outer, spans, (.014, .014))
    lo, hi = section(0.)[0], section(1.)[0]
    q = max(max(abs(t) for _, t in lo) / inner(x0), max(abs(t) for _, t in hi) / outer(x0))
    tilt = (lo[len(lo) // 2][1] - lo[0][1]) / chord / inner(x0)
    return degrees(q), lambda x: tilt * (x - x0) * .8


def standing(rows):
    platforms, seals, start = {"ceramic": [], "cast": []}, [], kit.SHELLS[0][1]
    alloy_seals, reach = [], {}
    groups = [[0, 1, 2], [3, 4]] if kit.WEB else [[i] for i in range(5)]     # rows of the same count as one mesh saves draw calls
    slants, phases = {}, {}
    for g in groups:
        s = Solid()
        for i in g:
            reach[i], slants[i] = vane_mesh(s, i, rows[i])
        nv = rows[g[0]].nv; r = max(reach[i] for i in g) + .6
        for i in g:
            phases[i] = start + (180 / nv if kit.WEB else r + .05)
        o = s.done(f"turbine.vane{g[0]}", rows[g[0]].mat, "casing")
        kind(place_vanes(o, nv, phases[g[0]], r), "vane")
    for i, row in enumerate(rows):
        n = pick(40, 3)                                      # many points: the joints run at an angle across the cut
        a, b = row.v0 - .014, row.v1 + .010                  # platforms reach a little further than the vane
        before = rows[i - 1] if i > 1 else None
        g0 = a if before is None else before.p1 + .006
        outer = track(casing, g0, row.p0 - .004, n) + track(casing, g0, row.p0 - .004, n, .028)[::-1]
        platforms[row.mat] += segments(f"turbine.outer{i}", soft(outer, .003, 2), row.nv, phases[i], slants[i], row.mat)
        inner = track(hub, a, b, pick(24, 1)) + track(hub, a, b, pick(24, 1), -.016)[::-1]
        platforms[row.mat] += segments(f"turbine.inner{i}", soft(inner, .003, 2), row.nv, phases[i], slants[i], row.mat)
        # inner ring: a box below the vanes, open to the fins of the rotor
        top, low = hub(S(a)) - .0165, SPACER + .026
        c, d = a + .022, b - .020
        box = [(c, top), (c, low + .03), (c - .010, low + .03), (c - .010, low), (d + .010, low), (d + .010, low + .03), (d, low + .03), (d, top)]
        if kit.WEB:
            box = [(c, top), (c, low), (d, low), (d, top)]
        alloy_seals += shell_lathe(f"turbine.ring{i}", soft(box, .004, 2), pick("alloy", "vane"), segments=pick(160, 72))
        if row.shroud:                                       # stepped ring: a land for each fin
            (xa, ra), (xb, rb) = fins(row); m, e0, e1 = (xa + xb) / 2 + .004, row.p0 - .001, row.p1 + .003
            la, lb = ra + .006, rb + .006
            lower = [(e0, casing(S(e0))), (xa - .034, la), (m - .003, la), (m, lb), (xb + .030, lb), (xb + .034, casing(S(xb + .034))), (e1, casing(S(e1)))]
        else:
            e0, e1 = row.p0 - .001, row.p1 + .003
            lower = track(casing, e0, e1, n)
            if not kit.WEB:                                  # shallow grooves across the tips
                lower = []
                for j in range(6):
                    x = e0 + (e1 - e0) * (j + .5) / 6; h = (e1 - e0) / 12
                    lower += [(y, casing(S(y)) + u) for y, u in ((x - h, 0), (x + h - .012, 0), (x + h - .010, .007), (x + h - .002, .007))]
                lower.append((e1, casing(S(e1))))
        upper = track(casing, e0, e1, pick(12, 2), .029)[::-1]
        seals += shell_lathe(f"turbine.tip{i}", lower + upper, "vane", segments=pick(192, 96))
    if kit.WEB:
        kind(joined(platforms["ceramic"], "turbine.platforms"), "vane"); kind(joined(platforms["cast"], "turbine.platforms2"), "vane"); seals += alloy_seals
    else:
        kind(platforms["ceramic"] + platforms["cast"], "vane"); kind(alloy_seals, "seal")
    kind(joined(seals, "turbine.tips"), "seal")


# Rotor -------------------------------------------------------------------------------------------

def finned(x0, x1, n):
    """A stretch of spacer with n thin seal fins."""
    out, n = [(x0, SPACER)], pick(n, 3)
    for j in range(n):
        x = x0 + (x1 - x0) * (j + .5) / n
        if kit.WEB:
            out += [(x - .006, SPACER), (x, SPACER + .020), (x + .006, SPACER)]; continue
        out += [(x - .008, SPACER), (x - .0025, SPACER + .020), (x + .0025, SPACER + .020), (x + .008, SPACER)]
    return out + [(x1, SPACER)]


def groove(x, wide=.022, deep=.012):
    return [(x - wide / 2 - .004, DRUM(x)), (x - wide / 2, DRUM(x) - deep), (x + wide / 2, DRUM(x) - deep), (x + wide / 2 + .004, DRUM(x))]


def disc(row):
    """Rim of one disc from its front to its back face; the plates that hold the roots sit in the lower part."""
    top = hub(S(row.x)) - RIM * 1.05
    if kit.WEB:
        return [(row.d0, SPACER), (row.d0, top), (row.d1, top), (row.d1, SPACER)]
    return [(row.d0 + .016, SPACER), (row.d0 + .016, SPACER + .042), (row.d0, SPACER + .054), (row.d0, top), (row.d1, top), (row.d1, SPACER + .054), (row.d1 - .016, SPACER + .042), (row.d1 - .016, SPACER)]


def rotor(rows):
    a, b = X(.425), rows[0].v0 - .030                        # first drum, under the first burner
    joint = -.16
    r = DRUM(joint); deep = r - .040
    drum = [(a, DRUM(a))] + groove(-.52) + [(joint - .085, DRUM(joint - .085)), (joint - .075, deep), (joint - .018, deep), (joint - .018, r - .002),
            (joint - .0015, r - .002), (joint - .0015, r - .008), (joint + .0015, r - .008), (joint + .0015, r - .002),
            (joint + .018, r - .002), (joint + .018, deep), (joint + .075, deep), (joint + .085, DRUM(joint + .085))] + groove(.17)
    drum += [(b - .02, DRUM(b)), (b, DRUM(b)), (b, SPACER - .02), (b, .30), (a, .30)]
    one = lathe("rotor.drum1", soft(drum, .005), "steel", "rotor", segments=pick(192, 108), spins=True)
    hp, l1 = rows[0], rows[1]
    c, d = hp.d1 + .235, l1.v0 - .030                        # second drum
    weld = 1.56
    drum = [(hp.d1 - .03, .30), (hp.d1 - .03, DRUM(c) - .008), (c - .01, DRUM(c) - .008), (c, DRUM(c))] + groove(c + .13)
    drum += [(weld - .034, DRUM(c)), (weld - .030, DRUM(c) - .005), (weld - .014, DRUM(c) - .005), (weld - .008, DRUM(c) + .0015), (weld, DRUM(c) + .004),
             (weld + .008, DRUM(c) + .0015), (weld + .014, DRUM(c) - .005), (weld + .030, DRUM(c) - .005), (weld + .034, DRUM(c))] + groove(d - .15) + [(d, DRUM(c)), (d, .30)]
    two = lathe("rotor.drum2", soft(drum, .005), "steel", "rotor", segments=pick(192, 108), spins=True)
    kind(joined([one, two], "rotor.drums"), "shaft")
    # discs and spacers
    body = [(b - .02, .30), (b - .02, SPACER)] + finned(b + .02, hp.d0 - .01, 3) + disc(hp) + [(hp.d1 - .01, .30)]
    parts = [lathe("rotor.disc0", soft(body, .003, 2), "steel", "rotor", segments=pick(192, 108), spins=True)]
    body = [(d - .02, .30), (d - .02, SPACER)] + finned(d + .02, l1.d0 - .01, 3)
    for i, row in enumerate(rows[1:]):
        body += disc(row)
        if i < 3:
            body += finned(row.d1 + .025, rows[i + 2].d0 - .025, 4)
    last = rows[-1].d1
    body += [(last - .012, .50), (last + .030, .49), (last + .036, .44), (last + .020, .40), (last + .020, .30)]
    parts.append(lathe("rotor.disc1", soft(body, .003, 2), "steel", "rotor", segments=pick(192, 108), spins=True))
    kind(joined(parts, "rotor.discs"), "disc")
    # heat shield behind the high-pressure disc: carries the gas path to the second burner
    e0, e1 = hp.p1 + .006, 1.028
    shield = [(e0, .668), (e1, .668), (e1, .640), (e1 - .02, .640), (e1 - .02, .575), (e1 - .045, .575), (e1 - .045, .640), (e0 + .05, .640), (e0 + .05, .575), (e0 + .025, .575), (e0 + .025, .640), (e0, .640)]
    if kit.WEB:
        kind(lathe("rotor.shield", shield, "alloy", "rotor", segments=128, spins=True), "seal")
    else:                                                    # 26 segments with thin joints
        s, h = Solid(), pi / 26 - .0022
        s.loft([[at(x, -h + 2 * h * j / 7, r) for x, r in soft(shield, .005)] for j in range(8)])
        kind(ring(s.done("rotor.shield", "alloy", "rotor", True), 26, 4), "seal")
    # rear hub, shaft, journal
    tail = [(last + .015, .12), (last + .015, .42), (last + .040, .42), (last + .060, .40), (last + .085, .33), (last + .125, .265), (last + .175, .232), (last + .20, .225), (4.133, .225), (4.133, .245), (4.144, .245), (4.144, .170),
            (4.420, .170), (4.420, .150), (4.470, .150), (4.480, .140), (4.480, .02), (last + .015, .02)]
    kind(lathe("rotor.shaft", soft(tail, .006), "steel", "rotor", segments=pick(128, 64), spins=True), "shaft")
    # bolts: one mesh, 36 times
    s = Solid()
    nut(s, joint - .018, DRUM(joint) - .020, .0125, -.018); nut(s, joint + .018, DRUM(joint) - .020, .0125, .018)
    if not kit.WEB:
        for row in rows:
            nut(s, row.d0 + .008, SPACER + .021, .0085, -.010, stud=False)
            nut(s, row.d1 - .008, SPACER + .021, .0085, .010, stud=False)
    for x in (c + .07, d - .07):                             # openings for the cooling air of the discs
        dot(s, (x, 0, DRUM(x)), (0, 0, 1), .0125, pick(16, 6))
    nut(s, last + .040, .455, .016, .016)
    kind(ring(s.done("rotor.bolts", "dark", "rotor", True), 36, 3), "bolt")
    if not kit.WEB:                                          # plates over the feet of the blade roots
        for i, row in enumerate(rows):
            for x, k in ((row.d0 + .016, -1), (row.d1 - .016, 1)):
                p = [(x - k * .004, SPACER + .003), (x + k * .0085, SPACER + .003), (x + k * .0085, SPACER + .039), (x - k * .004, SPACER + .039)]
                kind(lathe(f"rotor.plate{i}{k}", soft(p, .002, 2), "alloy", "rotor", segments=160, spins=True), "seal")


# Exhaust -----------------------------------------------------------------------------------------

def exhaust(rows):
    x0, joint, wall = rows[-1].p1 + .012, 4.745, .018
    n = pick(28, 8)
    lip = [(x0, hub(S(x0)) - .06), (x0, hub(S(x0)))]
    front = lip + track(hub, x0 + .01, joint, n) + [(joint, hub(S(joint)) - .055), (joint - .018, hub(S(joint)) - .055)] + track(hub, x0 + .02, joint - .018, n, -wall)[::-1] + [(x0 + .02, hub(S(x0)) - .06)]
    kind(shell_lathe("exhaust.inner", front, "alloy", segments=pick(160, 72)), "diffuser")
    e, nose = 4.92, 5.055                                    # the cone runs out into a round nose
    slope = (hub(S(e)) - hub(S(e - .02))) / .02; p0, p1, p2 = (Vector(p) for p in ((e, hub(S(e))), (nose, hub(S(e)) + slope * (nose - e)), (nose, .004)))
    curve = [tuple(p0.lerp(p1, k).lerp(p1.lerp(p2, k), k)) for k in [j / pick(12, 5) for j in range(1, pick(12, 5) + 1)]]
    back = track(hub, joint + .001, e, n // 2) + curve + [(nose - wall, .004)] + [(x - wall * .8, max(.006, r - wall * .8)) for x, r in curve[-2::-1]]
    back += track(hub, joint + .019, e - .02, n // 2, -wall * 1.2)[::-1] + [(joint + .019, hub(S(joint)) - .055), (joint + .001, hub(S(joint)) - .055)]
    kind(shell_lathe("exhaust.cone", back, "alloy", segments=pick(160, 72)), "cone")
    # struts
    s, a, b = Solid(), 4.30, 4.70
    section = foil(b - a, 0, 0, .21, pick(26, 10), nose=.30, tail=.012, bend=1)
    aerofoil(s, (a + b) / 2, lambda f: section, lambda x: hub(S(x)) - .004, lambda x: casing(S(x)) + .004, pick(6, 2), (.035, .035))
    o = s.done("exhaust.strut", "vane", "casing", smooth=40)
    kind(shell_ring(o, 6, 15, 0), "strut")
    # rear bearing: a split housing on a cone that hangs in the struts
    bush = [(4.165, .1735), (4.405, .1735), (4.405, .192), (4.165, .192)]
    if not kit.WEB:
        kind(shell_lathe("bearing.bush", soft(bush, .003), "copper", segments=128), "bearing")
        s, r = Solid(), hub(S(joint)) - .036                 # bolts of the cone joint, the bearing arm and the end cover
        nut(s, joint - .018, r, .009, -.011)
        nut(s, 4.440, .232, .011, .012)
        kind(shell_ring(s.done("exhaust.bolts", "dark", "casing"), 24, 7.5), "bolt")
    under = lambda x: hub(S(x)) - wall - .001                # where the bearing cone is welded to the inner wall
    h = [(4.150, .194), (4.420, .194), (4.420, .172), (4.440, .172), (4.440, .285), (4.395, .285), (4.395, .300), (4.340, .300), (4.398, under(4.398) - .022),
         (4.450, under(4.45) - .022), (4.450, under(4.45)), (4.374, under(4.374)), (4.306, .300), (4.200, .300), (4.200, .285), (4.118, .285), (4.118, .250), (4.128, .250), (4.128, .262), (4.150, .262)]
    if kit.WEB:
        h = [(4.150, .180), (4.440, .180)] + h[4:]            # the bush belongs to the housing there
    kind(shell_lathe("bearing.housing", soft(h, .004, 2), "vane", segments=pick(160, 64)), "bearing")


def build():
    rows = stages()
    for i, row in enumerate(rows):
        rotor_row(i, row)
    standing(rows)
    rotor(rows)
    exhaust(rows)
