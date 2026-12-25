"""The first compressor wheel as an exhibit: 26 thin, wide, twisted blades on their disc, for the page's view "Flutter".

A wheel of a size that is usual for large machines on land (hub 0.565 m, tip 1.13 m, blades 0.565 m high): not taken from a product. The
page lets the airfoils sway, each a little later than its neighbour; "sway" gives the radii between which it does so. Units: 2 to a metre.
The x axis is the axis of the wheel, the air flows to +x, at the top the wheel turns towards the visitor.

    python exhibit_flutter.py OUT.glb
"""
import numpy as np

from kit import *
from exhibits import Foil, Part, UP, aerofoil, finer, lines, loft, mirrored, rounded, shaft, slab, through, wall
from exhibit_burner import nut, revolve, shade

SET, N, HUB, HIGH = "flutter", 26, 1.13, 1.13
PITCH, X0, X1 = 2 * pi / N, -.300, .300                      # one blade's share of the wheel; front and rear face of the rim
lean = lambda x: .087 * x                                    # the slots run slightly askew, like the foot of the blade
FLOOR, LOW = HUB - .046, .815                                # underside of the platforms, bottom of the slots
NECK, WAIST, FLANK = .048, .040, .086                        # half widths of the dovetail


def foil():
    """Root, middle, tip: turned out of the axis by 5, 36 and 54 degrees; turning the air by 60, 28 and 9; 10, 5.5 and 3 per cent thick."""
    return Foil(HIGH, HUB, through(.50, .54, .60), through(-35, -50, -58.5), through(25, -22, -49.5), through(-5, -36, -54),
                through(.10, .055, .03), through(.45, .53, .60), through(.024, .010, .006), through(.014, .010, .009), wedge=.08)


def lift(part, by):
    """From the blade's own middle to its place on the wheel."""
    part.v = [v + np.array([0, 0, by]) for v in part.v]


def blade():
    f = foil(); z = -HIGH / 2; up = HUB + HIGH / 2; skin, base, root = Part(), Part(), Part()
    foot, top = aerofoil(skin, f, lines(f, .055, .0055, .0055), 17, foot=.026, edge=.005); wall(skin, f.high, top, [])
    half = HUB * PITCH / 2 - .003
    edge = rounded([(X0 + .012, z), (X1 - .012, z), (X1 - .012, z - .030, .008), (X1 - .030, z - .046, .010), (X0 + .030, z - .046, .010), (X0 + .012, z - .030, .008)], 2)
    outline, = slab(base, finer(edge, .10), half, lean, f.radius, (z,), edge=.003, across=5)
    wall(base, f.low, outline, [foot], points=np.stack(np.meshgrid(np.linspace(X0, X1, 9), np.linspace(-.12, .12, 7)), -1).reshape(-1, 2))
    q = lambda r: r - up
    tail = [(NECK + .012, q(FLOOR) + .002), (WAIST, q(FLOOR) - .034, .02), (WAIST, q(FLOOR) - .072, .02), (FLANK, q(FLOOR) - .130, .014), (FLANK, q(FLOOR) - .176, .014), (FLANK - .024, q(LOW) + .012, .012)]
    shaft(root, [X0 + .010, X1 - .010], [mirrored(tail, 4)] * 2, lean, edge=.006)
    for p in (skin, base, root): lift(p, up)
    out = [skin.done("airfoil", ["airfoil"], SET, "airfoil", sway=[HUB, HUB + HIGH]), base.done("platform", ["airfoil"], SET, "platform"), root.done("root", ["machined"], SET, "root")]
    # What keeps the root from sliding out of its slot at the front: a small plate, sprung into a groove and held by a screw
    p = Part(); w, a, b = .036, LOW + .006, LOW + .082
    plate = rounded([(-w, a, .014), (w, a, .014), (w, b, .014), (-w, b, .014)], 3); ring_ = lambda x, s: np.stack([np.full(len(plate), x), plate[:, 0] * s + lean(X0), (plate[:, 1] - (a + b) / 2) * s + (a + b) / 2], -1)
    loft(p, [ring_(x, s) for x, s in ((X0 + .004, 1), (X0 - .010, 1), (X0 - .013, .95))], smooth=30); nut(p, (X0 - .012, lean(X0), (a + b) / 2), (-1, 0, 0), .013, .012, mat=1)
    out.append(p.done("lock", ["machined", "dark"], SET, "locking plate"))
    return out


def post():
    """What stands between two slots of the disc, drawn about its own middle line, half a pitch further on."""
    c, s = cos(PITCH / 2), sin(PITCH / 2); play = .0022; p = Part()
    slot = [(NECK + .012 + play, FLOOR + .002), (WAIST + play, FLOOR - .034), (WAIST + play, FLOOR - .072 - play), (FLANK + play, FLOOR - .130 - play), (FLANK + play, FLOOR - .176), (FLANK - .024 + play, LOW)]
    left = [(y * c - r * s, y * s + r * c) for y, r in slot]                    # the slot's right side, seen from the middle of the post: its left side
    top = FLOOR - .005; right = [(-y, r) for y, r in left if r < top - .004]
    y0 = -left[0][0] if left[0][1] < top else right[0][0]
    ring_ = [(y0, top, .006), *[(y, r, .012) for y, r in right[:-1]], (right[-1][0], LOW - .002), (-right[-1][0], LOW - .002), *[(-y, r, .012) for y, r in reversed(right[:-1])], (-y0, top, .006)]
    shaft(p, [X0, X1], [rounded(ring_, 3)] * 2, lean, edge=.0025)
    o = p.done("post", ["disc"], SET, "disc"); return o


def disc():
    p = Part(); every = (0, 360); fr, re = X0, X1
    # Rim, web, thick heart with a bore; in front the hollow shaft to the bearing, at the rear the ring that carries the next disc
    front = [(fr, LOW + .001), (fr, .765), (fr + .012, .745), (fr + .060, .725), (fr + .150, .690), (fr + .165, .660), (fr + .165, .560), (fr + .150, .530), (fr + .060, .505), (fr + .020, .495), (fr + .010, .480), (fr + .010, .415), (fr - .030, .385), (fr - .110, .352), (fr - .230, .340), (fr - .430, .340)]
    end = [(fr - .436, .334), (fr - .436, .246), (fr - .430, .240)]; bore = [(fr - .150, .240), (fr - .100, .215), (re - .060, .215), (re - .040, .230)]
    rear = [(re - .040, .480), (re - .060, .505), (re - .150, .530), (re - .165, .560), (re - .165, .600), (re - .120, .625), (re + .230, .640), (re + .236, .646), (re + .236, .700), (re + .230, .706), (re - .060, .712), (re - .010, .735), (re, .760), (re, LOW + .001)]
    line = [*front, *end, *bore, *rear][::-1]
    revolve(p, [(re, LOW + .001), (fr, LOW + .001)], every, 104, mat=0); revolve(p, line, every, 104, mat=0, crease=35)
    o = p.done("disc", ["disc"], SET, "disc")
    b = Part(); nut(b, (fr + .009, 0, .447), (-1, 0, 0), .022, .022, mat=0); one = b.done("bolts", ["dark"], SET, "bolts"); ring(one, 24, 7.5)
    g = Part(); r = .7000                                    # balance weights in the groove of the web
    nut(g, (fr + .114, 0, .7070), (-1, 0, .30), .016, .020, mat=0); w = g.done("weights", ["machined"], SET, "balance weight"); ring(w, 5, 100, None); w["ring"] = [100, 112, 124, 251, 263]
    for c, a in zip([o_ for o_ in bpy.data.objects if o_.name.startswith(w.name)], (100, 112, 124, 251, 263)): c.matrix_world = Matrix.Rotation(radians(a), 4, "X")
    return o


def build():
    for o in blade(): ring(o, N)
    ring(post(), N, 180 / N); disc()
    for m in bpy.data.materials: m.use_backface_culling = True


if __name__ == "__main__":
    clear(); build(); shade(.45); export(sys.argv[1])
