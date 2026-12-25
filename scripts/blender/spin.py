"""The turning rotor for the profile page: python spin.py OUTDIR WIDTH HEIGHT SAMPLES FRAMES [phone] [first,step]
Every ring of blades or bolts moves on by a whole number of its own steps, close to TURN degrees, so the last picture leads
back to the first. Files: still.png (more samples), 00.png, 01.png ..."""
import os, sys, time
import assemble, kit, bpy

TURN = 35.4
PHONE = dict(eye=(-11.9, -9.6, 4.6), roll=6, fit=.015)


if __name__ == "__main__":
    out, w, h, n, frames, *more = sys.argv[1:]; w, h, n, frames = int(w), int(h), int(n), int(frames)
    first, step = map(int, more[-1].split(",")) if more and "," in more[-1] else (0, 1)
    os.makedirs(out, exist_ok=True); t = time.time()
    assemble.build(kit.CUTAWAY)
    kit.studio((w, h), n, **(PHONE if "phone" in more else assemble.HERO))
    sc = bpy.context.scene; sc.render.use_persistent_data = True
    turning = {}
    for o in bpy.data.objects:                               # copies of a ring share the count of their original
        if o.get("part") == "rotor" and "ring" in o:
            pitch = 360 / len(o["ring"]); turning[o.name] = round(TURN / pitch) * pitch, o.matrix_world.copy()
    print("turn by", sorted({round(a, 2) for a, _ in turning.values()}), flush=True)
    if "test" in more:
        kit.render(f"{out}/test.png"); print("test", round(time.time() - t, 1)); sys.exit()
    if first == 0:
        sc.cycles.samples = n * 4; kit.render(f"{out}/still.png"); sc.cycles.samples = n; print("still", round(time.time() - t, 1), flush=True)
    for f in range(first, frames, step):
        for name, (angle, home) in turning.items():
            bpy.data.objects[name].matrix_world = kit.Matrix.Rotation(kit.radians(angle * f / frames), 4, "X") @ home
        kit.render(f"{out}/{f:02}.png"); print(f, round(time.time() - t, 1), flush=True)
