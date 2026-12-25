"""Shared tools for modelling the reheat engine in Blender (bpy as a Python module).

Units: the engine is 10 long. The axis is X, gas flows towards +X, Z is up. The camera looks from -Y.
`s` is the axial station 0..1 of the profile drawing, so x = 10 s - 5; radii come from the same two contours.
Every repeated part is one mesh plus a ring rule (count, phase), so the web file stores it once.
"""
import sys
from math import atan2, cos, degrees, pi, radians, sin, tan
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cycle import solve                                      # noqa: E402
from shape import casing as _casing, hub as _hub             # noqa: E402

LENGTH, RADIUS = 10.0, 1.62                                  # RADIUS is the casing radius at the inlet
WEB = False                                                  # True while the light version for the browser is built
X = lambda s: LENGTH * s - LENGTH / 2
S = lambda x: x / LENGTH + .5
casing = lambda s: RADIUS * _casing(min(max(s, 0), 1))       # inner wall of the casing, the outer edge of the gas path
hub = lambda s: RADIUS * _hub(min(max(s, 0), 1))             # drum surface, the inner edge of the gas path
fine = lambda n, web=.5: max(3, round(n * web)) if WEB else n   # fewer segments in the browser


def srgb(code):
    c = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)


# name: colour, metallic, roughness, extra. The one list for all modules: two parts that share a name share the finish.
MATERIALS = {
    "steel": ("#b9bfc6", 1, .30, {}),                        # machined: discs, shaft
    "disc": ("#8d969f", 1, .36, {}),                         # compressor discs, darker than the blades in front of them
    "airfoil": ("#e6e8ea", 1, .30, {}),                      # compressor blades, satin: a mirror finish turns twelve dense rows into a maze
    "stator": ("#b3b9c0", 1, .38, {}),                       # compressor vanes
    "vane": ("#9aa3ad", 1, .34, {}),                         # rings, bearing housings
    "babbitt": ("#d9b98c", 1, .42, {}),                      # soft yellow metal of bearings and seal lands
    "alloy": ("#a79a86", 1, .36, {}),                        # nickel alloy: burners, liners
    "cast": ("#ddd8ce", 1, .36, {}),                         # bare blades of the last two turbine stages
    "ceramic": ("#e6decf", 0, .55, {}),                      # thermal barrier coating on hot blades
    "paint": ("#b2b9c0", .0, .40, {}),                       # painted casing: a cool light grey that stands out on white and on black
    "casting": ("#b9bfc5", .0, .62, {}),                     # inside of the castings, primed
    "machined": ("#c3c9cf", .45, .36, {}),                   # turned rims of the flanges
    "cut": ("#d9dde1", 1, .42, {}),                          # sawn faces of sheets and tiles
    "dark": ("#59636e", .8, .38, {}),                        # bolts, levers
    "hole": ("#0b0c0e", 0, .9, {}),
    "copper": ("#c98a5a", 1, .30, {}),                       # fuel lines
    "flame": ("#ff8a2a", 0, 1, dict(emit="#ff7a1a", power=6)),
}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    colour, metal, rough, extra = MATERIALS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = srgb(colour), metal, rough
    if "emit" in extra:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = srgb(extra["emit"]), extra["power"]
    return m


HEAT = [(15, "#4a90d9"), (575, "#9b6fb5"), (1030, "#e2542a"), (1250, "#f59e0b")]     # the homepage's temperature colours


GAS = dict(emit=.42, dim=.55)                                 # the walls that see the flame


def heat_material(name="heat", metallic=0., rough=.4, emit=0., dim=1.):
    """Coloured by the gas temperature at its axial position, from the same cycle as the drawing. It glows with `emit`;
    `dim` below 1 lets it take less of the studio light, so that the glow shapes it and not the lamps."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    from shape import temperature
    temp = temperature(solve())

    def colour(t):
        for (a, ca), (b, cb) in zip(HEAT, HEAT[1:]):
            if t <= b:
                k = max(0, (t - a) / (b - a))
                return tuple(p + (q - p) * k for p, q in zip(srgb(ca), srgb(cb)))
        return srgb(HEAT[-1][1])
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    b = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metallic, rough
    at, split, scale, ramp = (tree.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
    scale.inputs["From Min"].default_value, scale.inputs["From Max"].default_value = X(0), X(1)
    stops = ramp.color_ramp.elements
    marks = [0, .05, .2, .41, .445, .46, .5, .53, .55, .585, .61, .64, .67, .705, .72, .78, .84, .905, 1]
    front = lambda s: .50 if .455 < s < .50 else s           # the first front plate stands in the flame: hot from there on
    while len(stops) < len(marks):
        stops.new(.5)
    for e, s in zip(stops, marks):
        e.position, e.color = s, colour(temp(front(s)))
    tree.links.new(at.outputs["Position"], split.inputs[0]); tree.links.new(split.outputs["X"], scale.inputs["Value"])
    tree.links.new(scale.outputs["Result"], ramp.inputs["Fac"]); mix = tree.nodes.new("ShaderNodeVectorMath"); mix.operation, mix.inputs[1].default_value = "MULTIPLY", (dim,) * 3
    tree.links.new(ramp.outputs["Color"], mix.inputs[0]); tree.links.new(mix.outputs[0], b.inputs["Base Color"])
    if emit:
        tree.links.new(ramp.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


# Meshes ------------------------------------------------------------------------------------------

def mesh(name, verts, faces, mat, part, smooth=30, spins=False):
    """A mesh object. `part` is the piece of the engine it belongs to; `smooth` is the sharp-edge angle in degrees."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.materials.append(material(mat) if isinstance(mat, str) else mat)
    me.shade_smooth()
    if smooth is not None:
        me.set_sharp_from_angle(angle=radians(smooth))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o["part"], o["spins"] = part, int(spins)
    return o


def lathe(name, profile, mat, part, start=0., sweep=360., segments=128, closed=True, smooth=30, spins=False):
    """Turn a profile [(x, r), ...] about the axis. Angles in degrees: 0 is up (+Z), 90 is towards the camera (-Y).
    `closed` joins the last point to the first, which makes a solid; an open sweep is then capped at both ends."""
    full, n = sweep >= 360, max(2, round(fine(segments) * min(sweep, 360) / 360))
    rings, k = n if full else n + 1, len(profile)
    verts = []
    for i in range(rings):
        a = radians(start + sweep * i / n)
        verts += [(x, -r * sin(a), r * cos(a)) for x, r in profile]
    faces = []
    for i in range(n):
        for j in range(k if closed else k - 1):
            a, b = i * k + j, i * k + (j + 1) % k
            c, d = ((i + 1) % rings) * k + (j + 1) % k, ((i + 1) % rings) * k + j
            faces.append((a, b, c, d))
    if closed and not full:
        faces += [tuple(range(k - 1, -1, -1)), tuple(range(n * k, n * k + k))]
    o = mesh(name, verts, faces, mat, part, smooth, spins)
    outward(o)
    return o


def outward(o):
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()


def bevel(o, width=.01, segments=2, angle=30):
    """Round the edges that catch the light. Applied, so the web file gets it too; skipped there when WEB is set."""
    if WEB:
        return o
    m = o.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = width, segments, "ANGLE", radians(angle), True
    return o


def ring(o, count, phase=0., keep=None):
    """Repeat a part around the axis: `count` copies, the first turned by `phase` degrees.
    `keep(angle)` can leave copies out; angles as in lathe(). The web file stores only the rule."""
    angles = [phase + 360 * i / count for i in range(count)]
    angles = [a for a in angles if keep is None or keep(a % 360)]
    o["ring"] = angles
    base = o.matrix_world.copy()
    for i, a in enumerate(angles):
        c = o if i == 0 else o.copy()
        if i:
            bpy.context.scene.collection.objects.link(c)
            c["copy"] = 1
        c.matrix_world = Matrix.Rotation(radians(a), 4, "X") @ base
    return o


def row(o, xs):
    """The same part again at other axial places (each keeps its own ring): returns the list of new originals."""
    out = [o]
    for x in xs:
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location.x += x; out.append(c)
    return out


# Blades ------------------------------------------------------------------------------------------

def triangles(kind, r, rm, flow=.55, load=.36, reaction=.6):
    """Flow angles (degrees from the axis, positive in the turning direction) of a free-vortex stage at radius r.
    Returns (rotor in, rotor out, stator in, stator out), as seen by each row."""
    u = r / rm
    if kind == "compressor":
        c1 = (1 - reaction - load / 2) * rm / r              # swirl before and after the rotor, in units of blade speed
        c2 = c1 + load * rm / r
        return [degrees(atan2(v, flow)) for v in (c1 - u, c2 - u, c2, c1)]
    c2 = (1 - reaction + load / 2) * rm / r                  # turbine: the vanes give the swirl, the rotor takes it
    c3 = c2 - load * rm / r
    return [degrees(atan2(v, flow)) for v in (c2 - u, c3 - u, c3, c2)]


def section(chord, a_in, a_out, thick, n, camber_at=.5):
    """One aerofoil in the axial (a) and turning (t) directions, centred on its chord middle. `chord` is axial."""
    lo, hi = tan(radians(a_in)), tan(radians(a_out))
    slope = lambda k: lo + (hi - lo) * k
    height = lambda k: chord * (lo * k + (hi - lo) * k * k / 2)
    true = (chord ** 2 + height(1) ** 2) ** .5
    half = lambda k: 5 * thick * true * (.2969 * k ** .5 - .126 * k - .3516 * k ** 2 + .2843 * k ** 3 - .1015 * k ** 4) + .006 * true * k
    ks = [(1 - cos(pi * i / n)) / 2 for i in range(n + 1)]
    mid = height(.5)

    def side(k, sign):
        a = atan2(slope(k), 1)
        return chord * (k - .5) - sign * half(k) * sin(a), height(k) - mid + sign * half(k) * cos(a)
    return [side(k, 1) for k in ks] + [side(k, -1) for k in reversed(ks[1:-1])]


def blade(name, s, chord, angles, mat, part, thick=(.09, .04), foot=0., head=1., clearance=.0, spans=10, points=14, taper=1., spins=False, lean=0., sweep=0.):
    """A twisted blade that fills the gas path at station `s` (its middle). `chord` is axial, in engine units.
    angles(r) gives (in, out) in degrees. foot/head: from drum (0) to casing (1). thick: root and tip, share of the chord."""
    n, m = fine(points, .6), fine(spans, .5)
    verts, x0 = [], X(s)
    for j in range(m + 1):
        f = foot + (head - foot) * j / m
        r_mid = hub(s) + f * (casing(s) - hub(s))
        a_in, a_out = angles(r_mid)
        c = chord * (1 + (taper - 1) * f)
        for a, t in section(c, a_in, a_out, thick[0] + (thick[1] - thick[0]) * f, n):
            x = x0 + a + sweep * f
            r = hub(S(x)) + f * (casing(S(x)) - hub(S(x))) - (clearance if j == m else 0)
            q = (t + lean * f) / r
            verts.append((x, -r * sin(q), r * cos(q)))
    k = 2 * n
    faces = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(m) for i in range(k)]
    for j in (0, m):                                         # caps, as strips from the front to the back edge
        b = j * k
        faces += [(b, b + 1, b + k - 1)] + [(b + i, b + i + 1, b + k - i - 1, b + k - i) for i in range(1, n - 1)] + [(b + n - 1, b + n, b + n + 1)]
    o = mesh(name, verts, faces, mat, part, 50, spins)
    outward(o)
    return o


def bolt(name, size, mat="dark", part="casing", height=.7, stud=True):
    """A hexagon nut with a stud end, standing on the origin and pointing up (+Z)."""
    v, f = [], []
    for z in (0, height * size):
        v += [(size * cos(pi / 3 * i), size * sin(pi / 3 * i), z) for i in range(6)]
    f += [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(11, 5, -1))[::-1]]
    if stud and not WEB:
        b = len(v); q = 12
        for z in (height * size, height * size * 1.5):
            v += [(.55 * size * cos(2 * pi * i / q), .55 * size * sin(2 * pi * i / q), z) for i in range(q)]
        f += [(b + i, b + (i + 1) % q, b + q + (i + 1) % q, b + q + i) for i in range(q)] + [tuple(range(b + q, b + 2 * q))]
    return mesh(name, v, f, mat, part, 30)


def tube(name, points, radius, mat, part, sides=12, smooth_path=True, spins=False):
    """A pipe through the given points."""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", radius, max(1, fine(sides, .5) // 4), True
    c.resolution_u = 4 if WEB else 12
    s = c.splines.new("BEZIER" if smooth_path else "POLY")
    pts = s.bezier_points if smooth_path else s.points
    pts.add(len(points) - 1)
    for p, q in zip(pts, points):
        if smooth_path:
            p.co, p.handle_left_type, p.handle_right_type = q, "AUTO", "AUTO"
        else:
            p.co = (*q, 1)
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(material(mat) if isinstance(mat, str) else mat)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o["part"], o["spins"] = part, int(spins)
    return o


# Studio ------------------------------------------------------------------------------------------

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


LIGHT = dict(
    view="Khronos PBR Neutral", look="None", exposure=-.05,  # keeps the colours clean, and the browser uses the same curve
    sky=.5, floor=(.50, .50, .51),
    panels=[((-3, -6, 9), (11, 2.2), 2200),                  # key, long and high in front
            ((-1, -11, -1.5), (13, 2), 600, (1, .98, .95)),  # low strip in front: gives every blade a second edge
            ((-10, -5, 2), (4, 4), 500, (.95, .98, 1)),      # into the inlet
            ((0, 8, 6), (14, 2), 1000, (.97, .98, 1))],      # rim from behind
    lamp=60, lamps=[(.02, 1.40, .62, .14), (1.13, 1.34, .55, .20), (-.52, 1.10, .26, .24)])      # small ones around the burners: x, radius, length, height


def studio(res=(1200, 500), samples=48, eye=(-4.2, -13.5, 4.6), look=(0, 0, 0), lens=60, paper=None, roll=0., fit=None, inside=True):
    """Bright product light on a clear background. Metal needs something to reflect: big soft panels and a light sky.
    roll: the camera tilted by so many degrees. fit: zoom and shift the lens until the model fills the frame but for this margin."""
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling = "CYCLES", samples, True, True
    sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = paper is None, *res, 100
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = LIGHT["view"], LIGHT["look"], LIGHT["exposure"]
    sc.cycles.max_bounces, sc.cycles.caustics_reflective, sc.cycles.caustics_refractive = 6, False, False
    w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True
    n = w.node_tree
    bg = n.nodes.get("Background") or n.nodes.new("ShaderNodeBackground")
    tc, sep, rampn = n.nodes.new("ShaderNodeTexCoord"), n.nodes.new("ShaderNodeSeparateXYZ"), n.nodes.new("ShaderNodeValToRGB")
    n.links.new(tc.outputs["Generated"], sep.inputs[0]); n.links.new(sep.outputs["Z"], rampn.inputs["Fac"]); n.links.new(rampn.outputs["Color"], bg.inputs["Color"])
    rampn.color_ramp.elements[0].color, rampn.color_ramp.elements[1].color = (*LIGHT["floor"], 1), (.95, .97, 1, 1)
    bg.inputs["Strength"].default_value = LIGHT["sky"]

    def panel(at, size, power, colour=(1, 1, 1), to=(0, 0, 0), name="panel"):
        l = bpy.data.lights.new(name, "AREA"); l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", *size, power, colour
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = at
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        return o
    for lamp in LIGHT["panels"]:
        panel(*lamp)
    if inside and SHELLS is CUTAWAY:                         # small lamps held into the air space around the burners, at both cut faces
        for a, way in ((CUTAWAY[0][1] - 1.5, 1), (sum(CUTAWAY[0][1:]) + 1.5, -1)):
            q = radians(a)
            for x, r, long, high in LIGHT["lamps"]:
                at = Vector((x, -r * sin(q), r * cos(q))); along = Vector((0, -cos(q), -sin(q))) * way
                o = panel(at, (long, high), LIGHT["lamp"] * long * high, (1, .97, .93), at + along, "lamp"); o.visible_camera = o.visible_glossy = False
    cam = bpy.data.cameras.new("cam"); cam.lens, cam.sensor_width, cam.clip_end = lens, 36, 200
    o = bpy.data.objects.new("cam", cam); sc.collection.objects.link(o); o.location = eye
    turned = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(radians(roll), 3, "Z")
    o.rotation_euler = turned.to_euler(); sc.camera = o
    if fit is not None:
        u0, u1, v0, v1 = outline(eye, turned)
        half = max((u1 - u0) / 2, (v1 - v0) / 2 * res[0] / res[1]) * (1 + 2 * fit)
        cam.lens = 18 / half
        cam.shift_x, cam.shift_y = (u0 + u1) / 4 / half, (v0 + v1) / 4 / half
        print("lens", round(cam.lens, 1), "engine", round((u1 - u0) / (v1 - v0), 3), "frame", round(res[0] / res[1], 3))
    return o


def outline(eye, turned):
    """How far the visible model reaches to the left, right, bottom and top, seen from `eye` (as tangents)."""
    import numpy as np
    bpy.context.view_layer.update()
    m, points, box = np.array(turned), {}, [9., -9., 9., -9.]
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or not o.data.vertices:
            continue
        if o.data.name not in points:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); points[o.data.name] = a.reshape(-1, 3)
        w = np.array(o.matrix_world); p = ((points[o.data.name] @ w[:3, :3].T + w[:3, 3]) - np.array(eye)) @ m
        u, v = p[:, 0] / -p[:, 2], p[:, 1] / -p[:, 2]
        box = [min(box[0], u.min()), max(box[1], u.max()), min(box[2], v.min()), max(box[3], v.max())]
    return box


def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# The plan every module follows ---------------------------------------------------------------------

STAGES = 12                                                  # compressor
_w = [1 - .052 * i for i in range(STAGES)]
_k = .352 / sum(_w)
COMPRESSOR = [(.058 + _k * sum(_w[:i]), _k * _w[i]) for i in range(STAGES)]     # (start s, pitch) of each stage: rotor first, then vane
HP, LP = [.570], [.742 + .047 * i for i in range(4)]         # middle of the turbine rotor rows; their vanes stand in front

CUTAWAY = [("casing.low", 118, 252)]                         # the picture: open from 10 to 118 degrees, towards the camera
HALVES = [("casing.top", 270, 180), ("casing.low", 90, 180)]  # the real split line; used in the browser
SHELLS = CUTAWAY


def shell_lathe(name, profile, mat, margin=0., **more):
    """A part of the standing casing: one piece per shell. `margin` (degrees) lets it stick out at the cut."""
    return [lathe(f"{name}.{part}", profile, mat, part, start - margin, sweep + 2 * margin, **more) for part, start, sweep in SHELLS]


def shell_ring(o, count, phase=0., margin=1.5):
    """Repeat a standing part (vane, bolt, burner) around the axis, only where there is casing, and hand it to that shell.
    `margin` (degrees) keeps copies clear of the cut. Leaves out parts of the ring that were cut away."""
    base, out = o.name, []
    for part, start, sweep in SHELLS:
        inside = lambda a: (a - start - margin) % 360 <= sweep - 2 * margin
        if not any(inside(phase + 360 * i / count) for i in range(count)):
            continue
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.name, c["part"] = f"{base}.{part}", part
        out.append(ring(c, count, phase, inside))
    bpy.data.objects.remove(o)
    return out


def kind(o, name):
    """What the visitor taps on: blade, vane, inlet vane, lever, disc, shaft, bearing, strut, burner, lance, pipe, liner,
    mixer, flame, casing, flange, bolt, diffuser, cone, seal, variable vane, unison ring, actuator, pad. Works on one object or a list; returns it."""
    for one in (o if isinstance(o, (list, tuple)) else [o]):
        one["kind"] = name
    return o


def current(name, flow, points, ring=None, part="rotor", **more):
    """A line along which the page lets something move: cooling air, fuel or oil. points: (x, y, z) in the model.
    `flow` names what moves; ring: angles at which the line is repeated. It is not drawn in pictures."""
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o["flow"], o["path"], o["ring"], o["part"] = flow, [round(float(v), 4) for p in points for v in p], list(ring or [0]), part
    for k, v in more.items():
        o[k] = v
    return o


def shade_ends(distance=.3, samples=64):
    """Bake soft contact shadows into the points of every mesh, with all its neighbours in place (Cycles, vertex colours)."""
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.samples, sc.render.bake.target = "CYCLES", samples, "VERTEX_COLORS"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = distance
    originals, seen = [], set()
    for o in bpy.data.objects:
        o.select_set(False)
        if o.type == "MESH" and o.get("kind") != "flame" and not o.get("copy") and o.data.name not in seen:
            seen.add(o.data.name); originals.append(o)
            a = o.data.color_attributes.new("ao", "BYTE_COLOR", "POINT"); o.data.color_attributes.active_color = a
    for turning in (True, False):                            # each by itself: visitors see them opened, without the other's shadow
        for o in bpy.data.objects:                           # and gas casts no shadow
            o.hide_render = o.get("kind") == "flame" or (o.get("part") == "rotor") != turning
        for o in originals:
            o.select_set((o["part"] == "rotor") == turning)
        bpy.context.view_layer.objects.active = next(o for o in originals if o.select_get())
        bpy.ops.object.bake(type="AO")
    for o in bpy.data.objects:
        o.hide_render = False
    for o in originals:                                      # wide painted walls have few points: a dark one would smear over half a metre
        if o["kind"] == "casing":
            wide = {i for p in o.data.polygons if o.data.materials[p.material_index].name == "paint" for i in p.vertices}
            colours = o.data.color_attributes["ao"].data
            for i in wide:
                k = colours[i].color[0]; k = 1 - .25 * (1 - k); colours[i].color = (k, k, k, 1)


def export(path):
    """The browser's model: every mesh once, its ring rule and part as extras. Materials called gas* are coloured there.
    The lines of current() travel as one text with the scene, in thousandths, already in the browser's axes."""
    import json
    lines = [{"name": o.name, **{k: o[k] for k in o.keys() if k not in ("ring", "path")}, "ring": list(o["ring"]), "path": [round(1000 * v) for x, y, z in zip(*[iter(o["path"])] * 3) for v in (x, z, -y)]}
             for o in bpy.data.objects if "flow" in o]
    if lines:
        bpy.context.scene["currents"] = json.dumps(lines, separators=(",", ":"))
    for o in [o for o in bpy.data.objects if o.get("copy") or o.type != "MESH"]:
        bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if "ring" in o:                                      # the first copy goes back to its place before the ring rule
            o.matrix_world = Matrix.Rotation(-radians(o["ring"][0]), 4, "X") @ o.matrix_world
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_extras=True, export_apply=True, export_yup=True,
                              export_texcoords=False, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_cameras=False, export_lights=False)
