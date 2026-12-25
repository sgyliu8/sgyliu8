"""Inlet and compressor: bearing cone, struts, variable inlet guide vanes, twelve stages (the first three with variable
vanes), the linkage that turns them, exit guide vanes.

Everything that spins for s < .425, and the standing parts that touch the gas there. All rows follow one rule:
the velocity triangles give the angles, the axial room of the stage gives the chord, the chord gives the thickness.
"""
from math import asin

import kit
from kit import *

ROTOR_COUNT = [29, 33, 37, 41, 47, 47, 53, 53, 61, 61, 69, 69]
VANE_COUNT = [36, 36, 48, 50, 60, 60, 70, 70, 80, 80, 90, 90]       # tens: then platform edges fall on both cuts of the picture (252 degrees apart)
TURNING = 3                                                  # these first rows turn, like the inlet guide vanes; they have no platforms of their own
GROUPS = [[0], [1], [2], [3], [4, 5], [6, 7], [8, 9], [10, 11]]   # in the browser these rows share one mesh
PAIRS = [[3]] + [[i, i + 1] for i in range(4, STAGES, 2)]    # and these fixed vane rows
FLOW = .55                                                   # axial speed / blade speed at mid height
INLET_VANES, SPINDLE = 24, .0455                             # count, and the axis they turn about
# The linkage, one row per ring: how far the vanes turn from open to closed (degrees), and the length of their levers.
SWING = [(44, .165), (27, .130), (20, .125), (13, .120)]
SHAFT_AT, SHAFT_R, CRANK, PULL = 352, 2.05, .27, .27         # the torque shaft: angle, radius, length of its longest crank and of the cylinder's arm
BLEED = (6, 9)                                               # an open slot in front of these rotor rows leads to the bleed belts of the housing
END = .425                                                   # here turbine.py takes over
PLATFORM, SHROUD, LINER = .018, .026, .0298                  # thickness of blade platform, vane shroud, casing liner
GAP = .0022                                                  # half the gap between two platforms
deep = lambda i: .080 - .0014 * i                            # how far the spacer lies below the drum line
line = lambda x: hub(S(x))                                   # the two walls of the gas path against x
wall = lambda x: casing(S(x))


# Small tools --------------------------------------------------------------------------------------

class Solid:
    """Collects closed bodies, given as loops of (x, angle, radius), into one mesh."""
    def __init__(self):
        self.verts, self.faces = [], []

    def loft(self, loops, strips=False):
        """Skin a list of closed loops and cap both ends. `strips` caps an aerofoil from nose to tail."""
        b, k = len(self.verts), len(loops[0])
        for loop in loops:
            self.verts += [(x, -r * sin(q), r * cos(q)) for x, q, r in loop]
        for j in range(len(loops) - 1):
            for i in range(k):
                self.faces.append((b + j * k + i, b + j * k + (i + 1) % k, b + (j + 1) * k + (i + 1) % k, b + (j + 1) * k + i))
        for e in (b, b + (len(loops) - 1) * k):
            if strips:
                n = k // 2
                self.faces += [(e, e + 1, e + k - 1)] + [(e + i, e + i + 1, e + k - i - 1, e + k - i) for i in range(1, n - 1)] + [(e + n - 1, e + n, e + n + 1)]
            else:
                self.faces.append(tuple(range(e, e + k)))

    def post(self, x, z0, z1, radius, sides=20, top=None, y=0.):
        """A round pin along the radius, at angle 0."""
        n, b = fine(sides, .5), len(self.verts)
        for z, r in ((z0, radius), (z1, top or radius)):
            self.verts += [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)]
        self.faces += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]
        self.faces += [tuple(range(b, b + n)), tuple(range(b + n, b + 2 * n))]

    def plate(self, outline, z0, z1):
        """A flat plate square to the radius; outline in (x, y)."""
        b, n = len(self.verts), len(outline)
        self.verts += [(x, y, z) for z in (z0, z1) for x, y in outline]
        self.faces += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]
        self.faces += [tuple(range(b, b + n)), tuple(range(b + n, b + 2 * n))]

    def done(self, name, mat, part, smooth=40, spins=False):
        o = mesh(name, self.verts, self.faces, mat, part, smooth, spins)
        outward(o)
        return o


def join(objects, name):
    """Several objects of one material and part become one. Keeps their sharp edges."""
    import bmesh
    first, b = objects[0], bmesh.new()
    for o in objects:
        b.from_mesh(o.data)
    b.to_mesh(first.data); b.free()
    for o in objects[1:]:
        bpy.data.objects.remove(o)
    first.name = name
    return first


def turned(name, profiles, mat, part, **more):
    """Many turned rings in one mesh."""
    return join([lathe(name, p, mat, part, **more) for p in profiles], name)


def shell_turned(name, profiles, mat, **more):
    return [turned(f"{name}.{part}", profiles, mat, part, start=start, sweep=sweep, **more) for part, start, sweep in kit.SHELLS]


# Aerofoils ----------------------------------------------------------------------------------------

def swirl(i, y):
    """Swirl before and after rotor i at y = radius / middle radius, in units of the middle blade speed.
    The guide vanes swirl the tip more than the hub, and the hub does a little less work: both keep the long
    first blades from turning the flow far past the axis at the foot, which a free vortex would ask for."""
    before = .22 * y - .06 / y
    work = (.30 + .004 * i) * (min(1, .82 + .18 * y))
    return before, before + work / y


deg = lambda v: degrees(atan2(v, FLOW))
rotor_angles = lambda i: lambda y: (deg(swirl(i, y)[0] - y), deg(swirl(i, y)[1] - y))
vane_angles = lambda i: lambda y: (deg(swirl(i, y)[1]), deg(swirl(i, y)[0]))
stagger = lambda pair: atan2(tan(radians(pair[0])) + tan(radians(pair[1])), 2)


def grown(points, d):
    """An aerofoil section grown by d on all sides: the fillet at the foot."""
    out, k = [], len(points)
    for i, (a, t) in enumerate(points):
        (a0, t0), (a1, t1) = points[i - 1], points[(i + 1) % k]
        u, v = a1 - a0, t1 - t0
        w = (u * u + v * v) ** .5 or 1
        out.append((a - d * v / w, t + d * u / w))
    return out


def foil(body, s, chord, angles, thick, low=line, high=wall, points=14, spans=12, fillet=(0, 0), pin=.5, turn=0., tip=0.):
    """Add an aerofoil between two walls. chord(f) is the true chord; angles(y) in degrees; pin: chord share on the stacking line."""
    x0, a0, a1 = X(s), low(X(s)), high(X(s))
    mid, span = (a0 + a1) / 2, a1 - a0
    n, m = fine(points, .7), fine(spans, .5)
    levels = [(j / m, 0) for j in range(m + 1)]
    if not kit.WEB:                                          # a quarter circle at the foot (and the head, for vanes)
        round_ = [(1 - cos(pi / 2 * q / 5), 1 - sin(pi / 2 * q / 5)) for q in range(6)]
        for end, size in enumerate(fillet):
            if size:
                f = size / span
                levels = [l for l in levels if abs(l[0] - end) > f * 1.05]
                levels += [(abs(end - f * h), size * d) for h, d in round_]
        levels.sort()
    loops = []
    for f, more in levels:
        y = (a0 + f * span) / mid
        pair = angles(y)
        c = chord(f) * cos(stagger(pair))
        pts = section(c, *pair, thick(f), n)
        if more:
            pts = grown(pts, more)
        loop = []
        for a, t in pts:
            x = x0 + a + (.5 - pin) * c
            r = low(x) + f * (high(x) - low(x)) - (tip if f == 1 else 0)
            loop.append((x, t / r + turn, r))
        loops.append(loop)
    body.loft(loops, True)


def slab(body, xa, xb, top, bottom, count, skew, turn=0., gap=GAP, across=4, along=4):
    """One platform: a curved plate that takes 1/count of the circle, less a fine gap, its sides turned by `skew`."""
    na, nt, xm = fine(along, .25), fine(across, .25), (xa + xb) / 2
    na, nt = (1, 1) if kit.WEB else (na, nt)
    loops = []
    for j in range(na + 1):
        x = xa + (xb - xa) * j / na
        ro, ri = top(x), bottom(x)
        half, q0 = pi / count - gap / ro, turn + tan(skew) * (x - xm) / top(xm)
        qs = [q0 + half * (2 * i / nt - 1) for i in range(nt + 1)]
        loops.append([(x, q, ro) for q in qs] + [(x, q, ri) for q in reversed(qs)])
    body.loft(loops)


# The rotor ----------------------------------------------------------------------------------------

def rim(i):
    """Axial room of rotor disc i: front and back face."""
    s, p = COMPRESSOR[i]
    return X(s + .025 * p), X(s + .515 * p)


def root(i, count):
    """Dovetail outline as (half width as an angle, depth below the drum line): neck, flank, bottom."""
    pitch, d = 2 * pi / count, deep(i)
    return [(.20 * pitch, PLATFORM - .003), (.155 * pitch, .33 * d), (.165 * pitch, .42 * d), (.30 * pitch, .74 * d), (.30 * pitch, .86 * d), (.26 * pitch, .94 * d)]


def rotor_blade(body, i, turn=0.):
    s, p = COMPRESSOR[i]
    xa, xb = rim(i)
    at, count, room = S((xa + xb) / 2), ROTOR_COUNT[i], xb - xa
    angles = rotor_angles(i)
    span = casing(at) - hub(at)
    foot = stagger(angles(2 * hub(at) / (hub(at) + casing(at))))
    first = .85 * room / cos(foot)                           # the foot and its fillet fill the platform
    wide = lambda f: first * (1 + (.18 - .012 * i) * f * (1.5 - .5 * f))
    foil(body, at, wide, angles, lambda f: .105 - .062 * f ** .8, points=16 if i < 4 else 12, spans=16 - i // 2, fillet=(.045 * room + .004, 0), turn=turn, tip=.012)
    skew = max(-radians(24), min(radians(24), foot))
    slab(body, xa, xb, line, lambda x: line(x) - PLATFORM, count, skew, turn, along=5)
    if not kit.WEB:
        left = root(i, count)
        outline = [(-w, d) for w, d in left] + [(w, d) for w, d in reversed(left)]
        xm = (xa + xb) / 2
        body.loft([[(x, turn + w + tan(skew) * (x - xm) / line(xm), line(x) - d) for w, d in outline] for x in (xa + .005, xb - .005)])
    return skew


def rim_post(i):
    """The claw of the disc between two dovetails."""
    xa, xb = rim(i)
    xm, count = (xa + xb) / 2, ROTOR_COUNT[i]
    angles = rotor_angles(i)
    at = S(xm)
    skew = max(-radians(24), min(radians(24), stagger(angles(2 * hub(at) / (hub(at) + casing(at))))))
    pitch, slot = 2 * pi / count, .003 / line(xm)
    side = [(w + slot, d) for w, d in root(i, count)]
    side[0] = (side[0][0], PLATFORM + .002)
    side.append((side[-1][0], deep(i) + .003))
    outline = side + [(pitch - w, d) for w, d in reversed(side)]
    body = Solid()
    body.loft([[(x, w + tan(skew) * (x - xm) / line(xm), line(x) - d) for w, d in outline] for x in (xa + .002, xb - .002)])
    return kind(bevel(ring(body.done(f"claw{i}", "disc", "rotor", 30, True), count, 7.3 * i), .0025, 1), "disc")


def rotor():
    web, more = kit.WEB, dict(spins=True, segments=100 if kit.WEB else 200)
    for g in GROUPS if web else [[i] for i in range(STAGES)]:
        body = Solid()
        for i in g:
            rotor_blade(body, i, radians(7.3 * (i - g[0])))
        n = ROTOR_COUNT[g[0]]
        kind(ring(body.done(f"rotor blade {g[0] + 1}", "airfoil", "rotor", 45, True), n, 7.3 * g[0]), "blade")
        if not web:
            rim_post(g[0])

    discs, spacers = [], []
    for i in range(STAGES):
        xa, xb = rim(i)
        top = (lambda x: line(x) - PLATFORM - .001) if web else (lambda x: line(x) - deep(i) - .002)
        inner = .33 if i == 0 else line(xa) - .16
        front = [(xa + .002, inner), (xa + .002, top(xa))]
        if i == 0 and not web:                               # the balancing groove in the front face
            front = [(xa + .002, inner), (xa + .002, .365), (xa + .016, .361), (xa + .016, .389), (xa + .002, .385), (xa + .002, top(xa))]
        discs.append(front + [(xb - .002, top(xb)), (xb - .002, inner)])
        # The spacer to the next disc (after the last one: the drum end), with its seal fins
        last = i == STAGES - 1
        ya, yb = xb - .002, X(END) if last else rim(i + 1)[0] + .002
        low = (lambda x: line(END * 10 - 5) - .10) if last else (lambda x: line(x) - deep(i) - .006)
        g = .006 if not web else 0
        lo, hi = vane_room(i)
        if last:
            fins = [X(.4055 + .0038 * j) for j in range(2 if web else 5)]
            tips = lambda x: DIFFUSER_LAND - .006
        else:
            count = 2 if web else 3 if i < 7 else 2
            fins = [lo + (hi - lo) * (j + 1) / (count + 1) for j in range(count)]
            tips = lambda x: line(x) - SHROUD - .007
        top_line = [(ya + g, low(ya))]
        for x in fins:
            w = .008 if i < 7 else .006
            top_line += [(x - w, low(x)), (x - .0016, tips(x)), (x + .0016, tips(x)), (x + w, low(x))] if not web else [(x - w, low(x)), (x, tips(x)), (x + w, low(x))]
        top_line.append((yb - (0 if last else g), low(yb)))
        if web:
            spacers.append(top_line + [((ya + yb) / 2, low(ya) - .05)])
        else:
            a, b = low(ya) - .022, low(yb) - .022
            back = [(yb, b - .05)] if last else [(yb - g, b), (yb + .001, b), (yb + .001, b - .03)]
            spacers.append(top_line + back + [(ya - .001, a - .03), (ya - .001, a), (ya + g, a)])
    discs.append([(X(.38), .30), (X(.38), .50), (X(END), .50), (X(END), .30)])
    kind(bevel(turned("discs", discs, "disc", "rotor", **more), .003, 1), "disc")
    kind(turned("spacers", spacers, "steel", "rotor", **more), "disc")

    # The stub shaft: speed wheel seat, journal, thrust collar, flange against the first disc
    f = X(COMPRESSOR[0][0] + .025 * COMPRESSOR[0][1]) + .002
    c, plate, big = COUPLING, .075, .262                      # the shaft leaves through the nose: this end drives the generator
    shaft = [(c + .022, .002), (c + .022, .100), (c, .108), (c, big - .010), (c + .008, big), (c + plate - .006, big), (c + plate, big - .006), (c + plate, .172)]
    shaft += [(c + plate + .036 * (1 - cos(w)), .172 - .037 * sin(w)) for w in (pi / 2 * j / fine(6) for j in range(fine(6) + 1))] if not web else [(c + plate + .04, SHANK)]
    shaft += [(X(.0062), SHANK), (X(.0066), .142), (X(.0110), .142), (X(.0110), .145), (-4.888, .145), (-4.882, .170), (-4.694, .170), (-4.688, .160),
             (-4.632, .160), (-4.632, .285), (-4.626, .292), (-4.590, .292), (-4.584, .285), (-4.584, .185), (X(.0480), .185), (X(.0494), .20), (X(.0500), .225), (X(.0500), .345), (f, .345), (f, .002)]
    stub = kind(bevel(lathe("stub shaft", shaft, "steel", "rotor", **more), .004), "shaft")
    if not web:
        wheel = Solid()                                      # speed pick-up wheel
        wheel.loft([[(x, -.052, .138), (x, -.040, .164), (x, .040, .164), (x, .052, .138)] for x in (X(.0065), X(.0081))])
        kind(ring(bevel(wheel.done("speed wheel", "steel", "rotor", 30, True), .003, 1), 32), "shaft")
        nut = bolt("stub nut", .021, "dark", "rotor", .5, False)
        nut.data.transform(Matrix.Translation((X(.0500), 0, .285)) @ Matrix.Rotation(-pi / 2, 4, "Y"))
        nut["spins"] = 1
        kind(ring(nut, 20, 4), "bolt")
    # coupling bolts: a nut behind, a head in front
    bolted = bolt("coupling bolt", .024, "dark", "rotor", .8, False)
    bolted.data.transform(Matrix.Translation((c + plate - .001, 0, .217)) @ Matrix.Rotation(pi / 2, 4, "Y"))
    head = bolt("coupling head", .024, "dark", "rotor", .7, False)
    head.data.transform(Matrix.Translation((c + .001, 0, .217)) @ Matrix.Rotation(-pi / 2, 4, "Y"))
    bolted = join([bolted, head], "coupling bolt"); bolted["spins"] = 1
    if web:                                                  # welded to the shaft there: one draw call less
        import bmesh
        b = bmesh.new(); b.from_mesh(stub.data)
        for i in range(12):
            c = bolted.data.copy(); c.transform(Matrix.Rotation(radians(9 + 30 * i), 4, "X")); b.from_mesh(c)
        b.to_mesh(stub.data); b.free(); bpy.data.objects.remove(bolted)
    else:
        kind(ring(bolted, 12, 9), "bolt")


# The standing rows --------------------------------------------------------------------------------

DIFFUSER_LAND = .674                                         # inner radius of the seal behind the last disc


def vane_room(i):
    """Axial room of vane row i: front and back of its shroud."""
    s, p = COMPRESSOR[i]
    return X(s + .555 * p), X(s + .985 * p)


def vane(body, i, turn=0.):
    xa, xb = vane_room(i)
    count, at, room = VANE_COUNT[i], S((xa + xb) / 2), xb - xa
    angles = vane_angles(i)
    c = .84 * room / cos(stagger(angles(1)))
    foil(body, at, lambda f: c * (.95 + .12 * f), angles, lambda f: .095 - .02 * f, points=12 if i < 4 else 10, spans=11 - i // 3, fillet=(.05 * room + .004,) * 2, turn=turn)
    end = xb + .001 - (.010 if i + 1 in BLEED else 0)
    slab(body, xa - .001, end, lambda x: wall(x) + LINER, wall, count, 0, turn, .0010, across=3, along=3)
    if not kit.WEB:
        slab(body, xa, xb, line, lambda x: line(x) - .008, count, 0, turn, .0010, across=3, along=3)


def exit_vane(body, turn=0.):
    foil(body, .4137, lambda f: .078, lambda y: (24, -2), lambda f: .10, points=10, spans=6, fillet=(.006, .006), turn=turn)


def guide_seat():
    """The ring of the casing in which the inlet guide vanes turn."""
    return [(X(.0381), casing(.0381)), (X(.0482), casing(.0482)), (X(.0578), casing(.0578)), (X(.0578), casing(.0578) + LINER), (X(.0381), casing(.0381) + LINER)]


def standing_rows():
    web, edge = kit.WEB, kit.SHELLS[0][1]                    # `edge`: a vane platform begins exactly at the joint
    for g in PAIRS if web else [[i] for i in range(TURNING, STAGES)]:
        body = Solid()
        for i in g:
            vane(body, i)
        if web and g[-1] == STAGES - 1:
            exit_vane(body)
        kind(shell_ring(body.done(f"vane {g[0] + 1}", "stator", "casing", 45), VANE_COUNT[g[0]], edge + 180 / VANE_COUNT[g[0]], .5), "vane")
    if not web:
        body = Solid(); exit_vane(body)
        kind(shell_ring(body.done("exit guide vane", "stator", "casing", 45), VANE_COUNT[-1], edge + 180 / VANE_COUNT[-1], .5), "vane")

    shrouds, lands, liners = [], [], []
    for i in range(STAGES):
        xa, xb = vane_room(i)
        s, p = COMPRESSOR[i]
        over = 0 if web or i < TURNING else .0085            # the fixed vanes bring their own inner platforms
        if i < STAGES - 1:
            q = .006 if web else .008                        # honeycomb land under the ring
            shrouds.append([(xa, line(xa) - over), (xb, line(xb) - over), (xb, line(xb) - SHROUD + q), (xa, line(xa) - SHROUD + q)])
            if not web:
                lands.append([(xa + .008, line(xa) - SHROUD + q), (xb - .008, line(xb) - SHROUD + q), (xb - .008, line(xb) - SHROUD), (xa + .008, line(xa) - SHROUD)])
        else:                                                # inner wall of the diffuser and the seal on the drum end
            e = X(END) - .004
            shrouds.append([(xa, line(xa) - over), (X(.4100), line(e) - over), (X(.4102), line(e)), (e - .012, line(e)), (e, line(e) - .012), (e - .010, line(e) - .024), (X(.4215), line(e) - .024), (X(.4215), DIFFUSER_LAND + .012), (xa + .006, DIFFUSER_LAND + .012), (xa, line(xa) - .045)])
            lands.append([(xa + .010, DIFFUSER_LAND + .012), (X(.4215), DIFFUSER_LAND + .012), (X(.4215), DIFFUSER_LAND), (xa + .010, DIFFUSER_LAND)])
        ta = (.020 + X(s) if i in BLEED else vane_room(i - 1)[1] + .0025) if i else X(.0580)
        tb = xa - .0025                                      # hairline joints between tip rings and vane platforms
        steps = [ta, tb] if web else [ta + (tb - ta) * j / 3 for j in range(4)]
        liners.append([(x, wall(x)) for x in steps] + [(tb, wall(tb) + LINER), (ta, wall(ta) + LINER)])
        if i < TURNING:                                      # the ring in which these vanes turn
            liners.append([(xa - .001, wall(xa)), (xb, wall(xb)), (xb, wall(xb) + LINER), (xa - .001, wall(xa) + LINER)])
    e = X(END)                                               # outer wall of the diffuser, ending in a sharp step
    liners.append([(X(.4100), wall(X(.4100))), (e - .003, wall(e)), (e - .003, wall(e) + LINER), (X(.4100), wall(X(.4100)) + LINER)])
    if web:
        kind(shell_turned("shrouds and tip rings", shrouds + lands[-1:] + liners + [guide_seat()], "vane", segments=104), "seal")
    else:
        kind(shell_turned("vane shrouds", shrouds, "vane", segments=160), "seal")
        kind(shell_turned("tip rings", liners + [guide_seat()], "vane", segments=160), "seal")
        kind(shell_turned("seal lands", lands, "babbitt", segments=160), "seal")


# The inlet ----------------------------------------------------------------------------------------

def moves(objects, **how):
    """What the browser needs to turn a part of the linkage: how far its row turns, and how it follows."""
    for o in objects if isinstance(objects, (list, tuple)) else [objects]:
        for k, v in how.items():
            o[k] = v
    return objects


def linkage(row, x0, count, phase, bush, edge):
    """Levers on the spindles of one row, and the ring outside that moves them all together."""
    swing, reach = SWING[row]
    tip, way, slim = wall(x0), radians(swing / 2), row > 0   # open: the lever leans half the swing to one side, closed: to the other
    z, side, along = tip + .200, reach * sin(way), reach * cos(way)
    wide, eye = (.027, .019) if slim else (.042, .024)
    lever = Solid(); n = fine(10, .4)
    arc = lambda x, y, r, a, b: [(x + r * cos(a + (b - a) * j / n), y + r * sin(a + (b - a) * j / n)) for j in range(n + 1)]
    # turned: +y in the drawing is towards smaller angles about the axis
    lever.plate(arc(x0, 0, wide, way + radians(80), way + radians(280)) + arc(x0 + along, side, eye, way - radians(80), way + radians(80)), z, z + .022)
    lever.post(x0, z + .022, z + .044, wide * .8, 6 if not kit.WEB else 12)               # nut on the spindle
    lever.post(x0 + along, z - .048, z + .036, eye * .5, 14, y=side)                      # pin into the ring
    moves(kind(shell_ring(bevel(lever.done(f"vane lever {row}", "dark", "casing", 35), .003, 1), count, phase, edge), "lever"), swing=swing, turns=x0)
    xr, c = x0 + reach * (1 + cos(way)) / 2, .005            # halfway: the levers swing in an arc, the ring follows a little
    r0, r1, w = z - .046, z - .006, .024 if slim else .028
    outline = [(xr - w, r0 + c), (xr - w + c, r0), (xr + w - c, r0), (xr + w, r0 + c), (xr + w, r1 - c), (xr + w - c, r1), (xr - w + c, r1), (xr - w, r1 - c)]
    free, top = 6.6, wall(xr) + .345                          # the ring comes in halves; a bridge carries it over the split flange
    crank = CRANK * sin(way) * reach / (sin(radians(SWING[0][0] / 2)) * SWING[0][1])
    out = []
    for part, start, sweep in kit.SHELLS:
        marks = [start] + [a for a in (90, 270, 450) if start < a < start + sweep] + [start + sweep]
        ends = [(a + (free if a % 180 == 90 else 0), b - (free if b % 180 == 90 else 0)) for a, b in zip(marks, marks[1:])]
        pieces = [lathe("unison ring", outline, "steel", part, a, b - a, segments=160) for a, b in ends]
        whose = lambda angle: next(p for p, s0, s1 in kit.SHELLS + [(None, 0, 360)] if (angle - s0) % 360 <= s1) == part
        for angle in (90, 270):
            if whose(angle):
                body, d, e = Solid(), radians(free), .018
                half = [(d + radians(1.1), r1), (d + radians(1.1), r1 + e), (d + radians(.1), r1 + e), (d - radians(.5), top + e)]
                under = [(d - radians(.5) - e / top, top), (d - radians(.5), r1)]
                loop = half + [(-q, r) for q, r in reversed(half)] + [(-q, r) for q, r in under[::-1]] + under
                body.loft([[(x, q + radians(angle), r) for q, r in loop] for x in (xr - w + .004, xr + w - .004)])
                pieces.append(body.done("bridge", "steel", part, 30))
        if whose(SHAFT_AT):                                   # a bracket on the ring, and the link to the crank of the torque shaft
            pieces += link(xr, r1, SHAFT_R - crank)
        out.append(kind(join(pieces, f"unison ring {row}.{part}"), "unison ring"))
    moves(out, swing=swing, reach=reach, radius=z)
    return xr, crank


def link(x, ring, pin):
    """From a triangular bracket on the unison ring to the crank pin, .32 long, lying along the circle."""
    a, far = radians(SHAFT_AT), .32 / pin
    lean = far + radians(0)
    bracket, bar, pins = Solid(), Solid(), Solid()
    at = a - lean
    foot, head = .085 / ring, .030 / pin
    for d in (-.021, .021):
        bracket.loft([[(x + d + e, at + q, r) for q, r in ((-foot, ring - .004), (foot, ring - .004), (head, pin + .024), (-head, pin + .024))] for e in (-.005, .005)])
    n = 5
    bar.loft([[(x + dx, at + far * j / n, pin + dr) for dx, dr in ((-.010, -.017), (.010, -.017), (.010, .017), (-.010, .017))] for j in range(n + 1)])
    for q in (at, a):
        k = fine(14, .6)
        pins.loft([[(x + e, q + .015 * cos(2 * pi * j / k) / pin, pin + .015 * sin(2 * pi * j / k)) for j in range(k)] for e in (-.036, .036)])
    return [bracket.done("bracket", "steel", "casing", 30), bar.done("link", "steel", "casing", 30), pins.done("pins", "steel", "casing", 40)]


def torque_shaft(rows):
    """One shaft along the casing with a crank for every ring, and the hydraulic cylinder that turns it. A shorter crank
    moves its ring less, so the rear rows turn less than the inlet guide vanes."""
    part = next(p for p, s0, s1 in kit.SHELLS if (SHAFT_AT - s0) % 360 <= s1)
    n, a = fine(24, .5), radians(SHAFT_AT)
    # drawn at the top (angle 0) and turned into place; the shaft lies at y = 0, z = SHAFT_R
    def rod(body, x0, x1, r, y=0., z=SHAFT_R, k=n):
        body.loft([[(x, -(y + r * cos(2 * pi * j / k)), z + r * sin(2 * pi * j / k)) for j in range(k)] for x in (x0, x1)])

    class Flat(Solid):                                       # the same tools, but in plain x, y, z
        def loft(self, loops, strips=False):
            b, k = len(self.verts), len(loops[0])
            for loop in loops:
                self.verts += loop
            self.faces += [(b + j * k + i, b + j * k + (i + 1) % k, b + (j + 1) * k + (i + 1) % k, b + (j + 1) * k + i) for j in range(len(loops) - 1) for i in range(k)]
            self.faces += [tuple(range(b, b + k)), tuple(range(b + (len(loops) - 1) * k, b + len(loops) * k))]
    first, last = rows[0][0] - .10, rows[-1][0] + .16
    shaft = Flat(); rod(shaft, first, last, .034)
    for x, c in rows + [(last - .055, PULL)]:                # the last arm belongs to the cylinder
        rod(shaft, x - .016, x + .016, .060)
        for d in (-.024, .024):
            k = fine(8, .5)
            up = [(.052 * cos(pi * j / k), SHAFT_R + .052 * sin(pi * j / k)) for j in range(k + 1)]
            down = [(-.024 * cos(pi * j / k), SHAFT_R - c - .024 * sin(pi * j / k)) for j in range(k + 1)]
            outline = up + down
            shaft.loft([[(x + d + e, y, zz) for y, zz in outline] for e in (-.006, .006)])
    o = shaft.done("torque shaft", "steel", part, 35); o.matrix_world = Matrix.Rotation(a, 4, "X")
    moves(kind(bevel(o, .003, 1), "actuator"), swing=SWING[0][0], reach=SWING[0][1], crank=CRANK, pivot=SHAFT_R, ring=[SHAFT_AT])
    # bearings of the shaft on the casing, and the cylinder
    still_ = Flat()
    outer = lambda x: wall(x) + .14
    for x in (rows[0][0] + .20, (rows[1][0] + rows[2][0]) / 2, last - .13):
        rod(still_, x - .030, x + .030, .066)
        low = outer(x) - .02
        still_.loft([[(x + d, y, z) for y, z in ((-.13, low), (.13, low), (.048, SHAFT_R - .02), (-.048, SHAFT_R - .02))] for d in (-.020, .020)])
        still_.loft([[(x + d, y, z) for y, z in ((-.16, low), (.16, low), (.16, low + .05), (-.16, low + .05))] for d in (-.055, .055)])
    x, z = last - .055, SHAFT_R - PULL                       # the cylinder lies across the engine, its rod moves the last arm
    def cross(body, y0, y1, r, k=n):
        body.loft([[(x + r * cos(2 * pi * j / k), y, z + r * sin(2 * pi * j / k)) for j in range(k)] for y in (y0, y1)])
    for y0, y1, r in ((-.86, -.80, .072), (-.80, -.42, .056), (-.42, -.36, .072)):
        cross(still_, y0, y1, r)
    for y in (-.80, -.42):                                   # its feet
        q = (outer(x) ** 2 - y * y) ** .5 - .01
        still_.loft([[(x + d, y + e, zz) for e, zz in ((-.03, q), (.03, q), (.03, z - .04), (-.03, z - .04))] for d in (-.05, .05)])
        still_.loft([[(x + d, y + e, q + zz) for e, zz in ((-.055, .0), (.055, .0), (.055, .04), (-.055, .04))] for d in (-.09, .09)])
    for y in (-.76, -.46):                                   # oil connections
        still_.post(x, z + .05, z + .115, .018, 14, y=y)
    o = still_.done("actuator", "paint", part, 35); o.matrix_world = Matrix.Rotation(a, 4, "X")
    kind(bevel(o, .004, 1), "actuator"); o["ring"] = [SHAFT_AT]
    rod_ = Flat(); cross(rod_, -.38, -.02, .024, fine(18, .5)); cross(rod_, -.055, .030, .036, fine(18, .5))
    o = rod_.done("actuator rod", "steel", part, 35); o.matrix_world = Matrix.Rotation(a, 4, "X")
    moves(kind(o, "actuator"), swing=SWING[0][0], reach=SWING[0][1], crank=CRANK, pulls=PULL, ring=[SHAFT_AT])


def turning_vanes():
    """The inlet guide vanes and the first three vane rows turn about spindles that go through the casing."""
    x0, tip = X(SPINDLE), casing(SPINDLE)
    body = Solid()
    foil(body, SPINDLE, lambda f: .112 + .062 * f, lambda y: (0, 1.05 * deg(swirl(0, y)[0])), lambda f: .115 - .02 * f, low=lambda x: line(x) + .006, high=lambda x: wall(x) - .006, points=14, spans=12, fillet=(.008, .010), pin=.40)
    for lo, hi, r in ((line(x0) - .020, line(x0) + .009, .036), (tip - .008, tip + .024, .050)):
        body.post(x0, lo, hi, r, 28)                         # the round feet the vane turns on
    body.post(x0, tip + .02, tip + .250, .021, 20)           # spindle
    body.post(x0, tip + .128, tip + .180, .052, 24, .046)    # bush on the casing
    moves(kind(shell_ring(body.done("inlet guide vane", "stator", "casing", 40), INLET_VANES, 7.5, 4.6), "inlet vane"), swing=SWING[0][0], turns=x0)
    rows = [linkage(0, x0, INLET_VANES, 7.5, .052, 4.6)]
    for i in range(TURNING):
        xa, xb = vane_room(i)
        x0, count, room = (xa + xb) / 2 - .012, VANE_COUNT[i], xb - xa
        at, angles, tip, body = S((xa + xb) / 2), vane_angles(i), wall(x0), Solid()
        c = .88 * room / cos(stagger(angles(1)))
        foil(body, S(x0), lambda f: c * (.95 + .12 * f), angles, lambda f: .098 - .02 * f, low=lambda x: line(x) + .005, high=lambda x: wall(x) - .005, points=12, spans=10, fillet=(.007, .008), pin=.42)
        for lo, hi, r in ((line(x0) - .012, line(x0) + .008, .032), (tip - .007, tip + .022, .040)):
            body.post(x0, lo, hi, r, 26)
        body.post(x0, tip + .02, tip + .250, .015, 16)
        body.post(x0, tip + .128, tip + .176, .036, 20, .031)
        phase = 270 + 180 / count
        moves(kind(shell_ring(body.done(f"variable vane {i + 1}", "stator", "casing", 40), count, phase, 3.2), "variable vane"), swing=SWING[i + 1][0], turns=x0)
        rows.append(linkage(i + 1, x0, count, phase, .036, 3.2))
    torque_shaft(rows)


BORE, SHANK, COUPLING = .150, .135, -5.50                      # hole in the nose for the shaft, the shaft there, front face of its coupling


def nose():
    """The outside of the bearing cone: a ball end, open for the shaft, then the inner wall of the gas path up to the first disc."""
    slope = (line(X(.004)) - line(X(0))) / .04
    tilt = atan2(slope, 1)
    ball = hub(0) / cos(tilt)
    centre = X(0) + hub(0) * tan(tilt)
    n, first = fine(12, .6), asin(BORE / ball)
    return [(centre - ball * cos(a), ball * sin(a)) for a in (first + (pi / 2 - tilt - first) * j / n for j in range(n + 1))], tilt


def inlet():
    web = kit.WEB
    tip, tilt = nose()
    back = X(.0564)
    steps = fine(14, .6)
    outer = [(X(.0535 * j / steps), line(X(.0535 * j / steps))) for j in range(1, steps + 1)] + [(back, line(back))]
    t = .034
    joint = X(.0012)
    cap = tip + [(joint - .004, line(joint - .004))]
    cone = [p for p in outer if p[0] > joint]
    front = tip[0][0]                                        # around the bore the cap is thick: it holds the seal of the shaft
    collar = [(front + .085, BORE + .026), (front + .085, BORE)]
    cap_in = [(joint - .004, line(joint) - .075), (joint - .03, line(joint) - .075), (joint - .03, line(joint) - t)] + [(x + t * .9, r * .84) for x, r in reversed(tip[1:-2]) if r * .84 > BORE + .04] + collar
    if web:
        whole = tip + cone + [(back, line(back) - .05), (back - .016, line(back) - .05)] + [(x, r - t) for x, r in reversed(cone[:-1])] + collar
        kind(shell_lathe("bearing cone", whole, "paint", segments=112), "cone")
    else:
        kind(shell_lathe("nose cap", cap + cap_in, "paint", segments=128), "cone")
    a = [(joint, line(joint) - .075), (joint, line(joint) - .003), (joint + .003, line(joint + .003))] if not web else [(joint, line(joint))]
    hole = [(back, line(back) - .05), (back - .016, line(back) - .05), (back - .016, line(back) - t)]
    inside = [(x, r - t) for x, r in reversed(cone[1:-1])] + ([(joint + .03, line(joint + .03) - t), (joint + .03, line(joint) - .075)] if not web else [])
    if not web: kind(shell_lathe("bearing cone", a + cone + hole + inside, "paint", segments=128), "cone")

    if not web:                                              # the seal: a split ring with three lands, let into the bore
        lands = [(front + .012, BORE - .002), (front + .012, SHANK + .010)]
        for j in range(3):
            x = front + .012 + .021 * j
            lands += [(x + .009, SHANK + .010), (x + .012, BORE - .004), (x + .018, BORE - .004), (x + .021, SHANK + .010)] if j < 2 else [(x + .010, SHANK + .010)]
        kind(shell_lathe("shaft seal", lands + [(lands[-1][0], BORE + .004), (front + .012, BORE + .004)], "babbitt", segments=112), "seal")

    if not web:
        n = bolt("cone bolt", .013, "dark", "casing", .7, False)
        x = X(.0062)
        n.data.transform(Matrix.Translation((x, 0, line(x) - .002)) @ Matrix.Rotation(-tilt, 4, "Y"))
        kind(shell_ring(n, 18, 5), "bolt")

    # Struts: symmetric, thick, with a generous fillet into both walls
    body = Solid()
    foil(body, .0215, lambda f: .27, lambda y: (0, 0), lambda f: .20, low=lambda x: line(x) - .006, high=lambda x: wall(x) + .006, points=20, spans=6, fillet=(.035, .045))
    kind(shell_ring(body.done("inlet strut", "paint", "casing", 45), 7, 180 / 7, 3), "strut")

    # Bellmouth: the lip rolls outwards, then the liner up to the guide vanes and the ring they sit in
    # It is a sheet that lies on the casting of the inlet casing (housing.py), .010 proud of it.
    n, over = fine(18, .5), .010
    curve = lambda d: [(X(0) - (.165 + d * min(1, 3 * j / n)) * sin(1.42 * j / n), casing(0) + .18 - (.18 + d * min(1, 3 * j / n)) * cos(1.42 * j / n)) for j in range(n + 1)]
    lead = [(X(.0379 * j / 4), casing(.0379 * j / 4)) for j in range(4, 0, -1)]
    bell = lead + [(X(.001), casing(.001))] + curve(over)[1:] + list(reversed(curve(-.012)[2:])) + [(X(0), casing(0) + LINER), (X(.0379), casing(.0379) + LINER)]
    kind(shell_lathe("bellmouth", bell, "paint", segments=160), "casing")


def build():
    global LINER
    LINER = .025 if kit.WEB else .0298                       # the browser cuts the engine open: there the rings end just short of the coarser wall
    rotor()
    standing_rows()
    turning_vanes()
    inlet()
