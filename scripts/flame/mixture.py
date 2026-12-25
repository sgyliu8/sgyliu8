"""Lean to rich at the first burner: flame temperature, NOx and CO.

The temperature is that of the finished flame, in equilibrium. NOx and CO come from a stirred flame zone of 3 ms and a plain duct of 15 ms,
in ppm, dry, at 15 % oxygen. The mechanism is GRI 3.0, so take NOx within a factor of two. The results are the table MIX in docs/details.js.

    pip install cantera
    python mixture.py 0 .40 .45 .50 1.0 1.4       share of hydrogen in the fuel, then fuel by air against the exact amount
"""
import json, sys
import cantera as ct

T0, P = 575 + 273.15, 29.5e5


def fresh(phi, h2):
    g = ct.Solution("gri30.yaml"); g.TP = T0, P
    g.set_equivalence_ratio(phi, {"CH4": 1 - h2, "H2": h2}, "O2:0.21, N2:0.79"); return g


def ppm(s, name):
    dry = 1 - s["H2O"].X[0]; return s[name].X[0] / dry * (20.9 - 15) / (20.9 - 100 * s["O2"].X[0] / dry) * 1e6 if s["O2"].X[0] < .2 else 0


def burner(phi, h2=0., zone=3e-3, duct=15e-3):
    g = fresh(phi, h2); inlet = ct.Reservoir(g, clone=True); g.equilibrate("HP"); r = ct.IdealGasReactor(g, clone=True); out = ct.Reservoir(g, clone=True)
    feed = ct.MassFlowController(inlet, r, mdot=lambda t: r.mass / zone); ct.PressureController(r, out, primary=feed, K=1e-7); ct.ReactorNet([r]).advance(60 * zone)
    burns = r.T - 273.15 > 900; q = ct.IdealGasConstPressureReactor(r.phase, clone=True); ct.ReactorNet([q]).advance(duct); s = q.phase
    return dict(burns=bool(burns), NOx=round(ppm(s, "NO") + ppm(s, "NO2"), 2), CO=round(ppm(s, "CO"), 2))


if __name__ == "__main__":
    h2 = float(sys.argv[1])
    for phi in map(float, sys.argv[2:]):
        g = fresh(phi, h2); g.equilibrate("HP"); print(json.dumps(dict(phi=phi, C=round(g.T - 273.15), O2=round(100 * g["O2"].X[0] / (1 - g["H2O"].X[0]), 1), **burner(phi, h2))), flush=True)
