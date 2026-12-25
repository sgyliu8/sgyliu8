"""The tip of the first turbine blade under its ring, as an exhibit for the page: the gap, and how gas leaks over the tip.

Three neighbouring blades, the outer 40 % of each, stand on the true circle: tip radius 1200 mm, blade height 190 mm, 60 blades.
The blade is the high-pressure blade of exhibits.py with the same holes, passages and tip. Behind the cut follow three ring
segments with their ceramic coat, strip seals, impingement plate and carrier. The rim of the middle blade is at z = 0 and the
coat touches it: gap zero. Everything that belongs to the ring has o["slides"], so that the page can lift it off the blades.

x runs with the gas, z is up, the rotor turns towards -y, where the visitor stands. The ring is drawn in place(x, a, r):
a is the way around the engine at the tip radius, r the height above the rim. One millimetre is MM = 0.00821 units.

Not to scale: the coat is 4 mm instead of 1.3, and the page may show the gap wider than it is (0.0329 units for one millimetre
make it four times as wide). Holes, sheets and strips are a little coarser than real ones. Segments, plate and carrier have the
usual form, not that of a published drawing.

    python exhibit_tip.py OUT.glb   builds it, bakes the soft shadows, writes the file
"""
from exhibits import *

SET = "tip"
MM = 1.56 / 190                                              # the foil is 1.56 high
RIM = 1200 * MM
BLADES, SEGMENTS = 60, 104
CUT = .912                                                   # the blade is cut at this height, 58 % of it, between two slots of the tail
PITCH = 2 * pi * RIM / SEGMENTS
FROM = -.12                                                  # here the ring is opened, at a joint; plate and carrier are sawn a little further back
TO = FROM + 3 * PITCH
WAY = [0., 0., 1.]                                           # the ring moves outwards

MATERIALS["abradable"] = ("#f3ecdc", 0, .85, {})             # the porous ceramic coat, whiter and duller than the coat of the blade
MATERIALS["core"] = ("#958c80", .35, .70, {})                # cast walls of the passages: duller than the cut face, or their roofs shine like windows
MATERIALS["sawn"] = ("#98a0a8", 0, .75, {})                  # the sawn face of the carrier, as flat as the cut casing of the engine


def place(x, a, r):
    x, a, r = arr(x, a, r); return np.stack([x, (RIM + r) * np.sin(a / RIM), (RIM + r) * np.cos(a / RIM) - RIM], -1)


def outer_part(foil):
    """The blade above the cut, as a foil of its own: the same sections at their own heights, so that all tools of exhibits.py fit."""
    share = 1 - CUT / foil.height; near = lambda c: np.polynomial.Chebyshev(c.coef, (1 - 1 / share, 1))
    for n in ("a", "b", "c", "tail", "n", "length", "cx", "cy"): setattr(foil, n, near(getattr(foil, n)))
    foil.p, foil.height = [near(c) for c in foil.p], foil.height * share; foil.outer, foil.radius = RIM, RIM - foil.height
    foil.low, foil.high = (lambda x, y, z=z, r=r: z - y * y / 2 / r for z, r in ((-foil.height, foil.radius), (0., RIM)))
    return foil


# The blade ----------------------------------------------------------------------------------------

def blade():
    """Holes and passages stand where hp_blade() has them; q counts from the cut."""
    foil = hpblade_foil(); whole = foil.height; foil = outer_part(foil); H, d = foil.height, .0135
    h = Hollow(foil, SET, (.024, .966, 0, 1), [], None); L, t = h.L, .026 / 2 / h.L
    roof, turn = .895 * whole - CUT, .895 * whole - .125 - CUT          # the passages end below the tip; the rib of the turn ends a little earlier
    w1, w2, w3, pins, end = .096, *map(foil.part, (.32, .55, .76)), .933
    up = lambda n, lo, hi, shift: [q for q in ((np.arange(n) + .5 + shift) / n * (hi - lo) + lo) * whole - CUT if q > .022]

    # Holes: shower-head, two fan-shaped rows on each side, and the row below the rim on the pressure side
    A = lines(foil, blunt=.0139); slots = [q for q in np.arange(16) * .082 + .050 * whole + .055 - CUT if q > .03]
    rows = lambda us, side: drill(foil, [(foil.reach(u, side), q) for i, u in enumerate(us) for q in up(15, .10, .885, .25 * (-1) ** i)], d, True)
    holes = drill(foil, [(a, q) for i, a in enumerate((-.106, -.060, -.014, .032)) for q in up(20, .07, .93, .25 * (-1) ** i)], d)
    holes += rows((.16, .47), -1) + rows((.155, .33), 1)
    rim_row = [(a, H - .086) for a in np.linspace(foil.reach(.13, -1), foil.reach(.86, -1), 15)]; holes += drill(foil, rim_row, d)

    skin, small, dust, inside = Part(), Part(), Part(), Part()
    tail, extra = h.slots([(z, .026) for z in slots], .0139, .0062, .05, small)
    foot, top = aerofoil(skin, foil, A, 13, edge=.008, openings=[*[l for l, _ in holes], *tail], extra=extra)
    bores(small, foil, holes); squealer(skin, dust, foil, top, .024 * float(foil.c(1.)), .038 * whole, [.055, .17, .31, .47], .0125)

    # Passages: closed rings between the two inner walls, from the cut to the roof
    def ring(us, q, round_):
        """round_: which ends get round corners. Where two passages meet above the rib between them, the corners stay sharp."""
        u = np.asarray(us); p = np.concatenate([foil.inner(u, q / H, -1), foil.inner(u[::-1], q / H, 1)])[:, :2]; k = len(u); r = {0: 0, 2 * k - 1: 0, k - 1: 1, k: 1}
        p = rounded([(*v, .022 * round_[r[i]] if i in r else 0) for i, v in enumerate(p)], 3)
        return np.column_stack([p, foil.low(*p.T) + q / H * (foil.high(*p.T) - foil.low(*p.T))])
    grid = lambda a, b, n: np.linspace(a, b, n)
    nose, one, two, back = grid(.036, w1 - t, 5), grid(w1 + t, w2 - t, 6), grid(w2 + t, w3 - t, 6), np.concatenate([grid(w3 + t, pins, 5), grid(pins, end, 7)[1:]])
    tall, low = (np.linspace(0, q, 6) for q in (roof, turn)); more = dict(inside=True, smooth=50, mat=1)
    dark = lambda qs, n: np.repeat([[1 - .6 * q / roof] * 3 for q in qs], n, axis=0)
    mouths = []
    for us, qs, closed, round_ in ((nose, tall, True, (1, 1)), (one, low, False, (1, 0)), (two, low, False, (0, 1)), (back, tall, True, (1, 0))):
        rings = [ring(us, q, round_) for q in qs]; mouths.append(rings[0][:, :2])
        loft(inside, rings, (False, closed), tint=dark(qs, len(rings[0])), **more)
    qs = np.array([turn, (turn + roof) / 2, roof]); rings = [ring(np.concatenate([one, two]), q, (1, 1)) for q in qs]
    loft(inside, rings, (False, True), tint=dark(qs, len(rings[0])), **more)
    inside.add(np.stack([foil.inner(u, turn / H, s) for u, s in ((w2 - t, -1), (w2 + t, -1), (w2 + t, 1), (w2 - t, 1))]), [(0, 1, 2, 3)], toward=-UP, tint=.7, mat=1)

    # In the flow: pins in six staggered rows, as far up as one can look between them, and low bars at 45 degrees on both walls
    q0 = .050 * whole - CUT; p0, p1, p2, p3 = (u * L for u in (w1, w2, w3, pins)); s = t * L
    for i, p in enumerate(np.linspace(p3 + .02, end * L - .045, 6)):
        for q in np.arange(q0 + .045 + .031 * (i % 2), .24, .0625):
            if q > .02: band(inside, circle(p, q, .0125), lambda p, q: h.low(p, q, -.004), lambda p, q: h.top(p, q, -.004), False, smooth=50, mat=1)
    for a, b, hi, way in ((.040 * L, p0 - s, roof, 1), (p0 + s, p1 - s, turn, 1), (p1 + s, p2 - s, turn, -1), (p2 + s, p3 - .02, roof, 1)):
        rise = min(b - a, .16); runs = [((a + .008, z + (rise if way < 0 else 0)), (b - .008, z + (rise if way > 0 else 0))) for z in np.arange(.012, hi - rise - .01, .098)]
        for wall_ in (h.low, h.top): ribs(inside, wall_, runs, .0145, tint=.8, mat=1)

    # The cut face: the ceramic coat around the metal, 0.7 mm instead of about 0.3
    metal = foil.skin(A[:-1], 0., -np.minimum(.006, .3 * foil.half(foil.share(A[:-1]), 0.)))[:, :2]; wall(skin, foil.low, foot, [metal], -1); wall(inside, foil.low, metal, mouths, -1)
    skin.done("airfoil", ["ceramic"], SET, "airfoil", zones={"squealer tip": [-.066, .01]}); small.done("film holes", ["ceramic"], SET, "film holes")
    dust.done("dust holes", ["hole"], SET, "dust holes"); inside.done("inside", ["cut", "core"], SET, "pins and ribs")
    return foil, rim_row


# The ring -----------------------------------------------------------------------------------------

def corners(*points):
    """A profile in millimetres (x, r, radius of the corner)."""
    return rounded([tuple(v * MM for v in p) for p in points], 3)


def bar(part, profile, a0, a1, edge=.004, ends=(True, True), open_=(), step=.15, **more):
    """A profile (x, r) led around the engine from a0 to a1, its end edges broken. Faces at the heights open_ are left out. Returns the places a."""
    small = inset(profile, edge) if edge else profile; a = np.linspace(a0 + edge, a1 - edge, max(1, int(np.ceil((a1 - a0) / step))) + 1); k = len(profile)
    open_face = lambda i: any(abs(profile[i % k, 1] - r * MM) + abs(profile[(i + 1) % k, 1] - r * MM) < 1e-9 for r in open_)
    rings = [place(profile[:, 0], v, profile[:, 1]) for v in a]
    if edge: rings = [place(small[:, 0], a0, small[:, 1]), *rings, place(small[:, 0], a1, small[:, 1])]
    loft(part, rings, ends, lambda j, i: open_face(i), **more); return a


def level(part, profile, r, a, up, openings=(), notch=None, points=np.empty((0, 2)), **more):
    """The face that bar() left out at the height r, with openings (x, a) in it. notch: points that bite into its first edge.
    points: more places for corners, so that the shadow of an opening stays close to it."""
    r *= MM; x = profile[np.abs(profile[:, 1] - r) < 1e-9, 0]; x0, x1 = x.min(), x.max()
    edge = np.concatenate([[(x0, a[0])], *([notch] if notch is not None else []), np.stack([0 * a + x1, a], -1), np.stack([0 * a + x0, a[::-1]], -1)[:-1]])
    grid = np.stack(np.meshgrid(np.linspace(x0, x1, 5)[1:-1], a[1:-1]), -1).reshape(-1, 2)
    sheet(part, lambda x, v: place(x, v, r), [edge, *openings], np.concatenate([points, grid]), lambda x, v: place(x, v, r - up * .01), clear=.02, **more)


def clip(polygon, normal, limit):
    """What is left of a polygon where p . normal <= limit."""
    p = np.asarray(polygon); d = p @ np.asarray(normal, float) - limit; out = []
    for a, b, u, v in zip(p, np.roll(p, -1, 0), d, np.roll(d, -1)):
        if u <= 1e-9: out.append(a)
        if (u < -1e-9 and v > 1e-9) or (u > 1e-9 and v < -1e-9): out.append(a + (b - a) * u / (u - v))
    return np.array(out).reshape(-1, 2)


def segment():
    """One ring segment with two hooked rails. Its ends are ground and carry the slots of the strip seals."""
    part = Part(); a0, a1 = FROM + .8 * MM, FROM + PITCH - .8 * MM
    profile = corners((-56, 4, .8), (52, 4, .8), (52, 12, 1.5), (43, 13, 2), (43, 32, 1.5), (53, 32, .8), (53, 39, .8), (35, 39, .8), (35, 13, 2.5),
                      (-39, 13, 2.5), (-39, 39, .8), (-57, 39, .8), (-57, 32, .8), (-47, 32, 1.5), (-47, 13, 2), (-56, 12, 1.5))
    bar(part, profile, a0, a1, ends=(False, False)); small = inset(profile, .004)
    slot = lambda x0, x1, r0, r1: MM * np.array([(x0, r0), (x1, r0), (x1, r1), (x0, r1)])
    slots = [slot(-51, 47, 7.3, 9.7), slot(-44.2, -41.8, 12, 37), slot(37.8, 40.2, 12, 37)]
    for a, s in ((a0, 1), (a1, -1)):                         # s: into the metal
        face, floor = (lambda x, r, d=d: place(x, a + s * d * MM, r) for d in (0, 5.5))
        sheet(part, face, [small, *slots], (), floor, mat=1)
        for l in slots:
            band(part, l, face, floor, True, mat=2); part.add(floor(l[:, 0], l[:, 1]), [(0, 1, 2, 3)], toward=(0, -s, 0), mat=2)
    for x, back in ((-56, .01), (52, -.01)):                 # spent air leaves through both edges into the gas
        dots(part, lambda a, r, x=x: place(x * MM, a, r), [(a, 8 * MM) for a in np.linspace(a0, a1, 11)[1:-1]], 1.3 * MM, lambda a, r, x=x, b=back: place(x * MM + b, a, r), k=8)
    return part.done("segment", ["alloy", "cut", "hole"], SET, "ring segment", slides=WAY)


def coat():
    """The abradable layer, 1.3 mm in the engine and 4 here. Shallow grooves run the way the tail of the blade points, across the leak."""
    part = Part(); x0, x1, r1 = -55.2 * MM, 51.2 * MM, 4 * MM; a0, a1 = FROM + 1.1 * MM, FROM + PITCH - 1.1 * MM
    across = np.array([sin(radians(52)), -cos(radians(52))]); gap, half, deep = 7.2 * MM, 1.1 * MM, 1.1 * MM
    reach = np.array([(x0, a0), (x1, a0), (x1, a1), (x0, a1)]) @ across; v, faces = np.empty((0, 2)), []
    marks = sorted(m + s for m in np.arange(reach.min() - gap, reach.max() + gap, gap) for s in (-half, 0, half))
    middles = marks[1::3]; height = lambda p: deep * np.clip(1 - np.min(np.abs((p @ across)[:, None] - middles), 1) / half, 0, 1)
    for b0, b1 in zip(np.linspace(a0, a1, 5), np.linspace(a0, a1, 5)[1:]):         # four pieces along the bend
        piece = np.array([(x0, b0), (x1, b0), (x1, b1), (x0, b1)])
        for m, n in zip(marks, marks[1:]):
            p = clip(clip(piece, across, n), -across, -m)
            if len(p) > 2: faces.append(tuple(range(len(v), len(v) + len(p)))); v = np.concatenate([v, p])
    r = height(v); part.add(place(v[:, 0], v[:, 1], r), faces, toward=-UP, smooth=20, tint=1 - .3 * r / deep)
    for i, at, out in ((0, x0, (-1, 0, 0)), (0, x1, (1, 0, 0)), (1, a0, (0, -1, 0)), (1, a1, (0, 1, 0))):       # the sides follow the grooves
        e = v[np.abs(v[:, i] - at) < 1e-9]; e = e[np.unique(np.round(e[:, 1 - i], 7), return_index=True)[1]]; k = len(e)
        part.add(np.concatenate([place(e[:, 0], e[:, 1], height(e)), place(e[:, 0], e[:, 1], r1)]), [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], toward=out)
    return part.done("coat", ["abradable"], SET, "abradable coat", slides=WAY)


def strips():
    """Three thin strips that close the joint in front of the first segment; half of each is hidden in its slot."""
    part = Part()
    for x0, x1, r0, r1 in ((-50, 46, 7.8, 9.2), (-43.7, -42.3, 12.6, 36.4), (38.3, 39.7, 12.6, 36.4)):
        bar(part, corners((x0, r0), (x1, r0), (x1, r1), (x0, r1)), FROM - 5.6 * MM, FROM + 5.6 * MM, .002)
    return part.done("strips", ["disc"], SET, "strip seal", slides=WAY)


def plate():
    """A tray of thin sheet between the rails. Air shoots through its holes at the back of the segments."""
    part = Part(); a0, a1 = FROM + 8 * MM, TO - 1 * MM
    profile = corners((-36.6, 47), (-36.6, 22, 3), (30.6, 22, 3), (30.6, 47), (28.8, 47), (28.8, 23.8, 1.4), (-34.8, 23.8, 1.4), (-34.8, 47))
    a = bar(part, profile, a0, a1, 0, open_=(22, 23.8))
    holes = [circle(x * MM, v, 1.6 * MM) for i, v in enumerate(np.arange(a0 + 5 * MM, a1 - 4 * MM, 8.4 * MM)) for x in np.arange(-28.5 + 4.2 * (i % 2), 25, 8.4)]
    for r, up in ((22, -1), (23.8, 1)): level(part, profile, r, a, up, holes)
    for l in holes: band(part, l, lambda x, v: place(x, v, 22 * MM), lambda x, v: place(x, v, 23.8 * MM), True, tint=.4)
    w = 2 * pi * np.arange(8) / 8
    for x, s in ((-34.8, 1), (28.8, -1)):                    # screws that hold its sides in the carrier
        for v in FROM + PITCH * (np.arange(6) / 2 + .42):
            loft(part, [place((x + s * k) * MM, v + q * MM * np.cos(w), (43 + q * np.sin(w)) * MM) for k, q in ((-.2, 2.3), (1.5, 2.3), (1.9, 1.8))], (False, True), smooth=30, tint=.55)
    part.done("plate", ["steel"], SET, "impingement plate", slides=WAY); return holes


def carrier():
    """The ring that carries the segments: two feet reach under their hooks, two hooks on top hang in the casing. It is sawn through
    the first of its air holes."""
    part = Part(); bore = 6 * MM; mid = -3 * MM; a0, a1 = FROM + PITCH / 4, TO - .5 * MM; at = a0 + PITCH / 2 * np.arange(1, 6)
    profile = corners((-72, 21, 1.5), (-49, 21, 1.2), (-49, 31, 1), (-60, 31, 1.5), (-60, 40.5, 1.5), (-37, 40.5, 1), (-37, 50, 3), (31, 50, 3), (31, 40.5, 1), (56, 40.5, 1.5), (56, 31, 1.5),
                      (45, 31, 1), (45, 21, 1.2), (68, 21, 1.5), (68, 61, 2), (55, 61, 2.5), (55, 68, 1), (64, 68, 1), (64, 75, 1.2), (46, 75, 1.2), (46, 60, 3), (-50, 60, 3), (-50, 75, 1.2), (-68, 75, 1.2), (-68, 68, 1), (-59, 68, 1), (-59, 61, 2.5), (-72, 61, 2))
    a = bar(part, profile, a0, a1, 0, (False, True), (50, 60))
    w = pi * np.arange(13) / 12; half = np.stack([mid - bore * np.cos(w), a0 + bore * np.sin(w)], -1); half[[0, -1], 1] = a0; holes = [circle(mid, v, bore, 24) for v in at]
    top, roof = (lambda x, v, r=r: place(x, v, r * MM) for r in (60, 50))
    around = np.concatenate([circle(mid, v, 1.7 * bore, 14) for v in (a0, *at)])
    for r, up in ((50, -1), (60, 1)): level(part, profile, r, a, up, holes, half, around)
    for l in holes: band(part, l, top, roof, True, tint=.7, smooth=50)
    band(part, half, top, roof, True, lambda p, q: abs(p[1] - a0) + abs(q[1] - a0) < 1e-9, tint=.8, smooth=50)
    for side, limit in ((1, mid - bore), (-1, -mid - bore)):     # the sawn face, in two pieces beside the air hole
        p = clip(profile, (side, 0), limit); f = cap(np.column_stack([p, 0 * p[:, 0]])); part.add(place(p[:, 0], a0, p[:, 1]), f, toward=(0, -1, 0), mat=1)
    return part.done("carrier", ["vane", "sawn"], SET, "ring carrier", slides=WAY)


def pin():
    """Keeps a segment from wandering around the ring; from the front it goes through the carrier into the hook."""
    part = Part(); w = 2 * pi * np.arange(24) / 24; a, r = FROM + .62 * PITCH, 34.5 * MM
    rings = [place(x * MM, a + k * MM * np.cos(w), r + k * MM * np.sin(w)) for x, k in ((-70, 4.6), (-75.2, 4.6), (-76, 3.8), (-76, 2.2), (-75, 1.8))]
    loft(part, rings, (False, True)); return part.done("pin", ["dark"], SET, "locking pin", slides=WAY)


# Flow ---------------------------------------------------------------------------------------------

def flow(name, what, points, degrees, n=56, **more):
    current(f"{what} {SET} {name}", what, path(points, n), part=SET, of=SET, degrees=degrees, width=.012, **more)


def currents(foil, rim_row, holes):
    H, turned = foil.height, lambda p, a: np.stack([p[..., 0], *(np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]) @ np.stack([p[..., 1], p[..., 2] + RIM]))], -1) - [0, 0, RIM]
    ahead = lambda f, u: np.array([cos(foil.angle(u, f)), -sin(foil.angle(u, f)), 0.])
    bladed = 2 * pi / BLADES

    # The gas follows the bend of the passage, half-way between two blades
    for k, side in enumerate((-1, 1)):
        for i, (share, f) in enumerate(((.50, .84), (.34, .58), (.66, .58), (.50, .28))):
            u = np.linspace(0, 1, 9); mid = foil.at(u, f); go = [mid[0] - ahead(f, 0.) * s for s in (.62, .3)] + list(mid) + [mid[-1] + ahead(f, 1.) * s for s in (.2, .42)]
            flow(f"{k}{i}", "gas", [turned(p, bladed * (share if side > 0 else share - 1)) for p in go], 1250)

    # The leak: up along the pressure side, over both rims, out on the suction side; there it winds itself up into a vortex
    side = lambda u, s, over, z: foil.at(u, 1., s * (foil.half(np.array(u), np.array(1.)) + over)) + [0, 0, z]
    for i, u in enumerate((.24, .41, .58, .75)):
        points = [side(u - .10, -1, .15, -.20), side(u - .06, -1, .07, -.09), side(u - .02, -1, .012, -.005), side(u + .01, -1, -.02, .020), side(u + .04, 1, -.03, .016), side(u + .07, 1, .02, .010)]
        for at in np.linspace(u + .10, 1.42, 44):            # along the vortex: it grows and moves away from the blade; behind the tail it runs straight on
            b, grown, turned_by = min(at, 1.), np.clip((at - .2) / .9, 0, 1), 2 * pi * (.06 + 1.55 * (at - u - .10)); size = .03 + .055 * grown
            out = -foil.ss * np.array([sin(foil.angle(b, 1.)), cos(foil.angle(b, 1.)), 0]); wide = size * min(1, .55 + 3 * (at - u - .10))
            points.append(side(b, 1, size + .03, -size - .015) + max(at - 1, 0) * float(foil.length(1.)) * ahead(1., 1.) + wide * (sin(turned_by) * out + cos(turned_by) * UP))
        flow(f"{i}", "leak", points, 1250, 80)

    # Cooling air of the blade: through the dust holes and the row below the rim, then away with the leak
    for i, u in enumerate((.055, .17, .31, .47)):
        c = foil.at(u, 1.); flow(f"dust {i}", "cooling", [c - [0, 0, .20], c - [0, 0, .06], c - [0, 0, .005], (c + side(u + .05, 1, -.03, .018)) / 2, side(u + .05, 1, -.02, .018), side(u + .10, 1, .07, -.01), side(u + .18, 1, .10, -.06)], 575, 30)
    for i, (a, q) in enumerate(rim_row[2::4]):
        u = float(foil.share(a)); o = lambda up, out: foil.skin(a - .02, (q + up) / H, out)
        flow(f"rim {i}", "cooling", [foil.inner(u, (q - .09) / H, -1, .012), foil.inner(u, (q - .06) / H, -1), foil.skin(a, q / H), o(.03, .024), o(.07, .022), side(u + .02, -1, .0, .014), side(u + .03, -1, -.04, .016), side(u + .06, 1, -.02, .016), side(u + .09, 1, .05, .0)], 575, 36)

    # Cooling air of the ring: through a hole of the carrier, through the plate against the back of a segment, out at its edges.
    # slides=1: these lines belong to the ring
    spots = np.array([l.mean(0) for l in holes])
    for j, k in enumerate((0, 1, 3)):
        a = FROM + PITCH / 4 + PITCH / 2 * k
        for i, (x, da) in enumerate(((-26, .05), (-6, -.02), (20, .06))):
            hx, ha = spots[np.hypot(spots[:, 0] - x * MM, spots[:, 1] - a - da).argmin()]; e = -1 if x < 0 else 1
            p = lambda x, a, r: tuple(place(x * MM, a, r * MM)); m = hx / MM
            flow(f"ring {j}{i}", "cooling", [p(-3, a, 90), p(-3, a, 72), p(-3, a, 54), p(-3 + .3 * (m + 3), a, 45), p(m, ha, 37), p(m, ha, 26), p(m, ha, 20), p(m, ha, 15), p(m + e * 5, ha + .01, 14.5),
                  p(e * 32 - 2, ha + .01, 14), p(e * 46 - 2, ha + .01, 9), p(e * 54 - 2, ha + .01, 8),
                  *([p(-64, ha + .01, 7), p(-67, ha + .01, -1), p(-58, ha + .02, -7), p(-36, ha + .04, -11)] if e < 0 else [p(62, ha + .02, 6), p(74, ha + .05, 2)])], 575, 50, slides=1)


# Together -----------------------------------------------------------------------------------------

def build():
    foil, rim_row = blade()
    segment(), coat(), strips(), pin(), carrier(); holes = plate()
    currents(foil, rim_row, holes)


def again(name, a, label, **more):
    """The same part once more, `a` further around the ring. It shares the mesh, so the file holds it once."""
    o = bpy.data.objects[f"{SET}.{name}"]; c = o.copy(); bpy.context.scene.collection.objects.link(c); c.name = f"{SET}.{name} {label}"
    down = Matrix.Translation((0, 0, -RIM)); c.matrix_world = down @ Matrix.Rotation(-a / RIM, 4, "X") @ down.inverted()
    for k, v in more.items(): c[k] = v


def repeat():
    """After the shadows, which belong to the mesh."""
    for name in ("airfoil", "film holes", "dust holes", "inside"):
        for way, label in ((-1, "near"), (1, "far")): again(name, way * 2 * pi * RIM / BLADES, label, **({"zones": {"squealer tip": [-.12, .01]}} if name == "airfoil" else {}))
    for name in ("segment", "coat", "pin", "strips"):
        for i, label in enumerate(("second", "third", "last")[:3 if name == "strips" else 2]): again(name, (i + 1) * PITCH, label)


def shade_apart():
    """shade() bakes an exhibit with its lids off. Here the ring counts as one: otherwise the tips would lie in its shadow at gap zero."""
    ring = [o for o in bpy.data.objects if "slides" in o and o.type == "MESH"]
    for o in ring: o["lid"] = [0., 0., .5]
    shade()
    for o in ring: del o["lid"]


if __name__ == "__main__":
    clear(); build(); shade_apart(); repeat(); export(sys.argv[1])
