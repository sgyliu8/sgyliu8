"""Build the engine: python assemble.py hero OUT.png [WIDTH HEIGHT SAMPLES] | web OUT.glb
Optional: --only compressor,turbine   leaves the other modules out."""
import importlib, sys, time
import numpy as np
import kit, bpy

MODULES = ["compressor", "bearings", "burners", "turbine", "housing", "air"]
HERO = dict(eye=(-7.47, -13.48, 4.28), roll=5.5, fit=.012)


def build(shells, web=False, only=None):
    kit.clear(); kit.WEB, kit.SHELLS = web, shells
    for name in only or MODULES:
        importlib.import_module(name).build()
    if web:
        twins()


def twins():
    """In the file for the browser both halves of a turned part share one mesh: the lower is the upper, half a turn on."""
    turned = kit.Matrix.Rotation(kit.pi, 4, "X")
    key = lambda v: v[np.lexsort(np.round(v / 2e-4).astype(int).T)]
    for low in [o for o in bpy.data.objects if o.get("part") == "casing.low" and o.data.users == 1 and "ring" not in o]:
        top = bpy.data.objects.get(low.name.replace("casing.low", "casing.top"))
        if not top or top is low or len(top.data.vertices) != len(low.data.vertices) or low.data.materials[:] != top.data.materials[:]:
            continue
        a, b = (np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in (top, low))
        a[:, 1:] *= -1
        if np.abs(key(a) - key(b)).max() < 1e-3:
            old = low.data; low.data, low.matrix_world = top.data, turned @ top.matrix_world; bpy.data.meshes.remove(old)


def triangles():
    dep, total, seen = bpy.context.evaluated_depsgraph_get(), 0, {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            if o.data.name not in seen:
                m = o.evaluated_get(dep).to_mesh(); m.calc_loop_triangles(); seen[o.data.name] = len(m.loop_triangles)
            total += seen[o.data.name]
    return total, sum(seen.values())


if __name__ == "__main__":
    args = sys.argv[1:]
    only = args.pop(args.index("--only") + 1).split(",") if "--only" in args else None
    if only: args.remove("--only")
    what, out, *size = args; t = time.time()
    if what == "web":
        build(kit.HALVES, True, only); print("triangles drawn, stored:", *triangles()); kit.shade_ends(); kit.export(out)
    else:
        build(kit.CUTAWAY, False, only); print("triangles drawn, stored:", *triangles())
        w, h, n = (list(map(int, size)) + [1000, 414, 24][len(size):])[:3]
        kit.studio((w, h), n, **HERO); kit.render(out)
    print("seconds", round(time.time() - t, 1))
