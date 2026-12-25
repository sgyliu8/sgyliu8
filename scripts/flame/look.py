"""python look.py CASE [TIME] OUT.png : temperature with streamlines above, axial and swirl velocity below."""
import sys, os, re, json, numpy as np, subprocess
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.interpolate import griddata
def read(f):
    t = open(f).read(); m = re.search(r"internalField\s+nonuniform List<(\w+)>\s*\n?(\d+)\s*\n?\(", t)
    if not m:
        v = re.search(r"internalField\s+uniform\s+([^;]+);", t).group(1); return np.array([float(x) for x in v.strip("()").split()])
    body = t[m.end():t.index("\n)", m.end())]; a = np.fromstring(body.replace("(", " ").replace(")", " "), sep=" "); return a.reshape(-1, 3) if m.group(1) == "vector" else a
def times(root): return sorted([d for d in os.listdir(root) if re.fullmatch(r"[\d.e-]+", d)], key=float)
def centres(root):
    f = os.path.join(root, "centres.npy")
    if not os.path.exists(f):
        body = lambda n: re.search(r"\n\d+\s*\n\(\n(.*)\n\)", open(f"{root}/constant/polyMesh/{n}").read(), re.S).group(1)
        P = np.fromstring(body("points").replace("(", " ").replace(")", " "), sep=" ").reshape(-1, 3); faces = [[int(i) for i in l[l.index("(") + 1:-1].split()] for l in body("faces").split("\n")]
        mid = np.array([P[list(dict.fromkeys(i))].mean(0) for i in faces]); C = None; tot = cnt = 0
        for n in ("owner", "neighbour"):
            o = np.fromstring(body(n), sep=" ", dtype=int); N = N if n != "owner" else o.max() + 1; tot = tot + np.stack([np.bincount(o, mid[:len(o), k], N) for k in range(3)], 1); cnt = cnt + np.bincount(o, minlength=N)
        np.save(f, tot / cnt[:, None])
    return np.load(f)
def load(root, t):
    C = centres(root); U, T, b, p = (read(f"{root}/{t}/{n}") for n in ("U", "T", "b", "p")); return dict(x=C[:, 0], r=np.hypot(C[:, 1], C[:, 2]), U=U, T=T, b=b, p=p)
if __name__ == "__main__":
    root, out = sys.argv[1], sys.argv[-1]; t = sys.argv[2] if len(sys.argv) > 3 else times(root)[-1]; d = load(root, t); q = json.load(open(f"{root}/info.json"))
    xi, ri = np.linspace(-q["cone"], q["long"], 420), np.linspace(0, q["wall"], 90); X, R = np.meshgrid(xi, ri); inside = np.where(xi < 0, q["tip"] + (q["mouth"] - q["tip"]) * (xi + q["cone"]) / q["cone"], q["wall"])[None] >= R
    on = lambda v: np.where(inside, griddata((d["x"], d["r"]), v, (X, R), method="linear", fill_value=np.nan), np.nan); u, v, w, T = on(d["U"][:, 0]), on(d["U"][:, 1]), on(d["U"][:, 2]), on(d["T"] - 273)
    fig, ax = plt.subplots(3, 1, figsize=(9, 7.4)); m = ax[0].pcolormesh(X, R, T, cmap="inferno", vmin=500, vmax=q["hot_T"] - 273); fig.colorbar(m, ax=ax[0]); ax[0].streamplot(xi, ri, np.nan_to_num(u), np.nan_to_num(v), color="w", linewidth=.5, density=1.4, arrowsize=.6)
    for a, f, l in ((ax[1], u, q["speed"] * 1.8), (ax[2], w, q["speed"] * 1.6)): m = a.pcolormesh(X, R, f, cmap="RdBu_r", vmin=-l, vmax=l); fig.colorbar(m, ax=a); a.contour(X, R, f, [0], colors="k", linewidths=.6)
    ax[0].set_title(f"{root} t={float(t)*1e3:.1f} ms  umax {np.nanmax(u):.0f} umin {np.nanmin(u):.0f} wmax {np.nanmax(np.abs(w)):.0f}")
    for a in ax: a.set_aspect("equal")
    plt.tight_layout(); plt.savefig(out, dpi=80)
