"""One journal bearing with five tilting pads as an exhibit that opens: shaft, pads, oil bars, housing in two halves, end plates, seals.

Drawn in millimetres for a 450 mm shaft and pads 315 mm wide; 1 unit of the file is 500 mm. The shaft turns about the x axis, so
everything that stands still sits a little higher than the shaft: LOW is how far the shaft has sunk between the two lower pads.
Angles as in kit.lathe(): 0 is up, 90 is towards the camera (-y), and the shaft turns that way. The sizes follow a published
500 mm test bearing with the same proportions; the oil gap is the only thing that is not true to scale. It is GAP times wider,
clearance, preload, sinking and tilt all alike, so each wedge has its measured shape.

    python exhibit_journal.py OUT.glb
"""
from exhibits import *                                       # first: it starts bpy, which brings bmesh along
import bmesh

MM, NAME = 1 / 500, "journal"
SHAFT, HALF = 225., 157.5                                    # radius of the shaft, half the width of the pads
GAP = 50                                                     # the oil gap is drawn so many times wider
CLEAR, LOOSE, LOW = .27 * GAP, .27 / (1 - .54) * GAP, 10.5   # radial clearance at the pivots, clearance of a pad's own curve, sinking of the shaft
PIVOTS, TILT = [0, 72, 144, 216, 288], [3.4, 3.6, 1.3, 3.6, 4.6]      # degrees. The tilts give about the film thickness measured on every pad
FRONT, BACK = -.60 * 56, .40 * 56                            # the edges of a pad, seen from its pivot
FACE = SHAFT + LOOSE; SPINE = FACE + 65; LINING = 2.5        # radii in a pad's own frame: white metal, back; thickness of the white metal
REST = SHAFT + CLEAR + 65 + 12.5                             # where the pivots touch the housing, from the middle of the bearing
BORE, OUTSIDE, END = 326., 410., 196.                        # housing: hole, outside, half its length
FLOOR, ROOF, BAND = 380., 398., 405.                         # the oil channel inside it: floor and roof; the shallow band that shows from outside where it runs
GAPS = [p + BACK + 8 for p in PIVOTS]                        # the oil bars stand in the middle between two pads
LIFT_OFF, DROP = (0, 0, 1.15), (-.45, 0, -1.05)              # ways out of the upper half and of the lower half of the front plate
INLET, WIRES, HOSE = 130, (118, 258), 13                     # where the oil and the sensor wires pass the housing; the lift oil: so far behind the pivot
SIDE = 177.                                                  # hoses and drain slots lie in the rooms beside the pads, here
BOLTS, BOLT_RING = [18, 54, 90, 126, 162], 368.             # of an end plate, from the joint
MATERIALS.update(polished=("#cdd2d8", 1, .20, {}), brass=("#c8a657", 1, .36, {}), braid=("#8b929a", .8, .50, {}))

turn_x = lambda q: np.array(Matrix.Rotation(radians(q), 4, "X"))
move = lambda x, y, z: np.array(Matrix.Translation((x, y, z)))
STAND = move(0, 0, LOW)                                      # the middle of the bearing
PADS = [STAND @ turn_x(p) @ move(0, 0, REST) @ turn_x(t) @ move(0, 0, -SPINE - 12.5) for p, t in zip(PIVOTS, TILT)]      # each pad rolls on its line of contact
apply = lambda m, v: np.asarray(v, float) @ m[:3, :3].T + m[:3, 3]
polar = lambda x, r, a: np.stack([q * 1. for q in np.broadcast_arrays(x, -np.asarray(r) * np.sin(np.radians(a)), np.asarray(r) * np.cos(np.radians(a)))], -1)


# Bodies in millimetres ----------------------------------------------------------------------------

def body(verts, faces, mat=0):
    """A closed body as a scratch object, outside out."""
    me = bpy.data.meshes.new("scratch"); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-4)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for f in b.faces: f.material_index = mat
    b.to_mesh(me); b.free()
    for i in range(4): me.materials.append(bpy.data.materials.get(f"number {i}") or bpy.data.materials.new(f"number {i}"))      # faces keep their numbers when bodies are cut
    o = bpy.data.objects.new("scratch", me); bpy.context.scene.collection.objects.link(o); return o


def skinned(rings, mat=0, closed=False):
    """Skin over rings of points. closed: the last ring joins the first, without caps."""
    k, n = len(rings[0]), len(rings)
    f = [(j * k + i, j * k + (i + 1) % k, (j + 1) % n * k + (i + 1) % k, (j + 1) % n * k + i) for j in range(n if closed else n - 1) for i in range(k)]
    return body(np.concatenate(rings), f + ([] if closed else [tuple(range(k)), tuple(range((n - 1) * k, n * k))]), mat)


def turned_body(profile, start=0., sweep=360., n=96, mat=0):
    """A turned part: profile [(x, r), ...] closed, or from the axis to the axis."""
    p = np.array(profile, float); full = sweep >= 360
    return skinned([polar(p[:, 0], p[:, 1], start + sweep * i / n) for i in range(n if full else n + 1)], mat, full)


def bar(outline, stations, edge=0., mat=0):
    """An outline (y, z) drawn along x, with a small bevel at both ends."""
    o = np.asarray(outline, float); small = inset(o, edge) if edge else o; a, *mid, b = stations
    at = lambda l, x: np.column_stack([np.full(len(l), x), l])
    return skinned([at(small, a)] + ([at(o, a + edge)] if edge else []) + [at(o, x) for x in mid] + ([at(o, b - edge)] if edge else []) + [at(small, b)], mat)


def rod(start, way, steps, n=20, mat=0, closed=False, phase=.5):
    """A turned part about any line: steps are (distance along it, radius)."""
    d = unit(np.array(way, float)); u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); w = np.cross(d, u); q = 2 * pi * (np.arange(n) + phase) / n
    return skinned([np.asarray(start, float) + d * h + r * (np.outer(np.cos(q), u) + np.outer(np.sin(q), w)) for h, r in steps], mat, closed)


def post(x, a, steps, **more):
    """The same along the radius at the angle a: steps are (radius from the middle of the bearing, size)."""
    return rod((x, 0, 0), polar(0, 1, a), steps, **more)


def hose(points, size, n=10, mat=0, wave=None):
    """A pipe along a line. wave: the skin has ribs so far apart."""
    p = np.asarray(points, float)
    if wave: p = path(p, 1 + 2 * round(np.linalg.norm(np.diff(p, axis=0), axis=1).sum() / wave))
    d = unit(np.gradient(p, axis=0)); u = unit(np.cross(d[0], (.3, 1, .2))); rings, q = [], 2 * pi * np.arange(n) / n
    for i in range(len(p)):
        u = unit(u - (u @ d[i]) * d[i]); w = np.cross(d[i], u); r = size * (1 + (.06 * (-1) ** i if wave else 0))
        rings.append(p[i] + r * (np.outer(np.cos(q), u) + np.outer(np.sin(q), w)))
    return skinned(rings, mat)


def carve(o, tools, how="DIFFERENCE"):
    """Cut the tools out of a body, or weld them on. The cut faces keep the material number of the tool."""
    for t in tools:
        m = o.modifiers.new("cut", "BOOLEAN"); m.operation, m.object, m.solver, m.material_mode = how, t, "EXACT", "INDEX"
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for q in (o, *tools): bpy.data.objects.remove(q)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-3); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=2e-3); b.to_mesh(me); b.free()
    new = bpy.data.objects.new("scratch", me); bpy.context.scene.collection.objects.link(new); return new


def put(part, *bodies, round_=(), drop=None, smooth=38, tint=1.):
    """Move scratch bodies into the part. round_: radii of true cylinders about x, whose normals then come from the circle and not from
    the uneven faces that the cuts leave. drop(middles): faces that nobody can see."""
    for o in bodies:
        me = o.data; v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        faces, mats = [tuple(p.vertices) for p in me.polygons], [p.material_index for p in me.polygons]
        if drop:
            gone = drop(np.array([v[list(f)].mean(0) for f in faces]), np.array([p.normal[:] for p in me.polygons]))
            faces, mats = [f for f, g in zip(faces, gone) if not g], [m for m, g in zip(mats, gone) if not g]
        for m in sorted(set(mats)):
            part.add(v * MM, [f for f, q in zip(faces, mats) if q == m], mat=m, smooth=smooth, tint=tint)
            p, n = part.v[-1], part.n[-1]; r = np.maximum(np.hypot(p[:, 1], p[:, 2]), 1e-9); out = np.stack([0 * r, p[:, 1] / r, p[:, 2] / r], -1); along = (n * out).sum(1)
            on = np.any([np.abs(r - q * MM) < 8e-4 for q in round_], axis=0) & (np.abs(along) > .955) if len(round_) else np.zeros(len(p), bool)
            n[on] = out[on] * np.sign(along[on])[:, None]
        bpy.data.objects.remove(o)


def stand(o, m, lid=None, **more):
    """Put a finished object in its place (m in millimetres), and note its way out."""
    q = np.array(m, float); q[:3, 3] *= MM; o.matrix_world = Matrix(q)
    if lid: o["lid"] = list(lid)
    for k, v in more.items(): o[k] = v
    return o


def again(o, name, m, lid=None, **more):
    """The same mesh once more: the file stores it once."""
    c = bpy.data.objects.new(f"{NAME}.{name}", o.data); bpy.context.scene.collection.objects.link(c); c["part"], c["kind"], c["spins"], c["same"] = NAME, o["kind"], 0, 1
    return stand(c, m, lid, **more)


def made(name, mats, what, fill, m=STAND, lid=None, **more):
    """One object: fill(part) puts its bodies in."""
    p = Part(); fill(p); return stand(p.done(name, mats, NAME, what), m, lid, **more)


# The shaft ----------------------------------------------------------------------------------------

def the_shaft():
    """A piece of the shaft, cut on both sides: journal, a groove that throws the oil off, land of the seal, fillet and shoulder."""
    half = [(246, 0), (246, 38), (270, 38), (281, 52), (284, 52), (284, 208), (280.5, 212), (257.4, 212), (251, 214.6), (248.4, 221), (248.4, 223.6), (247, 225),
            (190, 225), (187, 221), (179, 221), (176, 225), (140, 225), (70, 225)]
    o = turned_body([(-x, r) for x, r in half] + [(0, 225)] + half[::-1], n=72)
    cuts = []
    for s in (-1, 1):                                        # a key slot for the speed sensor and two scribed lines: one sees the shaft turn
        slot = [(-8, 203), (8, 203), (8, 230), (-8, 230)]; cuts.append(bar(slot, sorted((s * 262, s * 300)), 0, 2))
        for a in (90, 270):
            line = np.array([(-1.4, 74), (1.4, 74), (1.4, 200), (-1.4, 200)]) @ np.array([[cos(radians(a)), sin(radians(a))], [-sin(radians(a)), cos(radians(a))]])
            cuts.append(bar(line, sorted((s * 282.9, s * 295)), 0, 2))
    o = carve(o, cuts)
    for p in o.data.polygons:
        x = abs(p.center[0]); p.material_index = 3 if p.material_index == 2 else 1 if x > 245.9 and np.hypot(*p.center[1:]) < 211 else 2 if x < 176 else 0
    p = Part(); put(p, o, round_=(225, 212)); o = p.done("shaft", ["steel", "cut", "polished", "hole"], NAME, "shaft"); o["spin"] = True


# The pads -----------------------------------------------------------------------------------------

def bend(p, r, q, k=5):
    """A round corner in (angle in degrees, radius): from p over the corner to q."""
    t = np.linspace(0, 1, k + 1)[:, None]; p, r, q = map(np.array, (p, r, q)); return list(p * (1 - t) ** 2 + 2 * r * t * (1 - t) + q * t * t)


def pads():
    """Steel body, white metal and pivot of each pad, in the frame of the pad: 0 is its pivot, the middle is that of its curve."""
    deg = lambda s, r: degrees(s / r); arc = lambda r, a, b, n=26: [(q, r) for q in np.linspace(a, b, n + 1)]
    e, l = deg(9, FACE), deg(LINING, FACE); steel, deep = FACE + LINING, FACE + 18
    nose = bend((FRONT + l, FACE + 9), (FRONT + l, steel), (FRONT + e, steel))
    lining = [(FRONT, deep), *bend((FRONT, FACE + 9), (FRONT, FACE), (FRONT + e, FACE)), *arc(FACE, FRONT + e, BACK - deg(1.5, FACE))[1:], (BACK, FACE + 1.2), (BACK, steel), *arc(steel, BACK, FRONT + e)[1:-1], *nose[::-1], (FRONT + l, deep)]
    c = deg(7, SPINE); back = [*bend((BACK, SPINE - 7), (BACK, SPINE), (BACK - c, SPINE), 3), *arc(SPINE, BACK - c, FRONT + c)[1:-1], *bend((FRONT + c, SPINE), (FRONT, SPINE), (FRONT, SPINE - 7), 3)]
    whole = [(FRONT, deep), (FRONT + l, deep), *nose, *arc(steel, FRONT + e, BACK)[1:], (BACK, FACE + 34), *back, (FRONT, FACE + 40)]
    yz = lambda l: polar(0, np.array(l)[:, 1], np.array(l)[:, 0])[:, 1:]; along = [-HALF, -105, -52, 0, 52, 105, HALF]
    seam = lambda c, n: (np.abs(np.hypot(c[:, 1], c[:, 2]) - steel) < .6) & (np.abs(n[:, 0]) < .5)      # white metal hides the steel behind it, and the other way round
    sensors = [(FRONT + .75 * (BACK - FRONT) + s * deg(5.5, FACE), FACE + LINING + 5) for s in (-1, 1)]      # at three quarters of the way, 5 mm below the white metal

    def block(loaded):
        side = np.array([(-32, SPINE - 3), (32, SPINE - 3), (32, SPINE + 9), (-32, SPINE + 9)]); cuts = [bar(side, (-HALF - 9, HALF + 9))]
        for s in (-1, 1) if loaded else ():                  # an open notch for the pin in the housing, wide enough to let the pad tilt
            q = np.linspace(0, pi, 9); u = np.concatenate([np.stack([-13.5 * np.cos(q), SPINE - 21 - 13.5 * np.sin(q)], -1), [(13.5, SPINE + 9), (-13.5, SPINE + 9)]])
            o = bar(u, sorted((s * (HALF - 25), s * (HALF + 9)))); o.data.transform(Matrix(turn_x(-12))); cuts.append(o)
        cuts += [rod(polar(-HALF - 5, r, a), (1, 0, 0), [(0, 3.2), (45, 3.2)], 12, 1) for a, r in sensors]
        if not loaded: cuts += [post(x, a, [(SPINE - 30, 7), (SPINE - 2, 7), (SPINE + 2, 11)], n=16) for x, a in ((-80, 13), (80, -22))]      # threads for the lifting gear
        return carve(bar(yz(whole), along, 1.6), cuts)

    def soft(loaded):
        o = bar(yz(lining), along, .7)
        if not loaded: return o
        lip = rounded([(-46, -28, 14), (46, -28, 14), (46, 28, 14), (-46, 28, 14)], 5)      # the pocket of the lift oil, above the pivot
        return carve(o, [skinned([polar(lip[:, 0] * k, r, np.degrees(lip[:, 1] * k / FACE)) for r, k in ((FACE - 9, 1), (FACE, 1), (FACE + 1.7, .955))]), post(0, 0, [(FACE - 1, 4), (FACE + 2.3, 4)], n=14, mat=1)])

    def pivot(p):
        y = np.linspace(-30, 30, 13); crown = [(v, SPINE + 12.5 - v * v / 360) for v in y]
        put(p, bar(rounded([(30, SPINE - .5, 1), *[(a, b) for a, b in crown[::-1]], (-30, SPINE - .5, 1)]), (-150, 150), 2.5), smooth=25)
        put(p, bar([(-31, SPINE - 3), (31, SPINE - 3), (31, SPINE - .4), (-31, SPINE - .4)], (-153, 153), mat=1))

    def pins(p):                                             # they stand in the lower half of the housing and keep the two lower pads from sliding
        for m in PADS[2:4]:
            for s in (-1, 1):
                x, y, z = apply(np.linalg.inv(STAND) @ m, polar(s * (HALF - 12.5), SPINE - 21, -12)); r = np.hypot(y, z)
                put(p, post(x, degrees(atan2(-y, z)), [(r - 3.5, 6.5), (r - 2, 8), (BORE + 5, 8)], n=14))
    made("locking pins", ["cut"], "locking pin", pins)

    first = {}
    for i, m in enumerate(PADS):
        loaded = i in (2, 3); n = {"pad": i + 1}
        for what, name, mats, fill in (("bearing pad", "pad", ["steel", "hole"], lambda p: put(p, block(loaded), round_=(SPINE,), drop=seam)),
                                       ("white metal", "white metal", ["babbitt", "hole"], lambda p: put(p, soft(loaded), round_=(FACE,), drop=seam)),
                                       ("pivot", "pivot", ["cut", "brass"], pivot)):
            key = (name, loaded and name != "pivot")
            if key in first: again(first[key], f"{name} {i + 1}", m, **n)
            else: first[key] = made(f"{name} {i + 1}", mats, what, fill, m, **n)
    return sensors


def holders():
    """The upper pads hang on an arch at each end, by loose screws that let them tilt. Its feet stand in the lower half, so that the
    housing can be lifted off and the pads stay. Both arches are the same part: the screws lie evenly about the pivots."""
    def fill(p):
        put(p, turned_body([(-160, 269), (-161, 268), (-167, 268), (-168, 269), (-168, 290), (-167, 291), (-161, 291), (-160, 290)], -96.4, 192.8, 48), round_=(268, 291))
        for s in (-1, 1):
            foot = s * 93.5; put(p, turned_body([(-160.4, 287), (-167.6, 287), (-167.6, 314), (-187, 314), (-188, 315), (-188, BORE + 1), (-160.4, BORE + 1)], foot - 2.9, 5.8, 3), post(-178, foot, [(303, 8.3), (304.5, 9.8), (315, 9.8)], n=6, mat=1))
        for a in PIVOTS[:2] + PIVOTS[4:]:
            for t in (a - 17, a + 17):
                c = polar(-HALF + 1, 279.5, t); put(p, rod(c, (-1, 0, 0), [(0, 9), (4, 9)], 12), rod(c - (11.4, 0, 0), (-1, 0, 0), [(0, 10.8), (2, 10.8)], 14, 1), rod(c - (13.4, 0, 0), (-1, 0, 0), [(0, 9.6), (6.5, 9.6), (8, 8)], 6, 1))
    one = made("pad holder front", ["vane", "dark"], "support", fill); again(one, "pad holder rear", STAND @ np.diag([-1., -1., 1., 1.]))


# Oil bars, hoses, wires ---------------------------------------------------------------------------

def oil_bars():
    """One bar in each gap, screwed to the housing at both ends. Oil comes through its back and leaves by a row of holes towards the shaft."""
    right = [(14, 252, 4), (24, 275, 8), (26, BORE + 2)]; shape = rounded(right[::-1] + [(-y, *r) for y, *r in right], 3)

    def fill(p):
        o = carve(bar(shape, (-HALF, -80, 0, 80, HALF), 1.8), [rod((x, 0, 244), (0, 0, 1), [(0, 2.8), (17, 2.8)], 8, 1) for x in np.linspace(-140, 140, 19)])
        put(p, o, drop=lambda c, n: c[:, 2] > BORE)
        for s in (-1, 1):
            foot = rounded([(s * (HALF - 8), -22), (s * 186, -22, 9), (s * 186, 22, 9), (s * (HALF - 8), 22)], 4)
            put(p, skinned([np.column_stack([q, np.full(len(q), z)]) for q, z in ((inset(foot, 1.5), 305), (foot, 306.5), (foot, BORE + 2))]))
            head = carve(rod((s * 171, 0, 305), (0, 0, -1), [(0, 11), (10.8, 11), (12, 9.8)], 14, 2), [rod((s * 171, 0, 285), (0, 0, 1), [(0, 5.6), (15, 5.6)], 6, 1)])
            put(p, head)
    o = None
    for i, a in enumerate(GAPS):
        m, more = STAND @ turn_x(a), dict(lid=LIFT_OFF if cos(radians(a)) > 0 else None, gap=i + 1)      # the two upper bars hang in the upper half
        o = again(o, f"oil bar {i + 1}", m, **more) if o else made(f"oil bar {i + 1}", ["machined", "hole", "dark"], "oil spray bar", fill, m, **more)


def lift_path(i):
    """Middle line of the hose to a lower pad, from below the bearing to the end face of the pad."""
    a = PIVOTS[i] + HOSE; m = np.linalg.inv(STAND) @ PADS[i]; pad = lambda x, r: apply(m, polar(x, r, HOSE)); r = FACE + 42
    q = radians(180 - a); wide = [polar(-SIDE, 445, a) - 130 * np.array([0, np.sign(q) * (cos(t) - cos(q)), sin(abs(q)) - sin(abs(t))]) for t in (0, q / 3, q * 2 / 3)]      # a bend that a hose can take
    low = [(-SIDE, wide[0][1], z) for z in (-560, -515)]
    return np.concatenate([path([*low, *wide, polar(-SIDE, 445, a), polar(-SIDE, 425, a)], 34), path([polar(-SIDE, 420, a), polar(-SIDE, 340, a), pad(-SIDE, r + 24), pad(-SIDE, r + 3), pad(-SIDE + 1, r), pad(-SIDE + 6, r), pad(-HALF - 4, r)], 18)])


def hoses():
    """High-pressure oil for the pockets of the two lower pads: from below through the housing, then short to the end face of the pad."""
    for i in (2, 3):
        a = PIVOTS[i] + HOSE; line = lift_path(i); local = np.linalg.inv(STAND) @ PADS[i]; out, tip = apply(local, polar(np.array([-HALF, -HALF - 9]), FACE + 42, HOSE)); way = unit(tip - out)

        def fill(p):
            outer = line[np.hypot(line[:, 1], line[:, 2]) > 428]
            put(p, hose(outer, 9.5, 9, 0, 8.), smooth=60); put(p, hose(line[33::2], 7, 8), smooth=60)
            put(p, rod(outer[0], (0, 0, 1), [(-9, 6.5), (-9, 11.5), (12, 11.5), (13, 10.5)], 12, 1), post(-SIDE, a, [(OUTSIDE - 3, 15), (420, 15), (422, 13), (434, 11.5), (435, 10)], n=12, mat=1))
            put(p, rod(out, way, [(-2, 13.5), (9, 13.5), (10.2, 12)], 6, 1), rod(out, way, [(9, 9.5), (15, 9.5), (16, 8)], 12, 1))
        made(f"lift oil hose {i + 1}", ["braid", "dark"], "lift oil hose", fill, pad=i + 1)


def sparse(p, near=1.2):
    """The line without the points it can do without: none of them lies further than `near` from what is left."""
    if len(p) < 3: return p
    d = p[-1] - p[0]; w = p - p[0]; k = np.clip(w @ d / max(d @ d, 1e-9), 0, 1); far = np.linalg.norm(w - k[:, None] * d, axis=1); i = int(far.argmax())
    return p[[0, -1]] if far[i] < near else np.concatenate([sparse(p[:i + 1], near)[:-1], sparse(p[i:], near)])


def wire_paths(sensors):
    """Two thin wires per pad, out of its end face, along the end faces and out through a gland. Pad 1 has holes only."""
    out, x = {}, -HALF - 6
    for i, door in ((1, WIRES[0]), (2, WIRES[0]), (3, WIRES[1]), (4, WIRES[1])):
        m = np.linalg.inv(STAND) @ PADS[i]
        for j, (a, r) in enumerate(sensors):
            tip, near = apply(m, polar(np.array([-HALF + 20, -HALF - 3]), r, a)); here = PIVOTS[i] + a; way = np.sign(door - here); high = 257 + 4.4 * (j if way > 0 else 1 - j)
            place_ = door + (j - .5) * .8 - .35 * way; run = np.arange(here + 5 * way, place_ - 2 * way, 4 * way)
            out[i, j] = path([tip, near, polar(x, high - 3, here + 1.5 * way), *polar(x, high, run), polar(x, high + 6, place_), polar(x - 8, 292, place_), polar(-END + 11, 318, place_), polar(-END + 11, 470, place_)], 44)
    return out


def wires(sensors):
    lines = wire_paths(sensors)
    for i in (1, 2, 3, 4): made(f"thermocouple {i + 1}", ["copper"], "thermocouple wire", lambda p: put(p, *[hose(sparse(lines[i, j], .25), 1.5, 5) for j in (0, 1)], smooth=80), pad=i + 1)

    def fill(p):                                             # clips on the end faces of the pads, glands outside
        for i, turns in ((1, (13, 19)), (2, (-1, -21)), (3, (19,)), (4, (-1, -21))):
            for a in turns: o = bar([(-3.5, 252.5), (3.5, 252.5), (3.5, 266), (-3.5, 266)], (-HALF - 8.6, -HALF + 1), .8); o.data.transform(Matrix(turn_x(PIVOTS[i] + a))); put(p, o)
        put(p, *[post(-END + 11, a, s, n=k) for a in WIRES for s, k in (([(OUTSIDE - 3, 13), (418, 13), (419.5, 11.5)], 6), ([(418, 9), (430, 9), (432, 7)], 12))])
    made("wire clamps", ["dark"], "wire clamp", fill)


# The housing --------------------------------------------------------------------------------------

def housing(top):
    """Half of the ring: an oil channel in its wall, a drilling from it to every oil bar, flanges at the joint. The lower half also has the
    inlet, the way out for the oil, and the holes for hoses and wires."""
    m = [(-END, BORE + 2), (-END + 2, BORE), (-140, BORE), (0, BORE), (140, BORE), (END - 2, BORE), (END, BORE + 2), (END, OUTSIDE - 4), (END - 4, OUTSIDE), (48, OUTSIDE), (45, BAND), (-45, BAND),
         (-48, OUTSIDE), (-END + 4, OUTSIDE), (-END, OUTSIDE - 4)]
    up = 1 if top else -1; ring = turned_body(m, -89.93 if top else 90.07, 179.86, 42); weld, cuts = [], []
    for s in (-1, 1):
        plan = rounded([(-165, s * 392), (165, s * 392), (165, s * 482, 22), (-165, s * 482, 22)], 5)
        weld.append(skinned([np.column_stack([q, np.full(len(q), up * z)]) for q, z in ((plan, .4), (plan, 48), (inset(plan, 1), 51), (inset(plan, 4), 52))]))
        if not top:
            cuts += [rod((x, s * 446, 5), (0, 0, -1), [(4, 18), (7.5, 16), (48, 16)], 18) for x in (-120, 0, 120)]
    if not top: weld.append(post(0, INLET, [(BORE + 20, 60), (426, 60), (428, 58)], n=28))
    tunnel = [turned_body([(-37.5, FLOOR), (37.5, FLOOR), (37.5, ROOF), (-37.5, ROOF)], -91 if top else 89, 182, 42)]
    cuts += [post(0, a, [(BORE - 9, 11), (FLOOR + 9, 11)], n=14) for a in GAPS if (cos(radians(a)) > 0) == top]
    if not top:
        cuts += [post(0, INLET, [(FLOOR + 2, 36), (440, 36)], n=28)]
        cuts += [post(-SIDE, a, [(BORE - 9, 11), (OUTSIDE + 9, 11)], n=12) for a in (PIVOTS[2] + HOSE, PIVOTS[3] + HOSE)] + [post(-END + 11, a, [(BORE - 9, 6), (OUTSIDE + 9, 6)], n=8) for a in WIRES]
        cuts += [rod(polar(-END - 5, BOLT_RING, 90 + a), (1, 0, 0), [(4, 11), (6.5, 9), (28, 9)], 10) for a in BOLTS]
        for s in (-1, 1):
            for a, b in ((160.5, 168.5), (183, 194), (198, 211)):          # drain slots in the floor of the rooms beside the pads
                w = radians(b - a) / 2 * BORE; o = rounded([(-11, -w, 10), (11, -w, 10), (11, w, 10), (-11, w, 10)], 3)
                cuts.append(skinned([polar(s * SIDE + o[:, 0], r, (a + b) / 2 + np.degrees(o[:, 1] / BORE)) for r in (BORE - 9, OUTSIDE + 9)]))
    o = carve(carve(carve(ring, weld, "UNION"), tunnel), cuts); name = "top" if top else "bottom"
    made(f"housing {name}", ["vane"], "bearing housing", lambda p: put(p, o, round_=(BORE, OUTSIDE, FLOOR, ROOF, BAND)), lid=LIFT_OFF if top else None)

    def seats(p):                                            # hard plates on which the pads rock
        for a in PIVOTS:
            if (cos(radians(a)) > 0) != top: continue
            q = np.linspace(-7.2, 7.2, 9); l = np.concatenate([np.stack([0 * q + REST, q], -1), np.stack([0 * q + BORE + 4, q[::-1]], -1)])
            ring_ = lambda x, c: polar(x, l[:, 0] + c * (l[:, 0] < BORE), a + l[:, 1] * (1 - c / 80))
            put(p, skinned([ring_(-160, 1.5), ring_(-158.5, 0), ring_(158.5, 0), ring_(160, 1.5)]), drop=lambda c, n: np.hypot(c[:, 1], c[:, 2]) > BORE + 2)
    made(f"pivot seats {name}", ["dark"], "pivot seat", seats, lid=LIFT_OFF if top else None)


def joint():
    """Bolts and dowels at the joint, two eyes to lift the upper half by."""
    def bolts(p):
        for s in (-1, 1):
            for x in (-120, 0, 120):
                put(p, rod((x, s * 446, 52), (0, 0, 1), [(0, 28), (4, 28)], 20), rod((x, s * 446, 56), (0, 0, 1), [(0, 25.5), (15.5, 25.5), (18, 21.5)], 6))
                put(p, rod((x, s * 446, 0), (0, 0, -1), [(-52, 15), (34, 15), (37, 12.5)], 12))
    made("joint bolts", ["dark"], "joint bolt", bolts, lid=LIFT_OFF)
    made("dowels", ["cut"], "dowel pin", lambda p: put(p, *[rod((x, s * 446, -9), (0, 0, 1), [(0, 9), (30, 8.6), (33, 6)], 14) for s in (-1, 1) for x in (-60, 60)]))

    def eyes(p):
        for x in (-120, 120):
            q, w = 2 * pi * np.arange(18) / 18, 2 * pi * np.arange(8) / 8; z = OUTSIDE + 36
            put(p, skinned([np.column_stack([x + (22 + 6.5 * np.cos(w)) * cos(a), 6.5 * np.sin(w), z + (22 + 6.5 * np.cos(w)) * sin(a)]) for a in q], closed=True), smooth=60)
            put(p, post(x, 0, [(OUTSIDE - 3, 17), (416, 17), (418, 15), (423, 9)], n=14))
    made("lifting eyes", ["dark"], "lifting eye", eyes, lid=LIFT_OFF)


def end_plates():
    """A plate in two halves closes each end. A seal ring floats in its groove: it follows the shaft and touches only the oil."""
    mirror = np.diag([-1., -1., 1., 1.])
    plate = [(0, 400), (0, 245), (2, 243), (10, 243), (10, 284), (34, 284), (34, 243), (42.5, 243), (44, 244.5), (44, 288), (41, 292), (28, 294), (24, 296.5), (22, 301), (22, 398), (18, 402), (2, 402)]
    seal = [(11.5, 226.5), (15, 226.5), (16, 229.5), (18, 229.5), (19, 226.5), (25, 226.5), (26, 229.5), (28, 229.5), (29, 226.5), (32.5, 226.5), (32.5, 266), (11.5, 266)]
    half = lambda l, gap, n: turned_body([(-END - x, r) for x, r in l], -90 + gap, 180 - 2 * gap, n)

    def bolts(p):
        for a in BOLTS:
            c = polar(-END - 22, BOLT_RING, a - 90)
            put(p, rod(c, (-1, 0, 0), [(0, 18), (3, 18)], 14), rod(c - (3, 0, 0), (-1, 0, 0), [(0, 16.5), (10.5, 16.5), (12.5, 13.8)], 6))
    one = made("front plate top", ["machined"], "end plate", lambda p: put(p, half(plate, .07, 40), round_=(243, 402)), lid=LIFT_OFF)
    ring_ = made("front seal top", ["babbitt"], "oil seal", lambda p: put(p, half(seal, .15, 36), round_=(226.5, 266)), np.eye(4), lid=LIFT_OFF)
    nut = made("front plate bolts top", ["dark"], "plate bolt", bolts, lid=LIFT_OFF)
    for name, m, lid in (("front {} bottom", turn_x(180), DROP), ("rear {} top", mirror, LIFT_OFF), ("rear {} bottom", mirror @ turn_x(180), None)):
        again(one, name.format("plate"), STAND @ m, lid); again(ring_, name.format("seal"), m, lid); again(nut, name.format("plate bolts"), STAND @ m, lid)


def inlet():
    """The supply pipe on its flange; six bolts."""
    d = polar(0, 1, INLET); side = np.array([1., 0, 0]); other = np.cross(d, side)

    def fill(p):
        put(p, post(0, INLET, [(428, 36), (428, 74), (443, 74), (445, 72), (445, 45), (450, 42.5), (535, 42.5), (536, 41.5), (536, 38), (450, 36)], n=36, closed=True), smooth=32)
        for a in range(6):
            q = radians(30 + 60 * a); c = (cos(q) * side + sin(q) * other) * 59 + d * 445
            put(p, rod(c, d, [(0, 9.8), (7.5, 9.8), (9, 8.2)], 6, 1))
    made("supply pipe", ["steel", "dark"], "oil supply pipe", fill)


# Where the oil goes -------------------------------------------------------------------------------

def flows():
    def line(name, flow, points, n=60, m=STAND, **more):
        current(f"{NAME} {name}", flow, apply(m, sparse(path(points, n))) * MM, part=NAME, of=NAME, **more)

    def film(i, x, a, share=.5):
        """A place in the oil over a pad: x along the shaft, a in degrees from the pivot, share of the gap (0 on the shaft)."""
        p = apply(PADS[i], polar(x, FACE, a)); r = np.hypot(p[..., 1], p[..., 2]); k = (SHAFT + share * (r - SHAFT)) / r
        return np.stack([p[..., 0], p[..., 1] * k, p[..., 2] * k], -1)

    for i, g in enumerate(GAPS):                             # in at the pipe, round the channel the shorter way, through the bar, out of its holes
        far = (g - INLET + 180) % 360 - 180; step = np.sign(far) * min(20, abs(far) / 2); upper = {"lid": 1} if cos(radians(g)) > 0 else {}
        for s in (-1, 1):
            lane = 9. * s; run = np.arange(INLET + step, INLET + far - step / 2, step)
            line(f"supply {i + 1}{'ab'[s > 0]}", "oil supply", [polar(lane, 610, INLET), polar(lane, 520, INLET), polar(lane, 425, INLET), polar(lane, 392, INLET + step * .3), *polar(lane, 389, run), polar(lane, 388, g - step * .15), polar(lane * .5, 376, g),
                 polar(lane * .5, 330, g), polar(s * 6, 300, g), polar(s * 30, 285, g), polar(s * 108.9, 283, g), polar(s * 124.4, 280, g), polar(s * 124.4, 262, g), polar(s * 124.4, 246, g)], gap=i + 1, **upper)
            for x in (62.2,):
                line(f"jet {i + 1}{'ab'[s > 0]}{round(x)}", "oil supply", [polar(s * (x - 14), 284, g), polar(s * (x - 1), 282, g), polar(s * x, 262, g), polar(s * x, 246, g)], gap=i + 1, **upper)

    for i in range(5):                                       # the shaft carries oil into the wedge; from a loaded pad more than half leaves at the sides
        loaded = i in (2, 3); a = np.linspace(0, 1, 9)
        for x, leave in ((-126, .42), (-84, .66), (-32, 9), (32, 9), (84, .66), (126, .42)) if loaded else ((-122, .62), (-60, 9), (0, 9), (60, 9), (122, .62)):
            u = a * min(leave, 1.); s = np.sign(x); q = FRONT + u * (BACK - FRONT); out = s * (HALF - abs(x) + 4) * a ** 2.6 if leave < 1 else x * .10 * a
            points = [*film(i, np.array([x, x]), np.array([FRONT - 7, FRONT - 3]), .35), *film(i, x + out, q, .5)]
            if leave < 1: points += [polar(s * 172, SHAFT + 24, PIVOTS[i] + q[-1] + 4), polar(s * 180, SHAFT + 40, PIVOTS[i] + q[-1] + 8)]
            else: points += [*film(i, np.array([points[-1][0]] * 2), np.array([BACK + 3, BACK + 8]), .35)]
            line(f"film {i + 1} {x}", "oil film", points, 40, np.eye(4), pad=i + 1)

    for i in (2, 3):                                         # up the hose, through the pad, into the pocket, then thin on all sides
        inside_ = np.linalg.inv(STAND) @ PADS[i]; pad = lambda x, r, a=0.: apply(inside_, polar(x, r, a)); hose_ = lift_path(i)[::4]; back_ = np.linalg.inv(STAND)
        for k, (x, a) in enumerate(((-92, -3), (92, 3), (0, -17), (0, 14))):
            spread = apply(back_, film(i, np.array([x * .3, x * .7, x * 1.2]), np.array([a * .3, a * .7, a * 1.2]), .5))
            line(f"lift {i + 1}{'abcd'[k]}", "oil lift", [*hose_, pad(-120, FACE + 42, HOSE), pad(-20, FACE + 42, HOSE), pad(0, FACE + 40, HOSE - 2), pad(0, FACE + 22, 1), pad(0, FACE + 12), pad(0, FACE - 1), *spread], pad=i + 1)

    for s in (-1, 1):                                        # beside the pads it runs down the wall and out through the slots
        for k, (a, slot) in enumerate(((60, 164), (112, 166), (172, 186), (248, 206), (300, 204), (208, 191))):
            run = np.linspace(a, slot, 2 + round(abs(slot - a) / 18)); r = np.linspace(262, 316, len(run))
            line(f"return {'fr'[s > 0]}{k + 1}", "oil return", [polar(s * 172, 246, a), *polar(s * (SIDE + 12), r, run), polar(s * SIDE, 345, slot), polar(s * SIDE, 425, slot), polar(s * SIDE, 440, slot) - (0, 0, 60), polar(s * SIDE, 440, slot) - (0, 0, 130)])


def build():
    the_shaft(); sensors = pads(); holders(); oil_bars(); hoses(); wires(sensors)
    housing(True); housing(False); joint(); end_plates(); inlet(); flows()


def shade_open(distance=.22, samples=64):
    """Soft contact shadows with the covers off, times the tints, as in exhibits.shade(). A mesh used several times is baked where it stands
    first. The shaft turns, so its shadows are evened out around it."""
    sc = bpy.context.scene; sc.render.engine, sc.cycles.samples, sc.render.bake.target = "CYCLES", samples, "VERTEX_COLORS"
    w = bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = distance; every = [o for o in bpy.data.objects if o.type == "MESH"]
    first, home = [o for o in every if not o.get("same")], {o: o.matrix_world.copy() for o in every}
    for o in every:
        o.select_set(o in first)
        if o in first: o.data.color_attributes.active_color = o.data.color_attributes.new("ao", "BYTE_COLOR", "POINT"); bpy.context.view_layer.objects.active = o
        if "lid" in o: o.matrix_world = Matrix.Translation(o["lid"]) @ home[o]
    bpy.ops.object.bake(type="AO")
    for o in every: o.matrix_world = home[o]
    for o in first:
        n = len(o.data.vertices); light, tint, v = np.empty(4 * n, np.float32), np.empty(3 * n, np.float32), np.empty(3 * n, np.float32); colours = o.data.color_attributes["ao"].data
        colours.foreach_get("color", light); o.data.attributes["tint"].data.foreach_get("vector", tint); o.data.vertices.foreach_get("co", v); light, v = light.reshape(-1, 4), v.reshape(-1, 3)
        if o.get("spin"):
            _, same = np.unique(np.round(np.stack([v[:, 0], np.hypot(v[:, 1], v[:, 2])], -1) / MM), axis=0, return_inverse=True); same = same.reshape(-1); light[:, 0] = (np.bincount(same, light[:, 0]) / np.bincount(same))[same]
            light[(np.abs(v[:, 0]) > 240 * MM) & (np.hypot(v[:, 1], v[:, 2]) > 50 * MM), 0] = 1      # out here nothing shades it
        if o["kind"] == "bearing housing":              # few points on the wide outside: a dark one would smear over half of it
            far = np.hypot(v[:, 1], v[:, 2]) / MM; wide = (np.abs(far - OUTSIDE) < 1) | (np.abs(far - BAND) < 1); light[wide, 0] = 1 - .25 * (1 - light[wide, 0])
        light[:, :3] = np.round((1 - .85 * (1 - light[:, :1])) * tint.reshape(-1, 3) * 12) / 12; colours.foreach_set("color", light.ravel()); o.data.attributes.remove(o.data.attributes["tint"])      # few steps of grey make a much smaller file
    for o in every:
        if "same" in o: del o["same"]


if __name__ == "__main__":
    clear(); build(); shade_open(); export(sys.argv[1])
