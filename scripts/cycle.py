"""Design-point air-standard cycle behind the engine drawing.

Textbook assumptions: ideal gas, one constant cp for compression and one for
combustion and expansion, no pressure loss, fuel mass ignored. solve() leaves
out the cooling air; cooled() shows what it costs.
"""
from dataclasses import dataclass

KELVIN = 273.15
CP_AIR, GAMMA_AIR = 1.005, 1.4      # kJ/(kg K)
CP_GAS, GAMMA_GAS = 1.148, 4 / 3
T_INLET = 15 + KELVIN
T_FIRE = 1250 + KELVIN              # exit of each burner that is lit
PRESSURE_RATIO = 30
HP_EXPANSION = 2                    # pressure ratio across the first turbine
ETA_POLY = 0.90


@dataclass(frozen=True)
class Cycle:
    """Temperatures in kelvin at the exits of the components, in flow order."""
    inlet: float
    compressor: float
    burner1: float
    hp_turbine: float
    burner2: float
    lp_turbine: float

    @property
    def work(self):
        turbines = (self.burner1 - self.hp_turbine) + (self.burner2 - self.lp_turbine)
        return CP_GAS * turbines - CP_AIR * (self.compressor - self.inlet)

    @property
    def heat(self):
        return CP_GAS * ((self.burner1 - self.compressor) + (self.burner2 - self.hp_turbine))

    @property
    def efficiency(self):
        return self.work / self.heat

    def celsius(self):
        """Values as drawn: rounded to 5 °C, which is all this model deserves."""
        return {k: int(5 * round((v - KELVIN) / 5)) for k, v in vars(self).items()}


# Cooling air of this engine: (behind which compressor stage, share of the inlet air, the row it cools).
STAGES, LP_ROWS = 12, 4
COOLING = ((12, .050, "hp vane"), (12, .035, "hp blade"), (9, .040, "lp vane 1"), (9, .030, "lp blade 1"),
           (9, .020, "lp vane 2"), (6, .012, "lp blade 2"), (6, .010, "lp vane 3"))
MIXING = .07                        # pressure lost where air joins the gas, per share of it (Horlock and others, 2001)


def cooled(takes=COOLING, second_burner=True, ratio=PRESSURE_RATIO):
    """The same cycle with air taken out of the compressor, per kg of air at the inlet: work, heat (kJ), efficiency, exhaust (K).

    The burners still reach T_FIRE. Air for a row of vanes joins before the row works, air for blades behind it.
    A place that is no row of the turbine ("out") means that the air is lost.
    """
    compress, expand = (GAMMA_AIR - 1) / GAMMA_AIR / ETA_POLY, (GAMMA_GAS - 1) / GAMMA_GAS * ETA_POLY
    rise = T_INLET * (ratio ** compress - 1) / STAGES
    left = lambda stage: 1 - sum(share for behind, share, _ in takes if behind < stage)
    work, flow, p = -CP_AIR * rise * sum(left(k) for k in range(1, STAGES + 1)), left(STAGES + 1), ratio

    def join(t, place):
        nonlocal flow, p
        for behind, share, where in takes:
            if where == place:
                t = (flow * t + share * (T_INLET + rise * behind)) / (flow + share)
                flow += share
                p *= 1 - MIXING * share / flow
        return t

    def row(t, name, drop):
        nonlocal work, p
        t = join(t, name.format("vane"))
        after = t * (drop or p) ** -expand
        work += flow * CP_GAS * (t - after)
        p /= drop or p
        return join(after, name.format("blade"))

    heat = flow * CP_GAS * (T_FIRE - T_INLET - rise * STAGES)
    t = row(T_FIRE, "hp {}", HP_EXPANSION)
    if second_burner:
        heat, t = heat + flow * CP_GAS * (T_FIRE - t), T_FIRE
    for i in range(1, LP_ROWS + 1):                     # the last row expands to the pressure outside
        t = row(t, f"lp {{}} {i}", (ratio / HP_EXPANSION) ** (1 / LP_ROWS) if i < LP_ROWS else None)
    return dict(work=work, heat=heat, efficiency=work / heat, exhaust=t)


def solve(second_burner=True):
    compress = (GAMMA_AIR - 1) / GAMMA_AIR / ETA_POLY
    expand = (GAMMA_GAS - 1) / GAMMA_GAS * ETA_POLY
    t2 = T_INLET * PRESSURE_RATIO ** compress
    t4 = T_FIRE * HP_EXPANSION ** -expand
    t5 = T_FIRE if second_burner else t4
    t6 = t5 * (PRESSURE_RATIO / HP_EXPANSION) ** -expand
    return Cycle(T_INLET, t2, T_FIRE, t4, t5, t6)


if __name__ == "__main__":
    on, off = solve(True), solve(False)
    for name, c in (("second burner on", on), ("second burner off", off)):
        print(f"{name}: {c.celsius()} work {c.work:.0f} kJ/kg efficiency {c.efficiency:.1%}")
    print(f"extra work from the second burner: {on.work / off.work - 1:.0%}")
    air = cooled()
    print(f"with {sum(s for _, s, _ in COOLING):.1%} of the air for cooling: work {air['work']:.0f} kJ/kg efficiency {air['efficiency']:.1%} exhaust {air['exhaust'] - KELVIN:.0f} °C")
