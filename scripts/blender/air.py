"""The air that never sees a flame: pipes that carry it from the compressor to the turbine, and the lines along which the
page lets air, fuel and gas move.

Three sources, each just strong enough for the place it feeds (the source must have more pressure than the hot gas there):
  compressor exit, 30 bar: first burner, high-pressure vane, and through the rotor the high-pressure blade
  behind stage 9, 17 bar:  second burner and low-pressure vanes 1 and 2 (15 and 9 bar)
  behind stage 6, 8.6 bar: low-pressure vane 3 and the wheel spaces (5 bar)
"""
import housing, kit
from burners import BARREL, CONE, IN2, MAIN1, MAIN2, MIXI, MIXO, MOUTH, OUT1, OUT2, PLATE, PORT1, PORT2, RB, RL, RM, SHIFT, STEP2, THROAT, Part, at, rounded, seated
from kit import *

kit.MATERIALS.setdefault("duct", ("#c9d0d6", .85, .34, {}))
RUN = 2.06                                                   # radius at which the pipes run along the engine, outside the fuel rings
WIDE, SLIM = .092, .076                                      # radius of the pipes for stage 9 and for stage 6
PIPES = dict(mid=(137, 223), low=(165, 195))                 # the angles of the two pairs, both under the engine
TEE = 1.02                                                   # here a branch leaves for the second burner
BURNERS = [18 * i + 9 for i in range(20)]           # as the two halves of the web engine hold them


# Pipes --------------------------------------------------------------------------------------------

def flange(p, o, axis, bore, bolts=8, thick=.026):
    """Two flanges bolted face to face around `o`."""
    q, rim = fine(30, .55), bore + .058
    for s in (1, -1):
        d = Vector(axis) * s
        p.turn([(.0012, rim), (thick - .004, rim), (thick, rim - .004), (thick, bore + .014), (thick + .034, bore + .001)] if not kit.WEB else [(.001, rim), (thick, rim), (thick, bore + .012), (thick + .03, bore)], o, d, q, "steel")
        u = Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0)); w = d.cross(u)
        for i in range(bolts):
            a = 2 * pi * (i + .5) / bolts
            p.nut(Vector(o) + d * thick + (u * cos(a) + w * sin(a)) * (bore + .036), d, .0135, .014)


def clamp(p, x, size, foot):
    """A saddle that holds the pipe on two legs; the pipe can slide in it when it grows warm."""
    q = fine(28, .5)
    p.turn([(-.022, size + .002), (-.022, size + .014), (.022, size + .014), (.022, size + .002)], at(x, 0, RUN), (1, 0, 0), q, "steel", closed=True)
    for s in (-1, 1):
        p.box((x - .016, x + .016), (s * (size + .020) - .012, s * (size + .020) + .012), (foot - .02, RUN + .012), "steel")
        p.nut(at(x, s * (size + .020), RUN + .012), (0, 0, 1), .014, .014)
    p.box((x - .05, x + .05), (-size - .06, size + .06), (foot - .03, foot + .016), "steel")


def valve(p, x, size):
    """A control valve in the run: round body, and the drive on its outside."""
    q, o = fine(32, .5), at(x, 0, RUN)
    p.turn([(-.13, size), (-.115, size + .02), (-.07, size + .042), (0, size + .052), (.07, size + .042), (.115, size + .02), (.13, size)], o, (1, 0, 0), q, "paint")
    up = (0, 0, 1)
    p.turn([(size, .050), (size + .070, .050), (size + .072, .068), (size + .090, .068)], o, up, q, "paint")
    p.turn([(size + .09, .018), (size + .165, .018)], o, up, fine(14), "steel")
    p.turn([(size + .150, .02), (size + .152, .088), (size + .172, .100), (size + .180, .100), (size + .200, .086), (size + .212, .03)], o, up, q, "dark")
    for x_ in (-130, 130):
        flange(p, o + Vector((x_ / 1000 * 1.23, 0, 0)), (1, 0, 0), size, 8, .020)


def line_of(x0, foot0, x1, foot1, size, bend=.20):
    """Up from the casing at x0, along the engine, down to the casing at x1."""
    k = 4 if kit.WEB else 9
    return rounded([at(x0, 0, foot0), at(x0, 0, RUN), at(x1, 0, RUN), at(x1, 0, foot1)], bend, k)


def collar(p, x, foot, size):
    """Where a pipe is welded into the casing."""
    p.turn([(-.03, size + .055), (.012, size + .05), (.045, size + .012), (.06, size)], at(x, 0, foot), (0, 0, 1), fine(30, .5), "paint")


def pipes():
    q = fine(30, .5)
    top = lambda x: housing.outer(x) + .165                  # over a bleed belt
    band = lambda x: housing.outer(x) + .05                  # over a cooling belt of the turbine
    b6, b9 = housing.BELTS; v2, v3 = housing.BANDS

    p = Part()
    p.pipe(line_of(b9, top(b9) - .02, v2, band(v2) - .02, WIDE), WIDE, q, "duct")
    p.pipe([at(TEE, 0, RUN - .02), at(TEE, 0, BARREL - .02)], WIDE, q, "duct")
    for x, foot in ((b9, top(b9)), (TEE, BARREL), (v2, band(v2))):
        collar(p, x, foot - .012, WIDE)
        flange(p, at(x, 0, (foot + .13 + RUN - .14) / 2 if x != TEE else 1.80), (0, 0, 1), WIDE)
    p.turn([(-.13, WIDE), (-.10, WIDE + .012), (.10, WIDE + .012), (.13, WIDE)], at(TEE, 0, RUN), (1, 0, 0), q, "duct")     # the tee
    flange(p, at(-.62, 0, RUN), (1, 0, 0), WIDE, 10, .032)   # measuring orifice, with its two thin lines
    for d in (-.05, .05):
        p.pipe([at(-.62 + d, 0, RUN + WIDE), at(-.62 + d, 0, RUN + WIDE + .11)], .008, fine(8), "steel")
    valve(p, .44, WIDE)
    clamp(p, -.02, WIDE, BARREL); clamp(p, 1.72, WIDE, BARREL)
    seat(p, "mid air", PIPES["mid"])

    p = Part()
    p.pipe(line_of(b6, top(b6) - .02, v3, band(v3) - .02, SLIM), SLIM, q, "duct")
    for x, foot in ((b6, top(b6)), (v3, band(v3))):
        collar(p, x, foot - .012, SLIM); flange(p, at(x, 0, (foot + .10 + RUN - .16) / 2), (0, 0, 1), SLIM)
    flange(p, at(-1.45, 0, RUN), (1, 0, 0), SLIM, 10, .030)
    for d in (-.046, .046):
        p.pipe([at(-1.45 + d, 0, RUN + SLIM), at(-1.45 + d, 0, RUN + SLIM + .10)], .008, fine(8), "steel")
    valve(p, 2.10, SLIM)
    clamp(p, .30, SLIM, BARREL); clamp(p, 1.30, SLIM, BARREL)
    seat(p, "low air", PIPES["low"])


def seat(p, name, angles):
    o = p.object(name, "air pipe", 35)
    for part, start, sweep in kit.SHELLS:
        mine = [a for a in angles if 6 < (a - start) % 360 < sweep - 6]
        if mine:
            c = o.copy(); bpy.context.scene.collection.objects.link(c); c.name, c["part"] = f"{name}.{part}", part
            ring(c, len(mine), mine[0]) if len(mine) == 1 else pair(c, mine)
    bpy.data.objects.remove(o)


def pair(o, angles):
    o["ring"] = list(angles)
    for i, a in enumerate(angles):
        c = o if i == 0 else o.copy()
        if i:
            bpy.context.scene.collection.objects.link(c); c["copy"] = 1
        c.matrix_world = Matrix.Rotation(radians(a), 4, "X")


# Lines for the page -------------------------------------------------------------------------------

def smooth(points, n):
    """n + 1 points at equal steps along a soft curve through the given ones (tuples of any length)."""
    v = [Vector(p) for p in points]; v = [v[0] * 2 - v[1]] + v + [v[-1] * 2 - v[-2]]; fine_ = []
    for a, b, c, d in zip(v, v[1:], v[2:], v[3:]):
        fine_ += [(b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t ** 2 + (b * 3 - a - c * 3 + d) * t ** 3) / 2 for t in [i / 24 for i in range(24)]]
    fine_.append(v[-2]); far = [0]
    for a, b in zip(fine_, fine_[1:]):
        far.append(far[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n + 1):
        goal = far[-1] * i / n
        while j < len(far) - 2 and far[j + 1] < goal:
            j += 1
        out.append(fine_[j].lerp(fine_[j + 1], (goal - far[j]) / ((far[j + 1] - far[j]) or 1)))
    return out


def turning(name, flow, points, n=36, **more):
    """points: (x, angle, radius); the angle is measured as arc length at radius 1 while smoothing."""
    current(name, flow, [polar3(x, a, r) for x, a, r in smooth([(x, radians(a), r) for x, a, r in points], n)], **more)


def polar3(x, a, r):
    return x, -r * sin(a), r * cos(a)


def cooling():
    """Where the cooling air goes, and how warm it sets out (°C)."""
    b6, b9 = housing.BELTS; v2, v3 = housing.BANDS; all_round = [45 * i + 20 for i in range(8)]
    # compressor exit: over the hood into the pressure vessel, then inwards through the high-pressure vane
    turning("air exit vane", "cooling", [(-.80, -6, .85), (-.62, -4, .95), (-.42, -2, 1.30), (.0, 0, 1.40), (.34, 1, 1.36), (.50, 1, 1.12), (.515, 1, .94), (.52, 1, .72)], 44, ring=all_round, degrees=575, part="still")
    turning("air exit film", "cooling", [(.50, 1, .84), (.55, 3, .845), (.62, 9, .84), (.72, 16, .84)], 14, ring=all_round, degrees=640, part="still")
    # and along the shaft, through the first disc, up into the high-pressure blade
    turning("air exit blade", "cooling", [(-.72, 0, .76), (-.50, 0, .60), (-.10, 0, .54), (.36, 0, .52), (.58, 0, .50), (.68, 0, .56), (.70, 0, .70), (.705, 0, .93)], 40, ring=[60 * i for i in range(6)], degrees=575, part="rotor")
    # stage 9: round the belt, down the pipe, into the second burner and the first two low-pressure vanes
    for side, a in (("near", PIPES["mid"][0]), ("far", PIPES["mid"][1])):
        s = 1 if side == "near" else -1; way = lambda d: a - s * d
        belt, room = housing.outer(b9) + .05, 1.42
        up = [(b9, way(62), .96), (b9, way(58), belt - .02), (b9, way(30), belt), (b9, way(3), belt), (b9, a, belt + .16), (b9, a, RUN - .1), (b9 + .12, a, RUN), (.2, a, RUN)]
        turning(f"air 9 {side} burner", "cooling", up + [(TEE - .10, a, RUN), (TEE, a, RUN - .12), (TEE, a, 1.62), (TEE + .06, way(4), room), (1.40, way(30), room), (1.80, way(48), 1.36), (2.02, way(52), 1.22), (2.20, way(54), 1.10), (2.21, way(54), .72)], 90, degrees=435, part="still")
        turning(f"air 9 {side} vane", "cooling", up + [(v2 - .14, a, RUN), (v2, a, RUN - .12), (v2, a, housing.outer(v2) + .02), (v2, way(6), housing.outer(v2) - .06), (v2, way(46), housing.outer(v2) - .06), (v2, way(48), 1.10), (v2, way(48), .72)], 90, degrees=435, part="still")
    for i in range(3):                                       # along the wall of the second burner, on its way forwards
        turning(f"air wall {i}", "cooling", [(2.03, 0, OUT2(2.03) + .07), (1.80, 1, OUT2(1.80) + .034), (1.56, 2, OUT2(1.56) + .034), (1.47, 2, 1.12), (1.36, 2, MIXO(1.36) + .034), (1.12, 2, MIXO(1.12) + .034)], 30, ring=[36 * k + 12 * i for k in range(10)], degrees=460, part="still") if i == 0 else None
    # stage 6: thinner pipes to the third low-pressure vane, then through its foot into the wheel space
    for side, a in (("near", PIPES["low"][0]), ("far", PIPES["low"][1])):
        s = 1 if side == "near" else -1; way = lambda d: a - s * d
        belt, high = housing.outer(b6) + .05, housing.outer(v3)
        turning(f"air 6 {side}", "cooling", [(b6, way(80), 1.10), (b6, way(76), belt - .02), (b6, way(40), belt), (b6, way(3), belt), (b6, a, belt + .16), (b6, a, RUN - .1), (b6 + .12, a, RUN), (0, a, RUN), (v3 - .14, a, RUN), (v3, a, RUN - .12), (v3, a, high + .02), (v3, way(5), high - .06), (v3, way(66), high - .06), (v3, way(68), 1.24), (v3, way(68), .66)], 90, degrees=295, part="still")


def burner_lines():
    """What happens inside the burners, once for every burner."""
    x0, x1 = CONE; slope = (MOUTH - THROAT) / (x1 - x0); size = lambda x: THROAT + slope * (min(x, x1) - x0)
    here = lambda x, a, r: at(x, r * cos(a), RB + r * sin(a))      # about the burner's own axis; the air turns from `sideways` to `up`
    near = [0]
    for turn in (0, pi):
        for i, xin in enumerate((-.585, -.515, -.445, -.395)):       # in through the slot, round and round, out of the mouth
            pts = [(xin - .02, turn - .75, size(xin) + .085), (xin - .005, turn - .35, size(xin) + .035), (xin, turn - .02, size(xin) + .002)]
            for j in range(1, 7):
                x = xin + (PLATE - xin) * j / 6; pts.append((x, turn + 1.25 * j * (.55 + .1 * i), size(x) * (.80 - .06 * i + .02 * j)))
            a = pts[-1][1]
            pts += [(PLATE + .06, a + 1.0, .108), (PLATE + .13, a + 1.8, .118), (PLATE + .22, a + 2.4, .108), (PLATE + .36, a + 2.8, .085)]
            current(f"swirl {turn > 0:d}{i}", "swirl", [here(*p) for p in smooth(pts, 34)], ring=BURNERS, part="still", degrees=575)
    for i in range(4):                                       # the hot gas that flows back along the axis and lights the fresh mixture
        a = pi / 2 * i + .4
        pts = [(PLATE + .20, a, .060), (PLATE + .175, a + .3, .026), (PLATE + .10, a + .6, .012), (PLATE + .03, a + .8, .014), (PLATE + .008, a + 1.1, .034), (PLATE + .04, a + 1.8, .062), (PLATE + .10, a + 2.4, .072)]
        current(f"back {i}", "back", [here(*p) for p in smooth(pts, 24)], ring=BURNERS, part="still")
    lip = lambda x: .030 * (.45 + .55 * (x - x0) / (x1 - x0))
    for s in (1, -1):                                        # gas: ring pipe, feed line, then the thin pipe beside each slot
        slot = lambda x: at(x, s * (SHIFT + size(x) + .0085), RB + s * (-lip(x) + .007))
        pts = [at(MAIN1, 0, RM), at(PORT1 + .06, 0, RM), at(PORT1, 0, RM - .06), at(PORT1, 0, 1.42), at(PORT1 - .06, 0, 1.33), at(-.62, 0, 1.13), at(-.659, 0, 1.06), at(-.650, 0, RB + .03), slot(x0 - .01), slot(-.52), slot(x1 - .04)]
        current(f"gas 1 {s}", "fuel 1", smooth(pts, 40), ring=BURNERS, part="still")
        for i, x in enumerate((-.56, -.49, -.42)):           # out of the fine holes into the entering air
            a0 = 0 if s > 0 else pi
            jet = [(x, a0 - .10, size(x) + .010), (x + .008, a0 + .12, size(x) * .93), (x + .04, a0 + .8, size(x) * .86), (x + .09, a0 + 1.6, size(x + .07) * .84), (min(x + .15, PLATE), a0 + 2.4, size(x + .12) * .82)]
            current(f"jet 1 {s}{i}", "fuel 1", [here(*p) for p in smooth(jet, 14)], ring=BURNERS, part="still")
    for i, x in enumerate((MAIN1, MAIN2)):                   # round the ring from the supply below
        for s in (1, -1):
            current(f"main {i + 1} {s}", f"fuel {i + 1}", [polar3(x, radians(151 + s * 180 * j / 40), RM) for j in range(41)], part="still")
        current(f"supply {i + 1}", f"fuel {i + 1}", [polar3(x, radians(151), RM + .30 - .30 * j / 6) for j in range(7)], part="still")
    stem = [at(MAIN2, 0, RM), at(PORT2 + .08, 0, RM), at(PORT2 + .012, 0, RM - .07), at(PORT2 + .012, 0, 1.3), at(PORT2 + .012, 0, RL + .06), at(PORT2 + .04, 0, RL + .008), at(PORT2 + .11, 0, RL)]
    current("gas 2", "fuel 2", smooth(stem, 30), ring=BURNERS, part="still")
    for i in range(6):                                       # the jets bend with the hot gas and are rolled up by the vortices
        a = 2 * pi * i / 6 + .5; j = lambda x, r, d=0.: at(x, r * cos(a + d), RL + r * sin(a + d))
        current(f"jet 2 {i}", "fuel 2", smooth([j(PORT2 + .112, .018), j(PORT2 + .122, .042), j(PORT2 + .150, .062, .2), j(PORT2 + .20, .072, .6), j(STEP2 + .03, .078, 1.1)], 18), ring=BURNERS, part="still")
    for i, (mid, face, away) in enumerate(((-4.5, MIXO, -1), (4.5, MIXO, -1), (-4.5, MIXI, 1), (4.5, MIXI, 1))):
        for s in (1, -1):                                    # behind each wedge two vortices, turning against each other: up in the middle, down outside
            pts, begin = [], 1.10 if away < 0 else 1.13
            for j in range(25):
                x = begin + (STEP2 - .01 - begin) * j / 24; k = min(1, j / 9); w = s * away * (-.4 + 9.5 * j / 24) + (0 if s > 0 else pi)
                r = .044 * k + .006; up = away * .070 * (.35 + .65 * k)
                pts.append(polar3(x, radians(mid) + (s * .036 + r * cos(w)) / face(max(x, 1.13)), face(max(x, 1.13)) + up + r * sin(w)))
            current(f"vortex {i}{s}", "vortex", pts, ring=BURNERS, part="still")


def build():
    pipes()
    if kit.WEB:
        cooling(); burner_lines()
