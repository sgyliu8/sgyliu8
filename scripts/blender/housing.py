"""The outer casing: five cast sections joined by ring flanges, split along the horizontal plane, and its gas-side lining.

Axial layout (x), for the neighbours:
  inlet casing -5.17 .. -4.14 | compressor casing .. -.76 | burner barrel .. 2.08 | turbine casing .. 4.03 | exhaust casing .. 5.02
  Ring flanges stand at those joints. The outside is left free at x -4.60 .. -4.28 (levers of the inlet guide vanes)
  and on the barrel above radius 1.62 (fuel pipes); the horizontal flange reaches radius 1.77 there, at 90 and 270 degrees.
  The barrel carries the high-pressure vanes on an inner ring (s .542 .. .604, up to casing(s) + .16) and a web at x .60 .. .67.
"""
from math import acos, asin, atan2, ceil, cos, degrees, floor, hypot, pi, radians, sin, tan

import kit
from kit import *

T = lambda x, y, z: Matrix.Translation((x, y, z))
turned = lambda a: Matrix.Rotation(radians(a), 4, "X")       # brings a part standing at the top (+Z) to the angle a
AFT, FORE = Matrix.Rotation(pi / 2, 4, "Y"), Matrix.Rotation(-pi / 2, 4, "Y")       # a part standing on +Z now points along +X, -X

# Joints and radii ----------------------------------------------------------------------------------
FRONT, J1, J2, J3, J4, END = -5.17, -4.14, -.76, 2.08, 4.03, 5.02
BARREL, HALF = 1.62, .10                                     # HALF: thickness of one half of the horizontal flange
BELTS = [X(COMPRESSOR[4][0]), X(COMPRESSOR[8][0])]           # bleed slots, just behind the 4th and 8th vane row
BANDS = [X(s) for s in (.7637, .8084, .853)]                 # cooling-air belts above the low-pressure vanes
RING_BOLTS = []                                              # filled while the sections are drawn

inner = lambda x: casing(S(x)) + .03


def outer(x):
    if x < J2:
        return casing(S(x)) + .14 + .04 * min(1, max(0, (S(x) - .05) / .37))
    return casing(S(x)) + .16


# Small geometry kit: a solid is (points, faces, material of each face) ------------------------------

def solid(verts, faces, mats):
    """Turn the faces outward: all solids here are closed and consistently wound, so the sign of the volume decides."""
    if isinstance(mats, str):
        mats = [mats] * len(faces)
    volume = 0
    for f in faces:
        a = Vector(verts[f[0]])
        for i in range(1, len(f) - 1):
            volume += a.dot(Vector(verts[f[i]]).cross(Vector(verts[f[i + 1]])))
    return verts, [tuple(reversed(f)) for f in faces] if volume < 0 else faces, mats


def rounded(points, per=None, split=None):
    """Points (a, b[, radius[, material]]) of a closed outline; corners with a radius become arcs. The material belongs to
    the edge that follows. `split`: hand the result back in two pieces, the second one starting with that point."""
    per, out, n, cut_at = per or (2 if kit.WEB else 6), [], len(points), 0
    for i, p in enumerate(points):
        if i == split:
            cut_at = len(out)
        rad, mat = (p[2] if len(p) > 2 else 0), (p[3] if len(p) > 3 else None)
        if not rad:
            out.append((p[0], p[1], mat)); continue
        a, b, c = Vector(points[i - 1][:2]), Vector(p[:2]), Vector(points[(i + 1) % n][:2])
        u, v = (a - b), (c - b); lu, lv = u.length, v.length; u /= lu; v /= lv
        angle = acos(max(-1, min(1, u.dot(v))))
        if angle > pi - .02:
            out.append((*b, mat)); continue
        cut = min(rad / tan(angle / 2), .49 * lu, .49 * lv); rad = cut * tan(angle / 2)
        centre = b + (u + v).normalized() * (rad / sin(angle / 2))
        p0, p1 = b + u * cut - centre, b + v * cut - centre
        turn_by = atan2(p0.x * p1.y - p0.y * p1.x, p0.dot(p1)); k = 1 if kit.WEB and rad < .032 else max(1, ceil(abs(turn_by) / (pi / 2) * per))
        for j in range(k + 1):
            t = turn_by * j / k
            out.append((centre.x + p0.x * cos(t) - p0.y * sin(t), centre.y + p0.x * sin(t) + p0.y * cos(t), mat if j == k else None))
    return out if split is None else (out[:cut_at], out[cut_at:])


def turn(profile, start, sweep, segments, mat="paint", cap="steel"):
    """A closed outline [(x, r[, material])] turned about the engine axis; the cut faces get their own material."""
    n, k = max(1, round(segments * sweep / 360)), len(profile)
    verts, faces, mats = [], [], []
    for i in range(n + 1):
        a = radians(start + sweep * i / n)
        verts += [(p[0], -p[1] * sin(a), p[1] * cos(a)) for p in profile]
    for i in range(n):
        for j in range(k):
            faces.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
            mats.append((profile[j][2] if len(profile[j]) > 2 else None) or mat)
    faces += [tuple(range(k - 1, -1, -1)), tuple(range(n * k, n * k + k))]
    return solid(verts, faces, mats + [cap, cap])


def spin(profile, n, mat="paint", loop=False):
    """A small round part about +Z from an outline [(r, z[, material])]. `loop`: hollow, the outline closes on itself."""
    k, verts, faces, mats = len(profile), [], [], []
    for p in profile:
        verts += [(p[0] * cos(2 * pi * i / n), p[0] * sin(2 * pi * i / n), p[1]) for i in range(n)]
    for j in range(k if loop else k - 1):
        a, b = j * n, (j + 1) % k * n
        faces += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
        mats += [(profile[j][2] if len(profile[j]) > 2 else None) or mat] * n
    if not loop:
        last = (profile[-1][2] if len(profile[-1]) > 2 else None) or mat
        faces += [tuple(range(n - 1, -1, -1)), tuple(range((k - 1) * n, k * n))]; mats += [mat, last]
    return solid(verts, faces, mats)


def plate(outline, lo, hi, mat="paint"):
    """A flat outline [(a, b)] made thick from c = lo to c = hi."""
    k = len(outline)
    verts = [(p[0], p[1], lo) for p in outline] + [(p[0], p[1], hi) for p in outline]
    faces = [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    return solid(verts, faces, [mat, mat] + [mat] * k)


def nut(size, detail=2, washer=True):
    """A hexagon nut on its washer with the end of the stud; stands on the origin along +Z. detail 0: a bare hexagon."""
    parts, z, q = [], 0, 20 if detail > 1 else 10
    if washer and detail:
        z = .16 * size
        parts.append(spin([(1.28 * size, -.02 * size), (1.28 * size, z)], q, "steel"))
    six = lambda r, h: [(r * cos(pi / 3 * i), r * sin(pi / 3 * i), h) for i in range(6)]
    h = z + .85 * size
    if detail:
        rings = [six(size, z - .01 * size), six(size, h - .14 * size), six(.86 * size, h)]
    else:
        rings = [six(size, -.02 * size), six(size, h)]
    v = [p for r in rings for p in r]; m = len(rings)
    f = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(m - 1) for i in range(6)]
    parts.append(solid(v, f + [tuple(range(5, -1, -1)), tuple(range(6 * m - 6, 6 * m))], ["dark"] * len(f) + [None, "dark"]))
    if detail > 1:
        parts.append(spin([(.56 * size, h - .1 * size), (.56 * size, h + .30 * size), (.46 * size, h + .40 * size)], 14, "dark"))
    return parts


class Bin:
    """Collects solids of one kind on one shell and makes a single object of them."""

    def __init__(self, name, part, kind_name):
        self.name, self.part, self.kind, self.items = name, part, kind_name, []

    def add(self, one, *where):
        m = Matrix.Identity(4)
        for w in where:
            m = m @ w
        for g in (one if isinstance(one, list) else [one]):
            self.items.append((g, m))
        return self

    def emit(self, edge=0., smooth=None):
        if not self.items:
            return None
        verts, faces, mats = [], [], []
        for (v, f, m), at in self.items:
            b = len(verts)
            verts += [at @ Vector(p) for p in v]
            faces += [tuple(b + i for i in q) for q, n in zip(f, m) if n and n != "-"]; mats += [n for n in m if n and n != "-"]    # "-": hidden, left out
        names = sorted(set(mats), key=mats.index)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(verts, [], faces)
        for n in names:
            me.materials.append(heat_material("gas", **kit.GAS) if n == "gas" else material(n))
        me.polygons.foreach_set("material_index", [names.index(n) for n in mats])
        me.shade_smooth(); me.set_sharp_from_angle(angle=radians(smooth or (47 if kit.WEB else 30))); me.update()
        o = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(o)
        o["part"], o["spins"], o["kind"] = self.part, 0, self.kind
        if edge and not kit.WEB:
            bevel(o, edge, 2)
        else:                                                # large flat faces keep their own normal next to small roundings
            w = o.modifiers.new("normals", "WEIGHTED_NORMAL"); w.keep_sharp, w.weight = True, 50
            if kit.WEB:                                      # applied, so that both halves can share the mesh
                done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                o.modifiers.clear(); o.data = done; bpy.data.meshes.remove(me)
        return o


def emit_twins(bins, edge=0.):
    """Both halves of a turned part are the same: the lower one is the upper one turned by half a circle, one mesh in the file."""
    first = None
    for b in bins.values():
        if first is None or not kit.WEB:
            first = b.emit(edge) or first
        else:
            o = first.copy(); bpy.context.scene.collection.objects.link(o); o.name, o["part"] = b.name, b.part
            o.matrix_world = turned(180)


def holds(part_start, sweep, angle, room=0.):
    return (angle - part_start - room) % 360 <= sweep - 2 * room


def around(name, kind_name, geom, at, angles, room):
    """One mesh, repeated at the given angles on whichever shell carries them (the same rule as kit.ring)."""
    data = None
    for part, start, sweep in kit.SHELLS:
        mine = [a for a in angles if holds(start, sweep, a, room)]
        if not mine:
            continue
        if data is None:
            o = Bin(f"{name}.{part}", part, kind_name).add(geom, at).emit(); data = o
        else:
            o = data.copy(); bpy.context.scene.collection.objects.link(o); o.name, o["part"] = f"{name}.{part}", part
        o["ring"] = mine
        for i, a in enumerate(mine):
            c = o if i == 0 else o.copy()
            if i:
                bpy.context.scene.collection.objects.link(c); c["copy"] = 1
            c.matrix_world = turned(a)
    return data


# The five sections: outlines ------------------------------------------------------------------------

def along(f, a, b, step):
    n = max(1, ceil((b - a) / step - 1e-6))
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def ends(f, a, b):
    """The wall between two features, without its two end points."""
    return along(f, a, b, .45 if kit.WEB else .10)[1:-1]


def rib(x, f, half=.025, high=.045, foot=.03):
    return [(x - half, f(x - half), foot), (x - half, f(x) + high, .012), (x + half, f(x) + high, .012), (x + half, f(x + half), foot)]


def sections():
    """Outer outline (front to back) and inner outline (front to back) of each section. Every flange has its own joint face."""
    chamfer, fillet, hair = .008, .045, 0 if kit.WEB else .002      # hair: the joint line that shows on the cut faces
    out = {}

    def flange(x, thick, high, side, base=None, joint=True):
        """The points of one ring flange; `side` -1: the joint lies behind it (at x), +1: in front of it."""
        r = (base or outer(x)) + high
        far = x + side * thick
        x += side * hair
        if side < 0:
            return [(far, (base or outer(far)), fillet), (far, r, .014, "machined"), (x, r, chamfer)]
        return [(x, r, chamfer, "machined"), (far, r, .014), (far, (base or outer(far)), fillet)]

    # Inlet: a rounded bell mouth with the flange for the intake duct.
    n = 5 if kit.WEB else 14
    bell = [(-5 - .165 * sin(pi / 2 * i / n), 1.80 - .18 * cos(pi / 2 * i / n)) for i in range(n + 1)]
    a = [(-5.17, 1.94, .014), (-5.07, 1.94, .014), (-5.07, outer(-5.07), .05)]
    a += ends(outer, -5.07, J1 - .075) + flange(J1, .075, .15, -1)
    lip = [(-5, 1.655), (-5, 1.62)] + bell[1:-1] + [(-5.17, 1.80, .01, "machined")]
    out["inlet"] = a, lip[::-1] + along(inner, -4.98, J1 - hair, .45 if kit.WEB else .1)
    RING_BOLTS.append(("front", FRONT, None, 1.875, 72))
    RING_BOLTS.append(("j1", J1 - .075, J1 + .075, outer(J1) + .078, 72))

    # Compressor: two bleed collectors, cast on; the slot opens to the gas path between a vane row and the next rotor.
    b, i = flange(J1, .075, .15, 1), []
    last_o, last_i = J1 + .075, J1 + hair
    for k, x in enumerate(BELTS):
        half, high = .21, .165
        b += ends(outer, last_o, x - half - .02)
        b += [(x - half - .02, outer(x - half), .05), (x - half, outer(x) + high, .07), (x + half, outer(x) + high - .02, .07), (x + half + .02, outer(x + half), .05)]
        last_o = x + half + .02
        top, floor_ = outer(x) + high - .055, outer(x) - .02
        i += along(inner, last_i, x - .022, .45 if kit.WEB else .1)
        i += [(x + .012, floor_, .012), (x - half + .055, floor_ + .01, .035), (x - half + .055, top, .045), (x + half - .055, top - .012, .045), (x + half - .055, floor_, .035), (x + .058, floor_, .012)]
        last_i = x + .022
        if k == 0:
            m = (BELTS[0] + BELTS[1]) / 2
            b += ends(outer, last_o, m - .025) + rib(m, outer); last_o = m + .025
    for m in (-1.20,):
        b += ends(outer, last_o, m - .025) + rib(m, outer); last_o = m + .025
    b += ends(outer, last_o, J2 - .085) + flange(J2, .085, .16, -1)
    i += along(inner, last_i, J2 - hair, .12 if kit.WEB else .1)
    out["compressor"] = b, i
    r2 = outer(J2) + .16
    RING_BOLTS.append(("j2", J2 - .085, None, outer(J2 - .085) + .083, 56))

    # Burner barrel: a pressure vessel with domed ends; the inner ring for the high-pressure vanes hangs on a web.
    n = 6 if kit.WEB else 18
    quarter = lambda x, r, a, b, back=False: [(x - a * cos(pi / 2 * i / n), r + b * sin(pi / 2 * i / n)) for i in range(n + 1)][::-1 if back else 1]
    c = [(J2 + hair, r2, chamfer), (J2 + .05, r2, .02)] + quarter(-.36, r2 + .01, .35, BARREL - r2 - .01)
    band = [(.40, BARREL, .03), (.42, BARREL + .035, .015), (.85, BARREL + .035, .015), (.87, BARREL, .03)]
    c += ends(lambda x: BARREL, -.36, .40) + band + ends(lambda x: BARREL, .87, 1.74)
    r3 = outer(J3) + .15
    c += [(2 * 1.74 - x, r) for x, r in quarter(1.74, r3 + .01, .28, BARREL - r3 - .01, True)] + [(J3 - .05, r3, .02), (J3 - hair, r3, chamfer)]
    i = [(J2 + hair, 1.11), (J2 + .08, 1.135), (-.61, 1.22, .03)] + quarter(-.38, r2 + .02, .22, 1.50 - r2 - .02)
    i += [(.40, 1.50), (.87, 1.50), (1.74, 1.50)]
    i += [(2 * 1.74 - x, r) for x, r in quarter(1.74, r3 + .03, .15, 1.50 - r3 - .03, True)][1:] + [(2.0, 1.262, .02), (J3 - hair, 1.20)]
    out["barrel"] = c, i
    RING_BOLTS.append(("j3", None, J3 + .085, r3 - .068, 60))

    # Turbine: flared, with low belts that carry cooling air over the vane rows.
    d, i, last_o, last_i = flange(J3, .085, .15, 1), [], J3 + .085, J3 + hair
    for x in BANDS:
        half, high = .13, .05
        d += ends(outer, last_o, x - half - .04) + [(x - half - .04, outer(x - half - .04), .03), (x - half, outer(x - half) + high, .02), (x + half, outer(x + half) + high, .02), (x + half + .04, outer(x + half + .04), .03)]
        last_o = x + half + .04
        i += along(inner, last_i, x - .085, .40 if kit.WEB else .08)
        i += [(x - .085, inner(x - .085) + .075, .03), (x + .085, inner(x + .085) + .075, .03)]
        last_i = x + .085
    d += ends(outer, last_o, J4 - .08) + flange(J4, .08, .15, -1)
    i += along(inner, last_i, J4 - hair, .40 if kit.WEB else .08)
    out["turbine"] = d, i
    RING_BOLTS.append(("j4", J4 - .08, J4 + .08, outer(J4) + .078, 76))

    # Exhaust casing with the flange for the diffuser duct.
    e = flange(J4, .08, .15, 1) + ends(outer, J4 + .08, 4.50) + rib(4.50, outer) + ends(outer, 4.525, END - .09)
    e += [(END - .09, outer(END - .09), fillet), (END - .09, outer(END) + .15, .014, "machined"), (END, outer(END) + .15, .014, "machined")]
    out["exhaust"] = e, along(inner, J4 + hair, 5, .45 if kit.WEB else .1)[:-1] + [(5, 1.72), (5, 1.685, .01), (END, 1.688)]
    RING_BOLTS.append(("end", END - .09, None, outer(END) + .078, 76))
    return out


# The horizontal flange -------------------------------------------------------------------------------

def envelope(xs):
    """Outer edge of the horizontal flange: follows walls, belts and ring flanges, with soft shoulders."""
    def raw(x):
        r = outer(x) + .165 if x < J2 or x > J3 else 0
        for a, b, high in [(FRONT, -5.07, 1.965), (J1 - .075, J1 + .075, outer(J1) + .17), (J2 - .1, J2 + .05, outer(J2) + .18), (-.52, 1.90, BARREL + .15),
                           (J3 - .03, J3 + .1, outer(J3) + .17), (J4 - .08, J4 + .08, outer(J4) + .17), (END - .09, END, outer(END) + .17)] + [(x0 - .2, x0 + .2, outer(x0) + .165 + .10) for x0 in BELTS]:
            r = max(r, high - 1.3 * max(0, a - x, x - b))
        return r
    grid = [FRONT + (END - FRONT) * i / 1000 for i in range(1001)]
    r = [raw(x) for x in grid]
    for _ in range(3):
        r = [sum(r[max(0, i - 6):i + 7]) / len(r[max(0, i - 6):i + 7]) for i in range(len(r))]

    def edge(x):
        f = min(999.999, max(0, (x - FRONT) / (END - FRONT) * 1000)); i = int(f)
        return r[i] + (r[i + 1] - r[i]) * (f - i)
    return edge


def simplify(p, tol):
    """Drop the points a straight line can do without."""
    if len(p) < 3:
        return p
    (ax, ay), (bx, by) = p[0], p[-1]; d = hypot(bx - ax, by - ay)
    far, i = max((abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / d, i) for i, (x, y) in enumerate(p))
    return [p[0], p[-1]] if far < tol else simplify(p[:i + 1], tol)[:-1] + simplify(p[i:], tol)


def split_flange(outlines, bins, bolts):
    wall, edge = [], envelope(None)
    for name in ("inlet", "compressor", "barrel", "turbine", "exhaust"):
        for p in outlines[name]:
            wall.append((max(p[0], wall[-1][0] if wall else FRONT), p[1]))
    rim = simplify([(FRONT + (END - FRONT) * i / 400, edge(FRONT + (END - FRONT) * i / 400)) for i in range(401)], .006 if kit.WEB else .0015)
    stations = [wall[0]]                                     # (x, radius of the wall), with the bends of the outer edge put in between
    for (ax, ar), (bx, br) in zip(wall, wall[1:]):
        stations += [(x, ar + (br - ar) * (x - ax) / (bx - ax)) for x, _ in rim if ax + .004 < x < bx - .004] + [(bx, br)]

    def section(x, r):
        """Across the flange, from the wall outwards along the joint and back along the top: (radius, height)."""
        e, c = edge(x), .012
        round_ = [(e, HALF - .02), (e - .02, HALF)] if kit.WEB else [(e - .02 + .02 * cos(pi / 2 * i / 4), HALF - .02 + .02 * sin(pi / 2 * i / 4)) for i in range(5)]
        return [(r, .0015), (e - c, .0015), (e, c)] + round_ + [(r - .014, HALF)]

    def loft(side, up):
        rows = [[(x, side * q, up * h) for q, h in section(x, r)] for x, r in stations]; k = len(rows[0])
        faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
        mats = ["steel"] + ["paint"] * (k - 2) + [None]      # None: the hidden side in the wall, left out
        return solid([p for r in rows for p in r], faces + [tuple(range(k - 1, -1, -1)), tuple(range((len(rows) - 1) * k, len(rows) * k))], mats * (len(rows) - 1) + ["paint", "paint"])
    size = .040
    path, spans = [], [(FRONT + .10, J1 - .215), (J1 + .075, J2 - .085), (J2 + .04, J3 - .04), (J3 + .085, J4 - .08), (J4 + .08, END - .09)]
    for a, b in spans:
        a, b, m = a + .075, b - .075, 200
        line = [(a + (b - a) * i / m, edge(a + (b - a) * i / m) - .072) for i in range(m + 1)]
        lengths = [0]
        for p, q in zip(line, line[1:]):
            lengths.append(lengths[-1] + hypot(q[0] - p[0], q[1] - p[1]))
        n = round(lengths[-1] / .175)
        for k in range(n + 1):
            i = min(range(m + 1), key=lambda i: abs(lengths[i] - lengths[-1] * k / n)); path.append(line[i])
    head = nut(size, 0 if kit.WEB else 2)
    q = 8 if kit.WEB else 20                                 # bolt holes, seen when the casing is open: a dark disc on the joint face
    hole = [(.026 * cos(2 * pi * i / q), -.026 * sin(2 * pi * i / q), 0) for i in range(q)], [tuple(range(q))], ["dark"]
    for part, start, sweep in kit.SHELLS:
        for angle, side in ((90, -1), (270, 1)):
            for up in (1, -1):                               # the upper half lies just above the joint, the lower just below
                inside = angle + (2 if (angle == 90) == (up < 0) else -2)
                if not holds(start, sweep, inside, 1):
                    continue
                bins[part].add(loft(side, up))
                flip = Matrix.Identity(4) if up > 0 else Matrix.Rotation(pi, 4, "X")
                for x, r in path:
                    bolts[part].add(head, T(x, side * r, up * HALF), flip, Matrix.Rotation(.26, 4, "Z"))
                    if len(kit.SHELLS) > 1:
                        bolts[part].add(hole, T(x, side * r, up * .0006), flip)


# Things that stand on the casing ---------------------------------------------------------------------

def top_of(outlines):
    """The outer radius at x, read from the drawn outlines."""
    lines = [[(p[0], p[1]) for p in o] for o in outlines.values()]

    def f(x):
        best = 0
        for l in lines:
            for (a, r), (b, q) in zip(l, l[1:]):
                if min(a, b) <= x <= max(a, b):
                    best = max(best, r + (q - r) * (x - a) / (b - a) if b != a else max(r, q))
        return best
    return f


def lug(n):
    """A lifting eye: a cast plate with a hole, in the plane of the axis."""
    hole, head, z0, foot = .062, .135, .19, .20
    outline = []
    for i in range(n):
        a = 2 * pi * i / n; c, s = cos(a), sin(a)
        reach = head
        if s < .25:                                          # below the head the sides run down to the foot
            side = (foot - head) / (z0 + .05)
            reach = min((z0 + .05) / -s if s < -1e-6 else 9, head * hypot(1, side) / max(1e-6, abs(c) + s * side) if abs(c) + s * side > 1e-6 else 9)
        outline.append((reach * c, z0 + reach * s))
    ring_ = [(hole * cos(2 * pi * i / n), z0 + hole * sin(2 * pi * i / n)) for i in range(n)]
    t, v, f = .045, [], []
    for y in (-t, t):
        v += [(x, y, z) for x, z in outline] + [(x, y, z) for x, z in ring_]
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return solid(v, f, "paint")


def stub(high, n):
    """A short bleed pipe with its flange, open, standing on the belt."""
    bore, wall, rim = .105, .135, .215
    out = [(wall + .05, -.03), (wall + .012, .03, .03), (wall, .06), (wall, high - .055, .02), (rim, high - .055, .008), (rim, high, .008, "steel"), (bore, high, .012), (bore, .02), (bore, -.03)]
    pipe = spin(rounded(out, 2 if kit.WEB else 4), n, "paint", True)
    return [pipe, spin([(bore + .002, .035), (bore + .002, .045)], n, "dark")]


def port(high, size, n):
    """A machined boss with a hexagon plug (borescope hole)."""
    boss = spin([(1.35 * size, -.03), (1.35 * size, .4 * high), (1.25 * size, high, "steel")], n)
    six = [(.72 * size * cos(pi / 3 * i), .72 * size * sin(pi / 3 * i)) for i in range(6)]
    return [boss, plate(six, high - .002, high + .7 * size, "dark")]


def hull(points):
    points = sorted(set((round(x, 5), round(y, 5)) for x, y in points))

    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return half(points) + half(points[::-1])


GROUND = -2.25                                               # the lowest point of the model, less .02


def support(b, bolts, x, r):
    """Two legs under the casing, each with a pin (the casing grows when it is hot), on one sole beam."""
    n, spread = 10 if kit.WEB else 28, 38
    lie = Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))          # outline (y, z) with its thickness along x
    disc = lambda y, z, q: [(y + q * cos(2 * pi * i / n), z + q * sin(2 * pi * i / n)) for i in range(n)]
    for side in (-1, 1):
        at = 180 + side * spread                             # side -1: towards the camera
        b.add(turn(rounded([(x - .24, r - .02), (x - .24, r + .045, .015), (x + .24, r + .045, .015), (x + .24, r - .02)]), at - 12, 24, 96 if kit.WEB else 256, cap="paint"))
        y, z = side * (r + .04) * sin(radians(spread)) * 1.04, -r * cos(radians(spread)) - .36
        foot = lambda a: (side * r * sin(radians(a)), -r * cos(radians(a)))
        ear = hull([foot(spread - 9), foot(spread + 9)] + disc(y, z, .125))
        for lo in (-.165, .095):
            b.add(plate(ear, lo, lo + .07), lie)
        leg = hull(disc(y, z, .125) + [(y - .24, GROUND + .10), (y + .24, GROUND + .10)])
        b.add(plate(leg, -.085, .085), lie)
        b.add(spin([(.062, -.20), (.062, .20, "steel")], n, "steel"), T(x, y, z), AFT)
        b.add(spin([(.095, -.19), (.095, .19)], n, "dark"), T(x, y, z), AFT)
        b.add(plate([(x - .27, y - .34), (x + .27, y - .34), (x + .27, y + .34), (x - .27, y + .34)], GROUND + .05, GROUND + .105))
        for dx in (-.19, .19):
            for dy in (-.27, .27):
                bolts.add(nut(.045, 0 if kit.WEB else 2), T(x + dx, y + dy, GROUND + .105))
    reach = (r + .04) * sin(radians(spread)) * 1.04 + .40
    b.add(plate([(x - .30, -reach), (x + .30, -reach), (x + .30, reach), (x - .30, reach)], GROUND - .02, GROUND + .052))


def bolt_in_cut(b, angle, front, back, ends_, r, size):
    """Where the cut meets a ring flange, one bolt is left whole in its hole, as in a museum piece."""
    a, z = front if front is not None else ends_[0], back if back is not None else ends_[1]
    b.add(spin([(.021, a), (.021, z)], 28, "steel"), turned(angle), T(0, 0, r), AFT)
    for x, way in ((front, FORE), (back, AFT)):
        if x is not None:
            b.add(nut(size), turned(angle), T(x, 0, r), way, Matrix.Rotation(pi / 6, 4, "Z"))
    hole = plate([(a + .002, r - .029), (z - .002, r - .029), (z - .002, r + .029), (a + .002, r + .029)], -.0022, .0022, "dark")
    b.add(hole, turned(angle), Matrix.Rotation(pi / 2, 4, "X"))


def build():
    web = kit.WEB
    RING_BOLTS.clear()
    outlines = {k: rounded(o + i[::-1], split=len(o)) for k, (o, i) in sections().items()}      # outside front to back, inside back to front
    parts = [p for p, _, _ in kit.SHELLS]
    body = {p: Bin(f"casing.{p}", p, "casing") for p in parts}
    flats = {p: Bin(f"split.{p}", p, "flange") for p in parts}
    bolts = {p: Bin(f"splitbolts.{p}", p, "bolt") for p in parts}
    ports = {p: Bin(f"ports.{p}", p, "port") for p in parts}
    feet = {p: Bin(f"feet.{p}", p, "support") for p in parts}
    pipes = {p: Bin(f"bleed.{p}", p, "pipe") for p in parts}
    lining = {p: Bin(f"lining.{p}", p, "casing") for p in parts}
    eyes = {p: Bin(f"eyes.{p}", p, "lifting eye") for p in parts}
    segments = 72 if web else 240

    # Walls.
    for part, start, sweep in kit.SHELLS:
        for o, i in outlines.values():
            inside = [(x, r, m or "casting") for x, r, m in i]                 # bare metal within, paint without
            body[part].add(turn(o + inside, start, sweep, segments))
        hp = [(p[0], p[1]) for p in along(inner, .42, 1.04, .16 if web else .06)]
        ring_ = hp + rounded([(1.04, inner(1.04) + .10, .02), (.68, 1.10, .04), (.675, 1.42, .05), (.74, 1.505), (.53, 1.505), (.595, 1.42, .05), (.59, 1.10, .04), (.42, inner(.42) + .10, .02)])
        body[part].add(turn(ring_, start, sweep, segments, "casting"))

        # Gas-side lining where no blade row brings its own wall: hot and coloured behind the high-pressure blades, bare sheet
        # in front of the first low-pressure vanes and through the exhaust.
        step = .3 if web else .08
        for a, b, mat in ((.803, 1.002, "gas"), (2.084, 2.126, "alloy"), (3.940, 4.998, "alloy")):
            line = along(lambda x: casing(S(x)), a, b, step)
            back = [(x, r + .029, "-" if web else mat) for x, r in line[::-1]]
            lining[part].add(turn(line + back[:-1] + [back[-1][:2]], start, sweep, segments, mat, "steel"))

    # Horizontal flange, ring flange bolts.
    split_flange({k: o for k, (o, _) in outlines.items()}, flats, bolts)
    for name, front, back, r, count in RING_BOLTS:
        size = .040
        one = []
        for x, way in ((front, FORE), (back, AFT)):
            if x is not None:
                m = T(x, 0, r) @ way
                one += [([m @ Vector(p) for p in v], f, mats) for v, f, mats in nut(size, 1 if web else 2, not web)]
        free = degrees((HALF + .055) / r)
        angles = [a for a in (360 / count * (i + .5) for i in range(count)) if abs((a % 180) - 90) > free]
        if kit.SHELLS is kit.CUTAWAY:
            for part, start, sweep in kit.SHELLS:
                for cut in (start, start + sweep):
                    angles = [a for a in angles if abs((a - cut + 180) % 360 - 180) > 252 / count]
                    bolt_in_cut(bolts[part], cut, front, back, {"front": (0, -5.07), "j2": (0, J2 + .07), "j3": (J3 - .07, 0), "end": (0, END - .01)}.get(name), r, size)
        if web and name in ("front", "j4"):                  # the next flange has as many bolts: one mesh for both
            waiting = one; continue
        if web and name in ("j1", "end"):
            one = waiting + one
        around(f"bolts.{name}", "bolt", one, Matrix.Identity(4), angles, degrees(.055 / r))

    # Single parts, each on the shell that carries its angle.
    top = top_of({k: o for k, (o, _) in outlines.items()})

    def on(bins, angle, room=6):
        return [bins[p] for p, start, sweep in kit.SHELLS if holds(start, sweep, angle, room)]
    for x in (-3.50, .635, 3.31):
        for b in on(eyes, 0):
            b.add(lug(18 if web else 56), T(x, 0, top(x)))
    for x in BELTS:
        for b in on(pipes, 133):
            b.add(stub(.27, 20 if web else 56), turned(133), T(x, 0, top(x) - .004))
            for i in range(8):
                a = pi / 4 * (i + .5)
                b.add(nut(.026, 0 if web else 2, False), turned(133), T(x + .175 * cos(a), .175 * sin(a), top(x) + .266))
    for angle in (42, 155, 335):
        for x in (-3.45, -2.50, -2.14, -1.35, -1.02, 2.32, 2.86, 3.31, 3.82):
            for b in on(ports, angle):
                b.add(port(.05, .042, 10 if web else 28), turned(angle), T(x, 0, outer(x) - .004))
    for i in range(12):
        for b in on(ports, 15 + 30 * i, 3):
            b.add(port(.03, .06, 12 if web else 32), turned(15 + 30 * i), T(.635, 0, BARREL + .035))
    for p, start, sweep in kit.SHELLS:
        if holds(start, sweep, 180, 60) and kit.SHELLS is not kit.CUTAWAY:      # the picture leaves the feet out: they would cost a fifth of its size
            support(feet[p], bolts[p], -4.86, outer(-4.86)); support(feet[p], bolts[p], 4.72, outer(4.72))

    emit_twins(body, .006); emit_twins(flats); emit_twins(lining)
    for group, edge in ((feet, .012), (eyes, .010), (bolts, 0), (ports, 0), (pipes, 0)):
        for b in group.values():
            b.emit(edge)
