"""Checks both builds of the engine and the two small models beside it: python check.py [hero] [web] [oil] [blades]   (no argument: all)

1  every object has a part, a kind and a material, and every number is finite
2  nothing that spins comes near a standing part: all surfaces are drawn into one (x, radius) map, where a cell stands for a
   whole circle, so the test holds at every angle of the rotor; and along x nothing spins outside the casing wall
3  triangles and objects stay within the budget below, so that the web page stays light
4  every closed body has its faces turned outwards (positive volume)
5  compressor and turbine blades turn the shaft the same way, and the vanes bend the other way
"""
import importlib, sys, time
import numpy as np
import assemble, kit, bpy

CELL = .0025                                                 # two surfaces closer than this count as touching
BUDGET = dict(compressor=(420, 58, 60), bearings=(20, 8, 24), burners=(200, 30, 30), turbine=(260, 40, 30), housing=(160, 45, 25), air=(30, 16, 4))     # thousand drawn, thousand stored, objects
TOTAL = dict(drawn=860, stored=185, objects=160)
wrong = []


def fail(*words):
    wrong.append(" ".join(map(str, words))); print("  WRONG", *words)


def arrays(o, dep, cache):
    """Points (world), triangles of one object; the mesh with its modifiers."""
    e = o.evaluated_get(dep); key = o.data.name if not o.modifiers else o.name
    if key not in cache:
        me = e.to_mesh(); me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
        cache[key] = v.reshape(-1, 3), t.reshape(-1, 3); e.to_mesh_clear()
    v, t = cache[key]; m = np.array(o.matrix_world, np.float32)
    return v @ m[:3, :3].T + m[:3, 3], t


def pieces(count, t):
    """Number of the loose body each point belongs to."""
    label = np.arange(count)
    while True:
        low = label[t].min(1); new = label.copy()
        for k in range(3):
            np.minimum.at(new, t[:, k], low)
        new = new[new]
        if (new == label).all():
            return label
        label = new


def volumes(v, t):
    """(signed volume, closed?, size) of every loose body."""
    g = np.round(v / 1e-5).astype(np.int64) + 2 ** 20; same, back = np.unique((g[:, 0] << 42) + (g[:, 1] << 21) + g[:, 2], return_inverse=True); q = back[t]
    q = q[(q[:, 0] != q[:, 1]) & (q[:, 1] != q[:, 2]) & (q[:, 2] != q[:, 0])]
    if not len(q):
        return []
    p = np.zeros((len(same), 3)); p[back] = v
    label = pieces(len(same), q)[q[:, 0]]
    names, which = np.unique(label, return_inverse=True)
    centre = np.stack([np.bincount(which, p[q].mean(1)[:, k]) for k in range(3)], 1) / np.bincount(which)[:, None]
    a, b, c = (p[q[:, k]] - centre[which] for k in range(3))
    volume = np.bincount(which, np.einsum("ij,ij->i", a, np.cross(b, c)) / 6)
    edge = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]); owner = np.tile(which, 3)
    n = len(same); key = edge.min(1) * n + edge.max(1); way = np.where(edge[:, 0] < edge[:, 1], 1, -1)
    keys, at = np.unique(key, return_inverse=True); balance = np.bincount(at, way)
    open_ = np.bincount(owner, balance[at] != 0)
    size = np.maximum.reduceat(p[q].max(1)[np.argsort(which, kind="stable")], np.r_[0, np.cumsum(np.bincount(which))[:-1]]) - \
           np.minimum.reduceat(p[q].min(1)[np.argsort(which, kind="stable")], np.r_[0, np.cumsum(np.bincount(which))[:-1]])
    return [(volume[i], open_[i] == 0, size[i].max()) for i in range(len(names))]


X0, NX, NR = -5.75, round(11.1 / CELL), round(2.6 / CELL)


def stamp(grid, number, v, t):
    """Draw triangles into the (x, radius) map."""
    p = v[t]; flat = np.stack([p[..., 0], np.hypot(p[..., 1], p[..., 2])], 2)
    side = np.linalg.norm(flat - np.roll(flat, 1, 1), axis=2).max(1)
    d1, d2 = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]
    thin = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) < CELL * .5 * side      # a strip of a turned part: its edges are enough
    long = np.linalg.norm(p - np.roll(p, 1, 1), axis=2).max(1)                       # chords about the axis dip inwards: look at their middle too
    need = np.maximum(np.ceil(side / CELL * 1.05), np.where(long > .02, 4, 1))
    need = np.ceil(1.35 ** np.ceil(np.log(need) / np.log(1.35) - 1e-9)).astype(int)
    for n in np.unique(need):
        for edges in (False, True):
            pick = p[(need == n) & (thin == edges)]
            if not len(pick): continue
            i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); keep = i + j <= n
            if edges: keep &= (i == 0) | (j == 0) | (i + j == n)
            i, j = i[keep] / n, j[keep] / n
            for part in np.array_split(pick, max(1, len(pick) * len(i) // 2_000_000 + 1)):
                q = part[:, 0, None] + i[None, :, None] * (part[:, 1] - part[:, 0])[:, None] + j[None, :, None] * (part[:, 2] - part[:, 0])[:, None]
                a = ((q[..., 0] - X0) / CELL).astype(np.int32).ravel(); b = (np.hypot(q[..., 1], q[..., 2]) / CELL).astype(np.int32).ravel()
                ok = (a >= 0) & (a < NX) & (b < NR); grid[a[ok], b[ok]] = number


def bend(v, t, middle):
    """How a blade is bent at mid height: > 0 if its middle line lies ahead (in the turning direction) of the line from nose to tail."""
    r, q = np.hypot(v[:, 1], v[:, 2]), np.arctan2(-v[:, 1], v[:, 2])
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = e[(r[e[:, 0]] < middle) & (r[e[:, 1]] >= middle)]
    k = (middle - r[e[:, 0]]) / (r[e[:, 1]] - r[e[:, 0]]); at = lambda f: f[e[:, 0]] + k * (f[e[:, 1]] - f[e[:, 0]])
    x, q = at(v[:, 0]), at(q); line = np.polyfit(x, q, 2)
    return -line[0] * np.ptp(x) ** 2


def check(web):
    print("web" if web else "hero"); t0 = time.time()
    numbers = {}
    kit.clear(); kit.WEB, kit.SHELLS = web, kit.HALVES if web else kit.CUTAWAY
    import importlib
    for name in assemble.MODULES:
        importlib.import_module(name).build()
        for o in bpy.data.objects:
            if "module" not in o: o["module"] = name
    bpy.context.view_layer.update()
    dep, cache = bpy.context.evaluated_depsgraph_get(), {}
    parts = {"rotor"} | {p for p, _, _ in kit.SHELLS}
    maps = [np.zeros((NX, NR), np.int16), np.zeros((NX, NR), np.int16)]; names = [None]
    drawn, stored, objects, seen, kinds, bad, open_bodies, opened = {}, {}, {}, set(), set(), 0, 0, {}
    for o in list(bpy.data.objects):
        if "flow" in o: continue                             # a line for the page, not a part
        if o.type != "MESH": fail(o.name, "is no mesh"); continue
        m = o["module"]; v, t = arrays(o, dep, cache)
        drawn[m] = drawn.get(m, 0) + len(t)
        if o.get("copy"): continue
        objects[m] = objects.get(m, 0) + 1
        if o.get("part") not in parts: fail(o.name, "has the part", o.get("part"))
        if not o.get("kind"): fail(o.name, "has no kind")
        if not o.data.materials or any(x is None for x in o.data.materials): fail(o.name, "has no material")
        if (o.get("part") == "rotor") != bool(o.get("spins")): fail(o.name, "rotor and spins disagree")
        if not np.isfinite(v).all(): fail(o.name, "has points at infinity"); continue
        kinds.add(o.get("kind"))
        if o.data.name not in seen:
            seen.add(o.data.name); stored[m] = stored.get(m, 0) + len(t)
            for volume, closed, size in volumes(v, t):
                if not closed and size < .5 and volume < -1e-6 * size ** 3:      # nuts and discs without a back; the sign means nothing for long open walls
                     bad += 1; fail(o.name, "has an open body turned inside out, size", round(float(size), 3))
                if not closed: open_bodies += 1; opened[o.name] = opened.get(o.name, 0) + 1
                elif volume < -1e-9 * max(size, .01): bad += 1; fail(o.name, "has a body turned inside out, size", round(float(size), 3))
        names.append(o.name)
        if "flame" not in o["kind"]: stamp(maps[int(o["spins"])], len(names) - 1, v, t)
    # 2 contact
    both = np.argwhere((maps[0] > 0) & (maps[1] > 0)); pairs = {}
    for a, b in both: pairs.setdefault((names[maps[1][a, b]], names[maps[0][a, b]]), []).append((round(X0 + a * CELL, 3), round(b * CELL, 3)))
    for (a, b), where in pairs.items(): fail(a, "touches", b, len(where), "places, first at x, r =", where[0])
    x = X0 + CELL * np.arange(NX); inside = (x > -4.98) & (x < 4.98)
    top = np.where(maps[1].any(1), NR - 1 - maps[1][:, ::-1].argmax(1), 0) * CELL; wall = np.array([kit.casing(kit.S(q)) for q in x])
    if (top[inside] > wall[inside] - .002).any(): i = np.argmax(np.where(inside, top - wall, -9)); fail("the rotor reaches past the casing line at x =", round(x[i], 3), "by", round(top[i] - wall[i], 4))
    rows = (top > .9 * wall) & inside; print("  smallest gap between blade tips and casing line", round(float((wall - top)[rows].min()), 4))
    # 5 which way
    for o in bpy.data.objects:
        if o.get("copy") or o.get("kind") not in ("blade", "vane", "variable vane") or not any(w in o.name for w in ("rotor blade", "turbine.blade", "vane ", "turbine.vane")) or "exit" in o.name: continue
        v, t = arrays(o, dep, cache); label = pieces(len(v), t)
        big = max(np.unique(label), key=lambda k: np.ptp(np.hypot(*v[label == k][:, 1:].T)))       # the tallest body is a blade
        t = t[label[t[:, 0]] == big]; p = v[label == big]; a = np.arctan2(-p[:, 1].mean(), p[:, 2].mean()); p = v.copy(); y, z = v[:, 1], v[:, 2]
        p[:, 1], p[:, 2] = y * np.cos(a) + z * np.sin(a), -y * np.sin(a) + z * np.cos(a)            # turned to the top
        s = kit.S(v[label == big][:, 0].mean()); way = bend(p, t, (kit.hub(s) + kit.casing(s)) / 2)
        turbine = o.name.startswith("turbine"); want = (1 if turbine else -1) * (1 if o["spins"] else -1)
        numbers[o.name] = round(float(way), 4)
        if way * want <= 0: fail(o.name, "is bent the wrong way", round(float(way), 4))
    # 3 budget
    for m in assemble.MODULES:
        line = f"  {m:11}{drawn[m]:>10,} drawn {stored[m]:>10,} stored {objects[m]:>4} objects"
        if web:
            d, s, n = BUDGET[m]; line += f"   budget {d}k / {s}k / {n}"
            if drawn[m] > d * 1000 or stored[m] > s * 1000 or objects[m] > n: fail(m, "is over its budget")
        print(line)
    n = sum(max(1, len(o.data.materials)) for o in bpy.data.objects if o.type == "MESH" and not o.get("copy"))
    print(f"  {'all':11}{sum(drawn.values()):>10,} drawn {sum(stored.values()):>10,} stored {sum(objects.values()):>4} objects, {n} draw calls, {open_bodies} open bodies left out of the volume test")
    if web and (sum(drawn.values()) > TOTAL["drawn"] * 1000 or sum(stored.values()) > TOTAL["stored"] * 1000 or sum(objects.values()) > TOTAL["objects"]): fail("over the budget in all")
    if opened: print("  open bodies:", opened)
    print("  kinds:", ", ".join(sorted(kinds))); print("  seconds", round(time.time() - t0, 1))


def small(name, budget):
    """The oil system or the single blades: kinds, materials, numbers, faces outwards, budget (thousand triangles, draw calls)."""
    print(name); kit.clear(); importlib.import_module(name).build(); bpy.context.view_layer.update()
    dep, cache, count, calls, open_bodies, kinds = bpy.context.evaluated_depsgraph_get(), {}, 0, 0, 0, set()
    for o in bpy.data.objects:
        if "flow" in o: continue
        if o.type != "MESH": fail(o.name, "is no mesh"); continue
        v, t = arrays(o, dep, cache); count += len(t); calls += len(o.data.materials); kinds.add(o.get("kind"))
        if not o.get("kind"): fail(o.name, "has no kind")
        if not o.data.materials or any(x is None for x in o.data.materials): fail(o.name, "has no material")
        if not np.isfinite(v).all(): fail(o.name, "has points at infinity"); continue
        for volume, closed, size in volumes(v, t):
            if not closed: open_bodies += 1
            elif volume < -1e-6 * max(size, .01) ** 3: fail(o.name, "has a body turned inside out, size", round(float(size), 3))
    print(f"  {count:,} triangles, {calls} draw calls, {open_bodies} open bodies left out of the volume test"); print("  kinds:", ", ".join(sorted(map(str, kinds))))
    if count > budget[0] * 1000 or calls > budget[1]: fail(name, "is over its budget")


if __name__ == "__main__":
    for one in sys.argv[1:] or ["hero", "web", "oil", "blades"]:
        if one in ("hero", "web"): check(one == "web")
        else: small(*{"oil": ("oil", (70, 36)), "blades": ("exhibits", (80, 24))}[one])
    print("OK" if not wrong else f"{len(wrong)} things to fix"); sys.exit(bool(wrong))
