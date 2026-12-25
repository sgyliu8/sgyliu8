"""Cold water that spins into a pipe twice as wide: the same mesh and turbulence model as the burner, set against measurements.

    python pipe.py CASE                 then, in that folder: blockMesh, simpleFoam
    python pipe.py CASE compare         mean error at four places

Dellenback, Metzger and Neitzel, AIAA Journal 26 (1988) 669: Reynolds number 30 000, swirl number 0.60. Speeds along and around the axis in m/s,
as tabulated for the open benchmark of the OpenFOAM turbomachinery group. Distances in diameters of the narrow pipe (50.78 mm) from the step.
"""
import os, sys
import numpy as np
from scipy.interpolate import LinearNDInterpolator

from case import field, mesh, write
from look import centres, read, times

D, WIDE, BULK, NU = .05078, .0985, .452, .452 * .05078 / 30000
R = np.array([0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95])        # part of the local radius
IN = [.163, .168, .224, .310, .384, .457, .510, .524, .538, .499], [.015, .215, .358, .450, .536, .563, .538, .488, .442, .334]
ALONG = {.25: [-.038, .002, .133, .332, .529, .568, .107, 0, -.028, -.044, -.024], .5: [-.094, -.077, .002, .169, .412, .511, .366, .162, -.022, -.140, -.155],
         1: [-.174, -.154, -.122, -.024, .138, .285, .338, .275, .150, -.031, -.065], 2: [-.054, -.038, 0, .032, .069, .086, .119, .149, .169, .173, .174]}
ROUND = {.25: [.004, .142, .267, .359, .361, .307, .184, .150, .138, .117, .086], .5: [.006, .080, .196, .280, .314, .276, .207, .158, .135, .121, .042],
         1: [.004, .087, .149, .205, .262, .269, .242, .186, .156, .128, .111], 2: [0, .110, .178, .201, .203, .196, .191, .177, .170, .108, .097]}


def build(root):
    q = dict(cone=2 * D, tip=D / 2, mouth=D / 2, wall=WIDE / 2, long=10 * D, neck=WIDE / 2, nx1=60, nx2=200, nr1=40, nr2=36, kind="tube"); mesh(root, q)
    m = q["nr1"]; w = .5 ** (np.arange(m) / (m - 1)); edge = np.r_[0, np.cumsum(w)] / w.sum(); r = (edge[1:] + edge[:-1]) / 2        # the cells across the inlet
    fade = np.minimum((1 - r) / .1, 1) ** (1 / 7); u, v = (np.interp(r, R[:10], c) * fade for c in IN); area = edge[1:] ** 2 - edge[:-1] ** 2; u, v = u * BULK / (u * area).sum(), v
    k = 1.5 * (.10 * BULK) ** 2; om = k ** .5 / (.09 ** .25 * .0025); Z = "type zeroGradient;"; fixed = lambda a: f"type fixedValue; value uniform {a};"
    vec = "type fixedValue; value nonuniform List<vector> %d (%s);" % (m, " ".join("(%g 0 %g)" % c for c in zip(u, v))); walls = lambda a: {"tube": a, "walls": a}
    field(root, "U", "[0 1 -1 0 0 0 0]", "(.2 0 0)", {"nose": vec, **walls("type noSlip;"), "outlet": Z}, "volVectorField"); field(root, "p", "[0 2 -2 0 0 0 0]", 0, {"nose": Z, **walls(Z), "outlet": fixed(0)})
    field(root, "k", "[0 2 -2 0 0 0 0]", k, {"nose": fixed(k), **walls("type kqRWallFunction; value uniform %g;" % k), "outlet": Z}); field(root, "omega", "[0 0 -1 0 0 0 0]", om, {"nose": fixed(om), **walls("type omegaWallFunction; value uniform %g;" % om), "outlet": Z})
    calc = "type calculated; value uniform 0;"; field(root, "nut", "[0 2 -1 0 0 0 0]", 0, {"nose": calc, **walls("type nutkWallFunction; value uniform 0;"), "outlet": calc})
    write(root, "constant/transportProperties", "transportModel Newtonian; nu %g;\n" % NU); write(root, "constant/turbulenceProperties", "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }\n")
    write(root, "system/fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } wallDist { method meshWave; }\n"
          "divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss limitedLinear 1; div(phi,omega) bounded Gauss limitedLinear 1; div((nuEff*dev2(T(grad(U))))) Gauss linear; }\n")
    write(root, "system/fvSolution", "solvers { p { solver PCG; preconditioner DIC; tolerance 1e-8; relTol .02; } \"(U|k|omega)\" { solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol .05; } }\nSIMPLE { nNonOrthogonalCorrectors 0; consistent no; }\nrelaxationFactors { fields { p .3; } equations { U .6; k .5; omega .5; } }\n")
    write(root, "system/controlDict", "application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 6000; deltaT 1; writeControl timeStep; writeInterval 1000; purgeWrite 2; writeFormat ascii; writePrecision 7; runTimeModifiable true;\n")


def compare(root, picture=None):
    t = times(root)[-1]; C = centres(root); U = read(f"{root}/{t}/U"); at = LinearNDInterpolator((C[:, 0], np.hypot(C[:, 1], C[:, 2])), U[:, [0, 2]]); print("round", t)
    for z in ALONG:
        mine = at(np.full(11, z * D), np.maximum(R, .02) * WIDE / 2)
        for name, m, c in (("along ", ALONG[z], mine[:, 0]), ("around", ROUND[z], mine[:, 1])): print(f"{z:4} D {name} measured  ", np.round(np.array(m) / BULK, 2), "\n              calculated", np.round(c / BULK, 2), f" mean error {np.nanmean(np.abs(c - m)) / BULK:.2f}")


if __name__ == "__main__":
    compare(sys.argv[1]) if sys.argv[2:3] == ["compare"] else build(sys.argv[1])
