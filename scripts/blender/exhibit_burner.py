"""The first burner with its piece of combustion chamber, as an exhibit: everything that stands around the flame is sawn along the axis.

The axis of the burner is x, the gas flows to +x, the mouth of its cone lies at x = 0; z is up, the visitor looks from -y. All sizes
here are metres; one unit of the file is SCALE times smaller, 0.25 m. Outline of the gas space, true to scale because a calculated
flow is laid into the plane y = 0: cone from (-.253, .033) to (0, .116), chamber .196 from 0 to .60, then straight to .13 at .80.
The burner is two half cones, moved apart sideways: they meet nowhere, and air enters through the two long slots between them. The
front one comes off as the lid. Angles run from the top (0) backwards (90) to the bottom (180).

    python exhibit_burner.py OUT.glb
"""
import numpy as np

from kit import *
from exhibits import DARK, Part, band, circle, loft, path, triangulate, unit

SCALE, SET = 4, "burner1"
CONE, TIP, MOUTH = -.253, .033, .116                         # narrow end of the cone: place and radius; radius at its mouth
WALL, BEND, END, NECK = .196, .60, .80, .13                  # chamber: radius, where it narrows, where it ends, radius there
SHIFT, THICK, COLLAR = .015, .004, -.034                     # each half cone is moved by SHIFT; from COLLAR on a ring joins them to the round mouth
COAT, METAL, RIB, GAP, JACKET = .003, .007, .0105, .024, .027      # chamber wall: distances from the gas (the coat is drawn thicker than it is)
RING, HOLE = .140, .1445                                     # outside of the burner's mouth ring, and the opening it stands in
HOOD, SIEVE = .240, -.335                                    # radius of the hood; x of the plate with holes
DAMPER, BORE = .085, .020                                    # x of the damper, radius of its neck
SPARK, EYE, TILT = .052, .168, radians(40)                   # x of the igniter and of the flame monitor, which looks back at the flame
LID = [-.75, -.9, 1.62]                                      # the front half cone rises over the hood

MATERIALS.setdefault("nickel", ("#8b857d", 1, .42, {}))      # front plate and chamber wall, darker than the burner
MATERIALS.setdefault("scorched", ("#6b6056", 0, .70, {}))    # the coat on the side of the gas, browned by heat: on a bright wall one would not see the flame
MATERIALS.setdefault("glass", ("#86a9bf", 0, .10, {}))       # window of the flame monitor
MATERIALS.setdefault("sawn", ("#e9ecef", .35, .50, {}))      # section faces: bright from every side
AXIS = (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)            # a frame: origin, axis, where the angle starts, where it goes
arr = lambda *v: np.array(v, float)
polar = lambda x, b, r: arr(x, r * sin(b), r * cos(b))
size = lambda x: TIP + (MOUTH - TIP) * (x - CONE) / -CONE    # radius of the cone
lip = lambda x: .030 * (.45 + .55 * (x - CONE) / -CONE)      # how far the outer edge of a slot reaches over the inner one


class Body(Part):
    """A Part that takes materials by name."""
    def __init__(self):
        super().__init__(); self.names = []

    def add(self, *a, mat="steel", **more):
        if mat not in self.names: self.names.append(mat)
        super().add(*a, mat=self.names.index(mat), **more)

    def finish(self, name, what, angles=None, **more):
        """One object. angles: it is stored once and repeated about the axis; the first place is the one its shadows are baked in."""
        self.v = [SCALE * v for v in self.v]; o = self.done(name, self.names, SET, what, **more); o.name = name
        if angles:
            o["ring"] = [-a for a in angles]
            for i, a in enumerate(angles):
                c = o if i == 0 else o.copy()
                if i: bpy.context.scene.collection.objects.link(c); c["copy"] = 1
                c.matrix_world = Matrix.Rotation(radians(-a), 4, "X")
        return o


# Shapes -------------------------------------------------------------------------------------------

def revolve(part, line, sweep=(0, 180), n=36, frame=AXIS, closed=False, crease=32, cut=None, **more):
    """A line of points (along the axis, radius) turned about the axis. The normals follow the formula, so pieces that meet show no seam.
    An open line has its outside on the left; a closed one is a solid. cut: material of the two faces where the sweep ends."""
    o, e, u, w = (np.array(v, float) for v in frame); p = np.array(line, float)
    if closed:
        q = np.roll(p, -1, 0)
        if (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() > 0: p = p[::-1]
        a, b = p, np.roll(p, -1, 0)
    else:
        a, b = p[:-1], p[1:]
    on = np.linalg.norm(b - a, axis=1) > 1e-7; a, b = a[on], b[on]; d = unit(b - a); side = np.stack([-d[:, 1], d[:, 0]], -1); k = len(a)
    ts = np.radians(np.linspace(*sweep, n + 1)); out = np.cos(ts)[:, None] * u + np.sin(ts)[:, None] * w; v, normal, faces = [], [], []
    for i in range(k):
        for end, j in ((a[i], i - 1), (b[i], i + 1)):
            near = side[j % k] if closed or 0 <= j < k else side[i]; m = unit(side[i] + near) if near @ side[i] > cos(radians(crease)) else side[i]
            v.append(o + e * end[0] + out * end[1]); normal.append(e * m[0] + out * m[1])
        s = 2 * i * (n + 1)
        for j in range(n):
            f = [s + j, s + j + 1, s + n + 1 + j + 1, s + n + 1 + j]
            faces.append([f[0], f[2], f[3]] if a[i][1] < 1e-7 else f[:3] if b[i][1] < 1e-7 else f)
    part.add(np.concatenate(v), faces, np.concatenate(normal), **more)
    if cut:
        P, T = triangulate([p])
        for t, way in ((ts[0], -1), (ts[-1], 1)):
            part.add(o + P[:, :1] * e + P[:, 1:] * (cos(t) * u + sin(t) * w), T, toward=way * (cos(t) * w - sin(t) * u), mat=cut)


def saw(part, loops, mat="sawn"):
    """Section faces in the plane y = 0: outlines (x, z)."""
    P, T = triangulate(loops); part.add(np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], -1), T, toward=(0, -1, 0), mat=mat)


def along(origin, axis):
    """The frame of a body that is turned about its own line."""
    e = unit(np.array(axis, float)); u = unit(np.cross(e, (0, 1, 0) if abs(e[1]) < .9 else (1, 0, 0))); return origin, e, u, np.cross(e, u)


def nut(part, at, axis, wide, high, mat="dark", **more):
    o, e, u, w = (np.array(v, float) for v in along(at, axis)); t = np.arange(6) * pi / 3
    loft(part, [o + e * h + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w) for h, r in ((0, wide), (.8 * high, wide), (high, .86 * wide))], (False, True), smooth=20, mat=mat, **more)


def pipe(part, points, r, n=14, caps=(True, True), **more):
    p = np.array(points, float); d = unit(np.gradient(p, axis=0)); u = unit(np.cross(d, (0, 1, 0) if abs(d[0][1]) < .9 else (1, 0, 0))); w = np.cross(d, u); t = 2 * pi * np.arange(n) / n
    loft(part, [q + r * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b) for q, a, b in zip(p, u, w)], caps, **{"smooth": 50, **more})


def drape(part, first, tilt=0.):
    """Bends what was added after piece `first` onto the round jacket: made flat above it, it sinks where the jacket curves away.
    tilt: it goes around a pipe that leaves the wall at EYE under this angle."""
    R = WALL + JACKET
    for v in part.v[first:]:
        if tilt: v[:, 0] = EYE + (abs(v[:, 2]) - WALL) * tan(tilt) + v[:, 0] / cos(tilt)
        v[:, 2] -= np.sign(v[:, 2]) * (R - np.sqrt(R * R - v[:, 1] ** 2))


def spot(part, at, way, r, k=8, lift=.0003):
    """The mouth of a fine hole: a dark disc just above the metal."""
    o, e, u, w = (np.array(v, float) for v in along(at, way)); t = 2 * pi * np.arange(k) / k
    part.add(o + e * lift + r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w), [tuple(range(k))], toward=e, mat="hole")


def arc(centre, r, a, b, k):
    """Points of a quarter turn or so, for rounded corners: (along, radius)."""
    t = np.radians(np.linspace(a, b, k)); return [(centre[0] + r * cos(q), centre[1] + r * sin(q)) for q in t]


def sieve(part, sawn, x0, x1, r0, r1, rows, hole, step=15, k=8, **more):
    """A sector of a flat plate with holes. rows: (radius, angles). A hole on the edge of the sector is cut in half: there the saw runs through it.
    The section faces go to the part `sawn`, once: between the sectors they would shine through the seams."""
    turn = lambda b: (arr(sin(b), cos(b)), arr(cos(b), -sin(b))); far = radians(step); half = np.linspace(0, pi, k // 2 + 1)

    def edge(b, way):
        e, t = turn(b); out = [r0 * e] if way > 0 else [r1 * e]
        for r in [r for r, angles in rows if any(abs(radians(q) - b) < 1e-6 for q in angles)][::way]: out += [r * e + hole * way * (-cos(q) * e + sin(q) * t) for q in half]
        return out
    ring = np.array(edge(0, 1) + [r1 * turn(far * i / 4)[0] for i in range(4)] + edge(far, -1) + [r0 * turn(far * i / 4)[0] for i in (4, 3, 2, 1)])
    holes = [circle(*(r * turn(radians(q))[0]), hole, k) for r, angles in rows for q in angles if 1e-6 < q < step - 1e-6]
    P, T = triangulate([ring, *holes]); on = lambda x: lambda y, z: np.stack([0 * y + x, y, z], -1)
    for x, way in ((x0, -1), (x1, 1)): part.add(on(x)(*P.T), T, toward=(way, 0, 0), **more)
    straight = lambda a, b: any(abs(a @ turn(c)[1]) + abs(b @ turn(c)[1]) < 1e-9 for c in (0, far))
    band(part, ring, on(x0), on(x1), False, straight, **more)
    for h in holes: band(part, h, on(x0), on(x1), True, smooth=60, **more)
    ends = [r0, *[q for r, angles in rows if 0 in angles for q in (r - hole, r + hole)], r1]
    for a, b in zip(ends[::2], ends[1::2]):
        for up in (1, -1): saw(sawn, [np.array([(x0, a), (x1, a), (x1, b), (x0, b)]) * [1, up]])


def offset(d, x0=0., x1=END):
    """The chamber's outline moved outwards by d, from x0 to x1: points (x, radius)."""
    a = atan2(WALL - NECK, END - BEND); bend = BEND + d * tan(a / 2); out = [(x0, WALL + d)]
    if x1 <= BEND: return out + [(x1, WALL + d)]
    for t in np.linspace(-1, 1, 5):                          # the corner is rounded by a few millimetres
        out.append((bend + .012 * (t if t < 0 else t * cos(a)) , WALL + d - .012 * sin(a) * (t + 1) ** 2 / 4))
    return out + [(x1 + d * sin(a), WALL + d * cos(a) - (x1 - BEND) * tan(a))]


def tube_hole(xc, r, tilt, R, bottom, k=9):
    """Half of the opening that a pipe of radius r in the plane y = 0 makes in a cylinder of radius R: (x, way around)."""
    t = np.linspace(0, pi, k); y = r * np.sin(t); z = np.sqrt(R * R - y * y); q = R * np.arcsin(y / R)
    return np.stack([xc + (z - WALL) * tan(tilt) - r * np.cos(t) / cos(tilt), pi * R - q if bottom else q], -1)


def cylinder(part, x0, x1, R, top, bottom, out=1, n=36, **more):
    """Half a cylinder with openings that the saw has cut in half. top, bottom: lists of (x, radius, tilt)."""
    q = pi * R * np.arange(n + 1) / n; notch = lambda list_, low: [tube_hole(x, r, t, R, low) for x, r, t in list_]
    a, b = notch(top, False), notch(bottom, True); xs = np.linspace(x0, x1, 9)
    ring = np.concatenate([[(x0, 0)], *a, [(x1, 0)], np.stack([0 * q[1:-1] + x1, q[1:-1]], -1), [(x1, q[-1])], *[h[::-1] for h in b[::-1]], [(x0, q[-1])], np.stack([0 * q[1:-1] + x0, q[-2:0:-1]], -1)])
    P, T = triangulate([ring], np.stack(np.meshgrid(xs[1:-1], q[1:-1]), -1).reshape(-1, 2), .006)
    b = P[:, 1] / R; n_ = np.stack([0 * b, np.sin(b), np.cos(b)], -1); part.add(np.stack([P[:, 0], 0 * b, 0 * b], -1) + R * n_, T, out * n_, **more)


def between(holes, d, x0, x1):
    """What the openings leave of a section line from x0 to x1 that runs d outside the face of the wall."""
    e = [x0, *[x + d * tan(t) + s * r / cos(t) for x, r, t in holes for s in (-1, 1)], x1]; return [*zip(e[::2], e[1::2])]


def rim(part, R0, R1, top, bottom, **more):
    """The cut edge of a sheet from R0 to R1 around the same openings."""
    for list_, low in ((top, False), (bottom, True)):
        for x, r, t in list_:
            v = np.concatenate([np.stack([h[:, 0], R * np.sin(h[:, 1] / R), R * np.cos(h[:, 1] / R)], -1) for R, h in ((R, tube_hole(x, r, t, R, low)) for R in (R0, R1))])
            k = len(v) // 2; faces = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]; part.add(v, faces, toward=np.array([v[[0, k - 1, k, 2 * k - 1]].mean(0) - v[list(f)].mean(0) for f in faces]) * [1, 1, 0], smooth=60, **more)


# The burner ---------------------------------------------------------------------------------------

ROOM = [(-.0265, .1235), (-.0275, .1245), (-.0275, .1335), (-.0265, .1345), (-.0085, .1345), (-.0070, .1330), (-.0070, .1245), (-.0080, .1235)]      # the ring at the mouth is hollow: cooling air runs in it


def shell(side):
    """One half cone with its half of the mouth ring, and the gas tube along its slot. side: 1 behind, -1 in front, half a turn about the axis."""
    p, gas = Body(), Body(); turn = lambda x, h, k: np.stack([np.broadcast_to(x, np.shape(h)), side * np.asarray(h), side * np.asarray(k)], -1)
    t = np.linspace(-pi / 2, pi / 2, 29); rings = []
    for x in np.linspace(CONE, COLLAR, 9):
        q, l = size(x), lip(x)
        inner, outer = (np.stack([r * np.cos(t), SHIFT + r * np.sin(t)], -1) for r in (q, q + THICK))
        loop = np.concatenate([inner, [(-l * .5, SHIFT + q), (-l, SHIFT + q), (-l, SHIFT + q + THICK), (-l * .5, SHIFT + q + THICK)], outer[::-1], [(-.0014, SHIFT - q - THICK * .8), (-.0014, SHIFT - q - THICK * .2)]])
        rings.append(turn(x, *loop.T))
    loft(p, rings, smooth=40, mat="alloy")
    # The ring at the mouth: inside it goes over from the two shifted halves to a round opening
    xs = [*np.linspace(COLLAR, -.003, 7), -.0008, 0]; bore = []
    for x in xs:
        e = min(1, (x - COLLAR) / (-.003 - COLLAR)); e = e * e * (3 - 2 * e); q = size(x) + (.0022 if x == 0 else 0)
        bore.append(turn(x, q * np.cos(t), (1 - e) * SHIFT + q * np.sin(t)))
    k, m = len(t), len(xs); v = np.concatenate(bore); quads = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(m - 1) for i in range(k - 1)]
    p.add(v, quads, toward=-(np.array([v[list(f)].mean(0) for f in quads]) * [0, 1, 1]), smooth=60, mat="alloy")
    rim = lambda x, r: turn(x, r * np.cos(t), r * np.sin(t))
    for one, two, way in ((bore[0], rim(COLLAR, RING - .002), -1), (bore[-1], rim(0, RING - .0025), 1)):
        p.add(np.concatenate([one, two]), [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], toward=(way, 0, 0), mat="alloy")
    outer = [(COLLAR, RING - .002), (COLLAR + .002, RING), (-.024, RING), (-.023, RING - .002), (-.0135, RING - .002), (-.0125, RING), (-.0025, RING), (-.0007, RING - .0008), (0, RING - .0025)]
    revolve(p, outer, (0, 180) if side > 0 else (180, 360), 36, mat="alloy")
    for up in (1, -1):                                       # where the two halves of the ring meet
        edge = [b[-1 if up > 0 else 0] * [1, 1, side * up] for b in bore]
        o = np.array([(q[0], q[2]) for q in edge] + [(x, r) for x, r in outer[::-1]]) * [1, side * up]
        P, T = triangulate([o, np.array(ROOM) * [1, side * up]]); p.add(np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], -1), T, toward=(0, -side, 0), mat="sawn")
    revolve(p, [ROOM[0], *ROOM[::-1]], (0, 180) if side > 0 else (180, 360), 24, crease=50, mat="alloy", tint=.5)
    # The gas tube is the rounded front edge of the slot; its holes blow across the air that comes in
    middle = lambda x: turn(x, -lip(x), SHIFT + size(x) + .0055); a, b = CONE - .012, COLLAR - .010; line = [middle(x) for x in (a, CONE, -.19, -.12, b)]; r = .0065
    pipe(gas, line + [line[-1] + (line[-1] - line[-2]) * f for f in (.028,)], r, 14, (True, False), mat="copper")
    e = unit(line[-1] - line[-2]); tip = line[-1] + (line[-1] - line[-2]) * .028
    revolve(gas, [(r * sin(q), r * cos(q)) for q in np.linspace(0, pi / 2, 5)], (0, 360), 14, along(tip, e), mat="copper")
    way = unit(turn(0, -.72, -.70) * [0, 1, 1])
    for x in np.linspace(CONE + .016, COLLAR - .018, 25): spot(gas, middle(x) + r * way, way, .0016)
    more = {"lid": LID} if side < 0 else {}; name = "front" if side < 0 else "back"
    return p.finish(f"{name} half cone", "half cone", **more), gas.finish(f"{name} gas tube", "gas tube", **more)


def flange(part, x, y, z, r, bore, way, bolts=4):
    """Two flanges bolted face to face in a pipe along x."""
    f = ((x, y, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    for s in (1, -1):
        revolve(part, [(s * .0004, bore), (s * .0004, r - .001), (s * .0014, r), (s * .0055, r), (s * .0065, r - .001), (s * .0065, bore + .006), (s * .0125, bore + .0006)][::s], (0, 360), 28, f, mat="steel")
        for i in range(bolts):
            b = 2 * pi * (i + .5) / bolts; nut(part, (x + s * .0065, y + (r - .0062) * sin(b), z + (r - .0062) * cos(b)), (s, 0, 0), .0042, .0044, mat="steel", tint=0.)


def head():
    """What closes the narrow end: a ring chamber that shares the gas between the two tubes, its neck, and the cover that is bolted to the plate."""
    p = Body(); back, rim = CONE - .047, .068
    line = [(CONE, 0), (CONE, .063), (CONE - .0015, .0645), (CONE - .009, .0645), (CONE - .010, .062), (CONE - .013, .062), (CONE - .014, rim - .002), (CONE - .016, rim), (back + .006, rim), (back + .002, rim - .002), (back, rim - .006),
            (back, .034), (back - .003, .029), (back - .008, .027), (SIEVE + .008, .027), (SIEVE + .0035, .031), (SIEVE + .0015, .088), (SIEVE - .0015, .088)]
    revolve(p, line[::-1], (0, 360), 60, mat="alloy")
    revolve(p, [(SIEVE - .0125, 0), (SIEVE - .0125, .0880), (SIEVE - .011, .0895), (SIEVE - .0016, .0895), (SIEVE - .0016, .0800)], (0, 360), 60, mat="steel")
    for i in range(1, 12):                                   # the gas pipe stands where the first one would be
        b = 2 * pi * i / 12; nut(p, polar(back, b, .057), (-1, 0, 0), .0038, .0042)
    for i in range(10):
        b = 2 * pi * (i + .5) / 10; nut(p, polar(SIEVE - .0125, b, .0785), (-1, 0, 0), .0045, .005)
    p.finish("burner head", "burner head")


GAS_IN = .052                                                # height of the gas pipe above the axis


def lance():
    """The pilot lance runs through the middle of the head. Air flows out around its nose and keeps it cool."""
    p = Body(); r, nose = .0105, CONE + .050
    revolve(p, [(-.462, .0075), (-.462, r), (-.405, r)], (0, 360), 20, mat="steel"); revolve(p, [(-.405, r), (CONE, r), (nose - .013, r), (nose - .0105, r - .0008), (nose - .001, .0048), (nose, .0036), (nose, 0)], (0, 360), 20, mat="steel")
    revolve(p, [(-.440, 0), (-.440, .0075), (-.462, .0075)], (0, 360), 14, mat="steel", tint=DARK)
    revolve(p, [(CONE - .001, .0176), (CONE + .003, .0176), (CONE + .0045, .0165), (nose - .018, .0165), (nose - .017, .0158), (nose - .0175, .0145), (CONE, .0145)], (0, 360), 24, mat="steel")
    flange(p, -.405, 0, 0, .024, r, 1)
    for i in range(8):
        b = 2 * pi * (i + .5) / 8; spot(p, polar(nose - .0057, b, .0073), polar(.52, b, .85), .0013, 6)
    p.finish("pilot lance", "pilot lance")
    p = Body(); r = .0125                                    # the main gas: one pipe into the ring chamber
    f = ((0, 0, GAS_IN), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    revolve(p, [(-.462, .0095), (-.462, r), (-.385, r), (SIEVE - .021, r), (SIEVE - .019, r + .004), (SIEVE - .0125, r + .0045)], (0, 360), 22, f, mat="copper"); revolve(p, [(-.440, 0), (-.440, .0095), (-.462, .0095)], (0, 360), 14, f, mat="copper", tint=DARK)
    revolve(p, [(SIEVE + .001, r), (CONE - .055, r), (CONE - .051, r + .0025), (CONE - .047, r + .0033), (CONE - .040, r + .0033)], (0, 360), 22, f, mat="copper")
    flange(p, -.385, 0, GAS_IN, .0265, r, 1, 6)
    p.finish("gas pipe", "gas pipe")


# What stands around it ----------------------------------------------------------------------------

EVERY = [15 * i for i in (5, 0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11)]       # twelve sectors behind the saw cut; the first one lies in the middle


def hood():
    """The wall around the burner and the plate with holes that makes the air arrive evenly."""
    p = Body(); fall = lambda x: (lambda k: k * k * (3 - 2 * k))(min(max((x + .085) / .055, 0), 1))
    inner = [(SIEVE + .0015, HOOD)] + [(x, HOOD - (HOOD - WALL - GAP) * fall(x)) for x in (-.085, -.074, -.063, -.052, -.041, -.030)] + [(-.025, WALL + GAP)]
    outer = [(x, r + .003) for x, r in inner]
    revolve(p, [*outer[1:-2], (-.031, WALL + JACKET), (-.031, .2385), (-.030, .2395), (-.0258, .2395), (-.0250, .2385), *inner[::-1], (SIEVE + .0015, .2555), (SIEVE + .0025, .2565), (SIEVE + .0065, .2565), (SIEVE + .0075, .2555), (SIEVE + .0075, HOOD + .006), (SIEVE + .0105, HOOD + .003)], closed=True, cut="sawn", mat="steel")
    revolve(p, [(SIEVE - .0015, .234), (SIEVE - .0015, .2565), (SIEVE - .0070, .2565), (SIEVE - .0070, .235)], closed=True, cut="sawn", mat="steel")      # it clamps the plate
    rows = []
    for i in range(8):
        r = .1000 + .0176 * i; n = max(1, round(r * radians(15) / .0190)); rows.append((r, [15 * j / n for j in range(n + 1)] if i % 2 else [15 * (j + .5) / n for j in range(n)]))
    plate = Body(); sieve(plate, p, SIEVE - .0015, SIEVE + .0015, .072, .2560, rows, .0052, k=10)
    p.finish("hood", "air hood"); plate.finish("plate with holes", "perforated plate", EVERY); return rows


COOL = [(.1505, 1), (.1630, 0), (.1755, 1), (.1880, 0)]      # rows of holes behind the front plate; 0: a hole lies in the saw cut


def front():
    """The front plate: a coated hot plate, and behind it on spacers a thin sheet whose holes throw the air at its back."""
    p = Body(); a, b = HOLE, WALL + .0015
    revolve(p, [(-COAT, a + .0010), (-.0018, a + .0002), (-.0006, a + .0006), (0, a + .0020), (0, WALL), (-COAT, WALL)], closed=True, cut="ceramic", mat="scorched")
    revolve(p, [(-.0085, a + .0008), (-.0080, a), (-COAT, a), (-COAT, b), (-.0085, b)], closed=True, cut="sawn", mat="nickel")
    thin, x0, x1, edge = Body(), -.0205, -.0185, WALL + COAT - .0002
    sieve(thin, p, x0, x1, RING + .0006, edge, [(r, [0, 5, 10, 15] if s == 0 else [2.5, 7.5, 12.5]) for r, s in COOL], .0021)
    bent = [(x1, edge), (-.0290, edge), (-.0290, edge - .002), (x0, edge - .002)]; revolve(thin, bent, (0, 15), 3, closed=True, mat="steel")
    for up in (1, -1): saw(p, [np.array(bent) * [1, up]])
    p.finish("front plate", "front plate"); thin.finish("sheet with holes", "impingement sheet", EVERY)
    p = Body(); f = along(polar(0, radians(7.5), .1693), (1, 0, 0))
    revolve(p, [(x1, .0030), (-.0085, .0030)], (0, 360), 12, f, mat="steel"); nut(p, polar(x0, radians(7.5), .1693), (-1, 0, 0), .0038, .0036, mat="steel", tint=0.)
    p.finish("spacers", "spacer", EVERY[::2])


def chamber():
    """The hot wall with its coat inside and ribs outside."""
    p = Body(); neck, eye = BORE + .0035, .0105; low = [(SPARK, .0085, 0), (EYE, eye, TILT)]; seam = .30
    def rest(d): return [(seam, WALL + d)] + offset(d, seam)[1:]
    cylinder(p, 0, seam, WALL, [(DAMPER, neck, 0)], low, -1, mat="scorched"); revolve(p, rest(0)[::-1], mat="scorched")
    cylinder(p, -.026, seam, WALL + METAL, [(DAMPER, neck, 0)], low, 1, mat="nickel"); revolve(p, rest(METAL), mat="nickel"); rim(p, WALL, WALL + METAL, [], low[:1], mat="nickel")
    end, last = offset(METAL)[-1], offset(0)[-1]; e = unit(np.array(end) - last); s = arr(e[1], -e[0])      # a rim at the outlet, for the seal to the turbine
    lip_ = [np.array(end) - s * .010, np.array(end) - s * .010 + e * .005, np.array(end) + e * .005, np.array(end)]
    revolve(p, lip_, mat="nickel"); revolve(p, [end, last], mat="nickel"); revolve(p, [(-COAT, WALL + COAT), (-.026, WALL + COAT), (-.026, WALL + METAL)], mat="nickel")
    for up, holes in ((1, [(DAMPER, neck, 0)]), (-1, low)):
        for d0, d1, x0, mat in ((0, COAT, 0, "ceramic"), (COAT, METAL, -.026, "sawn")):
            for (a, b), (c, d) in zip(between(holes, d0, x0, END), between(holes, d1, x0, END)): saw(p, [np.array(offset(d0, a, b) + ([*map(tuple, lip_[2:0:-1]), tuple(lip_[0])] if b == END and mat == "sawn" else []) + offset(d1, c, d)[::-1]) * [1, up]], mat)
    rib = lambda x, sweep, part: revolve(part, on_wall(x), sweep, 4, mat="nickel")
    a, b = Body(), Body()                                    # two sectors deep from the saw cut: farther back nobody sees them
    for x in .022 + .0145 * np.arange(53):
        near = .036 < x < .206; rib(x, (0, 15), b if near else a)
        for up, sweep, free in ((1, (0, 15), abs(x - DAMPER) > .036), (-1, (165, 180), abs(x - SPARK) > .022 and abs(x - EYE) > .030)):
            if near and free: rib(x, sweep, p)               # beside the openings some ribs are missing
            if free or not near: saw(p, [np.array(on_wall(x)) * [1, up]])
    p.finish("chamber wall", "hot wall"); a.finish("ribs", "cooling ribs", [15, 0, 150, 165]); b.finish("ribs beside", "cooling ribs", [15, 150])


def on_wall(x, wide=.0032):
    """Section of a rib at x: a low bar on the cold side of the wall."""
    a, b = (offset(d) for d in (METAL - .0004, RIB)); at = lambda line, x: (x, float(np.interp(x, *np.array(line).T)))
    return [at(a, x - wide / 2 - .0004), at(b, x - wide / 2), at(b, x + wide / 2), at(a, x + wide / 2 + .0004)]


def jacket():
    """The sheet around the wall. The cooling air enters at its flared end and runs in the gap towards the hood, against the gas."""
    p = Body(); seam, stop = .30, .775; neck, eye = BORE + .0055, .0125; low = [(SPARK, .0100, 0), (EYE, eye, TILT)]
    a, b = (offset(d, seam, stop) for d in (GAP, JACKET)); a[0], b[0] = (seam, WALL + GAP), (seam, WALL + JACKET)
    s = unit(np.subtract(b[-1], b[-2])); e = arr(-s[1], s[0]); c = np.array(b[-1]) + e * .008      # the flare: an eighth of a turn outwards
    curl = lambda r: [tuple(c - e * r * cos(q) + s * r * sin(q)) for q in np.linspace(.0, 1.25, 7)]
    out, inn = curl(.008), curl(.011)
    cylinder(p, -.025, seam, WALL + JACKET, [(DAMPER, neck, 0)], low, 1, mat="steel"); cylinder(p, -.025, seam, WALL + GAP, [(DAMPER, neck, 0)], low, -1, mat="steel"); rim(p, WALL + GAP, WALL + JACKET, [(DAMPER, neck, 0)], low, mat="steel")
    revolve(p, b[:-1] + out + inn[::-1] + a[:-1][::-1], mat="steel")
    for up, holes in ((1, [(DAMPER, neck, 0)]), (-1, low)):
        *some, last = zip(between(holes, GAP, -.025, seam), between(holes, JACKET, -.025, seam))
        for i, o in some: saw(p, [np.array([(i[0], WALL + GAP), (i[1], WALL + GAP), (o[1], WALL + JACKET), (o[0], WALL + JACKET)]) * [1, up]])
        saw(p, [np.array([(last[1][0], WALL + JACKET), *b, *out[1:], *inn[::-1], *a[:-1][::-1], (last[0][0], WALL + GAP)]) * [1, up]])
    revolve(p, [(-.0250, WALL + JACKET), (-.0250, .2385), (-.0242, .2395), (-.0200, .2395), (-.0190, .2385), (-.0190, WALL + JACKET)], closed=True, cut="sawn", mat="steel")
    for x in (.245, .400, .545):                             # hoops
        revolve(p, [(x - .006, WALL + JACKET - .0002), (x - .005, WALL + JACKET + .0045), (x + .005, WALL + JACKET + .0045), (x + .006, WALL + JACKET - .0002)], closed=True, cut="sawn", mat="steel")
    p.finish("jacket", "cooling jacket")
    p = Body(); b = radians(7.5)                             # nuts of the flanges, pins between wall and jacket
    for x, r, way in ((-.0310, .2310, -1), (-.0190, .2310, 1), (SIEVE - .0070, .2475, -1), (SIEVE + .0075, .2505, 1)): nut(p, polar(x, b, r), (way, 0, 0), .0042, .0044)
    for x in (.2015, .3175, .4770):
        revolve(p, [(WALL + METAL, .0026), (WALL + GAP + .001, .0026)], (0, 360), 8, along((x, 0, 0), polar(0, b, 1)), mat="dark"); nut(p, polar(x, b, WALL + JACKET), polar(0, b, 1), .0042, .0042)
    p.finish("nuts", "bolts", EVERY)


# Damper, igniter, flame monitor -------------------------------------------------------------------

def damper():
    """A bottle that rings at one pitch: neck of 40 mm bore and 100 mm length, about 3 litres behind it. Fine holes in its back let in air,
    which keeps the hot gas out."""
    p = Body(); low = WALL + .100; R, H = .085, .132; f = ((DAMPER, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0)); n = BORE + .0035
    line = [(WALL - .0008, BORE), *arc((low - .004, BORE + .004), .004, -90, 0, 5), (low, R - .008), *arc((low + .008, R - .008), .008, 180, 90, 5), (low + H, R),
            (low + H, .1015), (low + H - .001, .1025), (low + H - .006, .1025), (low + H - .007, .1015), (low + H - .007, R + .0065), (low + H - .010, R + .0035), *arc((low + .0075, R - .0085), .012, 90, 180, 6), (low - .0045, n + .007), (low - .010, n + .002), (low - .016, n), (WALL - .0008, n)]
    revolve(p, line, (0, 180), 40, f, closed=True, cut="sawn", mat="steel")
    # cover plate with the purge holes
    t = np.linspace(0, pi, 41); edge = .1025; notch = lambda x: [(x - .0028 * cos(q), .0028 * sin(q)) for q in np.linspace(0, pi, 6)]
    ring = np.array([(-edge, 0), *[q for x in (-.050, 0, .050) for q in notch(x)], *[(edge * cos(q), edge * sin(q)) for q in t[:-1]]]); holes = [circle(.050 * cos(q), .050 * sin(q), .0028, 10) for q in (pi / 3, 2 * pi / 3)]
    on = lambda z: lambda x, y: np.stack([DAMPER + x, y, 0 * x + z], -1); z0, z1 = low + H + .0004, low + H + .0065; P, T = triangulate([ring, *holes])
    straight = lambda a, b: abs(a[1]) + abs(b[1]) < 1e-9
    for z, way in ((z0, -1), (z1, 1)): p.add(on(z)(*P.T), T, toward=(0, 0, way), mat="steel")
    band(p, ring, on(z0), on(z1), False, straight, mat="steel"); band(p, ring, on(z0), on(z1), False, lambda a, b: not straight(a, b), mat="sawn")
    for h in holes: band(p, h, on(z0), on(z1), True, smooth=60, mat="steel")
    for i in range(6):
        a = pi * (i + .5) / 6; at = lambda z: (DAMPER + .0945 * cos(a), .0945 * sin(a), z); nut(p, at(z1), (0, 0, 1), .0046, .0050); nut(p, at(low + H - .007), (0, 0, -1), .0046, .0050)
    r, first = WALL + JACKET, len(p.v); revolve(p, [(r + .0004, n + .0008), (r + .0004, .0385), (r + .0014, .0395), (r + .0050, .0395), (r + .0060, .0385), (r + .0060, n + .0050), (r + .0100, n + .0008)], (0, 180), 28, f, closed=True, cut="sawn", mat="steel")      # collar: the neck can slide in it
    for a in (pi / 4, 3 * pi / 4): nut(p, (DAMPER + .0335 * cos(a), .0335 * sin(a), r + .0060), (0, 0, 1), .0034, .0036)
    drape(p, first)
    p.finish("damper", "damper")


def small_things():
    """At the lower side: the spark that lights the flame, and the eye that watches it."""
    p = Body(); f = ((SPARK, 0, 0), (0, 0, -1), (1, 0, 0), (0, 1, 0)); r = WALL + JACKET
    revolve(p, [(WALL + .001, .0040), (WALL + .001, .0068), (WALL + .002, .0078), (r + .0080, .0078), (r + .0095, .0095), (r + .034, .0095), (r + .0355, .008), (r + .0355, .0045)], (0, 360), 22, f, mat="steel")
    t = np.arange(6) * pi / 3; loft(p, [np.stack([SPARK + q * np.cos(t), q * np.sin(t), 0 * t - z], -1) for q, z in ((.0118, r + .014), (.0135, r + .0155), (.0135, r + .0225), (.0118, r + .024))], smooth=20, mat="steel", tint=0.)
    revolve(p, [(WALL - .0030, 0), (WALL - .0030, .0020), (WALL + .004, .0040)], (0, 360), 12, f, mat="ceramic"); revolve(p, [(WALL - .0075, 0), (WALL - .0075, .0010), (WALL - .002, .0010)], (0, 360), 8, f, mat="steel")
    revolve(p, [(r + .0355, .0062), (r + .050, .0052), (r + .0512, .0044)], (0, 360), 14, f, mat="ceramic"); revolve(p, [(r + .0512, .0032), (r + .061, .0032), (r + .062, .0024), (r + .062, 0)], (0, 360), 12, f, mat="steel")
    pipe(p, [(SPARK + .0062, 0, -WALL - .001), (SPARK + .0062, 0, -WALL + .0070), (SPARK + .0055, 0, -WALL + .0090), (SPARK - .0010, 0, -WALL + .0100)], .0010, 6, mat="steel")
    first = len(p.v); revolve(p, [(r + .0004, .0078), (r + .0004, .0170), (r + .0014, .0180), (r + .0050, .0180), (r + .0060, .0170), (r + .0060, .0078)], (0, 360), 28, f, mat="steel")
    for s in (1, -1): nut(p, (SPARK, s * .0138, -r - .0060), (0, 0, -1), .0024, .0024)
    drape(p, first)
    p.finish("igniter", "igniter")

    p = Body(); e = arr(sin(TILT), 0, -cos(TILT)); u = arr(cos(TILT), 0, sin(TILT)); o = arr(EYE, 0, -WALL); bore, wide, long = .0080, .0105, .064
    t = np.linspace(0, pi, 15); start = lambda r: -r * np.cos(t) * tan(TILT) * -1            # the inner end follows the wall
    at = lambda r, s: o + np.outer(s, e) + r * (np.outer(np.cos(t), u) + np.outer(np.sin(t), (0, 1, 0))); n = np.outer(np.cos(t), u) + np.outer(np.sin(t), (0, 1, 0)); k = len(t); quads = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]
    for r, way in ((bore, -1), (wide, 1)): p.add(np.concatenate([at(r, start(r)), at(r, 0 * t + long)]), quads, way * np.concatenate([n, n]), mat="steel")
    p.add(np.concatenate([at(bore, start(bore)), at(wide, start(wide))]), quads, toward=(0, 0, 1), mat="steel")
    for i in (0, -1): saw(p, [np.array([at(r, s)[i][[0, 2]] for r, s in ((bore, start(bore)), (wide, start(wide)), (wide, 0 * t + long), (bore, 0 * t + long))])])
    f = (o, e, u, (0, 1, 0)); glass = .040
    revolve(p, [(glass, 0), (glass, bore), (glass + .004, bore), (glass + .004, 0)], (0, 180), 14, f, closed=True, cut="glass", mat="glass")
    revolve(p, [(long, bore), (long - .006, wide), (long - .006, .0185), (long - .005, .0195), (long - .001, .0195), (long, .0185)], (0, 180), 20, f, closed=True, cut="sawn", mat="steel")
    revolve(p, [(long, 0), (long, .0185), (long + .001, .0195), (long + .005, .0195), (long + .006, .0185), (long + .006, .0155), (long + .036, .0155), (long + .038, .0140), (long + .038, .0055), (long + .050, .0050), (long + .050, 0)], (0, 360), 24, f, mat="dark")
    r, first = WALL + JACKET, len(p.v); revolve(p, [(r + .0004, wide + .0006), (r + .0004, .0155), (r + .0014, .0165), (r + .0035, .0165), (r + .0045, .0155), (r + .0045, wide + .0006)], (0, 180), 24, ((0, 0, 0), (0, 0, -1), (1, 0, 0), (0, 1, 0)), closed=True, cut="sawn", mat="steel")
    nut(p, (0, .0137, -r - .0045), (0, 0, -1), .0022, .0022); drape(p, first, TILT)
    p.finish("flame monitor", "flame monitor")


# Flame and flow -----------------------------------------------------------------------------------

OUTER = [(.006, 0), (.0095, .020), (.022, .042), (.050, .066), (.100, .094), (.180, .126), (.260, .149), (.300, .157)]
INNER = [(.016, 0), (.0195, .017), (.032, .036), (.061, .058), (.112, .083), (.194, .111), (.268, .130), (.300, .136)]


def burn(line, u, b):
    """A point of the flame: u along the line (0 the closed front, 1 the open end), b around. The turbulence wrinkles it, more and more on the way."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); x, r = (np.interp(u * d[-1], d, np.array(line)[:, i]) for i in (0, 1))
    w = u * (.0062 * np.sin(6 * b - 46 * x) + .0042 * np.sin(11 * b + 71 * x + 1) + .0030 * np.sin(4 * b + 130 * x)); return x + .4 * w, r + w


def flame():
    p, cut = Body(), Body(); us, bs = np.linspace(0, 1, 45), np.linspace(0, pi, 33); n = len(bs); edge = {}
    for line, way in ((smooth(OUTER), 1), (smooth(INNER), -1)):
        v = np.array([[x, max(r, 0) * sin(b) + .001, max(r, 0) * cos(b)] for u in us for b in bs for x, r in [burn(line, u, b)]]); edge[way] = v.reshape(len(us), n, 3)
        faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(us) - 1) for i in range(n - 1)]; mid = np.array([v[list(f)].mean(0) for f in faces])
        p.add(v, faces, toward=way * (mid * [0, 1, 1] - [.01, 0, 0]), smooth=80, mat="flame")
    p.add(np.concatenate([edge[1][-1], edge[-1][-1]]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], toward=(1, 0, 0), mat="flame")
    band_ = [edge[1][:, 0], edge[-1][:, 0], edge[1][:, -1], edge[-1][:, -1]]
    outline = np.concatenate([band_[0][::-1], band_[2][1:], band_[3][::-1], band_[1][1:]]); P, T = triangulate([outline[:, [0, 2]]])
    cut.add(np.stack([P[:, 0], 0 * P[:, 0] + .001, P[:, 1]], -1), T, toward=(0, -1, 0), mat="flame")
    p.finish("flame1 cone", "flame"); cut.finish("flame1 cut", "flame")


def smooth(points, n=40):
    """The same line without corners, ends kept."""
    p = path([(x, r, 0) for x, r in points], n); return p[:, :2]


def stream(name, flow, points, n=60, **more):
    current(name, flow, SCALE * path(points, n), part=SET, of=SET, **more)


def flows(rows):
    # Combustion air: through the plate, along the half cones, in through a slot, round and round, out of the mouth and along the flame
    for s in (1, -1):                                        # 1: the upper slot, which the visitor sees; the lower one is the same, half a turn on
        turn = lambda x, y, z: (x, s * y, s * z)
        for i, xin in enumerate((-.225, -.170, -.115, -.065)):
            q, l = size(xin), lip(xin); start = [(xin - .030 - .012 * i, -l - .060, q + .070), (xin - .012, -l - .030, q + .018), (xin - .006, -l - .012, q + .002), (xin, -l + .004, q + .0005), (xin + .003, 0, q + .001)]
            if s > 0: before = [(-.400, -l - .075, q + .105), (SIEVE, -l - .075, q + .105), (-.290, -l - .072, q + .100)]
            else:
                r, angles = rows[4 + i % 3 + 1 if i < 3 else 3]; b = radians(180 - 15 * (i % 2 + 1) + angles[0 if angles[0] else 1]); hole = (r * sin(b), r * cos(b)); before = [(x, -hole[0], -hole[1]) for x in (-.400, SIEVE - .02, SIEVE + .02, -.290)]
            spin, b0 = [], 0; steps = 14; turns = (4.4, 3.9, 3.2, 2.4)[i]
            for j in range(1, steps + 1):
                k = j / steps; x = xin + .003 - xin * k ** 1.15; b = turns * k
                r = min(size(x) - .010, .9 * size(x)) * (1 - .05 * i) - .010 * min(1, 3 * k); r += (q - r) * max(0, 1 - 3 * k) ** 2; spin.append((x, r * sin(b), r * cos(b)))
            for x, r, more in ((.035, .104, .35), (.075, .118, .8), (.130, .137, 1.3), (.200, .159, 1.8), (.290, .176, 2.35), (.360, .180, 2.7)): b = turns + more; spin.append((x, r * sin(b), r * cos(b)))
            stream(f"air {'over' if s > 0 else 'under'} {i}", "air", [turn(*p) for p in before + start + spin], 64, degrees=575)
    # Fuel gas: pipe, ring chamber, along each slot, out of three of the holes
    r = GAS_IN; tube = lambda s, x: (x, -s * lip(x), s * (SHIFT + size(x) + .0055)); mid = CONE - .030
    for s in (1, -1):
        a1 = atan2(-lip(CONE), SHIFT + TIP + .0055) + (0 if s > 0 else pi); ways = [(mid, r * sin(b), r * cos(b)) for b in np.linspace(0, a1, 2 if s > 0 else 9)]
        stream(f"gas {'over' if s > 0 else 'under'}", "fuel", [(-.460, 0, r), (-.36, 0, r), (mid - .01, 0, r), *ways, tube(s, CONE - .012), tube(s, CONE), tube(s, -.15), tube(s, COLLAR - .012)], 60)
        for i, x in enumerate(np.linspace(CONE + .016, COLLAR - .018, 25)[[3, 11, 19]]):
            y, z = -lip(x), SHIFT + size(x) + .0055; jet = [(x, y - .0052, z - .0050), (x + .001, y - .0045, z - .0125), (x + .004, y + .010, z - .0185), (x + .012, .002, size(x) - .001)]
            for j in range(1, 7): b = .45 * j; q = x + .012 + .014 * j; c = size(q) * .80; jet.append((q, c * sin(b), c * cos(b)))
            stream(f"jet {'over' if s > 0 else 'under'} {i}", "fuel", [(a, s * b, s * c) for a, b, c in jet if a < -.004], 30)
    # Hot gas that comes back along the axis to the mouth and lights the fresh mixture
    for i, b in enumerate((.5, 2.1, 3.7, 5.3)):
        loop = [(.255, b, .092), (.262, b + .15, .060), (.235, b + .3, .030), (.17, b + .6, .017), (.09, b + 1.0, .012), (.047, b + 1.3, .013), (.042, b + 1.6, .023), (.062, b + 1.9, .040), (.105, b + 2.3, .062), (.165, b + 2.7, .084), (.215, b + 3.0, .098)]
        stream(f"back {i}", "back", [(x, r * sin(a), r * cos(a)) for x, a, r in loop], 48)
    # Cooling air: along the wall in the gap, around what stands in its way, over the rim of the front plate into the hood
    mid = lambda x: float(np.interp(x, *np.array(offset((RIB + GAP) / 2)).T))
    for name, base, way, stops in (("top", 0, 1, [(DAMPER, .034)]), ("bottom", pi, -1, [(SPARK, .024), (EYE + .012, .028)])):
        aside = lambda x: .012 + sum(w / WALL * np.exp(-((x - c) / (w * .95)) ** 2 * .7) for c, w in stops)
        at = lambda x, r, b=None: polar(x, base + way * (aside(x) if b is None else b), r)
        run = [at(.835, .196, .012), at(.805, .172, .012), at(.785, mid(.785), .012)] + [at(x, mid(x)) for x in np.arange(.75, -.02, -.022)] + [at(-.040, .206, .04), at(-.062, .190, .05), at(-.095, .176, .06), at(-.135, .165, .08)]
        stream(f"wall {name}", "cooling", run, 64, degrees=575)
    for name, s in (("top", 1), ("bottom", -1)):             # through the sheet with holes, against the back of the hot plate, out through the ring gap
        for i, r in enumerate((.1630, .1880)):
            y = .0012; run = [(-.070, y, r + .006), (-.045, y, r + .001), (-.028, y, r), (-.017, y, r), (-.0125, y, r - .001), (-.0130, y, r - .010), (-.0130, y, HOLE + .004), (-.0110, y, HOLE - .0022), (-.004, y, HOLE - .0022), (.006, y, HOLE - .0022), (.016, y, HOLE + .004), (.022, y, HOLE + .016)]
            stream(f"plate {name} {i}", "cooling", [(a, b, s * c) for a, b, c in run], 40, degrees=575)
    y = .0012; high = WALL + .232; stream("purge", "cooling", [(DAMPER + .050, y, high + .012), (DAMPER + .050, y, high + .004), (DAMPER + .050, y, high - .02), (DAMPER + .046, y, high - .050), (DAMPER + .030, y, high - .085)], 24, degrees=575)
    # The gas in the neck swings to and fro
    x, y = DAMPER, .004; stream("neck", "damper", [(x - .009, y, .165), (x - .009, y, .20), (x - .009, y, .29), (x - .009, y, .325), (x, y, .335), (x + .009, y, .325), (x + .009, y, .29), (x + .009, y, .20), (x + .009, y, .165)], 40)


def build():
    shell(1); shell(-1); head(); lance()
    rows = hood(); front(); chamber(); jacket(); damper(); small_things(); flame(); flows(rows)
    for m in bpy.data.materials: m.use_backface_culling = True      # every sheet has two sides here: the browser need not draw the far ones


def shade(distance=.3, samples=64):
    """Soft contact shadows in the points, as in exhibits.py, but with repeated parts in place. Sawn faces stay clean."""
    sc = bpy.context.scene; sc.render.engine, sc.cycles.samples, sc.render.bake.target = "CYCLES", samples, "VERTEX_COLORS"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = distance; mine = [o for o in bpy.data.objects if o.type == "MESH" and not o.get("copy")]
    for o in bpy.data.objects:
        o.select_set(False)
        if o.get("kind") == "flame": o.hide_render = True
        if "lid" in o: o.location = [3 * v for v in o["lid"]]
    for o in mine:
        o.data.color_attributes.active_color = o.data.color_attributes.new("ao", "BYTE_COLOR", "POINT")
        if o["kind"] != "flame": o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="AO")
    for o in mine:
        o.hide_render, o.location = False, (0, 0, 0); n = len(o.data.vertices); light, tint = np.ones(4 * n, np.float32), np.empty(3 * n, np.float32)
        colours = o.data.color_attributes["ao"].data; o.data.attributes["tint"].data.foreach_get("vector", tint)
        if o["kind"] != "flame": colours.foreach_get("color", light)
        light = light.reshape(-1, 4); clean = [i for f in o.data.polygons if o.data.materials[f.material_index].name == "sawn" for i in f.vertices]; light[clean] = 1
        light[:, :3] = (1 - .85 * (1 - light[:, :1])) * tint.reshape(-1, 3); colours.foreach_set("color", light.ravel()); o.data.attributes.remove(o.data.attributes["tint"])


if __name__ == "__main__":
    clear(); build(); shade(); export(sys.argv[1])
