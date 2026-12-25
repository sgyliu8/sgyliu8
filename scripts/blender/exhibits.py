"""Four single blades as exhibits for the page's topic "Blades": a compressor blade, a cooled turbine blade and vane, the last blade.

Each stands upright about its own origin: x with the gas, z along the span, y as in the engine at the top of the wheel (the
rotor turns towards -y). Angles, thickness and chords are rounded, typical numbers; the high-pressure blade takes its flow
angles from the engine's own row. An aerofoil is a formula here, not a list of points: any point, normal or inner wall can be
asked for, and a surface with holes in it is triangulated around them. Two exhibits have a lid, the suction-side wall;
o["lid"] is its way out.

    python exhibits.py OUT.glb      builds all four, bakes the soft shadows, writes the file
"""
import numpy as np

from kit import *
import turbine                                               # after kit: it starts bpy, which brings bmesh and mathutils along
from mathutils.geometry import delaunay_2d_cdt

POINT, WEIGHT = (np.polynomial.legendre.leggauss(20)[0] + 1) / 2, np.polynomial.legendre.leggauss(20)[1] / 2
UP = np.array([0., 0., 1.])
LID = 1.1                                                    # how far a lid slides
DARK = .02                                                   # tint of the depth of a hole
arr = lambda *v: [np.asarray(q, float) for q in np.broadcast_arrays(*v)]
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
tone = lambda name, base: np.array([a / b for a, b in zip(srgb(MATERIALS[name][0])[:3], srgb(MATERIALS[base][0])[:3])])
BARE = tone("alloy", "cut") ** .7                                  # sawn faces and the cast walls behind them share one material (one draw call): the tint tells them apart


# Aerofoils ----------------------------------------------------------------------------------------

def through(*values, at=None):
    """A smooth curve over the span through the given values, evenly spaced from foot to tip unless `at` says where."""
    k = len(values); c = np.polyfit(np.linspace(0, 1, k) if at is None else at, values, k - 1); return lambda f: np.polyval(c, f)


class Foil:
    """A twisted blade. Everything is a function of u (share of the middle line, 0 to 1) and f (share of the height).
    chord(f): the straight line from nose to tail. inlet, outlet, stagger: degrees from the axis, plus in the turning direction;
    the stagger decides how early the middle line turns. Shares of the chord: thick (largest at `peak`), nose (diameter), tail.
    blunt < 1 cuts the tail off. walls(u) gives the walls of a hollow blade as shares (pressure side, suction side)."""

    def __init__(self, height, radius, chord, inlet, outlet, stagger, thick, peak, nose, tail, blunt=1., wedge=.09, walls=None):
        self.height, self.radius, self.outer, self.walls, self.blunt = height, radius, radius + height, walls, blunt
        self.low, self.high = (lambda x, y, z=z, r=r: z - y * y / 2 / r for z, r in ((-height / 2, radius), (height / 2, radius + height)))      # end walls bend about the axis
        fit = lambda g: np.polynomial.Chebyshev.fit(np.linspace(0, 1, 33), [float(g(f)) for f in np.linspace(0, 1, 33)], 12, domain=(0, 1))
        self.a, self.b, self.c, self.tail = fit(lambda f: radians(inlet(f))), fit(lambda f: radians(outlet(f))), fit(chord), fit(tail)

        def shape(f, n):                                     # of the middle line at unit length: its straight line
            q = self.a(f) + (self.b(f) - self.a(f)) * (1 - (1 - POINT) ** n); x, t = WEIGHT @ np.cos(q), WEIGHT @ np.sin(q)
            return atan2(t, x), float(np.hypot(x, t))

        def early(f):
            lo, hi = .8, 9.
            for _ in range(50):
                n = (lo + hi) / 2; far = (shape(f, n)[0] - radians(stagger(f))) * (self.b(f) - self.a(f)) > 0; lo, hi = (lo, n) if far else (n, hi)
            return n
        self.n = fit(early); self.length = fit(lambda f: self.c(f) / shape(f, self.n(f))[1])

        def bulge(f):                                        # thickness: a polynomial in the root of u, round at the nose, full at `peak`
            s, d = peak(f) ** .5, (nose(f) * self.length(f) / self.c(f)) ** .5
            rows = [[s ** k for k in range(2, 6)], [k * s ** (k - 1) for k in range(2, 6)], [1] * 4, list(range(2, 6))]
            return [d, *np.linalg.solve(rows, [thick(f) / 2 - d * s, -d, tail(f) / 2 - d, -2 * wedge - d])]
        self.p = [fit(lambda f, k=k: bulge(f)[k]) for k in range(5)]
        self.cx = self.cy = lambda f: 0.
        q, w = np.polynomial.legendre.leggauss(40); q, w = (q + 1) / 2, w / 2

        def centre(f, k):                                    # the sections are stacked on their centres of area
            h = self.half(q, np.full(40, f)) * w; return float((self.middle(q, np.full(40, f))[k] * h).sum() / h.sum())
        self.cx, self.cy = fit(lambda f: centre(f, 0)), fit(lambda f: centre(f, 1))
        self.ss = 1 if self.a(.5) > self.b(.5) else -1       # which side of the middle line is the suction side
        v = np.linspace(0, 1, 9000); s = np.sin(pi / 2 * v)  # way around the section: s = root of u, minus on the pressure side
        s = np.concatenate([-s[::-1], s[1:]]); p = self.around(s, np.full(len(s), .5))
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]); k = len(v) - 1
        self.front, self.back = d[k], d[-1] - d[k]; self.table = d - d[k], s      # length of the pressure side, of the suction side
        self.x = self.at(np.linspace(0, 1, 400), .5)[:, 0]

    def angle(self, u, f):
        return self.a(f) + (self.b(f) - self.a(f)) * (1 - np.maximum(0, 1 - u) ** self.n(f))

    def half(self, u, f):
        s = np.sqrt(u); h = sum(c(f) * s ** (k + 1) for k, c in enumerate(self.p)); e = self.blunt * self.tail(f) / 2 * self.c(f) / self.length(f)
        return self.c(f) * h * np.sqrt(np.maximum(0, 1 - np.clip((u - 1 + e) / e, 0, 1) ** 2))     # the tail ends in a half circle, or flatter

    def middle(self, u, f):
        q = self.angle(u[..., None] * POINT, f[..., None]); L = self.length(f) * u
        return L * (np.cos(q) @ WEIGHT) - self.cx(f), L * (np.sin(q) @ WEIGHT) - self.cy(f)

    def at(self, u, f, side=0.):
        """The point `side` away from the middle line, towards the suction side. f may run past 0 and 1: the section stays, z goes on."""
        u, f, side = arr(u, f, side); g = np.clip(f, 0, 1)
        x, t = self.middle(u, g); q = self.angle(u, g); x, y = x - side * self.ss * np.sin(q), -(t + side * self.ss * np.cos(q))
        lo, hi = self.low(x, y), self.high(x, y)
        return np.stack([x, y, lo + f * (hi - lo)], -1)

    def around(self, s, f):
        return self.at(s * s, f, np.sign(s) * self.half(s * s, np.clip(f, 0, 1)))

    def root(self, A):
        """The way along the skin, plus on the suction side of the nose and minus on the pressure side, to the signed root of u."""
        return np.interp((A + self.front) % (self.front + self.back) - self.front, *self.table)

    share = lambda self, A: self.root(A) ** 2

    def reach(self, u, side=1):
        """The other way: the place on the skin at u."""
        return np.interp(side * np.sqrt(u), self.table[1], self.table[0])

    def part(self, x):
        """u at the share x of the axial length, at mid-height."""
        return float(np.interp(self.x[0] + x * (self.x[-1] - self.x[0]), self.x, np.linspace(0, 1, 400)))

    def skin(self, A, f, out=0.):
        """The outside, or `out` above it."""
        A, f, out = arr(A, f, out); p = self.around(self.root(A), f)
        if out.any():
            d = self.around(self.root(A + 1.5e-3), f) - self.around(self.root(A - 1.5e-3), f); n = unit(np.stack([d[..., 1], -d[..., 0]], -1)) * self.ss
            x, y = p[..., 0] + out * n[..., 0], p[..., 1] + out * n[..., 1]; lo, hi = self.low(x, y), self.high(x, y)
            p = np.stack([x, y, lo + f * (hi - lo)], -1)
        return p

    def hollow(self, u, f, side=1):
        """From the middle line to the wall of the cooling passage. At the tail a slot stays open."""
        u, f = arr(u, f); g = np.clip(f, 0, 1); c = self.c(g); a, b = self.half(u, g) - c * self.walls(u)[0 if side < 0 else 1], .0055 * c
        return (a + b + np.sqrt((a - b) ** 2 + (.004 * c) ** 2)) / 2

    def inner(self, u, f, side, up=0.):
        """The wall of the cooling passage on one side, or `up` above it (into the passage)."""
        return self.at(u, f, side * (self.hollow(u, f, side) - up))

    def chord_line(self, f):
        """Length and angle (degrees) of the straight line from nose to tail."""
        p, q = self.at(0., f)[:2], self.at(1., f)[:2]
        return float(np.hypot(*(q - p))), degrees(atan2(-(q[1] - p[1]), q[0] - p[0]))


# Surfaces -----------------------------------------------------------------------------------------

class Part:
    """Points, normals, tints and faces of one object. Normals come from the formula of the surface where there is one, so that
    highlights run without a bump over the uneven triangles around the holes; elsewhere from the faces, weighted by area."""

    def __init__(self):
        self.v, self.n, self.t, self.f, self.m, self.count = [], [], [], [], [], 0

    def add(self, v, faces, n=None, tint=1., mat=0, toward=None, smooth=40, flip=False):
        """Outside is where the normals n or the directions `toward` point; without them the faces already run the right way, or all the other way."""
        v, tint = np.asarray(v, float), np.broadcast_to(np.asarray(tint, float).reshape(-1, 1) if np.ndim(tint) == 1 and len(tint) == len(v) else tint, (len(v), 3))
        faces = [tuple(int(i) for i in f) for f in faces]
        normal = np.array([sum((np.cross(v[f[i]] - v[f[0]], v[f[i + 1]] - v[f[0]]) for i in range(1, len(f) - 1)), np.zeros(3)) for f in faces])
        if n is not None or toward is not None:
            toward = np.array([n[list(f)].sum(0) for f in faces]) if n is not None else np.broadcast_to(toward, normal.shape)
            flip = (normal * toward).sum(1) < 0
        else:
            flip = np.full(len(faces), flip)
        some = np.linalg.norm(normal, axis=1) > 1e-10; faces = [f[::-1] if q else f for f, q, on in zip(faces, flip, some) if on]
        normal = np.where(flip[:, None], -normal, normal)[some]
        if n is None:
            v, faces, n, tint = self.split(v, faces, normal, tint, cos(radians(smooth)))
        self.v.append(v); self.n.append(n); self.t.append(tint); self.m += [mat] * len(faces)
        self.f += [tuple(i + self.count for i in f) for f in faces]; self.count += len(v)

    @staticmethod
    def split(v, faces, normal, tint, limit):
        """One point for every direction in which it is seen: hard edges stay hard, the rest runs smoothly."""
        _, same = np.unique(np.round(v, 6), axis=0, return_inverse=True); same = same.reshape(-1); direction = unit(normal)
        touch, new, out, key = {}, [], [], {}
        for j, f in enumerate(faces):
            for i in f: touch.setdefault(same[i], []).append(j)
        for j, f in enumerate(faces):
            g = []
            for i in f:
                near = [q for q in touch[same[i]] if direction[q] @ direction[j] > limit or q == j]
                n = unit(normal[near].sum(0)); k = (same[i], *np.round(n, 3), *np.round(tint[i], 3))
                if k not in key: key[k] = len(new); new.append((v[i], n, tint[i]))
                g.append(key[k])
            out.append(tuple(i for i, before in zip(g, g[-1:] + g[:-1]) if i != before))
        return np.array([q[0] for q in new]), out, np.array([q[1] for q in new]), np.array([q[2] for q in new])

    def done(self, name, mats, part, what, **more):
        o = mesh(f"{part}.{name}", np.concatenate(self.v), self.f, mats[0], part, None)
        for m in mats[1:]: o.data.materials.append(material(m))
        assert len(o.data.polygons) == len(self.f), f"{part}.{name}: empty faces"
        o.data.polygons.foreach_set("material_index", self.m)
        o.data.normals_split_custom_set_from_vertices(np.concatenate(self.n))
        o.data.attributes.new("tint", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.concatenate(self.t).ravel())
        for k, v in more.items(): o[k] = v
        return kind(o, what)


def inside(points, loops):
    """Which points lie inside the first loop and outside the others."""
    a = np.vstack(loops); b = np.vstack([np.roll(l, -1, 0) for l in loops]); odd = np.zeros(len(points), bool)
    for part in range(0, len(points), 2000):
        x, y = points[part:part + 2000, :1], points[part:part + 2000, 1:]; up = (a[:, 1] > y) != (b[:, 1] > y)
        cross = a[:, 0] + (y - a[:, 1]) / np.where(b[:, 1] == a[:, 1], 1, b[:, 1] - a[:, 1]) * (b[:, 0] - a[:, 0])
        odd[part:part + 2000] = (up & (x < cross)).sum(1) % 2 == 1
    return odd


def distance(points, loops):
    a = np.vstack(loops); d = np.vstack([np.roll(l, -1, 0) for l in loops]) - a; out = np.empty(len(points))
    for i in range(0, len(points), 1000):
        w = points[i:i + 1000, None] - a; k = np.clip((w * d).sum(2) / np.maximum((d * d).sum(1), 1e-18), 0, 1)
        out[i:i + 1000] = np.linalg.norm(w - k[..., None] * d, axis=2).min(1)
    return out


def triangulate(loops, points=(), clear=.008):
    """Triangles between an outline and the openings in it, with extra points where there is room for them."""
    loops = [np.asarray(l, float) for l in loops]; points = np.asarray(points, float).reshape(-1, 2)
    if len(points): points = points[inside(points, loops)]
    if len(points): points = points[distance(points, loops) > clear]
    P, edges, b = np.vstack(loops + [points]), [], 0
    for l in loops:
        edges += [(b + i, b + (i + 1) % len(l)) for i in range(len(l))]; b += len(l)
    _, _, faces, old, _, _ = delaunay_2d_cdt([Vector(p) for p in P], edges, [], 0, 1e-6, True)
    assert all(old), "outlines cross"
    T = np.array([[old[i][0] for i in f] for f in faces]); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    area = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]); long = np.linalg.norm([b - a, c - b, a - c], axis=2).max(0)
    return P, T[(area > 3e-6 * long) & inside((a + b + c) / 3, loops)]


def normals(way, P, behind, e=3e-4):
    """Directions square to the surface way(p, q), away from the points `behind` it."""
    p, q = P[:, 0], P[:, 1]
    n = unit(np.cross(way(p + e, q) - way(p - e, q), way(p, q + e) - way(p, q - e)))
    return n * np.sign((n * (way(p, q) - behind(p, q))).sum())


def sheet(part, way, loops, points, behind, clear=.008, **more):
    """A surface with openings."""
    P, T = triangulate(loops, points, clear)
    part.add(way(P[:, 0], P[:, 1]), T, normals(way, P, behind), **more)


def band(part, loop, one, two, inward, skip=None, **more):
    """The wall that joins the same outline on two surfaces. inward: it is seen from within the outline."""
    a, b = np.asarray(loop), np.roll(loop, -1, 0); d = b - a; area = (a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]).sum()
    m = (a + b) / 2; w = m + 1e-3 * unit(np.stack([-d[:, 1], d[:, 0]], -1)) * (1 if (area > 0) == inward else -1); k = len(a)
    keep = [i for i in range(k) if not (skip and skip(a[i], b[i]))]
    v = np.concatenate([one(a[:, 0], a[:, 1]), two(a[:, 0], a[:, 1])])
    part.add(v, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in keep], toward=(one(w[:, 0], w[:, 1]) - one(m[:, 0], m[:, 1]))[keep], **more)


def loft(part, rings, caps=(True, True), skip=None, inside=False, **more):
    """Skin over closed rings of points. skip(j, i): leaves out the face i between the rings j and j + 1. inside: it is seen from within."""
    k, n, v = len(rings[0]), len(rings), np.concatenate(rings); assert all(len(r) == k for r in rings)
    side = {(j, i): (j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)}; w = v - v.mean(0)
    volume = lambda f: sum(w[f[0]] @ np.cross(w[f[i]], w[f[i + 1]]) for i in range(1, len(f) - 1))
    ends = [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
    flip = (sum(map(volume, [*side.values(), *ends])) < 0) != inside           # the complete body tells what is outside, whatever is left out
    f = [q for at_, q in side.items() if not (skip and skip(*at_))]
    for on, j, way in zip(caps, (0, n - 1), (-1, 1)):
        if on: f += [tuple(i + j * k for i in t)[::way] for t in cap(rings[j])]
    part.add(v, f, flip=flip, **more)


def cap(ring):
    """Faces that close a flat ring, also one with notches. They run around like the ring itself."""
    if len(ring) < 13: return [tuple(range(len(ring)))]
    axes = np.linalg.svd(ring - ring.mean(0), full_matrices=False)[2]; p = (ring - ring.mean(0)) @ axes[:2].T
    turn = lambda a, b, c: (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]; way = sum(turn(p[0], a, b) for a, b in zip(p, np.roll(p, -1, 0)))
    return [tuple(t) if turn(*p[t]) * way > 0 else tuple(t[::-1]) for t in triangulate([p])[1]]


def rounded(points, k=3):
    """A closed outline with its corners rounded: points are (p, q) or (p, q, radius)."""
    out, n = [], len(points)
    for i, q in enumerate(points):
        p, a, b = (np.array(points[j % n][:2], float) for j in (i, i - 1, i + 1)); u, v = a - p, b - p; r = q[2] if len(q) > 2 else 0
        c = min(r, .5 * np.linalg.norm(u), .5 * np.linalg.norm(v)); u, v = p + unit(u) * c, p + unit(v) * c
        out += [p] if c < 1e-9 else [u * (1 - t) ** 2 + 2 * p * t * (1 - t) + v * t * t for t in np.linspace(0, 1, k + 1)]
    out = np.array(out); return out[np.linalg.norm(out - np.roll(out, 1, 0), axis=1) > 1e-4]      # two arcs may meet in one point


def finer(loop, step):
    """No side longer than step."""
    out = []
    for a, b in zip(loop, np.roll(loop, -1, 0)):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / step - 1e-6))); out += [a + (b - a) * i / n for i in range(n)]
    return np.array(out)


def inset(loop, d):
    """The outline moved inwards by d."""
    a, b = unit(loop - np.roll(loop, 1, 0)), unit(np.roll(loop, -1, 0) - loop); w = np.roll(loop, -1, 0)
    s = np.sign((loop[:, 0] * w[:, 1] - w[:, 0] * loop[:, 1]).sum())
    na, nb = np.stack([-a[:, 1], a[:, 0]], -1), np.stack([-b[:, 1], b[:, 0]], -1); m = na + nb
    return loop + s * d * m / np.maximum((m * m).sum(1, keepdims=True) / 2, .5)


def march(a, b, step):
    """Places from a to b, step(x) apart."""
    x = [a]
    while x[-1] < b: x.append(x[-1] + step(x[-1]))
    x = np.array(x); return a + (x - a) * (b - a) / (x[-1] - a)


def circle(p, q, r, k=8):
    w = 2 * pi * (np.arange(k) + .5) / k; return np.stack([p + r * np.cos(w), q + r * np.sin(w)], -1)


def drill(foil, places, d, fan=False):
    """Cooling holes that open at the places (A, q): their outlines on the skin and the ring of points in the depth. Round ones are
    drilled at 30 degrees along the span. Fan-shaped ones point downstream: 3 d long, 1.9 d wide at the end, the floor rising."""
    out = []
    for A, q in places:
        f, e = q / foil.height, 2e-3; c, a, b, up = (foil.skin(*v) for v in ((A, f), (A + e, f), (A - e, f), (A, f + e))); s = unit(a - b)
        n = unit(np.cross(a - b, up - c))
        n = n * np.sign(n @ (c - foil.at(foil.share(A), f)))
        if fan:
            way = 1 if A > 0 else -1; w = pi / 2 + pi * np.arange(5) / 4
            x, y = np.concatenate([-.5 + .5 * np.cos(w), [1.2, 1.9, 2., 2., 1.9, 1.2]]) * d, np.concatenate([.5 * np.sin(w), [-.78, -.92, -.75, .75, .92, .78]]) * d
            v = np.concatenate([w, pi + pi / 2 + pi * (np.arange(6) + 1) / 7]); loop = np.stack([A + way * x, q + y], -1)
            low = c - 1.05 * d * n + np.outer(way * d * (.50 * np.cos(v) - .30), s) + np.outer(.48 * d * np.sin(v), UP)
        else:
            w = 2 * pi * (np.arange(8) + .5) / 8; loop = np.stack([A + .5 * d * np.cos(w), q + d * np.sin(w)], -1)
            rim = foil.skin(loop[:, 0], loop[:, 1] / foil.height); a = -(.5 * n + .866 * UP); low = rim + np.outer(1.5 * d - (rim - c) @ a, a)
        out.append((loop, low))
    return out


def bores(part, foil, holes, mat=0):
    """The insides of drilled holes, darker with depth."""
    for loop, low in holes:
        rim = foil.skin(loop[:, 0], loop[:, 1] / foil.height); k = len(rim); n = unit(rim.mean(0) - rim + .4 * (rim - low)); out = unit((rim - low).mean(0))
        faces = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k, 2 * k))]
        part.add(np.concatenate([rim, low]), faces, np.concatenate([n, unit(n + out)]), tint=np.repeat([.75, DARK], k), mat=mat)


def dots(part, way, centres, size, behind, k=6, lift=.0012, **more):
    """Mouths of holes on a wall that is seen from afar: flat dark discs."""
    w = 2 * pi * np.arange(k) / k
    for p, q in centres:
        P = np.stack([p + size * np.cos(w), q + size * np.sin(w)], -1); n = normals(way, P, behind)
        part.add(way(P[:, 0], P[:, 1]) + lift * n, [tuple(range(k))], n, tint=DARK, **more)


def ribs(part, way, runs, high, wide=1., stations=3, tint=BARE, **more):
    """Low bars on a wall; way(p, q, h) is the point h above it, runs are pairs of ends (p, q)."""
    for a, b in runs:
        a, b = np.array(a), np.array(b); d = unit(b - a); s = np.array([-d[1], d[0]]) * high * wide
        rings = []
        for t in np.linspace(0, 1, stations):
            m = a + (b - a) * t; P = np.array([m - s * .75, m - s * .42, m + s * .42, m + s * .75])
            rings.append(way(P[:, 0], P[:, 1], np.array([-.003, high, high, -.003])))
        loft(part, rings, skip=lambda j, i: i == 3, tint=tint, smooth=30, **more)      # no underside


# Shared by all four -------------------------------------------------------------------------------

def lines(foil, coarse=.055, nose=.013, tail=.006, blunt=0.):
    """Where the points stand around the section, close together at the nose and the tail. The seam lies on the pressure side, clear of
    the tail. blunt: half the thickness of a tail that is cut off; then its two edges get points of their own."""
    a, b = (march(0, end - 2.2 * blunt, lambda A: min(coarse, nose + .16 * A, tail + .22 * abs(end - A))) for end in (foil.front, foil.back))
    if blunt: a, b = (np.concatenate([v, end - blunt * np.array([1.45, 1.14, 1., .8, 0])]) for v, end in ((a, foil.front), (b, foil.back)))
    A = np.concatenate([-a[::-1], b[1:]]); k = int(np.searchsorted(A, .09 - foil.front)); return np.concatenate([A[k:], A[1:k + 1] + foil.front + foil.back])


def aerofoil(part, foil, A, spans, foot=0., head=0., edge=0., openings=(), extra=np.empty((0, 2)), **more):
    """The outside from wall to wall, with fillets at the walls or a rounded edge at a free tip. Returns the outlines (x, y) at both ends."""
    H = foil.height; f0, f1 = foot / H, 1 - (head or edge) / H; way, behind = lambda A, q: foil.skin(A, q / H), lambda A, q: foil.at(foil.share(A), q / H)
    q = np.linspace(f0, f1, spans) * H; k = len(A); column = lambda a, q: np.stack([np.full(len(q), a), q], -1)
    line = lambda A, q: np.stack([A, np.full(len(A), q)], -1)
    ring = np.concatenate([line(A, q[0]), column(A[-1], q[1:-1]), line(A[::-1], q[-1]), column(A[0], q[-2:0:-1])])
    sheet(part, way, [ring, *openings], np.concatenate([extra, np.stack(np.meshgrid(A[1:-1], q[1:-1]), -1).reshape(-1, 2)]), behind, clear=.0035, **more)
    out, a = [], A[:-1]
    for end, size, sign in ((0, foot, 1), (1, head, -1)):
        if size:                                             # a quarter circle, hollow, running out into the wall
            n, away = normals(way, line(a, q[-end]), behind), lambda t: size * (1 - cos(t)) / H
            rings = [foil.skin(a, abs(end - away(t)), size * (1 - sin(t))) for t in pi / 2 * np.arange(6) / 5]
            strip(part, rings, [unit(sin(t) * n + cos(t) * sign * UP) for t in pi / 2 * np.arange(6) / 5], **more); out.append(rings[0][:, :2])
        elif end and edge:
            n, e = normals(way, line(a, q[-1]), behind), np.minimum(edge, .3 * foil.half(foil.share(a), 1.))      # hardly any at the thin ends
            rings = [foil.skin(a, f1), foil.skin(a, 1 - .3 * edge / H, -.3 * e), foil.skin(a, 1., -e)]
            strip(part, rings, [n, unit(n + UP), UP + 0 * n], **more); out.append(rings[-1][:, :2])
        else:
            out.append(foil.skin(a, float(end))[:, :2])
    return out


def strip(part, rings, directions, **more):
    k, n = len(rings[0]), len(rings)
    part.add(np.concatenate(rings), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)], np.concatenate(directions), **more)


def wall(part, height, outline, openings, up=1, points=(), **more):
    """An end wall seen from the gas: the surface height(x, y) around the foot of the blade."""
    sheet(part, lambda x, y: np.stack([x, y, height(x, y)], -1), [outline, *openings], points, lambda x, y: np.stack([x, y, height(x, y) - up], -1), clear=.03, **more)


def slab(part, profile, half, lean, radius, open_=(), grooves=(), across=5, edge=.010, **more):
    """A platform: an outline (x, z) drawn along y, bent about the engine's axis `radius` below, its sides following lean(x).
    Faces that lie at one of the heights open_ are left out; their outlines (x, y) come back. grooves: seal slots in both sides."""
    def place(x, q, z):
        y = lean(x) + q; return np.stack([x, y, z - y * y / 2 / radius], -1)
    small, q, k = inset(profile, edge), np.linspace(-half + edge, half - edge, across), len(profile)
    rings = [place(small[:, 0], -half, small[:, 1])] + [place(profile[:, 0], w, profile[:, 1]) for w in q] + [place(small[:, 0], half, small[:, 1])]
    level = lambda i, z: abs(profile[i % k, 1] - z) < 1e-9 and abs(profile[(i + 1) % k, 1] - z) < 1e-9
    loft(part, rings, (False, False), lambda j, i: 0 < j < across and any(level(i, z) for z in open_), **more)
    for s in (-1, 1):
        face, deep = (lambda x, z, d=d: place(x, s * (half - d), z) for d in (0, .035))
        sheet(part, face, [small, *grooves], (), deep, **more)
        for g in grooves:
            band(part, g, face, deep, True, **{**more, "tint": np.asarray(more.get("tint", 1.)) * .35})
            part.add(deep(g[:, 0], g[:, 1]), [tuple(range(len(g)))], toward=(0, s, 0), tint=DARK)
    out = []
    for z in open_:
        i = [i for i in range(k) if level(i, z)]; cut = next((j for j in range(len(i)) if i[j] != (i[j - 1] + 1) % k), 0); i = i[cut:] + i[:cut]
        i.append((i[-1] + 1) % k)
        out.append(np.concatenate([rings[1][i], [r[i[-1]] for r in rings[2:across]], rings[across][i[::-1]], [r[i[0]] for r in rings[across - 1:1:-1]]])[:, :2])
    return out


def fir(lobes, top, low, wide, narrow, tooth):
    """Right half of a fir-tree root as (y, z, radius) from the neck down: the upper flanks carry the pull of the blade."""
    p, out = (top - low) / lobes, []
    for i in range(lobes):
        w, z, r = wide + (narrow - wide) * i / (lobes - 1), top - i * p, .18 * p
        out += [(w - tooth, z - .06 * p, r), (w, z - .44 * p, r), (w, z - .62 * p, r), (w - tooth * 1.2, z - .97 * p, r)]
    return out[:-1] + [(narrow * .66, low, .08 * p)]


mirrored = lambda right, k=3: rounded(list(right) + [(-y, *z) for y, *z in reversed(right)], k)


def shaft(part, x, outlines, lean, open_=None, edge=.012, **more):
    """The root: outlines (y, z), one for each place x, drawn along the engine. open_: height of a face to leave out; its outline (x, y) comes back."""
    x, outlines = [x[0], x[0] + edge, *x[1:-1], x[-1] - edge, x[-1]], [inset(outlines[0], edge), *outlines, inset(outlines[-1], edge)]
    rings = [np.stack([np.full(len(o), a), o[:, 0] + lean(a), o[:, 1]], -1) for a, o in zip(x, outlines)]
    k, n, z = len(rings[0]), len(rings), outlines[1][:, 1]
    foot = [i for i in range(k) if open_ is not None and abs(z[i] - open_) < 1e-9 and abs(z[(i + 1) % k] - open_) < 1e-9]
    loft(part, rings, skip=lambda j, i: i in foot and 0 < j < n - 2, **more)
    return np.concatenate([[r[foot[0]] for r in rings[1:-1]], [r[(foot[-1] + 1) % k] for r in rings[-2:0:-1]]])[:, :2] if foot else None


def path(points, n=48):
    """A soft line through the points, evenly sampled."""
    p = np.array(points, float)
    for _ in range(3):                                       # cut the corners, keep the ends
        p = np.concatenate([p[:1], np.stack([.75 * p[:-1] + .25 * p[1:], .25 * p[:-1] + .75 * p[1:]], 1).reshape(-1, 3), p[-1:]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in range(3)], -1)


def air(of, name, points, degrees, n=48, **more):
    """Cooling air for the page, named and coloured like the lines of air.py. lid=1: the line leaves through the lid."""
    current(f"air {of} {name}", "cooling", path(points, n), part=of, of=of, degrees=degrees, width=.012, **more)


def film(foil, of, name, places, degrees, long=.40, **more):
    """Air that leaves a hole and lies down on the surface."""
    t = np.linspace(0, 1, 22)
    for i, (A, q) in enumerate(places):
        air(of, f"film {name}{i}", foil.skin(A + (1 if A > 0 else -1) * long * t ** 1.15, q / foil.height, .004 + .036 * (1 - np.exp(-9 * t)) - .022 * t), degrees, 24, **more)


# The four rows ------------------------------------------------------------------------------------

def thinner(u, nose, front, rear, tail):
    """Thickness of a wall along the blade, as a share of the chord."""
    ease = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((u - a) / (b - a), 0, 1))
    return nose + (front - nose) * ease(0, .14) + (rear - front) * ease(.2, .6) + (tail - rear) * ease(.66, .93)


def compressor_foil():
    return Foil(2.10, 1.80, through(1.45, 1.45, 1.45), through(-40, -43, -46, -50, -55), through(-2, -12, -23, -34, -47), through(-19, -27, -34, -42, -50),
                through(.09, .07, .055, .043, .037), through(.48, .53, .58), through(.021, .010, .0065), through(.0105, .010, .010), wedge=.08)


def hpblade_foil():
    row = turbine.stages()[0]; a, b = hub(S(row.x)), casing(S(row.x)) - .012; angles = lambda f: row.angles(a + f * (b - a))
    walls = lambda u: (thinner(u, .040, .026, .026, .010), thinner(u, .040, .026, .016, .010))
    return Foil(1.56, 1.56 * a / (b - a), through(1.114, 1.114, 1.114), lambda f: angles(f)[0], lambda f: angles(f)[1], through(-36, -46.5, -53),
                through(.20, .175, .15), through(.27, .27, .27), through(.092, .090, .086), through(.025, .025, .025), blunt=.30, wedge=.07, walls=walls)


def hpvane_foil():
    walls = lambda u: (thinner(u, .030, .024, .022, .010), thinner(u, .030, .024, .018, .010))
    return Foil(1.50, 3.9, through(1.80, 2.04, 2.12), through(10, 10, 10), through(74, 74, 73.5), through(44, 54, 57),
                through(.215, .20, .19), through(.20, .20, .20), through(.12, .115, .11), through(.0175, .0165, .0165), blunt=.30, wedge=.06, walls=walls)


def lpblade_foil():
    return Foil(2.20, 4.09, through(.588, .525, .560, at=(0, .6, 1)), through(32, 14, -9), through(-44, -53, -61), through(-11, -29, -46),
                through(.14, .10, .07), through(.41, .30, .19), through(.035, .026, .020), through(.022, .018, .016), wedge=.07)


# The two hollow ones ------------------------------------------------------------------------------

class Hollow:
    """What the cooled blade and vane share. Inside, a place is (p, q): along the middle line and along the span. The passages are
    outlines in this plane; their floor is the pressure-side wall, and the lid lies on the top of the ribs between them."""

    def __init__(self, foil, name, lid, passages, open_, gap=.0028):
        self.foil, self.name, self.L, self.H, self.gap = foil, name, float(foil.length(.5)), foil.height, gap
        self.passages, self.open, self.metal, self.cover = [finer(l, .075) for l in passages], open_, Part(), Part()
        u0, u1, f0, f1 = lid; a0, a1 = foil.reach(u0), foil.reach(u1); r = .045
        self.edge = finer(rounded([(a0, f0 * self.H, r), (a1, f0 * self.H, r), (a1, f1 * self.H, r), (a0, f1 * self.H, r)], 4), .06)      # of the lid, on the skin
        self.low, self.top = (lambda p, q, up=0., w=w: foil.inner(p / self.L, q / self.H, w, up) for w in (-1, 1))
        self.mid = lambda p, q: foil.at(p / self.L, q / self.H)
        self.skin, self.behind = lambda A, q: foil.skin(A, q / self.H), lambda A, q: foil.at(foil.share(A), q / self.H)
        self.under = lambda A, q, up=0.: foil.inner(foil.share(A), q / self.H, 1, up)          # the inside of the lid's wall below a place on the skin

    def grid(self, step):
        return np.stack(np.meshgrid(np.arange(step, self.L, step), np.arange(step, self.H, step * 1.4)), -1).reshape(-1, 2)

    def body(self, islands=()):
        """The pressure-side wall seen from inside, the ribs around the passages, the sawn faces under the lid. islands: pins and vanes in the flow."""
        m, seat = self.metal, np.stack([self.foil.share(self.edge[:, 0]) * self.L, self.edge[:, 1]], -1)
        sheet(m, self.top, [seat, *self.passages], self.grid(.09), self.low, clear=.02)
        band(m, self.edge, self.skin, self.under, True, smooth=30)
        for l in self.passages:
            sheet(m, self.low, [l], self.grid(.06), lambda p, q: self.low(p, q, -.02), clear=.02, tint=BARE)
            band(m, l, self.low, self.top, True, self.open, tint=BARE * .92)
        for l in islands:
            k = len(l); band(m, l, lambda p, q: self.low(p, q, -.004), self.top, False, tint=BARE, smooth=50); t = self.top(l[:, 0], l[:, 1])
            T = triangulate([l])[1] if k > 12 else [tuple(range(k))]; n = normals(self.top, l, self.low); m.add(t, T, n)

    def lid(self, A, spans, holes, mouths, size, runs, high, way=(0, 1, 0)):
        """The suction-side wall: a closed shell with its holes and the ribs on its inside. Its sides taper like those of a plug, so that it
        comes out without scraping; near the sharply bent nose it keeps a little more distance from its seat."""
        c, e, H = self.cover, inset(self.edge, self.gap), self.H; low = inset(self.edge, self.gap + .005); q = np.linspace(0, 1, spans)[1:-1] * H
        sheet(c, self.skin, [e, *[h[0] for h in holes]], np.stack(np.meshgrid(A, q), -1).reshape(-1, 2), self.behind, clear=.0065)
        bores(c, self.foil, holes)
        lift = lambda A, q: self.under(A, q, -.0022 - .008 * np.exp(-self.foil.share(A) / .06)); a0, a1 = e[:, 0].min(), e[:, 0].max()
        sheet(c, lift, [low], np.stack(np.meshgrid(a0 + (a1 - a0) * np.linspace(0, 1, 24) ** 1.3, q[::2]), -1).reshape(-1, 2), self.skin, clear=.02, tint=BARE, mat=1)
        band(c, e, self.skin, lambda *_: lift(*low.T), False, mat=1, smooth=30)
        runs = [(np.add(a, .012 * v), np.subtract(b, .012 * v)) for a, b in runs for v in [unit(np.subtract(b, a))]]
        ribs(c, self.top, runs, high, stations=5, mat=1); dots(c, self.top, mouths, size, lambda p, q: self.top(p, q, -.02), mat=1)
        o = c.done("lid", ["ceramic", "cut"], self.name, "airfoil"); o["lid"] = [round(float(v), 3) for v in LID * unit(np.array(way) * [1, -self.foil.ss, 1])]
        return o

    def end(self, p0, p1, q):
        """The open end of a passage as two closed rings: the edge itself, and one that leaves the seat of the lid some thickness."""
        l = np.vstack(self.passages); x = np.unique(np.round(l[(np.abs(l[:, 1] - q) < 1e-9) & (l[:, 0] > p0 - 1e-6) & (l[:, 0] < p1 + 1e-6), 0], 9))
        return [np.concatenate([self.low(x, 0 * x + q), self.top(x[::-1], 0 * x + q, up)]) for up in (0, .014)]

    def duct(self, p0, p1, q, steps):
        """Below the open part the passage goes on through platform and root, into the dark. steps: (depth, squeeze, tint)."""
        edge, ring = self.end(p0, p1, q); rings = [edge] + [ring * [1, squeeze, 1] - [0, 0, deep] for deep, squeeze, _ in steps]
        tints = [BARE] + [BARE * t for *_, t in steps]
        loft(self.metal, rings, (False, True), tint=np.repeat(tints, len(ring), axis=0), inside=True, smooth=35)

    def chimney(self, p0, p1, q, surface):
        """Above the open part it goes on up to the outside of the platform. Returns the outline (x, y) of its mouth."""
        edge, ring = self.end(p0, p1, q); up = np.column_stack([ring[:, :2], surface(ring[:, 0], ring[:, 1])])
        loft(self.metal, [edge, ring, up], (False, False), tint=BARE * .8, inside=True, smooth=35); return up[:, :2]

    def slots(self, places, half, wide, long, dark):
        """Slots in the blunt tail. Returns their outlines and extra points that keep the edge straight between them. half: of the tail."""
        A, u = self.foil.back, 1 - 1.2 * long / self.L
        loops = [np.array([(A - wide, z - high), (A + wide, z - high), (A + wide, z + high), (A - wide, z + high)]) for z, high in places]
        for l in loops:
            deep = self.foil.at(u, l[:, 1] / self.H, np.where(l[:, 0] > A, -1, 1) * .92 * wide)
            loft(dark, [self.skin(l[:, 0], l[:, 1]), deep], (False, True), inside=True, tint=np.repeat([.6, DARK], 4))
        side = half * np.array([.80, 1.0, 1.14, 1.45, 2.2]); around = np.concatenate([-side[::-1], side]) + A
        return loops, np.array([(a, z + k * high) for z, high in places for k in (-1, 0, 1) for a in around])


def hp_blade():
    """The rotor blade behind the first burner. Air for the nose runs straight up and out through the shower-head; the rest goes up,
    turns under the tip, comes down, turns above the root, goes up again and leaves between the pins through the tail."""
    foil, name = hpblade_foil(), "hpblade"; H, L = foil.height, float(foil.length(.5)); d = .0135
    q0, q1, t = .050 * H, .895 * H, .026                     # bottom and top of the passages, thickness of the ribs between them
    w1, w2, w3, pins, end, last = (u * L for u in (.096, *map(foil.part, (.32, .55, .76)), .933, .951))      # ribs at 14, 32 and 55 % of the axial length, pins from 76 %
    turn1, turn2 = q1 - .125, q0 + .16                       # the ribs end here and leave room for the turns
    slots = np.arange(16) * .082 + q0 + .055
    comb = [v for z in slots[::-1] for v in ((end, z + .0265, .006), (last, z + .0265, .004), (last, z - .0265, .004), (end, z - .0265, .006))]
    nose = rounded([(.036 * L, q0), (w1 - t / 2, q0), (w1 - t / 2, q1, .02), (.036 * L, q1, .02)])
    snake = [(w1 + t / 2, q0), (w1 + t / 2, q1, .07), (w3 - t / 2, q1, .07), (w3 - t / 2, turn2, .013), (w3 + t / 2, turn2, .013), (w3 + t / 2, q1, .05), (end, q1, .03), *comb, (end, q0, .03), (w2 + t / 2, q0, .08), (w2 + t / 2, turn1, .013), (w2 - t / 2, turn1, .013), (w2 - t / 2, q0)]
    inlet = lambda a, b: abs(a[1] - q0) + abs(b[1] - q0) < 1e-9 and max(a[0], b[0]) < w2
    h = Hollow(foil, name, (.024, .966, .034, .925), [nose, rounded(snake, 5)], inlet)

    # In the flow: pins in six staggered rows, vanes that lead the air around the two turns
    islands = [circle(p, q, .0125) for i, p in enumerate(np.linspace(pins + .02, end - .045, 6)) for q in np.arange(q0 + .045 + .031 * (i % 2), q1 - .03, .0625)]
    for middle, z, r, way, runs in (((w2, turn1), 0, (.045, .085), 1, (0, pi)), ((w3, turn2), 0, (.060, .110), -1, (pi, 2 * pi))):
        for q in r:
            a = np.linspace(runs[0] + .25, runs[1] - .25, 9); arc = lambda r: np.stack([middle[0] + r * np.cos(a) * 1.15, middle[1] + r * np.sin(a)], -1)
            islands.append(np.concatenate([arc(q + .005), arc(q - .005)[::-1]]))
    h.body(islands)
    runs = []                                                # low bars at 45 degrees that stir the air; they lean the way it flows
    for a, b, lo, hi, way in ((.040 * L, w1 - t / 2, q0, q1, 1), (w1 + t / 2, w2 - t / 2, q0, turn1 - .02, 1), (w2 + t / 2, w3 - t / 2, turn2 + .02, turn1 - .02, -1), (w3 + t / 2, pins - .02, turn2 + .02, q1 - .01, 1)):
        rise = min(b - a, .16)
        runs += [((a + .004, z + (rise if way < 0 else 0)), (b - .004, z + (rise if way > 0 else 0))) for z in np.arange(lo + .01, hi - rise - .01, .098)]
    ribs(h.metal, h.low, runs, .0145)

    # Holes: four staggered rows at the nose, two fan-shaped rows on each side
    A, up = lines(foil, blunt=.0139), lambda n, lo=.07, hi=.93, shift=0.: (np.arange(n) + .5 + shift) / n * (hi - lo) * H + lo * H
    shower = drill(foil, [(a, q) for i, a in enumerate((-.106, -.060, -.014, .032)) for q in up(20, shift=.25 * (-1) ** i)], d)
    press_at, suck_at = [(foil.reach(u, -1), n) for u, n in ((.16, 15), (.47, 15))], [(foil.reach(u), n) for u, n in ((.155, 15), (.33, 15))]
    press, suck = ([(a, q) for i, (a, n) in enumerate(rows) for q in up(n, .10, .885, .25 * (-1) ** i)] for rows in (press_at, suck_at))
    pressed, sucked = drill(foil, press, d, True), drill(foil, suck, d, True)
    dots(h.metal, h.low, [(foil.share(a) * L, q) for a, q in press], .009, lambda p, q: h.low(p, q, -.02))

    # The skin, one piece with the coated top of the platform and the tip
    skin, holes = Part(), Part(); tail, extra = h.slots([(z, .026) for z in slots], .0139, .0062, .05, holes)
    foot, top = aerofoil(skin, foil, A, 27, foot=.036, edge=.008, openings=[h.edge, *[l for l, _ in shower + pressed], *tail], extra=extra)
    bores(holes, foil, shower + pressed)
    squealer(skin, holes, foil, top, .024 * float(foil.c(1.)), .038 * H, [.055, .17, .31, .47], .0125)

    # Platform with overlapping edges, shank with pockets, fir-tree root
    lean, lean_root, half, z = lambda x: .15 + .42 * x, lambda x: .10 + .20 * x, .43, -H / 2
    edge = rounded([(-.545, z), (.60, z), (.60, z - .040, .012), (.535, z - .050, .02), (.515, z - .115, .02), (-.475, z - .115, .02), (-.50, z - .085, .02), (-.625, z - .080, .010), (-.625, z - .040, .010), (-.545, z - .040, .010)], 2)
    base = Part()
    outline, = slab(base, finer(edge, .20), half, lean, foil.radius, (z,), [rounded([(-.40, z - .072), (.46, z - .072), (.46, z - .056), (-.40, z - .056)])])
    wall(skin, foil.low, outline, [foot], points=np.stack(np.meshgrid(np.linspace(-.5, .55, 9), np.linspace(-.7, .8, 11)), -1).reshape(-1, 2))
    a, b, c = z - .105, z - .60, z - 1.44                    # below the platform, neck, foot
    teeth = fir(4, b, c, .295, .150, .066); wide = [(.395, a), (.395, a - .10, .04), (.370, a - .36, .05), (.245, b + .02, .04)]
    slim = [(.37, a), (.135, a - .09, .10), (.135, b + .10, .08), (.215, b + .02, .05)]
    outline = shaft(base, [-.46, -.385, -.335, .345, .395, .47], [mirrored(o + teeth) for o in (wide, wide, slim, slim, wide, wide)], lean_root, c)
    ways = [(-.30, .085, .055), (-.02, .13, .055), (.29, .045, .040)]      # three inlets: nose, middle, and a small one that freshens the air at the second turn
    inlets = [rounded([(x + sx * i, lean_root(x) + sy * j, sy) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 4) for x, sx, sy in ways]
    sheet(base, lambda x, y: np.stack([x, y, 0 * x + c], -1), [outline, *inlets], (), lambda x, y: np.stack([x, y, 0 * x + c + 1], -1))
    for l in inlets:
        loft(base, [np.column_stack([l, np.full(len(l), c + dz)]) for dz in (0, .05, .26)], (False, True), inside=True, tint=np.repeat([.8, .45, DARK], len(l)), smooth=50)
    for x0, s in ((-.45, -1), (.46, 1)):                     # wings that keep the hot gas out of the gap beside the disc
        wing = [(x0, a - .20), (x0 + s * .115, a - .20, .015), (x0 + s * .150, a - .155, .01), (x0 + s * .178, a - .155, .008), (x0 + s * .178, a - .235, .02), (x0, a - .275)]
        slab(base, rounded(wing, 2), .375, lean_root, foil.radius, edge=.003)
    for p0, p1 in ((0, w1), (w1, w2)): h.duct(p0, p1, q0, [(0, 1, .92), (.07, .96, .5), (.17, .9, DARK)])

    skin.done("airfoil", ["ceramic"], name, "airfoil", span=[-H / 2, H / 2], zones={"platform": [z - .06, z + .02], "squealer tip": [H / 2 - .062, H / 2 + .01]})
    holes.done("holes", ["ceramic"], name, "film holes")
    base.done("root", ["alloy"], name, "root", zones={"platform": [z - .13, z]}); h.metal.done("inside", ["cut"], name, "pins and ribs")
    h.lid(A, 27, sucked, [(foil.share(a) * L, q) for a, q in suck], .009, runs, .0145)

    # Where the air goes
    up_ = lambda x, *rest: [(x, lean_root(x), c - .14), (x, lean_root(x), c + .30), (x, lean_root(x), b), *rest]
    way = lambda p, q: tuple(h.mid(np.array(p), np.array(q)))
    n = (.036 * L + w1) / 2; m1, m2, m3 = (w1 + w2) / 2, (w2 + w3) / 2, (w3 + pins) / 2
    for i, (a_, f) in enumerate(((.032, .36), (-.060, .62), (.032, .86))):
        air(name, f"nose {i}", up_(-.30, way(n, q0), way(n, (f - .08) * H), way(n, (f - .02) * H), foil.skin(a_, f), foil.skin(a_ * 1.6, f + .03, .03), foil.skin(a_ + np.sign(a_) * .20, f + .05, .03), foil.skin(a_ + np.sign(a_) * .42, f + .05, .02)), 575)
    tip = foil.at(.055, 1.)
    air(name, "tip", up_(-.30, way(n, q0), way(n, .5 * H), way(n, q1), tuple(tip + [0, 0, .02]), tuple(tip + [.05, .06, .09]), tuple(tip + [.18, .18, .11])), 575)
    snake = [way(m1, q0), way(m1, turn1), way(m1 + .02, q1 - .05), way(w2, q1 - .045), way(m2 - .04, q1 - .05), way(m2, turn1), way(m2, turn2), way(m2 + .04, q0 + .06), way(w3, q0 + .055), way(m3 - .04, q0 + .06)]
    for i, f in enumerate((.14, .34, .54, .74)):
        q = slots[np.abs(slots - f * H).argmin()]; out = [foil.at(1., q / H) + k * (foil.at(1., q / H) - foil.at(.97, q / H)) for k in (0, 3, 9)]
        air(name, f"tail {i}", up_(-.02, *snake, *([way(m3, q0 + .16), way(m3, q - .07)] if f > .2 else []), way(m3 + .05, q - .02), way(pins + .06, q), way(end, q), way(last, q), *map(tuple, out)), 575, 60)
    x = ways[2][0]; air(name, "fresh", up_(x, way(w3 + .02, q0 - .06), way(w3 + .06, q0 + .05), way(m3, q0 + .2), way(m3, .5 * H), way(m3, .80 * H)), 575)
    film(foil, name, "pressure", [press[i] for i in (3, 9, 18, 25)], 640); film(foil, name, "suction", [suck[i] for i in (4, 11, 19, 26)], 640, lid=1)


def squealer(skin, holes, foil, top, rim, deep, dust, size):
    """The tip: a pocket with a thin rim that may rub, and holes in its floor through which dust leaves with some air."""
    u = np.linspace(0, 1, 400); u = u[foil.half(u, np.ones(400)) > rim + .006].max()          # the tail is too thin for a pocket
    e = foil.skin(np.linspace(foil.reach(u, -1), foil.reach(u), 74), 1., -rim)[:, :2]; high = lambda d: lambda x, y: np.stack([x, y, foil.high(x, y) - d], -1)
    below = lambda x, y: np.stack([x, y, foil.high(x, y) - 1], -1)
    sheet(skin, high(0.), [top, e], (), below, clear=.004); band(skin, e, high(0.), high(deep), True, tint=.92, smooth=50)
    rings = [circle(*foil.at(u, 1.)[:2], size, 10) for u in dust]
    sheet(skin, high(deep), [e, *rings], (), below, tint=.85)
    for r in rings:
        a, b = high(deep)(r[:, 0], r[:, 1]), high(deep + .035)(r[:, 0], r[:, 1])
        loft(holes, [a, b], (False, True), inside=True, tint=np.repeat([.6, DARK], 10), smooth=60)


def hp_vane():
    """The vane in front of that blade: two platforms and a fat aerofoil with three chambers. A tube of thin sheet stands in each; the air
    comes in from outside, shoots through its holes at the hot wall, then leaves through the film holes, the last of it between the pins."""
    foil, name = hpvane_foil(), "hpvane"; H, L = foil.height, float(foil.length(.5)); d, t = .0155, .040
    q0, q1, w1, w2, pins, end, last = .070 * H, .935 * H, .195 * L, .390 * L, .600 * L, .925 * L, .945 * L; back = pins - .015
    slots = np.arange(14) * .0925 + q0 + .047
    comb = [v for z in slots[::-1] for v in ((end, z + .029, .007), (last, z + .029, .005), (last, z - .029, .005), (end, z - .029, .007))]
    rooms = [(.034 * L, w1 - t / 2), (w1 + t / 2, w2 - t / 2), (w2 + t / 2, back)]
    box = [rounded([(a, q0, .04), (b, q0, .04), (b, q1), (a, q1)], 4) for a, b in rooms[:2]]
    box.append(rounded([(rooms[2][0], q0, .04), (end, q0, .04), *comb[::-1], (end, q1, .04), (back, q1), (rooms[2][0], q1)], 4))
    h = Hollow(foil, name, (.0265, .960, .045, .958), box, lambda a, b: abs(a[1] - q1) + abs(b[1] - q1) < 1e-9 and max(a[0], b[0]) < back + 1e-6)
    islands = [circle(p, q, .017, 10) for i, p in enumerate(np.linspace(pins + .085, end - .06, 6)) for q in np.arange(q0 + .05 + .0435 * (i % 2), q1 - .03, .087)]
    h.body(islands)
    runs = [((a + .012, q), (b - (.012 if i < 2 else -.02), q)) for i, (a, b) in enumerate(rooms) for q in np.arange(q0 + .11, q1 - .06, .165)]     # bars that keep the tubes off the wall
    ribs(h.metal, h.low, runs, .026, stations=5)

    A, up = lines(foil, coarse=.085, nose=.026, tail=.008, blunt=.0168), lambda n, lo=.085, hi=.915, shift=0.: (np.arange(n) + .5 + shift) / n * (hi - lo) * H + lo * H
    shower = drill(foil, [(a, q) for i, a in enumerate((-.262, -.200, -.138, -.076, -.014, .048, .104)) for q in up(17, shift=.25 * (-1) ** i)], d)
    press, suck = ([(foil.reach(u, side), q) for i, u in enumerate(rows) for q in up(15, .09, .905, .25 * (-1) ** i)] for side, rows in ((-1, (.165, .335, .555)), (1, (.105, .285))))
    pressed, sucked = drill(foil, press, d, True), drill(foil, suck, d, True)
    dots(h.metal, h.low, [(foil.share(a) * L, q) for a, q in press], .011, lambda p, q: h.low(p, q, -.02))
    skin = Part(); tail, extra = h.slots([(z, .028) for z in slots], .0168, .0078, .08, skin)
    feet = aerofoil(skin, foil, A, 22, foot=.050, head=.050, openings=[h.edge, *[l for l, _ in shower + pressed], *tail], extra=extra)
    bores(skin, foil, shower + pressed)

    # Platforms: sides as steep as the blade needs, seal slots in them; hooks for the casing outside, two rails for the seal ring inside
    top, low, metal = H / 2, -H / 2, Part(); lean = lambda x: -.175 - .85 * x; lean_in = lambda x: -.030 - .85 * x; roof = top + .075
    out = rounded([(-.80, top), (.82, top), (.82, top + .058, .01), (.70, top + .066, .02), (.70, top + .205, .02), (.80, top + .205, .010), (.80, top + .262, .012), (.625, top + .262, .012), (.625, roof, .03),
                   (-.655, roof, .03), (-.655, top + .235, .012), (-.84, top + .235, .012), (-.84, top + .180, .010), (-.73, top + .180, .02), (-.73, top + .066, .02), (-.80, top + .058, .01)], 3)
    ins = rounded([(-.80, low), (-.80, low - .050, .01), (-.66, low - .060, .02), (-.66, low - .235, .010), (-.655, low - .245), (-.60, low - .245, .010), (-.60, low - .065, .03), (.60, low - .065, .03), (.60, low - .225, .010),
                   (.67, low - .225, .010), (.67, low - .060, .02), (.82, low - .050, .01), (.82, low)], 3)
    slot = lambda a, b, z: rounded([(a, z - .009), (b, z - .009), (b, z + .009), (a, z + .009)])
    roof_, gas = slab(metal, finer(out, .3), .715, lean, foil.outer, (roof, top), [slot(-.62, .60, top + .036)], 9, .0045)
    floor, = slab(metal, finer(ins, .3), .520, lean_in, foil.radius, (low,), [slot(-.62, .60, low - .030)], 7, .0045)
    spots = np.stack(np.meshgrid(np.linspace(-.7, .7, 12), np.linspace(-1.5, 1.2, 22)), -1).reshape(-1, 2)
    wall(skin, foil.low, floor, [feet[0]], 1, spots); wall(skin, foil.high, gas, [feet[1]], -1, spots)
    over = lambda x, y: roof - y * y / 2 / foil.outer; mouths = [h.chimney(a, b, q1, over) for a, b in rooms]; wall(metal, over, roof_, mouths, 1, spots)

    tubes = Part()
    for (a, b), l in zip(rooms, mouths): sleeve(tubes, h, a, b, q0 + .02, l, over)
    skin.done("airfoil", ["ceramic"], name, "airfoil", span=[-H / 2, H / 2], zones={"platform": [low - .02, low + .02, top - .06, top + .01]})
    metal.done("platforms", ["alloy"], name, "platform")
    tubes.done("tubes", ["cut"], name, "insert"); h.metal.done("inside", ["cut"], name, "pins and ribs")
    h.lid(A, 22, sucked, [(foil.share(a) * L, q) for a, q in suck], .011, runs, .021, (.55, .83, .02))

    # Where the air goes
    way = lambda p, q, side=0.: tuple(foil.at(p / L, q / H, side * float(foil.hollow(p / L, q / H, -1)))); m1, m2, m3 = ((a + b) / 2 for a, b in rooms)
    into = lambda p, q: [way(p, H + .34), way(p, H + .10), way(p, q1), way(p, q + .12), way(p, q + .02)]
    for i, (a, q) in enumerate(((-.014, .30), (.048, .58), (-.138, .84))):
        s = 1 if a > 0 else -1
        air(name, f"nose {i}", [*into(m1, q * H), way(.060 * L, q * H), foil.skin(a, q), foil.skin(a + .06 * s, q + .02, .05), foil.skin(a + .30 * s, q + .03, .035), foil.skin(a + .60 * s, q + .03, .025)], 575)
    for i, (m, a, q) in enumerate(((m2, press[15 + 4], .30), (m2, press[15 + 10], .68))):       # out of the tube, along the wall, through a film hole
        p = float(foil.share(a[0])) * L
        air(name, f"wall {i}", [*into(m, a[1]), way(m, a[1], -.80), way((m + p) / 2, a[1], -.92), foil.skin(a[0], a[1] / H), foil.skin(a[0] - .10, a[1] / H, .035), foil.skin(a[0] - .45, a[1] / H, .02)], 575)
    for i, f in enumerate((.16, .40, .64, .86)):
        q = slots[np.abs(slots - f * H).argmin()]; o = [foil.at(1., q / H) + k * (foil.at(1., q / H) - foil.at(.98, q / H)) for k in (0, 3, 9)]
        air(name, f"tail {i}", [*into(m3, q), way(m3 + .06, q - .01), way(back - .01, q - .01), way(pins + .1, q), way(end, q), way(last, q), *map(tuple, o)], 575, 60)
    film(foil, name, "pressure", [press[i] for i in (3, 11, 34, 41)], 640, .55)
    film(foil, name, "suction", [suck[i] for i in (3, 11, 19, 26)], 640, .55, lid=1)


def sleeve(part, h, a, b, low, mouth, over, gap=.034, sheet_=.011):
    """A tube of perforated sheet in the chamber a to b, open at the top, with a collar that covers the mouth of the chamber. Windows are cut
    into it: a large one towards the lid, a smaller one behind it, so that one sees the wall it cools."""
    foil, L, H = h.foil, h.L, h.H; a, b = a + gap, b - gap; n = 9; flat = np.linspace(a + .035, b - .035, n); top = H + .110
    p = np.concatenate([[b, b, b - .012], flat[::-1], [a + .012, a, a, a, a + .012], flat, [b - .012, b, b]])          # once around: the flat side
    k = np.concatenate([[0, .62, .90], np.ones(n), [.90, .62, 0, -.62, -.90], -np.ones(n), [-.90, -.62, 0]])           # towards the lid is first, k = 1
    room = lambda x, f, s: np.where(s > 0, foil.hollow(x, f), foil.hollow(x, f, -1)) - gap
    m = foil.at(p / L, .5, k * room(p / L, .5 + 0 * p, k)); w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))])

    def skin(v, q, deep=0.):
        x, s = np.interp(v % w[-1], w, p), np.interp(v % w[-1], w, k); x = x - np.clip((x - (a + b) / 2) / (b - a) * 2, -1, 1) * deep
        return foil.at(x / L, q / H, s * (room(x / L, q / H, s) - deep))
    inner, axis = lambda v, q: skin(v, q, sheet_), lambda v, q: foil.at((a + b) / 2 / L, q / H); q = np.linspace(low, top, 11)
    sides = w[3:3 + n], w[8 + n:8 + 2 * n]; ends = w[2 + n:9 + n], np.concatenate([w[7 + 2 * n:], w[1:4] + w[-1]])
    frame = lambda e, f0, f1, cut: finer(rounded([(e[0 if i < 0 else -1] - i * cut * np.ptp(e), f * H, .03) for i, f in ((-1, f0), (1, f0), (1, f1), (-1, f1))], 3), .09)
    windows = frame(sides[0], .20, .80, .10), frame(sides[1], .30, .56, .22)
    for way, sign in ((skin, 1), (inner, -1)):
        face = lambda P, T: part.add(way(P[:, 0], P[:, 1]), T, sign * normals(way, P, axis, .009), tint=1. if sign > 0 else .9)
        for v, l in zip(sides, windows):
            ring = np.concatenate([np.stack([v, 0 * v + low], -1), np.stack([0 * q[1:-1] + v[-1], q[1:-1]], -1), np.stack([v[::-1], 0 * v + top], -1), np.stack([0 * q[1:-1] + v[0], q[-2:0:-1]], -1)])
            face(*triangulate([ring, l], np.stack(np.meshgrid(v[1:-1], q[1:-1]), -1).reshape(-1, 2), .015))
        for v in ends:                                       # the round edges: no triangle may cut across them
            c = len(v)
            face(np.stack(np.meshgrid(v, q), -1).reshape(-1, 2), [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(len(q) - 1) for i in range(c - 1)])
    for l in windows: band(part, l, skin, inner, True)
    e, c = w[:-1], len(w) - 1; at = lambda way, q: way(e, 0 * e + q)
    for way, up in ((skin, -1), (inner, 1)): part.add(at(way, low), cap(at(way, low)), toward=up * UP)
    part.add(np.concatenate([at(skin, top), at(inner, top)]), [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], toward=UP)
    o = inset(mouth, -.013); d = unit(np.roll(o, -1, 0) - o); o = rounded([(*v, .014 * (i @ j < .8)) for v, i, j in zip(o, np.roll(d, 1, 0), d)], 3)
    on = lambda up: lambda x, y: np.stack([x, y, over(x, y) + up], -1); sheet(part, on(.013), [o, at(skin, top)[:, :2]], (), on(0.))
    band(part, o, on(.013), on(-.002), False)
    for way, v, l, back in ((skin, sides[0], windows[0], axis), (inner, sides[1], windows[1], lambda v, q: skin(v, q, -.05))):
        (x0, y0), (x1, y1) = l.min(0) - .022, l.max(0) + .022
        dots(part, way, [(x, y) for i, x in enumerate(np.arange(v[0] + .02, v[-1] - .01, .070)) for y in np.arange(low + .06 + .04 * (i % 2), .93 * H, .080) if not (x0 < x < x1 and y0 < y < y1)], .0125, back)


# The two solid ones -------------------------------------------------------------------------------

def compressor_blade():
    """A rotor blade of the front stages: thin, wide and twisted, on a straight dovetail."""
    foil, name = compressor_foil(), "compressor"; z = -foil.height / 2; lean = lambda x: -.030 + .344 * x; skin, base, root_ = Part(), Part(), Part()
    foot, top = aerofoil(skin, foil, lines(foil, .05, .0045, .004), 38, foot=.050, edge=.006); wall(skin, foil.high, top, [])
    edge = rounded([(-.80, z), (.85, z), (.85, z - .045, .012), (.80, z - .085, .02), (-.75, z - .085, .02), (-.80, z - .045, .012)], 2)
    outline, = slab(base, finer(edge, .16), .285, lean, foil.radius, (z,), edge=.006, across=7)
    wall(base, foil.low, outline, [foot], points=np.stack(np.meshgrid(np.linspace(-.75, .8, 13), np.linspace(-.5, .5, 11)), -1).reshape(-1, 2))
    a = z - .080
    tail = [(.225, a), (.170, a - .045, .05), (.170, a - .115, .045), (.300, a - .245, .035), (.300, a - .345, .035), (.250, a - .400, .015)]      # flanks at 45 degrees
    shaft(root_, [-.735, .785], [mirrored(tail, 5)] * 2, lean, edge=.014)
    skin.done("airfoil", ["airfoil"], name, "airfoil", span=[z, -z]); base.done("platform", ["airfoil"], name, "platform")
    root_.done("root", ["machined"], name, "root")


def lp_blade():
    """The last rotor blade: long, slender, uncooled. Its shroud locks into the neighbours' and carries two fins against the casing."""
    foil, name = lpblade_foil(), "lpblade"; H, z = foil.height, -foil.height / 2
    foil.high = lambda x, y: H / 2 + .16 * x - y * y / 2 / foil.outer      # the casing opens towards the exhaust
    lean = lambda x: .012 + .20 * x; skin, base, root_, band_ = Part(), Part(), Part(), Part()
    foot, head = aerofoil(skin, foil, lines(foil, .034, .0035, .0026), 38, foot=.030, head=.026)
    edge = rounded([(-.375, z), (.395, z), (.395, z - .030, .008), (.365, z - .055, .012), (-.345, z - .055, .012), (-.375, z - .030, .008)], 2)
    outline, = slab(base, finer(edge, .10), .158, lean, foil.radius, (z,), edge=.004); wall(base, foil.low, outline, [foot])
    a, b, c = z - .050, z - .165, z - .700; neck = [(.135, a), (.080, a - .035, .04), (.080, b + .035, .03)]
    shaft(root_, [-.340, .360], [mirrored(neck + fir(4, b, c, .120, .058, .030))] * 2, lean, edge=.007)

    # The shroud: Z-shaped sides, the steep part (37 degrees from the plane of the wheel) presses on the neighbour; corners that carry nothing are cut away
    half, mid = .238, lambda x: .050 + .15 * (x - np.clip(x, -.06, .06)) + 1.327 * np.clip(x, -.06, .06)
    lo, hi = lambda x, r=0.: (x, mid(x) - half, r), lambda x, r=0.: (x, mid(x) + half, r)
    shape = finer(rounded([lo(-.255, .012), lo(-.06, .010), lo(.06, .010), lo(.125, .03), (.125, .000, .05), (.245, .095, .03), hi(.245, .012), hi(.06, .010), hi(-.06, .010), hi(-.125, .03), (-.125, .010, .05), (-.255, -.040, .03)], 4), .07)
    on = lambda up: lambda x, y: np.stack([x, y, foil.high(x, y) + up], -1); wall(band_, foil.high, shape, [head], -1); small = inset(shape, .004)
    band(band_, shape, on(0.), on(.031), False, smooth=40); k = len(shape); rim = np.concatenate([on(.031)(*shape.T), on(.035)(*small.T)])
    band_.add(rim, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], toward=UP, smooth=20); sheet(band_, on(.035), [small], (), on(0.))
    for x0 in (-.088, .088):
        y = np.linspace(mid(x0) - half + .003, mid(x0) + half - .003, 9)
        cut = [(-.024, -.004), (-.013, .008), (-.0085, .024), (-.0045, .092), (.0045, .092), (.0085, .024), (.013, .008), (.024, -.004)]
        loft(band_, [np.array([[x0 + dx, v, foil.high(x0, v) + .16 * dx * (up < .05) + .035 + up] for dx, up in cut]) for v in y], smooth=35)
    skin.done("airfoil", ["cast"], name, "airfoil", span=[z, -z]); base.done("platform", ["cast"], name, "platform")
    root_.done("root", ["machined"], name, "root"); band_.done("shroud", ["cast"], name, "shroud")


def build():
    compressor_blade()
    hp_blade()
    hp_vane()
    lp_blade()


def sink(o, deep=.006):
    """The dark discs that stand for holes would put the points of the wall below them in the shade: they go behind the wall while it is baked."""
    k = len(o.data.vertices); v, n, t = (np.empty(3 * k, np.float32) for _ in range(3)); o.data.vertices.foreach_get("co", v)
    o.data.vertex_normals.foreach_get("vector", n)
    o.data.attributes["tint"].data.foreach_get("vector", t); o.data.vertices.foreach_set("co", v - deep * n * (t <= DARK * 1.01)); o.data.update(); return v


def shade(distance=.3, samples=64):
    """Soft contact shadows in the points, times the tints. kit.shade_ends() is made for the engine; here every exhibit is baked by itself,
    with its lid off, because all four stand in the same place and visitors look inside."""
    sc = bpy.context.scene; sc.render.engine, sc.cycles.samples, sc.render.bake.target = "CYCLES", samples, "VERTEX_COLORS"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = distance; every = [o for o in bpy.data.objects if o.type == "MESH"]
    for one in {o["part"]: 0 for o in every}:
        for o in every:
            mine = o["part"] == one; o.hide_render = not mine; o.select_set(mine)
            if mine: o.data.color_attributes.active_color = o.data.color_attributes.new("ao", "BYTE_COLOR", "POINT"); bpy.context.view_layer.objects.active = o
            if "lid" in o: o.location = o["lid"]
        places = {o: sink(o) for o in every if o["part"] == one}
        bpy.ops.object.bake(type="AO")
        for o, v in places.items(): o.data.vertices.foreach_set("co", v); o.data.update()
    for o in every:
        n = len(o.data.vertices); light, tint = np.empty(4 * n, np.float32), np.empty(3 * n, np.float32); o.hide_render, o.location = False, (0, 0, 0)
        colours = o.data.color_attributes["ao"].data; colours.foreach_get("color", light); o.data.attributes["tint"].data.foreach_get("vector", tint)
        light = light.reshape(-1, 4); light[:, :3] = (1 - .85 * (1 - light[:, :1])) * tint.reshape(-1, 3); colours.foreach_set("color", light.ravel())
        o.data.attributes.remove(o.data.attributes["tint"])


if __name__ == "__main__":
    clear(); build(); shade(); export(sys.argv[1])
