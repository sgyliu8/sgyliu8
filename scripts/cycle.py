"""Design-point air-standard cycle behind the engine drawing.

Textbook assumptions: ideal gas, one constant cp for compression and one for
combustion and expansion, no cooling air, no pressure loss, fuel mass ignored.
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
