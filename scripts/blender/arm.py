"""The SO101 robot arm about to pick up a cube: a product picture on a clear background.

    SO101=path/to/SO-ARM100/Simulation/SO101 python arm.py arm.webp

Part models: TheRobotStudio/SO-ARM100 (Apache 2.0). They are not kept here. Their places come from the URDF. The screws,
the one servo lead with its two plugs, and the cubes are not in those files: they are added here.
Two renders make one picture: the arm on a table the camera cannot see, and the table's shadow alone. So the shadow stays
pure black with its own strength, on white and on dark pages alike.
"""
import os
import sys
import xml.etree.ElementTree as ET
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import bmesh                                                 # only there after bpy
import numpy as np
from mathutils import Matrix, Vector

import kit

SO101 = Path(os.environ["SO101"])

SCALE = 20                                                   # one metre is 20 units, so the arm fits the kit's light
ORIGIN = (-4, 0, -3.4)                                       # where the arm's base goes in the studio, units
TABLE = -.0024                                               # underside of the base in the URDF, metres
CUBE = .025
PITCH = radians(84)                                          # how far the gripper looks down
REACH, HOVER = .284, .023                                    # gripper point: metres from the base origin, above the table
PAN, ROLL, OPEN = radians(16), radians(0), radians(26)


# The arm from its URDF -----------------------------------------------------------------------------

def frame(tag):
    x, y, z = map(float, tag.get("xyz").split())
    r, p, w = map(float, tag.get("rpy").split())
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(w, 4, "Z") @ Matrix.Rotation(p, 4, "Y") @ Matrix.Rotation(r, 4, "X")


ROBOT = ET.parse(SO101 / "so101_new_calib.urdf").getroot()
JOINTS = [(j.get("name"), j.find("parent").get("link"), j.find("child").get("link"), frame(j.find("origin")),
           [float(j.find("limit").get(k)) for k in ("lower", "upper")] if j.find("limit") is not None else None) for j in ROBOT.findall("joint")]
VISUALS = [(l.get("name"), Path(v.find("geometry/mesh").get("filename")).stem, frame(v.find("origin")), v.find("material").get("name"))
           for l in ROBOT.findall("link") for v in l.findall("visual")]


def links(q, strict=True):
    """Where every link is for the joint angles q (radians). Every moving axis in this URDF is the joint's own z."""
    out, todo = {"base_link": Matrix()}, list(JOINTS)
    while todo:
        for j in [j for j in todo if j[1] in out]:
            name, parent, child, at, limit = j
            if limit and strict:
                assert limit[0] <= q[name] <= limit[1], f"{name} is outside its limits"
            out[child] = out[parent] @ at @ Matrix.Rotation(q.get(name, 0), 4, "Z")
            todo.remove(j)
    return out


def pose(reach=None, hover=None, pitch=None, pan=None, roll=None, opening=None):
    """Joint angles that bring the gripper point to `reach` and `hover` with the gripper looking down by `pitch`."""
    reach, hover, pitch = reach or REACH, hover if hover is not None else HOVER, pitch or PITCH
    lift, elbow = .1, .3
    q = lambda a, b: dict(shoulder_pan=0, shoulder_lift=a, elbow_flex=b, wrist_flex=pitch - a - b, wrist_roll=0, gripper=0)

    def miss(a, b):
        p = links(q(a, b), False)["gripper_frame_link"].translation
        return np.array([p.x - reach, p.z - TABLE - hover])
    for _ in range(30):
        m, d = miss(lift, elbow), 1e-3
        slope = np.column_stack([(miss(lift + d, elbow) - m) / d, (miss(lift, elbow + d) - m) / d])
        lift, elbow = np.array([lift, elbow]) - np.clip(np.linalg.solve(slope, m), -.2, .2)
    assert abs(miss(lift, elbow)).max() < 1e-4, "out of reach"
    return q(float(lift), float(elbow)) | dict(shoulder_pan=PAN if pan is None else pan, wrist_roll=ROLL if roll is None else roll, gripper=OPEN if opening is None else opening)


# Materials -----------------------------------------------------------------------------------------

def surface(name, colour, metal=0., rough=.45, edge=.0004, coat=0., grain=0., shine=.5):
    """A plain material. `edge` (metres) rounds sharp edges in the shading, which a downloaded CAD mesh cannot do in its shape."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = kit.srgb(colour), metal, rough
    b.inputs["Specular IOR Level"].default_value = shine
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = coat, .2
    last = None
    if edge:
        last = t.nodes.new("ShaderNodeBevel")
        last.samples, last.inputs["Radius"].default_value = 6, edge * SCALE
    if grain:
        noise, bump = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeBump")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 60, 3
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = grain, .002 * SCALE / 20
        t.links.new(noise.outputs[0], bump.inputs["Height"])
        if last:
            t.links.new(last.outputs[0], bump.inputs["Normal"])
        last = bump
    if last:
        t.links.new(last.outputs[0], b.inputs["Normal"])
    return m


# Parts ---------------------------------------------------------------------------------------------

HORN = (.0125, 0.)                                           # axis of the servo's output disc in the servo model


def is_metal(c):
    """Servo faces that are metal in reality: both output discs with their hubs, and the case screws."""
    off = ((c.x - HORN[0]) ** 2 + (c.y - HORN[1]) ** 2) ** .5
    if off < .01005 and (c.z > .0152 or c.z < -.0160):
        return True
    return c.z > .0170 and min((c - Vector((-.0207, s * .0102, c.z))).length for s in (-1, 1)) < .00175


def part(stem, plastic, servo, metal):
    """One STL as a clean mesh: welded, smooth with sharp edges from 30 degrees."""
    bpy.ops.wm.stl_import(filepath=str(SO101 / "assets" / f"{stem}.stl"))
    o = bpy.context.selected_objects[0]
    me, b = o.data, bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-6)
    bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    is_servo = stem.startswith("sts3215")
    for f in b.faces:
        f.material_index = int(is_servo and is_metal(f.calc_center_median()))
    b.to_mesh(me); b.free()
    me.materials.clear()
    for m in ([servo, metal] if is_servo else [plastic]):
        me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=radians(30))
    bpy.data.objects.remove(o)
    return me


def build(q, root):
    plastic = surface("printed", "#d1552b", rough=.5, edge=.0005, grain=.05, shine=.3)
    servo, metal = surface("servo", "#33383f", rough=.42, edge=.0003, shine=.4), surface("metal", "#aeb4bb", 1, .34, .0002)
    at, meshes, out = links(q), {}, []
    for link, stem, origin, _ in VISUALS:
        if stem not in meshes:
            meshes[stem] = part(stem, plastic, servo, metal)
        o = bpy.data.objects.new(f"{link}:{stem}", meshes[stem])
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = root @ at[link] @ origin
        w = o.modifiers.new("flat areas stay flat", "WEIGHTED_NORMAL"); w.keep_sharp, w.weight = True, 100
        out.append(o)
    return out, at, screws(at, root, metal)


def screw(name, r, h, m):
    """A round head with a hexagon socket, standing on z = 0."""
    n, verts, faces = 36, [], []
    socket = lambda k: .48 * r * cos(radians(30)) / cos(radians(k * 360 / n % 60 - 30))
    rings = [(lambda k: r, 0), (lambda k: r, .45 * h), (lambda k: .93 * r, .78 * h), (lambda k: .72 * r, h), (socket, h), (socket, .4 * h)]
    for f, z in rings:
        verts += [(f(k) * cos(2 * pi * k / n), f(k) * sin(2 * pi * k / n), z) for k in range(n)]
    for j in range(len(rings) - 1):
        faces += [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for k in range(n)]
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    me.shade_smooth(); me.set_sharp_from_angle(angle=radians(35))
    return me


def screws(at, root, metal):
    """The model files have the holes but no screws. Places were read from depth pictures of the parts (tools/depth.py):
    M3 through each driven part into the output discs, M2 through the holders into the servo cases; each on its hole's seat."""
    big, small = screw("m3", .0025, .0019, metal), screw("m2", .0018, .0013, metal)
    turned = Matrix.Rotation(pi, 4, "X")
    spots = []
    for link, up, down in (("shoulder_link", .0399, -.0035), ("upper_arm_link", .0399, -.0035), ("lower_arm_link", .0399, -.0035),
                           ("wrist_link", .0392, -.0030), ("moving_jaw_so101_v1_link", .0399, -.0035)):
        for x in (-.005, .005):
            for y in (-.005, .005):
                spots += [(big, at[link] @ Matrix.Translation((x, y, up))), (big, at[link] @ Matrix.Translation((x, y, down)) @ turned)]
    for link, stem, origin, _ in VISUALS:
        if stem.startswith("sts3215"):
            for y in (-.01025, .01025):
                spots.append((small, at[link] @ origin @ Matrix.Translation((-.0165, y, .0181))))
                if link not in ("base_link", "wrist_link"):  # their lower holes are hidden inside
                    spots.append((small, at[link] @ origin @ Matrix.Translation((-.0203, y, -.0181)) @ turned))
    out = []
    for me, where in spots:
        o = bpy.data.objects.new("screw", me); bpy.context.scene.collection.objects.link(o); o.matrix_world = root @ where; out.append(o)
    return out


def cable(at, root):
    """The one servo lead this camera sees: wrist servo, clip on the wrist, slack for the roll joint, clip on the gripper, gripper servo.
    (link, point, direction from wire 1 to wire 3), millimetres in the link's frame; the clips and pins were read off the parts."""
    g, w = "gripper_link", "wrist_link"
    way = [(g, (6.2, -20, -18.2), (0, 0, 1)), (g, (6.2, -25.2, -17.8), (0, .3, 1)), (g, (6.1, -27.2, -14.2), (0, 1, .5)), (g, (6.1, -26.3, -10), (0, 1, 0)), (g, (6.1, -26.4, -4.5), (0, 1, 0)),
           (g, (9.5, -28.0, 3.5), (.4, 1, 0)), (g, (15.0, -20.5, 5.6), (1, .6, 0)), (w, (-17.9, -54.2, 13.0), (-1, .3, 0)), (w, (-17.7, -48.8, 14.9), (-1, 0, 0)), (w, (-17.7, -43.5, 15.0), (-1, 0, 0)), (w, (-17.7, -36, 14.8), (-1, 0, 0)),
           (w, (-18.0, -29, 17), (-1, .2, 0)), (w, (-14.5, -21.5, 24), (-.8, .6, 0)), (w, (-9.5, -17.5, 29), (-.1, 1, 0)), (w, (-5.8, -17.3, 31.8), (.8, .6, 0)), (w, (-5.2, -21, 32.1), (1, 0, 0))]
    rubber, nylon = surface("lead", "#24272b", rough=.5, edge=0, shine=.4), surface("plug", "#e6e2d6", rough=.45, edge=.0002, shine=.4)
    out = []
    for i in (-1, 0, 1):
        out.append(kit.tube("lead", [root @ at[l] @ ((Vector(p) + Vector(d).normalized() * 1.3 * i) / 1000) for l, p, d in way], .00062 * SCALE, rubber, "arm"))
    for l, p, size in ((g, (6.2, -20.2, -18.2), (4.4, 5.8, 7.6)), (w, (-5.2, -22.4, 32.1), (7.6, 5.8, 4.4))):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name, o.data.name = "plug", "plug"
        o.data.transform(Matrix.Diagonal((*[v / 1000 for v in size], 1)))
        o.matrix_world = root @ at[l] @ Matrix.Translation(Vector(p) / 1000)
        o.data.materials.append(nylon); out.append(o)
    return out


def cube(name, x, y, turn, colour, root, size=CUBE, z=0.):
    bpy.ops.mesh.primitive_cube_add(size=size)
    o = bpy.context.object
    o.name = name
    o.matrix_world = root @ Matrix.Translation((x, y, TABLE + size / 2 + z)) @ Matrix.Rotation(turn, 4, "Z")
    b = o.modifiers.new("round", "BEVEL"); b.width, b.segments, b.harden_normals = .0016, 4, True
    o.data.shade_smooth()
    o.data.materials.append(surface(name, colour, rough=.35, edge=0, coat=.25))
    return o


# Picture -------------------------------------------------------------------------------------------

CAMERA = (6.0, -18.4, 5.6), (.1, 0, -.6), 76                  # eye, look, lens; fill() sets the lens anew


def fill(things, margin=(.045, .05, .045, .07)):
    """Zoom and shift (not turn) the camera until the things fill the picture up to the margins left, top, right, bottom."""
    sc = bpy.context.scene
    cam, wide, high = sc.camera, sc.render.resolution_x, sc.render.resolution_y
    bpy.context.view_layer.update()
    to = cam.matrix_world.inverted()
    p = np.array([(v.x / -v.z, v.y / -v.z) for v in (to @ (o.matrix_world @ v.co) for o in things for v in o.data.vertices)])
    lo, hi = p.min(0), p.max(0)
    room = np.array([1 - margin[0] - margin[2], (1 - margin[1] - margin[3]) * high / wide])   # in picture widths
    k = (room / (hi - lo)).min()                             # picture widths per unit of slope
    cam.data.lens = k * cam.data.sensor_width
    mid = (lo + hi) / 2 * k
    cam.data.shift_x, cam.data.shift_y = mid[0] - (margin[0] - margin[2]) / 2, mid[1] - (margin[3] - margin[1]) / 2 * high / wide


def lay_shadow(bare, raw, out, faint=.14, full=.60, curve=1.1, strength=.66):
    """Put the arm on its shadow. Only the darkness of the catcher is kept, as pure black: it can darken a page but never grey it.
    What is lighter than `faint` is dropped, so there is no wide haze; `full` gets the whole `strength`; the edges of the picture fade to nothing."""
    from PIL import Image, ImageFilter
    top = Image.open(bare).convert("RGBA")
    dark = np.asarray(Image.open(raw).convert("RGBA").filter(ImageFilter.GaussianBlur(.7))).astype(float)[..., 3] / 255
    dark = np.clip((dark - faint) / (full - faint), 0, 1) ** curve * strength
    high, wide = dark.shape
    edge = lambda n, d: np.clip(np.minimum(np.arange(n) + .5, n - np.arange(n) - .5) / (n * d), 0, 1)
    fade = np.minimum(*np.meshgrid(edge(wide, .05), edge(high, .06)))
    shade = np.zeros((high, wide, 4), np.uint8)
    shade[..., 3] = (dark * fade * fade * (3 - 2 * fade) * 255).round()
    Image.alpha_composite(Image.fromarray(shade), top).save(out)


def main():
    path, width, height, samples = Path(sys.argv[1]), *map(int, sys.argv[2:] or (822, 462, 96))
    kit.clear()
    root = Matrix.Translation(ORIGIN) @ Matrix.Scale(SCALE, 4)
    q = pose()
    arm, at, heads = build(q, root)
    tcp = at["gripper_frame_link"].translation
    heads += cable(at, root)
    out = Vector((cos(PAN), -sin(PAN), 0)); side = Vector((-out.y, out.x, 0))    # away from the base, and to its left
    spot = lambda far, left: tuple(tcp + out * far + side * left)[:2]
    cubes = [cube("blue", *spot(.0225, 0), -PAN, "#2b7bd6", root), cube("yellow", *spot(.082, .032), .30, "#f0b02a", root),
             cube("green", *spot(.040, .118), -.42, "#2f9e7d", root), cube("violet", *spot(-.105, -.012), .62, "#7d62c4", root)]
    bpy.context.view_layer.update()
    kit.studio((width, height), samples, *CAMERA)
    fill(arm + cubes)
    sc = bpy.context.scene
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Khronos PBR Neutral", "None", -.6
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, ORIGIN[2] + TABLE * SCALE))
    table = bpy.context.object
    table.data.materials.append(surface("table", "#d8d8d8", rough=.9, edge=0))
    table.visible_camera = False
    bare, raw = (path.with_name(f"{path.stem}-{end}.png") for end in ("noshadow", "shadow"))
    kit.render(bare)
    for o in arm + heads + cubes:
        o.visible_camera = False
    table.visible_camera, table.is_shadow_catcher = True, True
    sc.cycles.samples = min(48, samples)
    for l in bpy.data.lights:                                # mostly an even sky: then the contact is dark on every side
        l.energy *= .12
    kit.render(raw)
    lay_shadow(bare, raw, path)
    bare.unlink(); raw.unlink()


main()
