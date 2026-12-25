"""A double-sided thrust bearing as an exhibit that opens: one collar, eight tilting pads on each face, and behind the pads the
levelling plates, a ring of see-saws that gives every pad the same share of the push.

All sizes below are millimetres, x along the shaft from the middle of the collar, angles in degrees as in kit.py (0 up, 90 towards
the visitor, the shaft turns towards larger angles). One unit of the file is 400 mm. `d` counts from the face of a pad away from
the collar, so both sides share one drawing: side -1 is the front (inlet), +1 the rear (exhaust).
True sizes: pads 889 / 470 mm, 38.5 degrees, 76.2 mm thick up to the button, button at 60 % of the arc, 171.5 mm from pad face to
the back of the carrier, collar 895 x 152 mm, shaft neck 432 mm. Not true: the oil gaps and the tilt of the pads, 40 times too
large, the white metal, 5 instead of 3 mm, and the windows in the back of the carriers, cut wide so that the plates show.

    python exhibit_thrust.py OUT.glb      builds it, bakes the soft shadows, writes the file
"""
from math import sqrt

import numpy as np

from kit import *
from exhibits import DARK, Part, inset, loft, path, rounded, triangulate, unit

PART, U = "thrust", 1 / 400
STEP, ARC, FIRST = 45, 38.5, 22.5                            # eight pads: no pad crosses the joint of the two halves
PIVOT = FIRST + .1 * ARC                                     # the first button, 60 % of the way along its pad
COLLAR, RIM, NECK, SHAFT = 76, 447.5, 216, 225               # half the thickness of the collar, then radii
FILM = 10                                                    # each oil gap with the shaft in the middle: 0.25 mm, 40 times too large
LEAN = 2.8 / ARC                                             # the wedge: a pad stands 0.07 mm further off at its front edge, times 40
INSIDE, OUTSIDE, REACH = 235, 444.5, 345                     # radii: white metal, white metal, button
BACK = 171.5                                                 # d of the back of the carrier
END = COLLAR + FILM + BACK                                   # x where the carriers lean on the housing
ROOM = 122                                                   # half the width of the room around the collar
UPPER, LOWER = (270, 450), (90, 270)                         # the two halves
LID, OFF = (0, 0, 1.9), (-1., 0, 0)                          # upper half: up. End cover: forward over the end of the shaft
EIGHT = [STEP * i for i in range(8)]

away = lambda side, d: side * (COLLAR + FILM + d)            # x of a depth d
within = lambda a, half, first=0.: [a_ for a_ in (first + STEP * i for i in range(16)) if half[0] - a < a_ < half[1] + a]


def polar(x, q, r):
    x, q, r = np.broadcast_arrays(*(np.asarray(v, float) for v in (x, np.radians(q), r))); return np.stack([x, -r * np.sin(q), r * np.cos(q)], -1)


flat = lambda q, r: polar(0, q, r)[..., 1:]                  # the same without x: for outlines square to the shaft


class Body(Part):
    """Collects faces in millimetres. Shared points find each other at the end, so that rounded edges run smoothly from piece to piece.
    Triangles of one plane count as one large face there: a flat face looks flat up to its rim, and only the broken edge bends the light."""

    def __init__(self):
        super().__init__(); self.todo = []

    def add(self, v, faces, n=None, tint=1., mat=0, toward=None, flip=False, **_):
        self.todo.append((np.asarray(v, float), faces, n, tint, mat, toward, flip))

    def done(self, name, mats, what, **more):
        points, faces, normal, tints, count = [], [], [], [], 0
        for v, f, n, tint, mat, toward, flip in self.todo:
            f = [tuple(int(i) for i in q) for q in f]; a = np.array([sum((np.cross(v[q[i]] - v[q[0]], v[q[i + 1]] - v[q[0]]) for i in range(1, len(q) - 1)), np.zeros(3)) for q in f])
            way = np.array([n[list(q)].sum(0) for q in f]) if n is not None else np.broadcast_to(toward, a.shape) if toward is not None else None
            back = (a * way).sum(1) < 0 if way is not None else np.full(len(f), flip)
            a = np.where(back[:, None], -a, a); size = np.linalg.norm(a, axis=1); w = a / np.maximum(size, 1e-9)[:, None]; at = (w * np.array([v[q[0]] for q in f])).sum(1)
            _, flat_ = np.unique(np.round(np.column_stack([w, at / 20]) + .00137, 2) + 0., axis=0, return_inverse=True); flat_ = flat_.reshape(-1); w *= np.bincount(flat_, size)[flat_][:, None]
            for q, w_, b, big in zip(f, w, back, size):
                if big > 1e-6: faces.append(tuple(i + count for i in (q[::-1] if b else q))); normal.append(w_); self.m.append(mat)
            points.append(v); tints.append(np.broadcast_to(np.asarray(tint, float).reshape(-1, 1) if np.ndim(tint) else tint, (len(v), 3))); count += len(v)
        v, f, n, t = self.split(np.concatenate(points), faces, np.array(normal), np.concatenate(tints), cos(radians(58)))
        self.v, self.f, self.n, self.t = [v * U], f, [n], [t]
        return super().done(name, mats, PART, what, **more)


# Surfaces ------------------------------------------------------------------------------------------

def out(outline):
    """Which way is out for each side of a closed outline (p, q)."""
    p = np.asarray(outline, float); w = np.roll(p, -1, 0); s = np.sign((p[:, 0] * w[:, 1] - w[:, 0] * p[:, 1]).sum()); return s * np.stack([(w - p)[:, 1], -(w - p)[:, 0]], -1)


def net(part, G, toward, **more):
    """Faces over the points G[i, j]; toward[j]: where the strip between j and j + 1 looks at i = 0."""
    a, b = G.shape[:2]; tint = more.pop("tint", 1.); tint = np.broadcast_to(tint, (a, b)).ravel() if np.ndim(tint) else tint; v = G.reshape(-1, 3)
    for back in (False, True):
        n = np.cross(G[1, :-1] - G[0, 1:], G[1, 1:] - G[0, :-1]); strip = [j for j in range(b - 1) if (n[j] @ toward[j] < 0) == back]
        if strip: part.add(v, [(i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1) for i in range(a - 1) for j in strip], flip=back, tint=tint, **more)


def turned(part, section, angles, skip=(), ends=True, **more):
    """A closed section (x, r) swept about the shaft through the angles. skip: sides left out, because something else closes them."""
    section = np.asarray(section, float); k = len(section); way, m = out(section), radians((angles[0] + angles[1]) / 2)
    keep = [j for j in range(k) if j not in skip]; loop = np.concatenate([section, section[:1]]); tint = more.pop("tint", 1.)
    if np.ndim(tint): tint = np.append(tint, tint[0])
    for j in keep:
        G = np.stack([polar(x, np.asarray(angles), r) for x, r in loop[j:j + 2]], 1)
        net(part, G, [(way[j, 0], -way[j, 1] * sin(m), way[j, 1] * cos(m))], tint=tint[j:j + 2] if np.ndim(tint) else tint, **more)
    if ends and angles[-1] - angles[0] < 359.9:
        P, T = triangulate([section])
        for q, s in ((angles[0], -1), (angles[-1], 1)): part.add(polar(P[:, 0], q, P[:, 1]), T, toward=s * polar(0, q + 90, 1), **more)


def spun(part, origin, axis, profile, n=24, hollow=False, phase=0., **more):
    """A profile (way along the axis, radius) turned about any axis. hollow: the profile is closed and stays clear of the axis."""
    axis = unit(np.asarray(axis, float)); e = unit(np.cross(axis, (1, 0, 0) if abs(axis[0]) < .9 else (0, 0, 1))); f = np.cross(axis, e)
    p = np.asarray(profile, float); w = 2 * pi * np.arange(n + 1) / n + phase; w[-1] = w[0]; tint = more.pop("tint", 1.)
    if hollow: p = np.concatenate([p, p[:1]])
    way = out(p[:-1] if hollow else np.concatenate([p, [(p[-1, 0], 0), (p[0, 0], 0)]])); m = w[0] + pi / n
    G = np.asarray(origin, float) + p[None, :, :1] * axis + p[None, :, 1:] * (np.cos(w)[:, None, None] * e + np.sin(w)[:, None, None] * f)
    net(part, G, [a * axis + b * (cos(m) * e + sin(m) * f) for a, b in way[:len(p) - 1]], tint=tint, **more)


def plane(part, x, loops, way, points=(), **more):
    """A flat face square to the shaft: an outline and the openings in it, as (y, z)."""
    P, T = triangulate(loops, points, 6.); part.add(np.concatenate([np.full((len(P), 1), x), P], 1), T, toward=(way, 0, 0), **more)


def sides(part, loop, x0, x1, inward, **more):
    """The wall along an outline (y, z) from x0 to x1. inward: of an opening."""
    w = np.roll(loop, -1, 0); n = len(loop); v = np.concatenate([np.concatenate([np.full((n, 1), x), loop], 1) for x in (x0, x1)]); o = out(loop) * (-1 if inward else 1)
    part.add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], toward=np.concatenate([np.zeros((n, 1)), o], 1), **more)


def block(part, loop, x0, x1, edge=2., **more):
    """A raised piece on a flat face: open at x0, where it stands, with a broken edge at x1."""
    at = lambda l, x: np.concatenate([np.full((len(l), 1), x), l], 1); s = np.sign(x1 - x0); loft(part, [at(loop, x0), at(loop, x1 - s * edge), at(inset(loop, edge), x1)], (False, True), **more)


def hole(part, x, y, z, size, deep, k=12):
    """A drilled hole that starts on a flat face at x. Returns its outline for the face."""
    w = 2 * pi * np.arange(k) / k; loop = np.stack([y + size * np.cos(w), z + size * np.sin(w)], -1)
    sides(part, loop, x, x + deep, True, tint=np.repeat([.55, DARK], k)); plane(part, x + deep, [loop], -np.sign(deep), tint=DARK); return loop


def sector(r0, r1, q0, q1, c=0., n=12, inner=6, notch=None, k=3):
    """Outline (angle, radius) of a piece of a ring with corners rounded by c mm; it starts along the outer arc, n steps, the inner arc has
    `inner`. notch: (angle, half width, depth) of a slot in the outer arc; with no depth it only keeps its points."""
    t = np.linspace(0, pi / 2, k + 1) if c else np.zeros(1); a, b = c * (1 - np.cos(t)), c * (1 - np.sin(t)); deg = lambda r: np.degrees(1 / r)
    s, e = q0 + deg(r1) * a, q1 - deg(r1) * a; arc = np.linspace(s[-1], e[-1], n + 1)[1:-1]; r = np.full(len(arc), float(r1))
    if notch:
        q, w, deep = notch; w = deg(r1) * w; m = n // 2; u = np.array([-1, -1, -.72, 0, .72, 1, 1])
        arc = np.concatenate([np.linspace(s[-1], q - w, m)[1:-1], q + w * u, np.linspace(q + w, e[-1], m)[1:-1]]); r = np.full(len(arc), float(r1)); r[m - 2:m + 5] -= deep * np.array([0, .62, .90, 1, .90, .62, 0])
    s0, e0 = q0 + deg(r0) * a, q1 - deg(r0) * a; low = np.linspace(e0[-1], s0[-1], inner + 1)[1:-1]
    return np.concatenate([np.stack([s, r1 - b], -1), np.stack([arc, r], -1), np.stack([e[::-1], r1 - b[::-1]], -1), np.stack([e0, r0 + b], -1), np.stack([low, 0 * low + r0], -1), np.stack([s0[::-1], r0 + b[::-1]], -1)])


# Pads ----------------------------------------------------------------------------------------------

def pad(side):
    """One pad as it stands at the first place; ring() makes eight of it. It leans a little: the oil goes in where the gap is wide."""
    q0, q1 = FIRST - ARC / 2, FIRST + ARC / 2; body = Body(); slot = lambda deep: (FIRST, 9, deep)
    lay = lambda d, l: polar(away(side, d - LEAN * (l[:, 0] - PIVOT)), l[:, 0], l[:, 1])
    piece = lambda e, front=None, r1=OUTSIDE, deep=0., r0=INSIDE: sector(r0 + e, r1 - e, q0 + np.degrees((front or e) / 340), q1 - np.degrees(e / 340), 7, 14, 8, slot(deep))

    # White metal: the front edge is rounded wide, so that oil finds its way in; the others a little
    t = np.radians((90, 60, 30, 0)); face = [lay(4 * (1 - sin(a)), piece(3 * (1 - cos(a)), 11 * (1 - cos(a)) + .01)) for a in t]
    loft(body, [*face, lay(5, piece(0))], (True, False), mat=1)

    # Steel: a step to a wider foot, a slot for the pin of the carrier, a lower part that goes between the walls of the carrier
    foot, low = OUTSIDE + 6.5, lambda e: sector(268 + e, 406 - e, FIRST - 16.5 + e / 6, FIRST + 16.5 - e / 6, 9, 14, 8, slot(0)); hot = FIRST + .25 * ARC
    rings = [(5, piece(0)), (8.5, piece(0)), (10, piece(.8)), (10, piece(1.2, r1=foot)), (11.2, piece(0, r1=foot)), (28, piece(0, r1=foot)), (28, piece(0, r1=foot, deep=13)), (42.5, piece(0, r1=foot, deep=13)),
             (44, piece(1.5, r1=foot, deep=13)), (44, low(0)), (66, low(0)), (68, low(2))]
    edge = piece(0, r1=foot); top = [i for i in range(len(edge)) if edge[i, 1] == foot]; i0, i1 = max(i for i in top if edge[i, 0] < hot - .8), min(i for i in top if edge[i, 0] > hot + .8); rim = range(i0, i1 + 1)
    loft(body, [lay(*r) for r in rings], (False, True), lambda j, i: j == 4 and i0 <= i < i1, tint=.62)

    # The hole for the thermometer, drilled from the rim to three quarters of the way out: there and three quarters along the arc the pad is hottest
    w = 2 * pi * np.arange(12) / 12; mouth = np.stack([foot * radians(hot) + 5 * np.cos(w), 19 + 5 * np.sin(w)], -1); s = edge[rim, 0] * pi / 180 * foot
    P, T = triangulate([np.concatenate([np.stack([s, 0 * s + 11.2], -1), np.stack([s[::-1], 0 * s + 28], -1)]), mouth]); on = lambda p, r: lay_(np.degrees(p[:, 0] / foot), p[:, 1], r)
    lay_ = lambda q, d, r: polar(away(side, d - LEAN * (q - PIVOT)), q, r); body.add(on(P, foot), T, toward=polar(0, hot, 1), tint=.62)
    m = (mouth + np.roll(mouth, -1, 0)) / 2 - mouth.mean(0)
    body.add(np.concatenate([on(mouth, foot), on(mouth, 392)]), [(i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i) for i in range(12)], toward=polar(-side * m[:, 1], hot, 0) - m[:, :1] * polar(0, hot + 90, 1), tint=np.repeat([.4, DARK], 12))

    # The button: hardened, ground to a ball on its end, let into the back of the pad
    at, ball = polar(away(side, 0), PIVOT, REACH), 92.; dome = [(76.2 - ball + sqrt(ball * ball - r * r), r) for r in (34, 27, 19, 10, 0)]
    spun(body, at, (side, 0, 0), [(66, 46), (68.2, 46), (68.2, 41.5), (66.6, 41.5), (66.6, 38), (68.4, 38), (dome[0][0] - .4, 36.5), *dome], 32, tint=[.5, .5, .35, .3, .3, .95, 1, 1, 1, 1, 1, 1])
    name = "front" if side < 0 else "rear"
    return ring(body.done(f"{name} pads", ["steel", "babbitt"], "bearing pad"), 8, 0)


# Levelling plates ----------------------------------------------------------------------------------

def bar(part, profile, plug, r0=265, r1=398, edge=2.5, tint=.9):
    """A plate drawn end-on, as (mm sideways at the radius of the buttons, d), and widened with the radius like everything in the ring; its ends are flat.
    plug: d of the hole in the outer end, where the carrier's pin holds the plate loosely."""
    lay = lambda l, r: np.stack([away(-1, l[:, 1]), -r * np.tan(l[:, 0] / REACH), np.full(len(l), float(r))], -1); small = inset(profile, edge * .7)
    loft(part, [lay(small, r0), lay(profile, r0 + edge), *(lay(profile, r) for r in np.linspace(r0 + edge, r1 - edge, 4)[1:]), lay(small, r1)], (True, False), tint=tint)
    w = 2 * pi * np.arange(14) / 14; mouth = np.stack([9 * np.cos(w) * REACH / r1, plug + 9 * np.sin(w)], -1); P, T = triangulate([small, mouth]); part.add(lay(P, r1), T, toward=(0, 0, 1), tint=tint)
    mid = np.stack([0 * w, -np.sin(w + pi / 14)], -1); in_ = np.stack([mid[:, 1] * -1, np.cos(w + pi / 14), 0 * w], -1)
    part.add(np.concatenate([lay(mouth, r1), lay(mouth, r1 - 22)]), [(i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i) for i in range(14)], toward=in_, tint=np.repeat([.5, .12], 14)); part.add(lay(mouth, r1 - 22), [tuple(range(14))], toward=(0, 0, 1), tint=.12)


both = lambda half, *middle: [*half, *middle, *((-s, *r) for s, *r in half[::-1])]      # the other half is its mirror image


def plates():
    """The see-saws. An upper plate stands under each button and rests with its two arms on the arms of two lower plates; a lower plate rocks
    on a ridge in the bottom of the carrier. Where one pad carries too much, its plate sinks and lifts the neighbours."""
    up, low = Body(), Body()
    bar(up, rounded(both([(33, 77.4, 2.4), (37, 81, 3), (79, 81, 6), (81.5, 110, 8), (55, 110, 13), (38, 126, 12), (33, 138.5, 5)]), 4), 102)
    spun(up, polar(away(-1, 0), 0, REACH), (-1, 0, 0), [(80, 31), (76.8, 31), (76.2, 30), (76.2, 0)], 28, tint=1)
    crown = [(67.7 + s, 110 + s * s / 46) for s in (-13, -8, -4, 0, 4, 8)]; ridge = [(14.5, 138.6, 2), *((25 * sin(a), 146 - 25 * (1 - cos(a))) for a in np.radians((32, 24, 16, 8)))]
    half = [(27, 83, 5), (32, 101, 10), (47, 113.8, 6), *crown, (80, 113.5, 4), (81.5, 134, 6), (66, 138.6, 5), *ridge]
    bar(low, rounded(both(half, (0, 146)), 3), 122)
    a, b = up.done("front upper plates", ["cut"], "upper levelling plate"), low.done("front lower plates", ["alloy"], "lower levelling plate")
    for o, first, name in ((a, PIVOT, "rear upper plates"), (b, PIVOT + STEP / 2, "rear lower plates")):      # the rear ones are the same plates, turned round
        rear = o.copy(); bpy.context.scene.collection.objects.link(rear); rear.name, rear.matrix_world = f"{PART}.{name}", Matrix.Rotation(pi, 4, "Z")
        ring(o, 8, first); ring(rear, 8, first)


# Carriers ------------------------------------------------------------------------------------------

def carrier(part, side, half, rim=True, hub=True):
    """Half of the ring that holds pads and plates: a channel whose bottom is cut away but for eight arms, one behind each ridge. Lugs on its
    walls stand between the pads. rim: with the outer wall, hub: with the inner one. The upper half comes in two pieces: its rim goes
    with the housing, its hub and arms stay, so that nothing hangs in the air."""
    whole = rim and hub; steps = np.arange(half[0], half[1] + 1, 5); X = lambda d: away(side, d); shut = whole and side > 0; r0, r1, deep = 245 if hub else 408, 424, 158
    walls = []
    if rim: walls += [(410, 146), (410, 48), (412, 46), (452, 46), (454, 48), (454, 119), (452, 121), (426, 121), (424, 123), (424, deep)]
    if hub: walls += [(245, deep), (245, 46), (260, 46), (262, 48), (262, 146 if whole else deep)]
    if rim and not hub: walls += [(408, deep), (408, 146)]
    turned(part, [(X(d), r) for r, d in walls], steps, (5, *((9, 14) if whole else ())) if rim else (), tint=.86)
    if whole:
        windows = [flat(*sector(280, 400, a - 15.8, a + 15.8, 11, 12, 8).T) for a in within(0, half, PIVOT)]; edge = lambda a, b: np.concatenate([flat(steps, b), flat(steps, a)[::-1]])
        for d, a, way in ((deep, r1, side), (146, 410, -side))[shut:]: plane(part, X(d), [edge(r0 if way == side else 262, a), *windows], way, tint=.8)
        for w in windows: sides(part, w, X(146), X(deep), True, tint=.6)
    clip = lambda a, w: (max(a - w, half[0]), min(a + w, half[1]))
    for a in within(5, half, PIVOT + STEP / 2) if hub else ():
        if not whole: loop = flat(*sector(261.5, 404, *clip(a, 6.7), 3, 4, 3).T); block(part, loop, X(deep), X(146), 1.5); plane(part, X(deep), [loop], side, tint=.8)
        if not shut: block(part, flat(*sector(r0 + 2, 422 if whole else 402, *clip(a, 5.7), 3, 4, 3).T), X(deep), X(BACK), 1.5)      # here the push goes into the housing
    for a in within(1, half):
        if rim: block(part, flat(*sector(413, 451, *clip(a, 2.1), 3, 3, 2).T), X(46), X(16), 2.5)
        if hub:
            block(part, flat(*sector(247, 260, *clip(a, 2.4), 3, 3, 2).T), X(46), X(18), 2)
            if a % 180 != 90: nozzle(part, X, a)
    for first, d in ((PIVOT, 102), (PIVOT + STEP / 2, 122)) if not whole else ():      # pins hold the plates loosely, in holes of their ends; below nobody sees them
        for a in within(-2, half, first): spun(part, polar(X(d), a, 0), polar(0, a, 1), [(412, 7), (386, 7), (386, 0)] if rim else [(261, 7), (275, 7)], 8, tint=.55)
    if rim:
        for a in within(-2, half, FIRST): spun(part, polar(X(0), a, 446), (side, 0, 0), [(48, 5.5), (30, 5.5), (30, 0)], 8, tint=.55)      # and one for each pad, in the slot of its rim


def nozzle(part, X, a):
    """Two holes in an inner lug: here the oil is sprayed into the gap between two pads."""
    w = 2 * pi * np.arange(8) / 8
    for d in (27, 38): part.add(polar(X(d + 4 * np.sin(w)), a + np.degrees(4 * np.cos(w) / 260), 260.2), [tuple(range(8))], toward=polar(0, a, 1), tint=DARK)


def carriers():
    for side, name in ((-1, "front"), (1, "rear")):
        low, top = Body(), Body(); carrier(low, side, LOWER); carrier(low, side, UPPER, rim=False); carrier(top, side, UPPER, hub=False)
        low.done(f"{name} carrier", ["vane"], "carrier ring"); top.done(f"{name} carrier top", ["vane"], "carrier ring", lid=LID)


# Shaft ---------------------------------------------------------------------------------------------

def shaft():
    """Shaft and collar are one forging. Both ends are cut, with the bore in the middle; dark marks show that it turns."""
    body = Body(); a, b, e = -372, 424, COLLAR
    half = lambda s, end: [(s * end - s * 130, 0), (s * end - s * 142, 34), (s * end - s * 4, 34), (s * end, 38), (s * end, SHAFT - 5), (s * end - s * 5, SHAFT), (s * 192, SHAFT), (s * 184, SHAFT - 2), (s * 178, NECK),
                         (s * (e + 13), NECK), (s * (e + 6), NECK + 1.6), (s * (e + 1.6), NECK + 6), (s * e, NECK + 13), (s * e, 320), (s * e, RIM - 6.4), (s * (e - 6.4), RIM)]
    p = [*half(-1, -a), *half(1, b)[::-1]]; tint = [.15, .3, .9, .8, .8, *[1] * 22, .8, .8, .9, .3, .15]
    turned(body, p, np.linspace(0, 360, 85), (len(p) - 1,), tint=tint)
    for q in (0, 180):                                       # a mark along the rim of the collar and on the front end
        strip = lambda x0, x1, r, w: body.add(np.stack([polar(x, q + s * w / r * 57.3, r) for x, s in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))]), [(0, 1, 2, 3)], toward=polar(0, q, 1), mat=1)
        strip(-68, 68, RIM + .5, 6 if q else 9)
        if not q: strip(a + 6, a + 34, SHAFT + .5, 6); body.add(np.array([(a - .5, y, z) for y, z in ((-6, 60), (-6, 212), (6, 212), (6, 60))]), [(0, 1, 2, 3)], toward=(-1, 0, 0), mat=1)
    body.done("shaft and collar", ["steel", "hole"], "shaft and collar", spin=True, slides=[1, 0, 0])


# Housing -------------------------------------------------------------------------------------------

WIDE, HIGH, BLEND, BEHIND = 655, 58, 20, 300                 # joint flange: half width, height of one half, fillet; x of the rear face
INLET = 216                                                  # x of the two oil inlets
BOLTS, ROUND = [(x, s * 608) for s in (1, -1) for x in (-190, -50, 90, 230)], 505
girth = [(-END, 547), (-END + 3, 550), (-214, 550), (-211, 547), (-207, 527), (-192, 515), (-157, 515), (-144, 527), (-140, 542), (-137, 545), (137, 545), (140, 542), (144, 527), (157, 515), (276, 515), (290, 510), (BEHIND, 494)]


def shell(x, r, up):
    """Outline of one half of the housing at x, from the back to the visitor: joint flange, fillet, round body, fillet, joint flange."""
    e = min(1., max(0., 1 - min(x + END, BEHIND - x) / 40)); w = WIDE - 40 * (1 - sqrt(1 - e * e)); f = BLEND; c = sqrt((r + f) ** 2 - (HIGH + f) ** 2); t = atan2(HIGH + f, c)
    v = -pi / 2 - (pi / 2 - t) * np.linspace(0, 1, 5); m = np.linspace(t, pi - t, 43)
    one = np.concatenate([[(w - 1.5, 0), (w, 1.5), (w, HIGH - 9), (w - 2.6, HIGH - 2.6), (w - 9, HIGH)], np.stack([c + f * np.cos(v), HIGH + f + f * np.sin(v)], -1)])
    y = np.concatenate([one, np.stack([r * np.cos(m), r * np.sin(m)], -1)[1:-1], one[::-1] * (-1, 1)]); return y * (1, up)


def housing(up):
    """Half of the housing: painted outside, machined inside and on the joint."""
    body = Body(); xs = np.array([x for x, _ in girth] + [-END + 14, 0]); xs = np.sort(xs); r = np.interp(xs, *zip(*girth))
    rows = [shell(x, v, up) for x, v in zip(xs, r)]; G = np.stack([np.concatenate([np.full((len(l), 1), x), l], 1) for x, l in zip(xs, rows)]); k = G.shape[1]
    m = G.mean(0); mid = (m[1:] + m[:-1]) / 2; side = np.diff(m, axis=0); o = np.stack([0 * side[:, 0], side[:, 2], -side[:, 1]], -1); o *= np.sign(o[k // 2] @ mid[k // 2])
    net(body, G, o)
    q = np.linspace(90, -90 if up > 0 else 270, 25 if up > 0 else 37); arc = lambda r: flat(q, r)      # from the visitor's side to the back
    inner = [(-END, 457), (-END + 2, 455), (-ROOM, 455), (-ROOM, 494), (-ROOM + 11, 505), (ROOM - 11, 505), (ROOM, 494), (ROOM, 455), (END, 455), (END, 262), (END + 4, 258), (322, 258), (322, 314), (318, 318), (BEHIND, 318)]
    turned(body, inner, np.sort(q), (*range(len(inner) - 4, len(inner)),), ends=False, mat=1)
    turned(body, inner, np.sort(q), (*range(len(inner) - 4), len(inner) - 1), ends=False)
    studs = np.arange(101.25, 270, 22.5) if up < 0 else ()   # the holes of the upper half never come to light
    plane(body, -END, [np.concatenate([rows[0], arc(457)]), *(hole(body, -END, *flat(a, ROUND), 11, 30) for a in studs)], -1, mat=1)
    plane(body, BEHIND, [np.concatenate([rows[-1], arc(318)])], 1)
    for s in (1, -1):                                        # the joint: what a saw would show of the wall, and the flange with its bolt holes
        line = [*((x, s * abs(l[0, 0])) for x, l in zip(xs, rows)), *((x, s * v) for x, v in inner[::-1])]; w = 2 * pi * np.arange(14) / 14
        holes = [np.stack([x + 20 * np.cos(w), y + 20 * np.sin(w)], -1) for x, y in BOLTS if y * s > 0 > up]; P, T = triangulate([line, *holes])
        body.add(np.concatenate([P, 0 * P[:, :1]], 1), T, toward=(0, 0, -up), mat=1)
        for l in holes:
            deep = np.concatenate([np.concatenate([l, np.full((14, 1), z)], 1) for z in (0, up * 40)]); n = l.mean(0) - (l + np.roll(l, -1, 0)) / 2
            body.add(deep, [(i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i) for i in range(14)], toward=np.concatenate([n, 0 * n[:, :1]], 1), mat=1, tint=np.repeat([.5, DARK], 14)); body.add(deep[14:], [tuple(range(14))], toward=(0, 0, -up), mat=1, tint=DARK)
    if up > 0:
        body.todo = [(v - (0, 0, .3), *rest) for v, *rest in body.todo]      # a hair into the lower half, or light shines through the joint
        body.done("housing top", ["paint", "machined"], "housing", lid=LID)
    else: body.done("housing", ["paint", "machined"], "housing")


def hexagon(part, at, axis, size, high, washer, shank=0., stud=0.):
    """A bolt head on its washer; the shank goes the other way, a stud end stands out above."""
    spun(part, at, axis, [(0, washer), (high * .2, washer), (high * .2, 0)], 16, tint=.9)
    spun(part, at, axis, [(high * .2, size), (high * .92, size), (high, size * .86), (high, 0)], 6)
    if stud: spun(part, at, axis, [(high, stud), (high * 1.35, stud), (high * 1.35, 0)], 12)
    if shank: spun(part, at, axis, [(0, shank * .5), (-washer * 3, shank * .5), (-washer * 3, 0)], 10)


def nut(part, at, axis, size, high):
    """A small bolt head, for the pipe flanges."""
    spun(part, at, axis, [(0, size), (high, size), (high, 0)], 6)


def cover():
    """The front end cover with its shaft seal and bolts. It is lifted off first, forward over the end of the shaft."""
    body, seal = Body(), Body(); a = -END
    p = [(a, 262), (a, 550), (a - 25, 550), (a - 28, 547), (a - 28, 470), (a - 33, 462), (a - 43, 452), (a - 43, 330), (a - 48, 320), (a - 61, 316), (a - 64, 312), (a - 64, 258), (a - 4, 258)]
    for h in (UPPER, LOWER): turned(body, p, np.linspace(h[0] + .08, h[1] - .08, 46))     # two halves: the line between them shows
    body.done("end cover", ["paint"], "end cover", lid=OFF)
    labyrinth(seal, a - 6, -1); seal.done("front seal", ["babbitt"], "shaft seal", lid=OFF)
    b = Body(); hexagon(b, (a - 28, 0, ROUND), (-1, 0, 0), 23, 20, 28)
    o = b.done("cover bolts", ["dark"], "bolt", lid=OFF); ring(o, 16, 11.25)


def labyrinth(part, x, way, half=(0, 360)):
    """A ring of soft metal with sharp teeth close to the shaft: air is drawn in past them, so the oil stays inside."""
    teeth = [v for i in range(3) for v in ((x + way * (4 + 17 * i), 238), (x + way * (10 + 17 * i), 227.5), (x + way * (14 + 17 * i), 238))]
    turned(part, [(x, 258.6), (x, 238), *teeth, (x + way * 54, 238), (x + way * 54, 258.6)], np.linspace(*half, round((half[1] - half[0]) / 7.5) + 1), tint=.95)


def fittings():
    """Rear seal, joint bolts, eyes for the crane, the drain on top and the oil inlets below."""
    for half, name, more in ((LOWER, "rear seal", {}), (UPPER, "rear seal top", dict(lid=LID))):
        s = Body(); labyrinth(s, END + 8, 1, half); s.done(name, ["babbitt"], "shaft seal", **more)
    b = Body()
    for x, y in BOLTS: hexagon(b, (x, y, HIGH), (0, 0, 1), 30, 30, 37, 36, 17)
    b.done("joint bolts", ["dark"], "bolt", lid=LID)

    # The drain leaves along the way the collar throws the oil, at the top, so the room around the collar stays full
    drain = Body(); q = -30; n, t, c = polar(0, q, 1), polar(0, q + 90, 1), 476; w = 2 * pi * np.arange(57) / 56; w[-1] = 0; long = 428

    def around(r, size):                                     # a ring of the pipe where it is r away from the shaft: the root follows the round housing, widest where it stands steep on it
        size = 54 + (size - 54) * (1 - np.maximum(0, np.cos(w))); h = c + size * np.cos(w); return np.sqrt(r * r - h * h)[:, None] * t + h[:, None] * n + (size * np.sin(w))[:, None] * (1, 0, 0)
    root = np.stack([around(r, size) for r, size in ((545.3, 79), (548.5, 71), (554, 64), (562, 59), (573, 55.5), (585, 54))], 1); end = c * n + long * t
    straight = [np.stack([c * n + s * t + 54 * (np.cos(a) * n + np.sin(a) * np.array((1, 0, 0))) for a in w]) for s in (long - 26,)]
    G = np.concatenate([root, np.stack(straight, 1)], 1); net(drain, G, [n] * (G.shape[1] - 1))
    spun(drain, end, t, [(-26, 53), (-26, 86), (-24, 88), (-2, 88), (0, 86), (0, 45), (-3, 42), (-86, 42)], 32, tint=[1, 1, 1, 1, 1, .9, .6, DARK]); spun(drain, end, t, [(-86, 42.5), (-86, 0)], 32, mat=1)      # black in the depth
    for i in range(8):
        a = pi / 4 * (i + .5); o = 71 * (cos(a) * n + sin(a) * np.array((1, 0, 0))); nut(drain, end - 26 * t + o, -t, 11, 10); spun(drain, end + o, t, [(.4, 7), (.4, 0)], 8, tint=DARK)
    drain.done("oil drain", ["vane", "hole"], "oil drain", lid=LID)

    eye = Body(); a = 2 * pi * np.arange(21) / 20; a[-1] = 0; b_ = 2 * pi * np.arange(9) / 8; b_[-1] = 0
    for x in (-178, 182):
        spun(eye, (x, 0, 513), (0, 0, 1), [(0, 26), (9, 26), (9, 13), (22, 11)], 14)
        G = np.stack([np.stack([np.full(21, x + 8. * sin(v)), (26 + 8 * cos(v)) * np.sin(a), 554 + (26 + 8 * cos(v)) * np.cos(a)], -1) for v in b_], 1); net(eye, G, [(sin(v + pi / 8), 0, cos(v + pi / 8)) for v in b_[:-1]])
    eye.done("lifting eyes", ["dark"], "lifting eye", lid=LID)

    # Two inlets, one for each side, from one header; each has a plate with a hole between two flanges that sets its share of the oil
    inlet = Body(); low = -700
    for s, root in ((-1, [(500, 40), (553, 40), (557, 38.5), (559, 36)]), (1, [(508, 60), (517, 59), (522, 54), (527, 45), (534, 38), (540, 36)])):      # in front the end cover needs a flat face beside the pipe
        at, ring_ = (s * INLET, 0, 0), lambda z: [(z, 34), (z, 61), (z + 1, 62), (z + 13, 62), (z + 14, 61), (z + 14, 34)]
        spun(inlet, at, (0, 0, -1), [*root, (584, 36)], 24); spun(inlet, at, (0, 0, -1), [(616, 36), (-low - 30, 36)], 24)
        spun(inlet, at, (0, 0, -1), ring_(584), 24); spun(inlet, at, (0, 0, -1), ring_(602), 24); spun(inlet, at, (0, 0, -1), [(598, 34), (598, 57), (602, 57), (602, 34)], 24, tint=.5)
        for i in range(4):
            a = pi / 2 * (i + .5); spun(inlet, (s * INLET + 50 * cos(a), 50 * sin(a), 0), (0, 0, -1), [(575, 0), (575, 9), (625, 9), (625, 0)], 6)
    spun(inlet, (0, 0, low), (1, 0, 0), [(-330, 0), (-329.2, 11), (-326.5, 22), (-321.5, 33), (-314, 42), (-305, 49), (-294, 52), (392, 52)], 32)
    spun(inlet, (0, 0, low), (1, 0, 0), [(392, 51), (392, 86), (394, 88), (414, 88), (416, 86), (416, 45), (413, 42), (326, 42)], 32, tint=[1, 1, 1, 1, 1, .9, .6, DARK]); spun(inlet, (0, 0, low), (1, 0, 0), [(326, 42.5), (326, 0)], 32, mat=1)
    for i in range(8):
        a = pi / 4 * (i + .5); nut(inlet, (392, 71 * cos(a), low + 71 * sin(a)), (-1, 0, 0), 11, 10); spun(inlet, (416, 71 * cos(a), low + 71 * sin(a)), (1, 0, 0), [(.4, 7), (.4, 0)], 8, tint=DARK)
    inlet.done("oil inlet", ["vane", "hole"], "oil inlet")


def rope(part, points, size, k=8, n=30):
    p = path(points, n); d = unit(np.gradient(p, axis=0)); w = 2 * pi * np.arange(k + 1) / k; w[-1] = 0; e = unit(np.cross(d[0], (1, .3, .2))); rows = []
    for a, t in zip(p, d):
        e = unit(e - (e @ t) * t); f = np.cross(t, e); rows.append(a + size * (np.cos(w)[:, None] * e + np.sin(w)[:, None] * f))
    G = np.stack(rows, 0).transpose(1, 0, 2); net(part, G, [(G[0, j] + G[1, j]) / 2 - p[j] for j in range(n - 1)])


def sensors():
    """A thermometer in one pad of each side. The cables run around the collar and leave through the lower half, so the top can come off."""
    body = Body(); hot = FIRST + STEP + .25 * ARC
    for s in (-1, 1):
        x = away(s, 19 - LEAN * (hot - STEP - PIVOT)); out_ = 30 * s
        spun(body, polar(x, hot, 0), polar(0, hot, 1), [(430, 3.6), (452, 3.6), (452, 6.5), (460, 6.5), (461.5, 5), (461.5, 0)], 10)
        rope(body, [polar(x, hot, 459), polar(x, hot, 474), polar(x - 8 * s, hot + 4, 481), *(polar(x + (out_ - x) * k, hot + 4 + 31 * k, 486) for k in (.25, .5, .75)), polar(out_, 112, 487), polar(out_, 113, 505), polar(out_, 113, 545), polar(out_, 113, 600), polar(out_, 116, 640), polar(out_, 124, 660)], 3.6, n=44)
        spun(body, polar(out_, 124, 660), unit(polar(out_, 124, 660) - polar(out_, 116, 640)), [(-6, 0), (-6, 5.5), (0, 7.5), (26, 7.5), (28, 6), (28, 0)], 10)
        spun(body, polar(out_, 113, 0), polar(0, 113, 1), [(541, 17), (550, 17), (551, 16), (551, 11), (566, 11), (568, 9), (568, 0)], 6)
    body.done("temperature sensors", ["copper"], "temperature sensor")


# Oil -----------------------------------------------------------------------------------------------

def flow(what, name, points, places=(0,), n=48, **more):
    current(name, what, path(np.array(points) * U, n), ring=list(places), part=PART, of=PART, **more)


def oil():
    """Where the oil goes: in behind the carriers, along the shaft, up between the pads; across the faces; around the collar and out at the top.
    lid=1: a line that needs the upper half around it; the page leaves it out while that is off."""
    for s, name in ((-1, "front"), (1, "rear")):
        for way in (-1, 1):
            groove = lambda a, b: [polar(s * 232, 180 + way * a, 439) for a in np.linspace(a, b, 8)]      # around the carrier, up to the joint and on
            flow("oil supply", f"supply {name} {way}", [(400, 0, -700), (s * INLET, 0, -700), (s * INLET, 0, -640), (s * INLET, 0, -480), *groove(6, 88)], n=32)
            flow("oil supply", f"supply {name} {way} top", groove(88, 154), n=16, lid=1)
        back = lambda d, q, r: polar(away(s, d), q, r); low = [a for a in EIGHT if LOWER[0] < a + PIVOT < LOWER[1]]; top = [a for a in EIGHT if a not in low]
        enter = [back(150, PIVOT, 439), back(165, PIVOT, 430), back(165, PIVOT, 400), back(152, PIVOT, 375)]
        inside = [back(152, PIVOT, 375), back(154, PIVOT, 320), back(166, PIVOT, 275), back(166, PIVOT + 1, 245), back(150, PIVOT + 4, 235), back(90, PIVOT + 11, 231), back(30, PIVOT + 17, 230), back(22, STEP, 238), back(20, STEP, 262), back(18, STEP + 1, 340), back(12, STEP + 2, 400)]
        flow("oil supply", f"supply {name} pads", enter[:3] + inside, low, 32); flow("oil supply", f"supply {name} pads top", inside, top, 28); flow("oil supply", f"supply {name} pads in", enter, top, 8, lid=1)
        for i, (r0, r1) in enumerate(((258, 318), (322, 392), (386, 446))):
            q = np.linspace(-ARC / 2 - 3, ARC / 2 + 3, 9); r = r0 + (r1 - r0) * ((q - q[0]) / np.ptp(q)) ** 1.3
            flow("oil film", f"film {name} {i}", back(-1.4 - LEAN * (q + FIRST - PIVOT), q, r), [FIRST + a for a in EIGHT], 12)
        for i, start in enumerate((-330, -200, -110) if s < 0 else (-270, -155, -75)):
            q = np.linspace(start, -30, int((-30 - start) / 9) + 1); k = np.clip((q - start) / 60, 0, 1)
            flow("oil return", f"return {name} {i}", [polar(s * 81, start - 6, 425), *polar(s * (84 - (84 - 20 * (i + .5)) * k), q, 458 + 18 * k), *(polar(s * 20 * (i + .5), -30, 476) + a * polar(0, 60, 1) for a in (60, 140, 230, 330, 440, 560))], n=44, lid=1)


# All of it -----------------------------------------------------------------------------------------

def build():
    shaft(); pad(-1); pad(1); plates(); carriers(); housing(1); housing(-1); cover(); fittings(); sensors(); oil()


def shade(distance=.3, samples=48):
    """Soft contact shadows in the points, times the tints, with the bearing open, as visitors look into it. The shaft turns, so its shadows are
    evened out around the axis."""
    sc = bpy.context.scene; sc.render.engine, sc.cycles.samples, sc.render.bake.target = "CYCLES", samples, "VERTEX_COLORS"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = distance; every, own = [o for o in bpy.data.objects if o.type == "MESH"], {}
    for o in every:
        if "lid" in o: o.matrix_world = Matrix.Translation(3 * Vector(o["lid"])) @ o.matrix_world
        if o.data.name not in own: own[o.data.name] = o; o.data.color_attributes.active_color = o.data.color_attributes.new("ao", "BYTE_COLOR", "POINT")
        o.select_set(own[o.data.name] is o); bpy.context.view_layer.objects.active = o if own[o.data.name] is o else bpy.context.view_layer.objects.active
    bpy.ops.object.bake(type="AO")
    for o in own.values():
        n = len(o.data.vertices); light, tint, v = np.empty(4 * n, np.float32), np.empty(3 * n, np.float32), np.empty(3 * n, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        colours = o.data.color_attributes["ao"].data; colours.foreach_get("color", light); o.data.attributes["tint"].data.foreach_get("vector", tint); light = light.reshape(-1, 4)
        if "spin" in o:
            _, same = np.unique(np.round(np.stack([v[:, 0], np.hypot(v[:, 1], v[:, 2])], -1), 3), axis=0, return_inverse=True); same = same.reshape(-1); light[:, 0] = (np.bincount(same, light[:, 0]) / np.bincount(same))[same]
        light[:, :3] = (1 - .85 * (1 - light[:, :1])) * tint.reshape(-1, 3); colours.foreach_set("color", light.ravel()); o.data.attributes.remove(o.data.attributes["tint"])
    for o in every:
        if "lid" in o: o.matrix_world = Matrix.Translation(-3 * Vector(o["lid"])) @ o.matrix_world


if __name__ == "__main__":
    clear(); build(); shade(); export(sys.argv[1])
