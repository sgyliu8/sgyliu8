"""Both annular burners: hood, premix burners, tiled chambers, the mixing section with its lances, flames and fuel lines.

Every repeated part is built once at the top of the engine (angle 0) in the frame x (along the axis), t (sideways, the way
angles grow) and r (radius). The picture's cut goes through the axis of a burner: 20 burners stand 18 degrees apart and
the opening is six steps wide, so both cut faces show one burner in section.
"""
import bmesh
import kit
from kit import *
from shape import pchip

COUNT = 20                                                   # burners, and lances of the second burner
STEP = 360 / COUNT
RB = .985                                                    # radius of the burner axes
PLATE = -.365                                                # x of the first front plate, gas side
MOUTH, THROAT = .116, .033                                   # premix cone: radius at its mouth and at its narrow end
CONE = (-.630, PLATE - .012)
SHIFT = .0150                                                # how far the two half shells are moved apart
RL, STEP2 = .895, 1.500                                      # second burner: radius of the lance tips, x of the step
BARREL = 1.62                                                # outside of the housing around the burners
PORT1, PORT2 = -.325, 1.290                                  # x of the bosses for the fuel lines
MAIN1, MAIN2, RM = -.105, 1.510, 1.840                       # the two ring manifolds

# Gas side of the walls: x, r
OUT1 = pchip([(-.42, 1.180), (-.15, 1.192), (.0, 1.165), (.14, 1.065), (.28, .966), (.42, .943)])
IN1 = pchip([(-.42, .792), (-.20, .762), (.0, .722), (.20, .688), (.42, .680)])
MIXO = pchip([(1.0, 1.007), (1.04, 1.020), (1.16, 1.034), (1.30, 1.036), (1.52, 1.036)])
MIXI = pchip([(1.04, .680), (1.13, .722), (1.24, .752), (1.52, .756)])
OUT2 = pchip([(1.49, 1.246), (1.72, 1.250), (1.86, 1.196), (2.0, 1.090), (2.12, 1.037)])
IN2 = lambda x: .680



# Building one part from simple bodies ------------------------------------------------------------

def norm(v):
    return Vector(v).normalized()


def polar(x, a, r):
    a = radians(a)
    return (x, -r * sin(a), r * cos(a))


def at(x, t, r):
    return Vector((x, -t, r))


class Part:
    """Collects bodies, each with its material, and becomes one object."""
    def __init__(self):
        self.v, self.f, self.m, self.mats = [], [], [], []

    def add(self, verts, faces, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        b = len(self.v)
        self.v += [tuple(p) for p in verts]
        for i, face in enumerate(faces):
            self.f.append(tuple(b + q for q in face))
            self.m.append(self.mats.index(mat))
        return self

    def loft(self, loops, mat, caps=True, first=None):
        """Closed loops of equal length joined to a skin. `first`: (number of loop edges, material) for the leading edges."""
        k, n = len(loops[0]), len(loops)
        verts = [p for loop in loops for p in loop]
        quad = lambda i, j: (i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
        b = len(self.v)
        ends = [tuple(range(k - 1, -1, -1)), tuple(range((n - 1) * k, n * k))] if caps else []
        cut = first[0] if first else 0
        self.add(verts, [quad(i, j) for i in range(n - 1) for j in range(cut, k)] + ends, mat)
        if cut:
            if first[1] not in self.mats:
                self.mats.append(first[1])
            for i in range(n - 1):
                for j in range(cut):
                    self.f.append(tuple(b + q for q in quad(i, j))); self.m.append(self.mats.index(first[1]))
        return self

    def sector(self, profile, a0, a1, n, mat, first=None):
        """A closed profile [(x, r)] turned from angle a0 to a1."""
        return self.loft([[polar(x, a0 + (a1 - a0) * i / n, r) for x, r in profile] for i in range(n + 1)], mat, True, first)

    def turn(self, profile, origin, axis, n, mat, closed=False):
        """Turn [(distance along axis, radius)] about any axis. Ends are capped unless the profile is `closed`."""
        z = norm(axis); u = norm(z.cross(Vector((0, 1, 0)) if abs(z.y) < .9 else Vector((1, 0, 0)))); w = z.cross(u)
        o = Vector(origin)
        loops = [[o + z * d + (u * cos(2 * pi * i / n) + w * sin(2 * pi * i / n)) * max(q, 1e-5) for i in range(n)] for d, q in profile]
        return self.loft(loops + loops[:1], mat, False) if closed else self.loft(loops, mat)

    def pipe(self, points, radius, n, mat):
        pts = [Vector(p) for p in points]
        u, loops = None, []
        for i, p in enumerate(pts):
            d = norm(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            u = norm(d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0)))) if u is None else norm(u - d * u.dot(d))
            w = d.cross(u)
            loops.append([p + (u * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * radius for j in range(n)])
        return self.loft(loops, mat)

    def box(self, x, t, r, mat):
        """x, t, r: (from, to)"""
        self.loft([[at(x[0], a, b) for a, b in zip((t[0], t[1], t[1], t[0]), (r[0], r[0], r[1], r[1]))],
                   [at(x[1], a, b) for a, b in zip((t[0], t[1], t[1], t[0]), (r[0], r[0], r[1], r[1]))]], mat)
        return self

    def nut(self, origin, axis, size, height, mat="dark"):
        return self.turn([(0, size), (height * .85, size), (height, size * .86)] if not kit.WEB else [(0, size), (height, size)], origin, axis, 6, mat)

    def dots(self, points, radius, mat="hole", n=8):
        """Holes, drawn as dark discs just above the surface. points: (place, normal)."""
        for p, d in points:
            z = norm(d); u = norm(z.cross(Vector((0, 1, 0)) if abs(z.y) < .9 else Vector((1, 0, 0)))); w = z.cross(u)
            c = Vector(p) + z * .0012
            self.add([c + (u * cos(2 * pi * i / n) + w * sin(2 * pi * i / n)) * radius for i in range(n)] + [c - z * .004], 
                     [tuple(range(n))] + [((i + 1) % n, i, n) for i in range(n)], mat)
        return self

    def object(self, name, called, smooth=35, round_edges=0., segments=2, wind=True):
        o = kit.mesh(name, self.v, self.f, self.mats[0], "casing", smooth)
        assert len(o.data.polygons) == len(self.f), name
        for m in self.mats[1:]:
            o.data.materials.append(kit.material(m) if isinstance(m, str) else m)
        o.data.polygons.foreach_set("material_index", self.m)
        if wind:
            outward(o)
        if round_edges and not kit.WEB:
            bevel(o, round_edges, segments, 40); settle(o)
        return kind(o, called)


def settle(o):
    """Apply the modifiers once, so that all copies share one mesh."""
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dep))
    old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name; bpy.data.meshes.remove(old)


def rounded(points, radius, k):
    """A path with its corners rounded."""
    pts = [Vector(p) for p in points]; out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        q = min(radius, (a - b).length * .5, (c - b).length * .5)
        p0, p1 = b + norm(a - b) * q, b + norm(c - b) * q
        out += [p0 * (1 - u) ** 2 + b * 2 * u * (1 - u) + p1 * u * u for u in (i / k for i in range(k + 1))]
    return out + [pts[-1]]


# Setting parts into the shells -------------------------------------------------------------------

def opened():
    return kit.SHELLS is kit.CUTAWAY or len(kit.SHELLS) == 1


# The browser gets few objects: there all parts of one kind and one ring rule are welded into one before they are set.
WAITING = {}
ALIKE = {"flange": "liner"}                # drawn together with these
PLAIN = {"burner": {"copper": "copper", "*": "alloy"}, "hood": {"*": "steel"}, "liner": {"*": "alloy", "gas": "gas"}, "mixer": {"ceramic": "ceramic", "*": "gas"},
         "lance": {"ceramic": "ceramic", "*": "steel"}, "pipe": {"paint": "steel"}, "flange": {}, "flame": {}}


def wait(o, rule):
    called = ALIKE.get(o["kind"], o["kind"])
    WAITING.setdefault((rule, called, o.name if called == "flame" else ""), []).append(o)
    return []


def weld():
    for (rule, called, name), objects in WAITING.items():
        p, plain = Part(), PLAIN[called]
        for o in objects:
            names = [plain.get(m.name, plain.get("*", m.name)) for m in o.data.materials]
            groups = {}
            for f in o.data.polygons:
                groups.setdefault(names[f.material_index], []).append(tuple(f.vertices))
            for m, faces in groups.items():
                used = sorted({i for f in faces for i in f}); new = {i: k for k, i in enumerate(used)}
                p.add([o.data.vertices[i].co for i in used], [tuple(new[i] for i in f) for f in faces], m)
            bpy.data.objects.remove(o)
        o = p.object(name or f"{called}{rule or ''}", called, None if called == "flame" else 35, wind=False)
        if rule:
            shell_ring(o, rule, kit.SHELLS[0][1] + 180 / rule, margin=.5)
            continue
        base = o.name
        for i, (part, start, sweep) in enumerate(kit.SHELLS):  # both halves are the same mesh, half a turn apart
            c = o if i == 0 else o.copy()
            if i:
                bpy.context.scene.collection.objects.link(c)
            c.name, c["part"], c["ring"] = f"{base}.{part}", part, [(start - kit.SHELLS[0][1]) % 360]
            c.matrix_world = Matrix.Rotation(radians(c["ring"][0]), 4, "X")
    WAITING.clear()


def around(o, count):
    """Parts that lie side by side between the edges of each shell (tiles)."""
    if kit.WEB:
        return wait(o, count)
    return shell_ring(o, count, kit.SHELLS[0][1] + 180 / count, margin=.5)


def halve(o, side):
    """Saw a part at the plane through the engine axis and keep the side t > 0 (side=1) or t < 0 (side=-1)."""
    b = bmesh.new(); b.from_mesh(o.data)
    n = len(o.data.materials); o.data.materials.append(kit.material("cut"))
    r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-6, plane_co=(0, 0, 0), plane_no=(0, side, 0), clear_outer=True)
    edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and len(e.link_faces) == 1]
    new = bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=edges, normal=(0, side, 0))["geom"]
    for f in new:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index, f.smooth = n, False
            if f.normal.y * side < 0:
                f.normal_flip()
    b.to_mesh(o.data); b.free()
    return o


def seated(o, count=COUNT, sawn=True):
    """Parts on the burner axes. In the picture one stands on each cut face: sawn in half, or left whole."""
    if not opened():
        return around(o, count)
    (part, start, sweep), base, out = kit.SHELLS[0], o.name, []
    for side, a in ((1, start), (-1, start + sweep)):
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
        c.name, c["part"] = f"{base}.{'low' if side > 0 else 'high'}", part
        if sawn:
            halve(c, side)
        c["ring"] = [a]; c.matrix_world = Matrix.Rotation(radians(a), 4, "X"); out.append(c)
    return out + shell_ring(o, count, start, margin=1)


def turned(name, profile, mat, called, hot=None, **more):
    """A turned standing part; its two cut faces are bright. hot: (material, 1 or -1) for the side that looks outwards or inwards."""
    if kit.WEB:
        more.pop("margin", 0)
        out = [lathe(name, profile, mat, "casing", kit.SHELLS[0][1], kit.SHELLS[0][2], **more)]
    else:
        out = kit.shell_lathe(name, profile, mat, **more)
    for o in out:
        if hot:
            o.data.materials.append(hot[0])
            for p in o.data.polygons:
                y, z = p.center.y, p.center.z
                p.material_index = int((p.normal.y * y + p.normal.z * z) * hot[1] > .3 * (y * y + z * z) ** .5)
        if opened():
            o.data.materials.append(kit.material("cut")); n = len(o.data.materials) - 1
            for p in o.data.polygons:
                if abs(p.normal.x) < 1e-3 and all(abs(p.normal.y * o.data.vertices[i].co.y + p.normal.z * o.data.vertices[i].co.z) < 1e-4 for i in p.vertices):
                    p.material_index = n
    kind(out, called)
    return wait(out[0], 0) if kit.WEB else out


# Walls -------------------------------------------------------------------------------------------

def line(f, a, b, n):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def offset(pts, d):
    """The same line moved sideways: d > 0 away from the axis."""
    out = []
    for i, (x, r) in enumerate(pts):
        (xa, ra), (xb, rb) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        l = ((xb - xa) ** 2 + (rb - ra) ** 2) ** .5
        out.append((x - (rb - ra) / l * d, r + (xb - xa) / l * d))
    return out


def sheet(pts, d0, d1):
    return offset(pts, d0) + offset(pts, d1)[::-1]


THICK, RIB, AIR, SKIN = .013, .006, .034, .042               # tile, its cooling ribs, distance of the cooling sheet and its outside


def tile(p, f, side, a, b, angle, gas, screws=2):
    """One wall tile between x = a and b, `angle` degrees wide, gas side towards f. side: +1 outer wall, -1 inner wall."""
    gap, n = .0035, fine(8, .4)
    g = line(f, a + gap, b - gap, n)
    if kit.WEB:
        cold = offset(g, side * THICK)[::-1]
    else:                                                    # cooling ribs across the flow, on the cold side
        m, cold = 9, []
        fineline = line(f, a + gap, b - gap, 4 * m)
        low, high = offset(fineline, side * THICK), offset(fineline, side * (THICK + RIB))
        for i in range(4 * m + 1):
            here, there = (high, low) if i % 4 in (1, 2) else (low, high)
            if i % 4 == 1: cold.append(low[i])
            cold.append(here[i])
            if i % 4 == 2: cold.append(low[i])
        cold = cold[::-1]
    r = f((a + b) / 2)
    half = angle / 2 - degrees(gap / r)
    p.sector(g + cold, -half, half, fine(6, .5), gas if kit.WEB else "alloy", (n, gas))
    if kit.WEB:
        return
    for i in range(screws):                                  # screw heads in the gas side, nuts behind the cooling sheet
        u = .2 + .6 * i / max(1, screws - 1)
        for t in (-.62, .62):
            x = a + (b - a) * u
            (x0, r0), (x1, r1) = offset(line(f, x - .001, x + .001, 2), 0)[1], offset(line(f, x - .001, x + .001, 2), -side * .1)[1]
            c, d = Vector(polar(x0, half * t, r0)), norm(Vector(polar(x1, half * t, r1)) - Vector(polar(x0, half * t, r0)))
            p.turn([(-.004, .0085), (.0016, .0085), (.0026, .0065)], c, d, 12, "steel")
            p.dots([(c + d * .0022, d)], .0034, n=6)


def chamber(name, fo, fi, rows_o, rows_i, gas):
    """The wall tiles of one combustion chamber. rows: x of the seams, outer and inner wall."""
    p = Part()
    for x, y in zip(rows_o, rows_o[1:]):
        tile(p, fo, 1, x, y, 12, gas)
    around(p.object(name + ".tiles.outer", "liner", 35, .0016), 30)
    p = Part()
    for x, y in zip(rows_i, rows_i[1:]):
        tile(p, fi, -1, x, y, 18, gas)
    around(p.object(name + ".tiles.inner", "liner", 35, .0016), 20)


def impinge(name, f, a, b, count=30, rows=16):
    """The hole pattern of the cooling sheet, seen from outside."""
    p, half = Part(), 180 / count
    pts = offset(line(f, a, b, rows), SKIN); far = offset(line(f, a, b, rows), SKIN + .1)
    for i, ((x0, r0), (x1, r1)) in enumerate(zip(pts, far)):
        for j in range(5):
            w = -half + 2 * half * (j + .25 + .5 * (i % 2)) / 5
            p.dots([(polar(x0, w, r0), Vector(polar(x1, w, r1)) - Vector(polar(x0, w, r0)))], .0065, n=8)
    around(p.object(name, "liner"), count)


def panel(p, x, thick, r0, r1, angle, hole, centre, mat, back, gap=.004):
    """A piece of a front plate with a round hole for the burner; the gas side looks downstream."""
    m = fine(8, .5)
    half = angle / 2 - degrees(gap / centre)
    edge = [(half * (2 * i / m - 1), r1 - gap) for i in range(m)] + [(half, r1 - gap + (r0 - r1 + 2 * gap) * i / m) for i in range(m)] + \
           [(half * (1 - 2 * i / m), r0 + gap) for i in range(m)] + [(-half, r0 + gap + (r1 - r0 - 2 * gap) * i / m) for i in range(m)]
    rim = [Vector(polar(0, a, r)) for a, r in edge]
    c = Vector((0, 0, centre))
    ring_ = [c + norm(q - c) * hole for q in rim]
    loops = [[q + Vector((d, 0, 0)) for q in loop] for loop, d in ((ring_, x), (rim, x), (rim, x - thick), (ring_, x - thick), (ring_, x))]
    k = len(rim)
    p.loft(loops[:2], mat, False).loft(loops[1:], back, False)


# First burner ------------------------------------------------------------------------------------

def premix():
    """One burner: two half cones moved apart sideways, so that air enters through two long slots and swirls."""
    p = Part()
    x0, x1 = CONE
    m, n, thick, lip = fine(10, .2), fine(18, .45), .0045, .030
    c = Vector((0, 0, RB))
    place = lambda x, u, w: c + Vector((x, u, w))            # u sideways, w up

    def outline(x, turn):
        k = (x - x0) / (x1 - x0)
        q = THROAT + (MOUTH - THROAT) * k
        l = lip * (.45 + .55 * k)
        arc = [(SHIFT + (q + thick) * cos(pi * i / n), (q + thick) * sin(pi * i / n)) for i in range(n + 1)]
        arc += [(SHIFT + q * cos(pi * i / n), q * sin(pi * i / n)) for i in range(n, -1, -1)]
        loop = [(SHIFT + q, -l), (SHIFT + q + thick, -l)] + arc
        return [place(x, turn * u, turn * w) for u, w in loop]
    for turn in (1, -1):
        p.loft([outline(x0 + (x1 - x0) * i / m, turn) for i in range(m + 1)], "alloy")
        # fuel channel along the slot, and its row of tiny holes just where the air comes in
        edge = lambda x, out, down: place(x, turn * (SHIFT + THROAT + (MOUTH - THROAT) * (x - x0) / (x1 - x0) + out), turn * down)
        l = lambda x: lip * (.45 + .55 * (x - x0) / (x1 - x0))
        p.pipe([edge(x, .0085, -l(x) + .007) for x in ((x0 - .012, x1 - .035) if kit.WEB else (x0 - .012, x0 + .03, x0 + .12, x1 - .035))], .0062, fine(10, .4), "copper")
        if not kit.WEB:
            xs = [x0 + .035 + (x1 - x0 - .065) * i / 11 for i in range(12)]
            p.dots([(edge(x, -.0002, .004), (0, -turn, 0)) for x in xs], .0032, n=8)
            p.dots([(edge(x, .0145, -l(x) + .007), (0, turn, 0)) for x in xs], .0024, n=6)
    q = fine(40, .4)
    # round collar at the mouth
    p.turn([(-.030, MOUTH - .004), (-.030, MOUTH + .024), (-.020, MOUTH + .029), (-.002, MOUTH + .029), (.004, MOUTH + .025), (.010, MOUTH + .019),
            (.010, MOUTH + .011), (.002, MOUTH + .006)] if not kit.WEB else [(-.030, MOUTH - .004), (-.030, MOUTH + .029), (.008, MOUTH + .024), (.008, MOUTH + .009)],
           at(PLATE, 0, RB), (1, 0, 0), q, "alloy", closed=True)
    return p.object("burner", "burner", 35)


def heart():
    """The head at the narrow end of a burner, with the pilot lance through its middle."""
    p, x0 = Part(), CONE[0]
    p.turn([(-.050, .020), (-.050, .040), (-.012, .040), (-.012, .050), (.004, .050), (.004, .034)], at(x0, 0, RB), (1, 0, 0), fine(28, .4), "steel")
    p.turn([(-.068, .012), (-.068, .022), (-.050, .022), (-.050, .0125), (.060, .0125), (.072, .0105), (.088, .005)], at(x0, 0, RB), (1, 0, 0), fine(18, .4), "steel")
    if not kit.WEB:
        p.dots([(at(x0 + .066, .0118 * cos(a), RB + .0118 * sin(a)), (.2, -cos(a), sin(a))) for a in (2 * pi * i / 8 for i in range(8))], .0022, n=6)
        for i in range(6):
            a = 2 * pi * i / 6 + .5
            p.nut(at(x0 - .012, .0445 * cos(a), RB + .0445 * sin(a)), (-1, 0, 0), .0045, .005)
    return p.object("burner.head", "burner", 35)


def first(gas):
    r0, r1 = IN1(PLATE), OUT1(PLATE)
    seated(premix())
    seated(heart(), sawn=False)
    p = Part()                                               # front plate: heat shield towards the flame, carrier behind it
    panel(p, PLATE, .014, r0, r1, STEP, MOUTH + .021, RB, gas, gas if kit.WEB else "alloy")
    if not kit.WEB:
        half = STEP / 2
        spots = [(a, r) for r in (r0 + .025, r0 + .055, r1 - .055, r1 - .025) for a in [half * (2 * (i + .5) / 9 - 1) for i in range(9)]
                 if (Vector(polar(0, a, r)) - Vector((0, 0, RB))).length > MOUTH + .037]
        p.dots([(polar(PLATE, a, r), (1, 0, 0)) for a, r in spots], .0036, n=8)
    seated(p.object("shield1", "liner", 35, .0016))
    p = Part()                                               # in the browser one piece with the burner: one draw call less
    panel(p, PLATE - .026, .010, r0 - .02, r1 + .03, STEP, MOUTH + .010, RB, "steel", "steel", .0)
    seated(p.object("carrier1", "burner" if kit.WEB else "hood", 35))
    chamber("chamber1", OUT1, IN1, [PLATE + .004, -.195, .0, .205, .415], [PLATE + .004, -.125, .145, .415], gas)

    n = fine(40, .4)
    a, b = PLATE - .026, .415
    lo, li = line(OUT1, a, b, n), line(IN1, a, b, n)
    turned("sheet1.outer", sheet(lo, AIR, SKIN), "alloy", "liner", segments=160)
    if not kit.WEB:
        impinge("holes1", OUT1, PLATE + .03, .33, rows=17)
    turned("sheet1.inner", sheet(li, -SKIN, -AIR), "alloy", "liner", segments=128)
    # hood around the burners: open towards the compressor, its lips rolled
    k = fine(14, .5)
    cowl = pchip([(-.565, 1.126), (-.530, 1.170), (-.465, 1.204), (-.391, 1.2165)])
    bell = pchip([(-.555, .818), (-.525, .788), (-.465, .766), (-.391, .753)])
    lip = lambda x, r, q: [(x + q * cos(w), r + q * sin(w)) for w in [2 * pi * i / fine(14, .5) for i in range(fine(14, .5))]]
    turned("hood.outer", sheet(line(cowl, -.565, -.391, k), 0, .009), "steel", "hood", segments=160)
    turned("hood.inner", sheet(line(bell, -.555, -.391, k), -.009, 0), "steel", "hood", segments=128)
    turned("hood.lip.outer", lip(-.568, 1.129, .0115), "steel", "hood", segments=160)
    turned("hood.lip.inner", lip(-.558, .814, .0115), "steel", "hood", segments=128)
    # the compressor blows into the widening room in front of the hood; inside, a cover keeps the air off the shaft
    cover = pchip([(-.738, .741), (-.62, .735), (-.45, .706), (-.2, .674), (.1, .636), (.41, .618)])
    turned("cover1", sheet(line(cover, -.738, .41, fine(24)), -.014, 0), "steel", "liner", segments=128)
    turned("rim1", [(.372, .986), (.372, 1.045), (.396, 1.045), (.396, .986)], "steel", "flange", segments=160)


# Second burner -----------------------------------------------------------------------------------

def wedge(p, x, a, r, width, length, height, side, mat):
    """Vortex generator: a tetrahedron on the wall; its ramp rises downstream to a sharp upright edge."""
    foot = r + side * .004                                   # let into the wall a little
    v = [polar(x, a - width / 2, foot), polar(x, a + width / 2, foot), polar(x + length, a, foot), polar(x + length, a, r - side * height)]
    p.add(v, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], mat)


def lance():
    """One fuel lance: round stem from outside, streamlined strut across the hot gas, tip pointing downstream."""
    p = Part()
    n = fine(14, .5)

    def leaf(r, chord, thick):
        ks = [(1 - cos(pi * i / n)) / 2 for i in range(n + 1)]
        half = lambda k: 5 * thick * chord * (.2969 * k ** .5 - .126 * k - .3516 * k ** 2 + .2843 * k ** 3 - .1015 * k ** 4) + .0008
        pts = [(k, half(k)) for k in ks] + [(k, -half(k)) for k in reversed(ks[1:-1])]
        return [at(PORT2 - .035 + chord * k, t, r) for k, t in pts]
    p.loft([leaf(r, c, q) for r, c, q in ((MIXO(PORT2) + .010, .118, .30), (1.00, .110, .30), (.95, .104, .29), (RL + .004, .100, .28))], "ceramic")
    q = fine(20, .5)
    body = [(-.052, .001), (-.048, .009), (-.036, .0165), (-.012, .0205), (.040, .0215), (.095, .0195), (.128, .0150), (.150, .0100), (.153, .001)]
    p.turn(body if not kit.WEB else body[::2], at(PORT2, 0, RL), (1, 0, 0), q, "alloy")
    p.turn([(0, .040), (.010, .040), (.014, .034), (.014, .020)], at(PORT2 + .012, 0, MIXO(PORT2) + SKIN - .002), (0, 0, 1), q, "steel")
    p.pipe([at(PORT2 + .012, 0, MIXO(PORT2) + .01), at(PORT2 + .012, 0, BARREL + .05)], .0195, q, "steel")
    if not kit.WEB:
        p.dots([(at(PORT2 + .112, .0178 * cos(a), RL + .0178 * sin(a)), (.12, -cos(a), sin(a))) for a in (2 * pi * i / 8 + .4 for i in range(8))], .0034, n=8)
        p.dots([(at(PORT2 + .1525, 0, RL), (1, 0, 0))], .0042, n=8)
    return p.object("lance", "lance", 35)


def second(gas):
    n = fine(24, .4)
    mo, mi = line(MIXO, 1.006, STEP2, n), line(MIXI, 1.045, STEP2, n)
    turned("mixer.outer", sheet(mo, 0, .016), "alloy", "mixer", (gas, -1), segments=160)
    turned("mixer.inner", sheet(mi, -.016, 0), "alloy", "mixer", (gas, 1), segments=128)
    turned("mixer.sheet", sheet(line(MIXO, 1.06, STEP2 - .03, n), AIR, SKIN), "alloy", "liner", segments=160)
    p = Part()
    for t in (-.25, .25):
        wedge(p, 1.085, STEP * t, MIXO(1.17), 6.0, .150, .088, 1, "ceramic")
        wedge(p, 1.120, STEP * t, MIXI(1.17), 7.6, .125, .070, -1, "ceramic")
    around(p.object("vortex", "mixer", 20, .0022), COUNT)
    seated(lance(), sawn=False)
    p = Part()                                               # the step: heat shields that look downstream
    for a, b in ((MIXO(STEP2) - .000, OUT2(STEP2)), (.680, MIXI(STEP2))):
        half = 9 - degrees(.0035 / b)
        p.sector([(STEP2 + .012, a + .003), (STEP2 + .012, b - .003), (STEP2 - .002, b - .003), (STEP2 - .002, a + .003)], -half, half, fine(8, .4), gas if kit.WEB else "alloy", (1, gas))
        if not kit.WEB:
            rows = [a + (b - a) * (i + .5) / 4 for i in range(4)] if b - a > .1 else [(a + b) / 2]
            p.dots([(polar(STEP2 + .012, 9 * (2 * (i + .5 + .25 * (-1) ** j) / 9 - 1), r), (1, 0, 0)) for j, r in enumerate(rows) for i in range(9)], .0036, n=8)
    around(p.object("shield2", "liner", 35, .0016), COUNT)
    turned("carrier2", [(STEP2 - .012, 1.055), (STEP2 - .012, 1.292), (STEP2 - .024, 1.292), (STEP2 - .024, 1.055)], "alloy", "liner", segments=160)
    chamber("chamber2", OUT2, IN2, [STEP2 + .016, 1.72, 1.90, 2.070], [STEP2 + .016, 1.81, 2.115], gas)
    turned("sheet2.outer", sheet(line(OUT2, STEP2 - .012, 2.046, fine(30, .4)), AIR, SKIN), "alloy", "liner", segments=160)
    if not kit.WEB:
        impinge("holes2", OUT2, STEP2 + .03, 2.03, rows=13)
        impinge("holes3", MIXO, 1.09, 1.22, rows=3)
        impinge("holes4", MIXO, 1.36, 1.44, rows=2)
        hangers()
    turned("sheet2.inner", sheet(line(IN2, STEP2 - .012, 2.115, 2), -SKIN, -AIR), "alloy", "liner", segments=128)
    turned("cover2", [(1.05, .612), (1.05, .626), (2.11, .626), (2.11, .612)], "steel", "liner", segments=128)
    turned("rim2", [(2.020, OUT2(2.020) + .044), (2.020, 1.170), (2.042, 1.170), (2.042, OUT2(2.042) + .044)], "steel", "flange", segments=160)


def hangers():
    """Links that hang the chambers in the pressure barrel: an eye on the liner, a bar, an eye on the housing."""
    p = Part()
    for x, foot in ((-.225, OUT1(-.225) + SKIN), (1.62, OUT2(1.62) + SKIN)):
        top = 1.500
        p.box((x - .045, x + .045), (-.032, .032), (foot - .006, foot + .010), "steel")
        p.box((x - .045, x + .045), (-.032, .032), (top - .012, top + .010), "steel")
        for r, way in ((foot + .034, -1), (top - .036, 1)):
            for t in (-.017, .017):
                p.box((x - .016, x + .016), (t - .005, t + .005), tuple(sorted((r - way * .018, r + way * .034))), "steel")
            p.turn([(-.030, .0095), (.030, .0095)], at(x, 0, r), (0, 1, 0), 16, "dark")
        p.box((x - .013, x + .013), (-.0095, .0095), (foot + .014, top - .016), "vane")
    around(p.object("hangers", "strut", 35, .002), 20)


# Flames ------------------------------------------------------------------------------------------

def glow(name, stops, strength):
    """Flame for the picture: adds light and hides nothing. It fades towards its rim, as a thin glowing gas does."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; t.nodes.clear()
    new = lambda k: t.nodes.new("ShaderNode" + k)
    out, both, clear, light, face, inv, pw, dim, power, geo, xyz, span, ramp = (new(k) for k in (
        "OutputMaterial", "AddShader", "BsdfTransparent", "Emission", "LayerWeight", "Math", "Math", "Math", "Math", "NewGeometry", "SeparateXYZ", "MapRange", "ValToRGB"))
    a, b = stops[0][0], stops[-1][0]
    span.inputs["From Min"].default_value, span.inputs["From Max"].default_value = a, b
    e = ramp.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for one, (x, code, k) in zip(e, stops):
        one.position, one.color = (x - a) / (b - a), (*srgb(code)[:3], k)
    face.inputs["Blend"].default_value = .5
    inv.operation, pw.operation, dim.operation, power.operation = "SUBTRACT", "POWER", "MULTIPLY", "MULTIPLY"
    inv.inputs[0].default_value, pw.inputs[1].default_value, power.inputs[1].default_value = 1, 1.6, strength
    t.links.new(face.outputs["Facing"], inv.inputs[1]); t.links.new(inv.outputs[0], pw.inputs[0])
    t.links.new(pw.outputs[0], dim.inputs[0]); t.links.new(ramp.outputs["Alpha"], dim.inputs[1])
    t.links.new(dim.outputs[0], power.inputs[0]); t.links.new(power.outputs[0], light.inputs["Strength"])
    t.links.new(geo.outputs["Position"], xyz.inputs[0]); t.links.new(xyz.outputs["X"], span.inputs["Value"])
    t.links.new(span.outputs["Result"], ramp.inputs["Fac"]); t.links.new(ramp.outputs["Color"], light.inputs["Color"])
    t.links.new(clear.outputs[0], both.inputs[0]); t.links.new(light.outputs[0], both.inputs[1]); t.links.new(both.outputs[0], out.inputs["Surface"])
    return m


def tongue(name, mat, shape, centre, tall=1., lobes=5, depth=.20, twist=1.1, size=1.):
    """A tapered tongue of flame along `centre(x)`; shape: [(x, radius)]."""
    f = pchip(shape); a, b = shape[0][0], shape[-1][0]
    n, k = fine(36, .24), fine(60, .17)
    loops = []
    for i in range(n + 1):
        x = a + (b - a) * i / n
        u = i / n
        rad = lambda w: max(1e-4, f(x)) * size * (1 + (0 if kit.WEB else depth) * u * (2 - u) * cos(lobes * (w - twist * 2 * pi * u / 2)))
        loops.append([at(x, rad(w) * cos(w), centre(x) + rad(w) * tall * sin(w)) for w in (2 * pi * j / k for j in range(k))])
    p = Part().loft(loops, mat)
    o = p.object(name, "flame", None)
    return o


def flames():
    if kit.WEB:
        a = b = "flame"
    else:
        a = glow("flame.1", [(-.375, "#7fa8ff", .35), (-.32, "#ffa030", .7), (-.21, "#ffa030", 1), (-.02, "#ff8414", .6), (.15, "#f86000", .0)], .55)
        b = glow("flame.2", [(1.52, "#ff8414", .0), (1.62, "#ffa030", .9), (1.76, "#ffa030", 1), (1.92, "#ff8414", .6), (2.06, "#f86000", .0)], .5)
        one = glow("flame.core1", [(-.370, "#8fb4ff", .5), (-.30, "#ffe6a0", 1), (-.17, "#ffd060", .8), (.00, "#ff9a20", 0)], 2.4)
        two = glow("flame.core2", [(1.56, "#ffb040", 0), (1.64, "#ffe6a0", 1), (1.78, "#ffd060", .8), (1.95, "#ff9a20", 0)], 2.4)
    c1 = pchip([(-.42, RB), (-.25, RB - .01), (0, .925), (.25, .84)])
    c2 = pchip([(1.4, RL), (1.6, .915), (1.8, .930), (2.1, .870)])
    s1 = [(-.375, .030), (-.32, .066), (-.24, .086), (-.11, .068), (.03, .032), (.15, .002)]
    s2 = [(1.525, .003), (1.58, .040), (1.68, .082), (1.80, .074), (1.94, .038), (2.06, .002)]
    seated(tongue("flame1", a, s1, c1, 1.12), sawn=False)
    seated(tongue("flame2", b, s2, c2, 1.45, lobes=4), sawn=False)
    if not kit.WEB:
        seated(tongue("flame1.core", one, [(-.370, .012), (-.31, .032), (-.23, .038), (-.12, .024), (.00, .002)], c1, 1.1, lobes=3), sawn=False)
        seated(tongue("flame2.core", two, [(1.565, .003), (1.62, .022), (1.72, .040), (1.82, .028), (1.95, .002)], c2, 1.4, lobes=3), sawn=False)


# Fuel lines --------------------------------------------------------------------------------------

def feed(p, port, main, inside):
    """From the ring manifold through a bolted boss into the engine."""
    q, k = fine(16, .4), fine(6, .4)
    boss = p if kit.WEB else Part()                          # the boss belongs to the housing and is sawn with it
    boss.turn([(-.030, .066), (.018, .066), (.024, .060), (.024, .020)] if not kit.WEB else [(-.02, .066), (.022, .064)], at(port, 0, BARREL), (0, 0, 1), fine(28, .4), "paint")
    p.turn([(.024, .054), (.040, .054), (.044, .050), (.044, .026), (.066, .026), (.070, .022)] if not kit.WEB else [(.022, .052), (.042, .052)], at(port, 0, BARREL), (0, 0, 1), fine(28, .4), "steel")
    if not kit.WEB:
        seated(boss.object("boss", "flange", 35))
        for i in range(6):
            a = 2 * pi * (i + .5) / 6
            p.nut(at(port + .041 * cos(a), .041 * sin(a), BARREL + .044), (0, 0, 1), .0075, .009)
        p.nut(at(port, 0, BARREL + .070), (0, 0, 1), .026, .024, "steel")
        s = 1 if main > port else -1
        p.nut(at(main - s * .046, 0, RM), (-s, 0, 0), .024, .022, "steel")
    p.pipe(rounded([at(main, 0, RM), at(port, 0, RM), at(port, 0, BARREL + .04)], .075, k), .0145, q, "copper")
    if inside:
        p.pipe(rounded(inside, .05, k), .0125, q, "steel")


def fuel():
    p = Part()
    feed(p, PORT1, MAIN1, [at(PORT1, 0, BARREL + .05), at(PORT1, 0, 1.360), at(-.659, 0, 1.095), at(-.659, 0, RB + .03)])
    if not kit.WEB:                                          # sleeve where the line enters the hood
        a, b = at(PORT1, 0, 1.360), at(-.659, 0, 1.095)
        p.turn([(-.018, .013), (-.018, .021), (.018, .021), (.018, .013)], a + (b - a) * .645, b - a, 24, "steel")
    seated(p.object("feed1", "pipe", 35), sawn=False)
    p = Part()
    feed(p, PORT2 + .012, MAIN2, None)
    seated(p.object("feed2", "pipe", 35), sawn=False)
    n = fine(20, .5)
    for i, x in enumerate((MAIN1, MAIN2)):
        turned(f"main{i + 1}", [(x + .046 * cos(2 * pi * j / n), RM + .046 * sin(2 * pi * j / n)) for j in range(n)], "copper", "pipe",
               margin=3.2 if opened() else 0, segments=160)
        if opened():                                         # dished ends: the manifold stops just behind its last branch
            p = Part()
            for a, way in ((kit.SHELLS[0][1] - 3.2, 1), (sum(kit.SHELLS[0][1:]) + 3.2, -1)):
                o, d = Vector(polar(x, a, RM)), Vector((0, cos(radians(a)), sin(radians(a)))) * way
                p.turn([(-.006, .046), (-.006, .0495), (.008, .0495), (.008, .046)], o, d, 40, "steel", closed=True)
                p.turn([(-.01, .0455)] + [(.022 * sin(w), .0455 * cos(w)) for w in (pi / 2 * i / 8 for i in range(9))], o, d, 40, "copper")
            p.object(f"main{i + 1}.ends", "pipe", 35)["part"] = kit.SHELLS[0][0]
    supply()
    if kit.WEB:
        return
    p = Part()                                               # saddles that carry the manifolds
    for x in (MAIN1, MAIN2):
        p.box((x - .012, x + .012), (-.018, .018), (BARREL - .01, RM - .035), "steel")
        p.box((x - .055, x + .055), (-.030, .030), (BARREL - .02, BARREL + .014), "steel")
        if not kit.WEB:
            p.turn([(-.016, .047), (-.016, .054), (.016, .054), (.016, .047)], at(x, 0, RM), (0, 1, 0), 28, "steel", closed=True)
            for s in (-1, 1):
                p.nut(at(x + s * .036, 0, BARREL + .014), (0, 0, 1), .010, .010)
    around(p.object("saddle", "pipe", 35, .0025), 10)


def supply(angle=151):
    """One flanged supply pipe for each manifold, hanging from the lower half."""
    for part, start, sweep in kit.SHELLS:
        if not 0 < (angle - start) % 360 < sweep:
            continue
        p = Part(); q = fine(28, .5)
        for x in (MAIN1, MAIN2):
            o, up = at(x, 0, RM), (0, 0, 1)
            p.turn([(.0, .040), (.215, .040)], o, up, q, "copper")
            p.turn([(.040, .058), (.052, .058), (.066, .044), (.066, .040)][::-1], o, up, q, "steel")
            p.turn([(.200, .042), (.215, .048), (.222, .092), (.248, .092), (.248, .034)], o, up, q, "steel")
            p.turn([(.250, .092), (.276, .092), (.278, .088), (.278, .034)], o, up, q, "steel")
            for i in range(8):
                a = 2 * pi * (i + .5) / 8
                for d, s in ((.278, 1), (.222, -1)):
                    p.nut(at(x + .072 * cos(a), .072 * sin(a), RM + d), (0, 0, s), .011, .012)
        o = p.object("supply", "flange", 35)
        o["part"] = part; o["ring"] = [angle]; o.matrix_world = Matrix.Rotation(radians(angle), 4, "X")


def build():
    WAITING.clear()
    gas = heat_material("gas", **kit.GAS)
    first(gas)
    second(gas)
    flames()
    fuel()
    weld()
