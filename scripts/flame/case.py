"""A premixed swirl flame in 2D (axisymmetric, with swirl): writes an OpenFOAM case for XiFoam.

    python case.py FOLDER name=value ...          then:  blockMesh, setFields, XiFoam

The mixture is burnt or not burnt (one equation for b, 1 = fresh); the turbulent flame speed follows Weller's closure, the laminar
one and all gas properties come from Cantera. Lengths in metres. x = 0 is the mouth of the burner.
"""
import os, re, sys, json
import numpy as np, cantera as ct

P = dict(phi=.42, h2=0., T=848.15, p=29.5e5, cone=.253, tip=.033, mouth=.116, wall=.196, long=.80, neck=.13, nose=40., speed=53., swirl=1.0, nx1=70, nx2=200, nr1=44, nr2=40, end=.10, Su=0., Xi=.62, kind="cone", write=.01, hot=1, hub=.0045)


def gas(phi, h2, T, p):
    g = ct.Solution("gri30.yaml"); fuel = {"CH4": 1 - h2, "H2": h2}; air = "O2:0.21, N2:0.79"; out = {}
    g.TP = T, p; g.set_equivalence_ratio(phi, fuel, air); g.TP = T, p
    for name in ("reactants", "products"):
        if name == "products": g.equilibrate("HP")
        X = g.X; k = np.array([s.thermo.coeffs for s in g.species()]); hi, lo = X @ k[:, 1:8], X @ k[:, 8:15]
        out[name] = dict(W=g.mean_molecular_weight, hi=hi, lo=lo, mu=g.viscosity, T=g.T, rho=g.density, Pr=g.viscosity * g.cp / g.thermal_conductivity)
    if P["Su"]: S = P["Su"]
    else:
        g.TP = T, p; g.set_equivalence_ratio(phi, fuel, air); f = ct.FreeFlame(g, width=.006); f.set_refine_criteria(ratio=3, slope=.08, curve=.15); f.solve(0, auto=True); S = float(f.velocity[0])
    return out, S


head = lambda kind, name: 'FoamFile { version 2.0; format ascii; class %s; object %s; }\n' % (kind, name)


def write(root, name, text, kind="dictionary"):
    f = os.path.join(root, name); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(head(kind, os.path.basename(name)) + text)


def field(root, name, dims, inside, patches, kind="volScalarField"):
    body = "".join("  %s { %s }\n" % (k, v) for k, v in {**patches, "axis": "type empty;", "front": "type wedge;", "back": "type wedge;"}.items())
    write(root, "0/" + name, "dimensions %s;\ninternalField uniform %s;\nboundaryField {\n%s}\n" % (dims, inside, body), kind)


def mesh(root, q):
    """Four blocks: the cone (or tube), the chamber behind it, the ring around that, and the narrowing exit."""
    a = np.radians(2.5); c, s = np.cos(a), np.sin(a); L1, r0, R, W, L, N = (q[k] for k in ("cone", "tip", "mouth", "wall", "long", "neck")); L3 = .75 * L
    pts = [(-L1, 0), (0, 0), (L3, 0), (L, 0)]                                                      # 0-3 on the axis
    ring = [(-L1, r0), (0, R), (L3, R), (L, N * R / W), (0, W), (L3, W), (L, N)]                     # 4.. pairs: back (-a), front (+a)
    v = [(x, 0, 0) for x, _ in pts] + [(x, r * c, z * r * s) for z in (-1, 1) for x, r in ring]; b, f = (lambda i: 4 + i), (lambda i: 11 + i)
    n1, n2, n3, m1, m2 = q["nx1"], int(q["nx2"] * .82), int(q["nx2"] * .18), q["nr1"], q["nr2"]
    # (axis start, axis end, end top front/back ...): order for a wedge: 0 1 1' 0' at the axis
    hexes = ["hex (0 1 %d %d 0 1 %d %d) (%d %d 1) simpleGrading (.6 .5 1)" % (b(1), b(0), f(1), f(0), n1, m1), "hex (1 2 %d %d 1 2 %d %d) (%d %d 1) simpleGrading (4 .5 1)" % (b(2), b(1), f(2), f(1), n2, m1),
             "hex (2 3 %d %d 2 3 %d %d) (%d %d 1) simpleGrading (.8 .5 1)" % (b(3), b(2), f(3), f(2), n3, m1), "hex (%d %d %d %d %d %d %d %d) (%d %d 1) simpleGrading (4 ((.5 .5 4) (.5 .5 .25)) 1)" % (b(1), b(2), b(5), b(4), f(1), f(2), f(5), f(4), n2, m2),
             "hex (%d %d %d %d %d %d %d %d) (%d %d 1) simpleGrading (.8 ((.5 .5 4) (.5 .5 .25)) 1)" % (b(2), b(3), b(6), b(5), f(2), f(3), f(6), f(5), n3, m2)]
    quad = lambda *i: "(%s)" % " ".join(map(str, i)); back = [quad(0, b(0), b(1), 1), quad(1, b(1), b(2), 2), quad(2, b(2), b(3), 3), quad(b(1), b(4), b(5), b(2)), quad(b(2), b(5), b(6), b(3))]; fr = [quad(0, 1, f(1), f(0)), quad(1, 2, f(2), f(1)), quad(2, 3, f(3), f(2)), quad(f(1), f(2), f(5), f(4)), quad(f(2), f(3), f(6), f(5))]
    slot = quad(b(0), f(0), f(1), b(1)); patch = lambda name, kind, faces: "%s { type %s; faces (%s); }\n" % (name, kind, " ".join(faces))
    cone = q["kind"] == "cone"; walls = [quad(b(1), f(1), f(4), b(4)), quad(b(4), f(4), f(5), b(5)), quad(b(5), f(5), f(6), b(6))]
    write(root, "system/blockMeshDict", "convertToMeters 1;\nvertices (\n%s);\nblocks (\n%s\n);\nedges ();\nboundary (\n%s);\nmergePatchPairs ();\n" % ("".join("(%.12f %.12f %.12f)\n" % p for p in v), "\n".join(hexes),
          patch("nose", "patch", [quad(0, 0, f(0), b(0))]) + (patch("slot", "patch", [slot]) if cone else patch("tube", "wall", [slot])) + patch("walls", "wall", walls) + patch("outlet", "patch", [quad(3, b(3), f(3), 3), quad(b(3), b(6), f(6), f(3))]) + patch("back", "wedge", back) + patch("front", "wedge", fr) + patch("axis", "empty", [])))


def build(root, q):
    g, Su = gas(q["phi"], q["h2"], q["T"], q["p"]); u, h = g["reactants"], g["products"]; mesh(root, q)
    A = np.pi * q["mouth"] ** 2; slope = np.arctan2(q["mouth"] - q["tip"], q["cone"]); cone = q["kind"] == "cone"
    side = np.pi * (q["mouth"] + q["tip"]) * np.hypot(q["cone"], q["mouth"] - q["tip"]); nose = np.pi * q["tip"] ** 2
    if cone:                                                    # air enters all along the cone: square to its wall, and turning around the axis
        un = (q["speed"] * A - q["nose"] * nose) / side; turn = q["swirl"] * q["speed"]; Uin = {"nose": "(%g 0 0)" % q["nose"], "slot": "(%.4f %.4f %.4f)" % (un * np.sin(slope), -un * np.cos(slope), turn)}; inlets = ["nose", "slot"]
    else: Uin, inlets = {"nose": "(%g 0 0)" % q["speed"]}, ["nose"]
    k0, l0 = 1.5 * (.12 * q["speed"]) ** 2, .1 * q["mouth"]; w0 = k0 ** .5 / (.09 ** .25 * l0); wall = ["walls"] + ([] if cone else ["tube"])
    flow = lambda ins, w, out: {**{n: ins if isinstance(ins, str) else ins[n] for n in inlets}, **{n: w for n in wall}, "outlet": out}
    Z = "type zeroGradient;"; fixed = lambda v: "type fixedValue; value uniform %s;" % v; back = lambda v: "type inletOutlet; inletValue uniform %s; value uniform %s;" % (v, v)
    field(root, "U", "[0 1 -1 0 0 0 0]", "(%g 0 0)" % (.3 * q["speed"]), flow({n: fixed(v) for n, v in Uin.items()}, "type noSlip;", back("(0 0 0)")), "volVectorField")
    psi = g["reactants"]["W"] / 8314.46 / q["T"]
    field(root, "p", "[1 -1 -2 0 0 0 0]", q["p"], flow(Z, Z, "type waveTransmissive; field p; psi thermo:psi; gamma 1.3; fieldInf %g; lInf .5; value uniform %g;" % (q["p"], q["p"])))
    field(root, "T", "[0 0 0 1 0 0 0]", q["T"], flow(fixed(q["T"]), Z, back(round(h["T"])))); field(root, "Tu", "[0 0 0 1 0 0 0]", q["T"], flow(fixed(q["T"]), Z, back(q["T"])))
    field(root, "b", "[0 0 0 0 0 0 0]", 1, flow(fixed(1), Z, back(0))); field(root, "Su", "[0 1 -1 0 0 0 0]", Su, flow(fixed(Su), Z, Z)); field(root, "Xi", "[0 0 0 0 0 0 0]", 2, flow(fixed(1), Z, Z))
    field(root, "k", "[0 2 -2 0 0 0 0]", k0, flow(fixed(k0), "type kqRWallFunction; value uniform %g;" % k0, back(k0))); field(root, "omega", "[0 0 -1 0 0 0 0]", w0, flow(fixed(w0), "type omegaWallFunction; value uniform %g;" % w0, back(w0)))
    calc = "type calculated; value uniform 0;"; field(root, "nut", "[0 2 -1 0 0 0 0]", 0, flow(calc, "type nutkWallFunction; value uniform 0;", calc)); field(root, "alphat", "[1 -1 -1 0 0 0 0]", 0, flow(calc, "type compressible::alphatWallFunction; Prt .85; value uniform 0;", calc))
    part = lambda n, s: "%s { specie { molWeight %.5f; } thermodynamics { Tlow 200; Thigh 6000; Tcommon 1000; highCpCoeffs (%s); lowCpCoeffs (%s); } transport { mu %.4g; Pr %.4g; } }\n" % (n, s["W"], " ".join("%.8g" % v for v in s["hi"]), " ".join("%.8g" % v for v in s["lo"]), s["mu"], s["Pr"])
    write(root, "constant/thermophysicalProperties", "thermoType { type heheuPsiThermo; mixture homogeneousMixture; transport const; thermo janaf; equationOfState perfectGas; specie specie; energy absoluteEnthalpy; }\nstoichiometricAirFuelMassRatio stoichiometricAirFuelMassRatio [0 0 0 0 0 0 0] 17.2;\n" + part("reactants", u) + part("products", h))
    write(root, "constant/turbulenceProperties", "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }\n")
    write(root, "constant/combustionProperties", """laminarFlameSpeedCorrelation constant; fuel Methane; Su Su [0 1 -1 0 0 0 0] %g; SuModel unstrained; equivalenceRatio equivalenceRatio [0 0 0 0 0 0 0] 1; sigmaExt sigmaExt [0 0 -1 0 0 0 0] 1e5;
XiModel algebraic; XiCoef XiCoef [0 0 0 0 0 0 0] %g; XiShapeCoef XiShapeCoef [0 0 0 0 0 0 0] 1; uPrimeCoef uPrimeCoef [0 0 0 0 0 0 0] 1; ignite yes; ignitionSites ( { location (%g 0 %g); diameter %g; start 0; duration 1e-5; strength 1; } ); ignitionSphereFraction 1; ignitionThickness ignitionThickness [0 1 0 0 0 0 0] .001; ignitionCircleFraction .5; ignitionKernelArea ignitionKernelArea [0 2 0 0 0 0 0] .001;\n""" % (Su, q["Xi"], .5 * q["long"], .02 * q["wall"], .1 * q["wall"]))      # the equation for b only runs after a spark; this one falls into gas that is burnt already
    write(root, "system/fvSchemes", """ddtSchemes { default Euler; } gradSchemes { default Gauss linear; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } wallDist { method meshWave; }
divSchemes { default none; div(phi,U) Gauss limitedLinearV 1; div(phid,p) Gauss limitedLinear 1; div(phi,K) Gauss limitedLinear 1; div(phi,k) Gauss limitedLinear 1; div(phi,omega) Gauss limitedLinear 1; div(phiXi,Xi) Gauss limitedLinear 1; div(phiXi,Su) Gauss limitedLinear 1; div(phiSt,b) Gauss limitedLinear01 1;
 div(phi,ft_b_ha_hau) Gauss multivariateSelection { fu limitedLinear01 1; ft limitedLinear01 1; b limitedLinear01 1; ha limitedLinear 1; hau limitedLinear 1; }; div(U) Gauss linear; div((Su*n)) Gauss linear; div((U+((Su*Xi)*n))) Gauss linear; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }\n""")
    write(root, "system/fvSolution", """solvers { "(p|rho).*" { solver PCG; preconditioner DIC; tolerance 1e-7; relTol .02; } "(U|b|Su|Xi|ha|hau|k|omega).*" { solver PBiCGStab; preconditioner DILU; tolerance 1e-7; relTol .01; } }
PIMPLE { nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; }\n""")
    write(root, "system/controlDict", "application XiFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime %g; deltaT 1e-6; writeControl adjustableRunTime; writeInterval %g; purgeWrite 0; writeFormat ascii; writePrecision 7; timePrecision 8; runTimeModifiable true; adjustTimeStep yes; maxCo .6; maxDeltaT 1e-4;\n" % (q["end"], q["write"]))
    write(root, "system/decomposeParDict", "numberOfSubdomains 4; method simple; simpleCoeffs { n (4 1 1); delta .001; }\n")
    hot = "boxToCell { box (.02 -9 -9) (9 9 9); fieldValues ( volScalarFieldValue b 0 volScalarFieldValue T %g ); }" % h["T"] if q["hot"] else ""
    write(root, "system/setFieldsDict", "defaultFieldValues ( volScalarFieldValue b 1 volScalarFieldValue T %g );\nregions ( %s );\n" % (q["T"], hot))
    if not cone: q["profile"] = True
    # Swirl number: momentum around the axis over momentum along it, for the air as it enters
    if cone:
        r = np.linspace(q["tip"], q["mouth"], 200); m = 2 * np.pi * u["rho"] * un * np.trapezoid(r, r) / np.sin(slope); G = 2 * np.pi * u["rho"] * un * turn * np.trapezoid(r * r, r) / np.sin(slope); S = G / (q["mouth"] * u["rho"] * q["speed"] ** 2 * A)
    else: S = 0
    info = dict(q, Su=Su, hot_T=h["T"], rho=u["rho"], S=round(float(S), 3), kg=u["rho"] * q["speed"] * A, Re=u["rho"] * q["speed"] * 2 * q["mouth"] / u["mu"]); json.dump(info, open(os.path.join(root, "info.json"), "w"), default=float); return info


def vanes(root, q, time="0"):
    """After blockMesh: the air from flat vanes, one angle at every radius, around a solid hub. The mean speed stays as asked."""
    body = lambda n: open(f"{root}/constant/polyMesh/{n}").read()
    grab = lambda n: re.search(r"\n\d+\s*\n\(\n(.*)\n\)", body(n), re.S).group(1)
    pts = np.array([[float(v) for v in l.strip("()").split()] for l in grab("points").split("\n")]); faces = grab("faces").split("\n")
    n, s = (int(re.search(r"nose\s*\{[^}]*?%s\s+(\d+);" % k, body("boundary")).group(1)) for k in ("nFaces", "startFace"))
    r, area = np.zeros(n), np.zeros(n)
    for k, f in enumerate(faces[s:s + n]):
        c = pts[[int(i) for i in f[f.index("(") + 1:-1].split()]]; r[k] = np.hypot(*c.mean(0)[1:]); area[k] = np.linalg.norm(sum(np.cross(c[i] - c[0], c[i + 1] - c[0]) for i in range(1, len(c) - 1))) / 2
    open_ = r > q["hub"]; u = np.where(open_, q["speed"] * area.sum() / area[open_].sum(), 0)
    f = f"{root}/{time}/U"; t = open(f).read(); a = t.index("nose", t.index("boundaryField")); a = t.index("{", a); b = t.index("}", a)
    open(f, "w").write(t[:a] + "{ type fixedValue; value nonuniform List<vector> %d (%s); " % (n, " ".join("(%g 0 %g)" % (v, v * q["swirl"]) for v in u)) + t[b:])


if __name__ == "__main__":
    if sys.argv[2:3] == ["vanes"]: vanes(sys.argv[1], json.load(open(sys.argv[1] + "/info.json")), *sys.argv[3:]); sys.exit()
    q = dict(P)
    for a in sys.argv[2:]:
        k, v = a.split("="); q[k] = type(P[k])(v); P[k] = q[k]
    print(build(sys.argv[1], q))
