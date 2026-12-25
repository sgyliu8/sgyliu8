"""Two short straight rows side by side, cut flat at the top so that the sections are seen: a compressor row and a turbine row.

One unit is one chord, the same for both. Gas flows along +x, the blades of a row stand one behind the other along y, and both
rows would turn towards -y, as in the engine at the top of the wheel. The sections are the formula of exhibits.py with typical
numbers of published blades. The lines in the gas are streamlines: the plane flow through an endless row of the same section.

    python exhibit_rows.py OUT.glb [SECTIONS.json]      builds, bakes the soft shadows, writes the file (and both outlines)
"""
import json

import numpy as np

from kit import *
from exhibits import UP, Foil, Part, aerofoil, bores, circle, drill, finer, inset, lines, loft, march, normals, path, ribs, rounded, shade, sheet, strip, through, triangulate, unit

HEIGHT, TOP = .8, .40                                        # of the blades; they stand from -TOP to TOP
COUNT, MIDDLE = 4, 1                                         # blades in a row, and the one that is a part of its own
ROOT = np.linspace(.62, 1, 6)                                # the hollow curve at the foot, a little darker towards the plate
COAT, BOND = .0105, .0045                                    # ceramic and the layer that holds it, about 3 times too thick to be seen
NOSE = -.105, -.056, -.007, .042                             # rows of holes around the nose of the turbine blade, along the skin
DEEP = .55                                                   # how far down the channels are modelled; below that it is dark
SLIT, FLOOR = .0045, .028                                    # half the width of the slot in the turbine tail; depth of the one that the cut has opened


def straight(inlet, outlet, stagger, thick, peak, nose, tail, chord=1., **more):
    """The same section from foot to tip. Angles from the axis, nose as a diameter; the rest in shares of the chord."""
    return Foil(HEIGHT, 1e6, *map(through, (chord, inlet, outlet, stagger, thick, peak, nose, tail)), **more)


class Row:
    """A section, its spacing and the flow it was made for. to and off: angles of the gas before and after, up in the drawing is plus."""

    def __init__(self, foil, pitch, to, off, x):
        self.foil, self.pitch, self.to, self.off, self.x = foil, pitch, to, off, x
        p = outline(foil); self.span = p.real.min(), p.real.max(); middle = (p.imag.max() + p.imag.min()) / 2
        self.places = [np.array([x - sum(self.span) / 2, (i - (COUNT - 1) / 2) * pitch - middle, 0]) for i in range(COUNT)]


def rows():
    compressor = straight(-57.5, -32.5, -44, .06, .45, .012, .012, wedge=.075)
    turbine = straight(40, -66, -26, .25, .30, .092, .028, .966, blunt=.7, wedge=.04)      # chord 1 along a straight edge laid on the hollow side
    return Row(compressor, 1 / 1.3, 55, 39.3, -.98), Row(turbine, .70, -40, 64, .98)


# The gas ------------------------------------------------------------------------------------------

class Cascade:
    """Plane flow without friction through an endless row of the outline `body` (complex numbers), `pitch` apart. The outline carries
    vortices, just strong enough to make it a streamline; together they turn the flow from one angle to the other."""

    def __init__(self, body, pitch, to, off):
        a, d = body, np.roll(body, -1) - body; long, n = np.abs(d), len(body); self.pitch = pitch
        t, w = np.polynomial.legendre.leggauss(6); self.at, weight = (a[:, None] + d[:, None] * (t + 1) / 2).ravel(), (long[:, None] * w / 2).ravel()
        before, after = tan(radians(to)), tan(radians(off)); self.mean, total = (before + after) / 2, pitch * (after - before)
        sheet_ = (self.kernel((a + d / 2)[:, None] - self.at) * weight).reshape(n, n, -1).sum(2)
        sheet_[np.diag_indices(n)] -= (long * (np.log(long / 2) - 1) - (w / 2 * np.log(np.abs(long[:, None] * t / 2)) * long[:, None]).sum(1)) / 2 / pi      # its own panel exactly
        m = a + d / 2; found = np.linalg.solve(np.block([[sheet_, -np.ones((n, 1))], [long[None], np.zeros((1, 1))]]), np.append(self.mean * m.real - m.imag, total))
        self.strength, self.level = np.repeat(found[:n], len(t)) * weight, found[n]

    def kernel(self, z):
        q = 2 * pi * z / self.pitch; return -np.log(2 * (np.cosh(q.real) - np.cos(q.imag))) / 4 / pi

    def stream(self, z):
        """How much gas passes between a point and the blade below it, as a share of what goes through one passage."""
        return (z.imag - self.mean * z.real + self.kernel(z[:, None] - self.at) @ self.strength - self.level) / self.pitch

    def way(self, z):
        v = np.conj(1 - 1j * self.mean + (1 / np.tanh(pi * (z[:, None] - self.at) / self.pitch)) @ self.strength / 2j / self.pitch); return v / np.abs(v)

    def lines(self, shares, span, step=.012, run=.44):
        """Streamlines through the passage above the blade, given by the share of gas below them. They begin and end `run` before and
        behind the row, which spans from x to x."""
        x0, x1 = span[0] - run, span[1] + run; shares = np.asarray(shares, float); lo, hi = np.full(len(shares), -4.), np.full(len(shares), 4.)
        for _ in range(40):
            y = (lo + hi) / 2; low = self.stream(x0 + 1j * y) < shares; lo, hi = np.where(low, y, lo), np.where(low, hi, y)
        z = [x0 + 1j * (lo + hi) / 2]
        while z[-1].real.min() < x1:
            p = z[-1]; a = self.way(p); b = self.way(p + step / 2 * a); c = self.way(p + step / 2 * b); z.append(p + step / 6 * (a + 2 * b + 2 * c + self.way(p + step * c)))
        out = []
        for q in np.array(z).T:
            d = np.concatenate([[0], np.cumsum(np.abs(np.diff(q)))]); a, b = (np.interp(x, q.real, d) for x in span); out.append(q[(d > a - run) & (d < b + run)])
        return out


def outline(foil):
    """The section as complex numbers, once around, without a point twice."""
    p = foil.skin(lines(foil, .022, .003, .003)[:-1], .5); return p[:, 0] + 1j * p[:, 1]


def gas(row, flow, name, shares, z):
    """Lines through the three passages."""
    field = Cascade(outline(row.foil), row.pitch, row.to, row.off); put(row, flow, name, field.lines(shares, row.span), z)


def put(row, flow, name, found, z, n=30):
    for i, place in enumerate(row.places[:-1]):
        for k, q in enumerate(found):
            current(f"{name} {i + 1}.{k + 1}", flow, path(np.stack([q.real, q.imag, 0 * q.real + z], -1) + place, n), part="rows", of="rows", width=.014)


def stalled(row, flow, name, steep, z):
    """The same row when the air comes in too steeply (steep > 0) or too flat. It no longer follows one side of the blade: the back from 30 %
    of the chord on, or the hollow side from just behind the sharp nose. A body of dead air lies there and behind the tail, the plane flow
    runs around both, and the air next to it is dragged into slow whirls."""
    if steep > 0: side, start, off = 1, .30, 52; free, tail_ = ((.95, .285, .10), (1.85, .235, -.04)), ((1.0, -.004, .16), (1.85, .220, .12)); shares, curls = (.075, .19, .47, .76), ((.80, .100, 1.8), (1.36, .105, 1.7))
    else: side, start, off = -1, .03, 42; free, tail_ = ((.60, -.165, -.02), (1.0, -.165, .05), (1.85, -.075, .05)), ((1.0, .004, -.12), (1.85, -.060, -.04)); shares, curls = (.92, .80, .52, .25), ((.58, .088, 1.8), (1.14, .088, 1.7))
    foil = row.foil; nose, tail = foil.at(0., .5)[:2] @ [1, 1j], foil.at(1., .5)[:2] @ [1, 1j]; along = tail - nose; here = lambda c, n: nose + along * (c + 1j * n)
    body = foil.skin(np.concatenate([foil.reach(np.linspace(0, 1, 40) ** 1.6, -side)[::-1], foil.reach(np.linspace(0, start ** .5, 24) ** 2, side)[1:]]), .5)[:, :2] @ [1, 1j]      # tail, nose, up to where it leaves
    edge = (body[-1] - nose) / along; lift = (body[-1] - body[-2]) / along      # leaves along the skin
    c, d = np.linspace(edge.real, 1.85, 60)[1:], np.linspace(1.85, 1.0, 26)[1:-1]
    field = Cascade(np.concatenate([body, here(c, spline(c, [(edge.real, edge.imag, lift.imag / lift.real), *free])), here(d, spline(d, tail_))]), row.pitch, row.to + steep, off)
    near, next_, *rest = field.lines(shares, row.span); nose = nose + (1j * row.pitch if side < 0 else 0); whirls = []      # the hollow side belongs to the blade above the passage
    for q, start, size, turns in zip((near, next_), *zip(*curls)):      # one beside the rear of the blade, one behind the tail
        cut_ = q[((q - nose) / along).real < start]; a = np.linspace(0, 2 * pi * turns, 90); r = size * (1 - .75 * a / a[-1])
        middle = cut_[-1] / along - 1j * side * size; whirls.append(np.concatenate([cut_, (middle + 1.4 * r * np.sin(a) + 1j * side * r * np.cos(a))[1:] * along]))
    put(row, flow, name, whirls, z, 64); put(row, flow, name + " free", rest, z)


def spline(x, knots):
    """A smooth curve through (x, y, slope)."""
    y = np.zeros(len(x))
    for (a, p, s), (b, q, t) in zip(knots, knots[1:]):
        k = (x - a) / (b - a); on = (k >= 0) & (k <= 1 + 1e-9); k = k[on]; h = b - a
        y[on] = p * (1 + 2 * k) * (1 - k) ** 2 + h * s * k * (1 - k) ** 2 + q * k * k * (3 - 2 * k) + h * t * k * k * (k - 1)
    return y


# Blades -------------------------------------------------------------------------------------------

def compressor_blade(foil):
    """Solid metal. A hollow quarter circle at the foot. The cut face is bright right up to its edge: a line or a bevel around it would
    be thinner than a pixel on the page and break up."""
    skin, A = Part(), lines(foil, .032, .0030, .0025)
    foot, top = aerofoil(skin, foil, A, 10, foot=.024); a = A[:-1]; skin.t[1] = skin.t[1] * np.repeat(ROOT, len(a))[:, None]
    skin.add(np.column_stack([top, np.full(len(top), TOP)]), triangulate([top])[1], toward=UP, mat=1)
    return skin, foot


def ease(u, a, b):
    t = np.clip((u - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Turbine:
    """The cooled blade: ceramic, the layer below it, metal with three channels and a room with pins, open through a slot in the tail."""

    def __init__(self, foil):
        self.foil, self.L = foil, float(foil.length(.5)); self.metal, self.coat = Part(), Part()
        u = np.linspace(.98, 1, 4000); self.lip = float(np.interp(-SLIT, -foil.half(u, .5 + 0 * u), u))      # where the slot meets the outside
        self.end = .945                                      # up to here the last room is open over the whole height, then slots and bridges take turns
        self.ways = [(.052, .128, .020, .014), (.153, .308, .016, .016), (.333, .545, .016, .016)]      # from, to, radius of the corners: nose, two in the middle
        self.last = .570, .016
        low, up = foil.reach(self.lip, -1), foil.reach(self.lip); tail = np.array([.0085, .0110, .0132, .0158, .020, .027, .038])
        a, b = (np.concatenate([march(0, e - .038, lambda A: min(.036, .009 + .12 * A, .013 + .25 * abs(e - A))), e - tail[-2::-1], [stop]]) for e, stop in ((foil.front, -low), (foil.back, up)))
        self.A = np.concatenate([-a[::-1], b[1:]]); s = foil.share(self.A); thin = ease(s, .55, .93); self.thick, self.bond = COAT - (COAT - .0030) * thin, BOND - (BOND - .0014) * thin

    def room(self, u, side=1):
        """From the middle line to the wall of the cooling channel: the outside less ceramic and metal, but never narrower than the slot."""
        wall = .047 - .012 * ease(u, 0, .14) - .010 * ease(u, .2, .6) - .017 * ease(u, .62, .93); a = self.foil.half(u, .5 + 0 * u) - wall + (.002 if side > 0 else 0)
        return (a + SLIT + np.sqrt((a - SLIT) ** 2 + .003 ** 2)) / 2 - .0009 * ease(u, .8, .95)

    def wall(self, u, side, z, up=0.):
        """A place on the wall of a channel, or `up` above it."""
        u, side, z, up = np.broadcast_arrays(np.asarray(u, float), side, z, up); return self.foil.at(u, (z + TOP) / HEIGHT, side * (self.room(u) - up))

    def corner(self, u, u0, u1, r0, r1):
        """How far the wall draws in near both ends of a channel."""
        out = 0 * u
        for d, r in ((u - u0, r0), (u1 - u, r1)): d = np.clip(d * self.L, 0, r); out = np.maximum(out, r - np.sqrt(r * r - (r - d) ** 2))
        return out

    def ring(self, u0, u1, r0, r1):
        """The outline of a channel, seen from above."""
        bend = lambda r: r / self.L * (1 - np.cos(np.linspace(0, pi / 2, 5))); u = np.concatenate([u0 + bend(r0), march(u0 + r0 / self.L, u1 - r1 / self.L, lambda _: .032)[1:-1], u1 - bend(r1)[::-1]])
        a, b = (self.wall(u, side, TOP, self.corner(u, u0, u1, r0, r1)) for side in (-1, 1)); return np.concatenate([a, b[::-1]])

    def tail_room(self):
        """The last room from the slot on the suction side, around its front end, back to the slot. The first three points on each side lie on the
        outside, under the ceramic and under the layer below it."""
        u0, r = self.last; edge = self.lip - np.array([0, self.thick[-1], self.thick[-1] + self.bond[-1]]) / self.L
        u = np.concatenate([edge, np.linspace(self.end, u0 + r / self.L, 13), u0 + r / self.L * (1 - np.cos(np.linspace(pi / 2, 0, 5)))[1:]])
        up = np.where(u > self.end + 1e-9, self.room(u) - SLIT, self.corner(u, u0, 9., r, 0)); a, b = (self.wall(u, side, TOP, up) for side in (1, -1)); return np.concatenate([a, b[::-1]])

    def cut(self, holes):
        """What the cut shows: ceramic and the dark line of the layer below it belong to different parts, then the metal with its channels."""
        f, A = self.foil, self.A; path_ = self.tail_room(); k = len(path_) - 1
        rings = [f.skin(A, 1.), f.skin(A, 1., -self.thick), f.skin(A, 1., -self.thick - self.bond)]
        for i, r in enumerate(rings): r[0], r[-1] = path_[k - i], path_[i]
        n = len(A); quads = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        self.coat.add(np.concatenate(rings[:2]), quads, toward=UP); self.metal.add(np.concatenate(rings[1:]), quads, toward=UP, mat=1, tint=.6)
        channels = [self.ring(*w) for w in self.ways]; whole = np.concatenate([rings[2], path_[3:-3]])
        P, T = triangulate([whole[:, :2], *[c[:, :2] for c in channels]]); self.metal.add(np.column_stack([P, np.full(len(P), TOP)]), T, toward=UP)
        for c in channels: self.shaft(c, TOP)
        # The slot that the cut has opened: sides, floor, and below it the room that the bridges close
        low = path_ - [0, 0, FLOOR]; e = 3; d = np.diff(path_, axis=0); into = np.stack([d[:, 1], -d[:, 0], 0 * d[:, 0]], -1); m = k + 1
        self.metal.add(np.concatenate([path_, low]), [(i, i + 1, m + i + 1, m + i) for i in range(k)], toward=into * np.sign((into[2] @ (path_[k - 2] - path_[2]))), mat=1)
        seam = f.skin(np.array([f.back]), 1.) - [0, 0, FLOOR]; left, right = low[:e + 1], low[k - e:][::-1]
        self.metal.add(np.concatenate([left, right, seam]), [(i, i + 1, e + 2 + i, e + 1 + i) for i in range(e)] + [(0, e + 1, 2 * e + 2)], toward=UP, mat=1)
        self.shaft(low[e:k - e + 1], TOP - FLOOR)
        for h in holes: self.metal.add(np.column_stack([h, np.full(len(h), TOP + .0007)]), [tuple(range(len(h)))], toward=UP, mat=1, tint=.12)

    def shaft(self, ring, top):
        """The walls of a channel down into the dark."""
        deep = np.array([0, .025, .06, .11, .18, .27, .39, DEEP]); rings = [np.column_stack([ring[:, :2], np.full(len(ring), top - d)]) for d in deep]
        loft(self.metal, rings, (False, False), inside=True, mat=1, smooth=50); self.metal.add(rings[-1], [tuple(t) for t in triangulate([ring[:, :2]])[1]], toward=UP, mat=1, tint=.4)

    def inside(self):
        """Low bars at 45 degrees on both walls of the channels, pins from wall to wall in the last room."""
        L, way = self.L, lambda side: lambda p, z, up: self.wall(p / self.L, side, z, up)
        for u0, u1, *_ in self.ways:
            a, b = u0 * L + .009, u1 * L - .007
            for side in (-1, 1):
                z = TOP - .020 - (b - a) - (.034 if side > 0 else 0) - .072 * np.arange(np.floor((DEEP - .06 - b + a) / .072))
                ribs(self.metal, way(side), [((a, q), (b, q + b - a)) for q in z], .0095, mat=1)
        u = np.linspace(.625, .905, 6)
        for i, q in enumerate(u):
            for z in np.arange(TOP - .030 - .028 * (i % 2), TOP - DEEP + .02, -.056):
                c = circle(q * L, z, .0095, 8); n = np.array([self.foil.at(q + .001, .5, 0.) - self.foil.at(q, .5, 0.)]); a, b = (self.wall(c[:, 0] / L, s, c[:, 1], -.002) for s in (-1, 1)); w = 2 * pi * (np.arange(8) + .5) / 8
                around = np.outer(np.cos(w), unit(n)[0]) + np.outer(np.sin(w), UP); self.metal.add(np.concatenate([a, b]), [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)], np.concatenate([around, around]), mat=1)

    def outside(self):
        """The ceramic skin with its holes, the slots of the tail and the hollow curve at the foot. Returns the outline of the foot and,
        for the cut face, the holes that lie in its plane."""
        f, A, H = self.foil, self.A, HEIGHT; foot = .024; d = .0095
        up = lambda n, shift: foot + .035 + (np.arange(n) + .5 + shift) / n * (H - foot - .075)
        nose = [(a, q) for i, a in enumerate(NOSE) for q in up(14, .25 * (-1) ** i)]
        sides = [(f.reach(.235), q) for q in up(11, .2)] + [(f.reach(u, -1), q) for u, shift in ((.28, -.2), (.52, .2)) for q in up(11, shift)]
        holes = drill(f, nose, d) + drill(f, sides, d, True); bores(self.coat, f, holes, mat=1)
        back, front, lo, hi = f.back, -f.front, A[0], A[-1]; slots = np.array([(z - .046, z) for z in np.arange(H - FLOOR - .030, foot + .09, -.076)])[::-1]
        right = [v for a, b in slots for v in ((back, a), (hi, a), (hi, b), (back, b))] + [(back, H - FLOOR), (hi, H - FLOOR)]
        left = [(q + front - back if q == back else lo, z) for q, z in right]
        ring = np.concatenate([[(front, foot)], np.stack([A, 0 * A + foot], -1), [(back, foot)], right, np.stack([A[::-1], 0 * A + H], -1), left[::-1]])
        q = np.concatenate([[foot + .02, foot + .05], np.linspace(foot + .11, H - .10, 6), [H - .045]]); grid = np.stack(np.meshgrid(A[1:-1], q), -1).reshape(-1, 2)
        rear = np.concatenate([A[1:9], A[-9:-1]]); marks = np.unique(np.concatenate([slots.ravel(), slots.mean(1), slots[:, 0] - .015, [H - FLOOR]])); grid = np.concatenate([grid, np.stack(np.meshgrid(rear, marks), -1).reshape(-1, 2)])
        sheet(self.coat, lambda A, q: f.skin(A, q / H), [ring, *[h[0] for h in holes]], grid, lambda A, q: f.at(f.share(A), q / H), clear=.0034)
        for a, b in slots:                                   # pockets that end in the dark, as deep as the bridges are long
            P = np.array([(lo, a), (back, a), (hi, a), (hi, b), (back, b), (lo, b)]); deep = f.at(self.end, P[:, 1] / H, SLIT * np.array([-1, 0, 1, 1, 0, -1]))
            loft(self.coat, [f.skin(P[:, 0], P[:, 1] / H), deep], (False, True), inside=True, mat=1)
        a = np.concatenate([[front], A]); n = normals(lambda A, q: f.skin(A, q / H), np.stack([a, 0 * a + foot], -1), lambda A, q: f.at(f.share(A), q / H)); t = pi / 2 * np.arange(6) / 5
        rings = [f.skin(a, foot * (1 - cos(w)) / H, foot * (1 - sin(w))) for w in t]; strip(self.coat, rings, [unit(sin(w) * n + cos(w) * UP) for w in t], tint=np.repeat(ROOT, len(a)))
        return rings[0][:, :2], self.opened(d)

    def opened(self, d):
        """Holes in the plane of the cut: those of the nose lean along the span and show as dots, those of the sides lie in it and show as slits."""
        f, L = self.foil, self.L; out = [circle(*f.skin(np.array([a]), 1., -.026)[0, :2], .55 * d, 8) for a in NOSE]
        for u, side in ((.235, 1), (.28, -1), (.52, -1)):      # from the wall of the channel, slanting back, to the skin; both ends follow the curve they end on
            inner = self.wall(u - .045 + .65 * d / L * np.array([1, -1]), side, TOP, -.0004); out.append(np.concatenate([f.skin(f.reach(u, side) + side * d * np.linspace(-.6, 1.5, 5), 1.), inner])[:, :2])
        return out


# Plates and assembly ------------------------------------------------------------------------------

def plate(part, screws, x0, x1, y0, y1, feet, thick=.17, edge=.035):
    """A ground plate with rounded edges and four sunk screws. feet: outlines of the blades that stand on it."""
    at = lambda d, z: np.column_stack([q := finer(rounded([(x0 + d, y0 + d, .09 - d / 2), (x1 - d, y0 + d, .09 - d / 2), (x1 - d, y1 - d, .09 - d / 2), (x0 + d, y1 - d, .09 - d / 2)], 6), 9.), np.full(len(q), z)])
    w = pi / 2 * np.arange(6) / 5; small = .012; rings = [at(small, -TOP - thick), at(0, -TOP - thick + small)] + [at(edge * (1 - cos(t)), -TOP - edge * (1 - sin(t))) for t in w]
    loft(part, rings, (True, False), smooth=30); top = rings[-1]; m, r = .15, .056
    holes = [circle(x, y, r, 36) for x in (x0 + m, x1 - m) for y in (y0 + m, y1 - m)]
    flat = lambda x, y: np.stack([x, y, 0 * x - TOP], -1); grid = np.stack(np.meshgrid(np.arange(x0 + .05, x1, .065), np.arange(y0 + .05, y1, .065)), -1).reshape(-1, 2)
    sheet(part, flat, [top[:, :2], *feet, *holes], grid, lambda x, y: flat(x, y) - UP, clear=.022)
    for h in holes:
        c = h.mean(0); on = lambda q, z: np.column_stack([q, np.full(len(q), -TOP + z)]); scale = lambda s: c + (h - c) * s
        loft(part, [on(h, 0), on(h, -.060)], (False, True), inside=True, smooth=40)
        head = [on(scale(.82), -.060), on(scale(.82), -.016), on(scale(.74), -.010)]; loft(screws, head, (False, False), smooth=30)
        hexagon = c + .024 * np.stack([np.cos(pi / 3 * np.arange(6)), np.sin(pi / 3 * np.arange(6))], -1)
        sheet(screws, lambda x, y: np.stack([x, y, 0 * x - TOP - .010], -1), [head[-1][:, :2], hexagon], (), lambda x, y: np.stack([x, y, 0 * x - 1], -1))
        loft(screws, [on(hexagon, -.010), on(hexagon, -.040)], (False, True), inside=True, smooth=30, tint=np.repeat([.7, .15], 6))


def copies(part, places):
    """The same blade at several places, as one part."""
    out = Part()
    for p in places:
        out.v.append(np.concatenate(part.v) + p); out.n += part.n; out.t += part.t; out.m += part.m; out.f += [tuple(i + out.count for i in f) for f in part.f]; out.count += part.count
    return out


def build():
    """Returns, for every body of a blade: the one in the middle, the others of its row, and where these stand."""
    cold, hot = rows(); solid, foot = compressor_blade(cold.foil); blade = Turbine(hot.foil); foot_hot, holes = blade.outside(); blade.cut(holes); blade.inside(); out = []

    def done(part, name, mats, what):
        o = part.done(name, mats, "rows", what); o.name = o.data.name = name; return o
    for row, part, name, coat, mats in ((cold, solid, "compressor", "", ["machined", "cut"]), (hot, blade.metal, "turbine", "", ["cut", "alloy", "hole"]), (hot, blade.coat, "turbine", " coat", ["ceramic", "hole"])):
        rest = [p for i, p in enumerate(row.places) if i != MIDDLE]; what = "ceramic coat" if coat else f"{name} blade"
        out.append((done(copies(part, [row.places[MIDDLE]]), f"{name} blade{coat}", mats, what), done(copies(part, rest), name + (coat or " row"), mats, what), row))
    z = TOP + .008                                           # in the plane of the cut, where no blade stands in front of a line
    gas(cold, "air row", "air", (.17, .5, .83), z); gas(hot, "gas row", "gas", (.17, .5, .83), z); stalled(cold, "air stalled", "stalled", 12, z); stalled(cold, "air stalled under", "stalled under", -10, z)
    base, screws = Part(), Part(); wide = .80
    for row, f in ((cold, foot), (hot, foot_hot)):
        plate(base, screws, row.x - wide, row.x + wide, -1.74, 1.74, [f + p[:2] for p in row.places])
    done(base, "row base", ["disc"], "base plate"); done(screws, "base screws", ["dark"], "screw"); return out


def share(bodies):
    """All blades of a row are alike, so the file holds one mesh for them: the middle one with its shadows, which has a neighbour on both
    sides. The others were real only while the shadows were baked."""
    for one, others, row in bodies:
        name = others.name; bpy.data.objects.remove(others)
        for i, p in enumerate(row.places):
            if i != MIDDLE:
                o = one.copy(); bpy.context.scene.collection.objects.link(o); o.name, o.location = f"{name} {i + 1}", p - row.places[MIDDLE]


def sections(file):
    """Both outlines for the flat drawing, at most 60 points a side, in chords. x with the gas, y as in the model seen from above, nose at the origin."""
    out = {}
    for name, row in zip(("compressor", "turbine"), rows()):
        f = row.foil; u = (1 - np.cos(np.linspace(0, pi, 60))) / 2; nose = f.at(0., .5)[:2]; points = lambda p: (np.asarray(p)[:, :2] - nose).round(4).tolist()
        out[name] = {"pitch": round(row.pitch, 4), "gas": [row.to, row.off], "suction": points(f.at(u, .5, f.half(u, .5 + 0 * u))), "pressure": points(f.at(u, .5, -f.half(u, .5 + 0 * u)))}
        if name == "turbine": t = Turbine(f); out[name] |= {"channels": [points(t.ring(*w)) for w in t.ways] + [points(t.tail_room())], "coat": COAT}
    with open(file, "w") as o: json.dump(out, o, separators=(",", ":"))


if __name__ == "__main__":
    clear(); bodies = build(); shade(); share(bodies); export(sys.argv[1])
    if len(sys.argv) > 2: sections(sys.argv[2])
