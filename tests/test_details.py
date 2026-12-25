"""The physics behind the topics (docs/details.js), and that every topic has its words, drawing and 3D names."""
import json
import re
import struct
import subprocess
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def ask(expression):
    """Value of a JavaScript expression that may use D (details.js) and E (engine.js)."""
    code = f"const D = require('./details.js'), E = require('./engine.js'); console.log(JSON.stringify({expression}))"
    return json.loads(subprocess.check_output(["node", "-e", code], cwd=DOCS, text=True))


class Vanes(unittest.TestCase):
    def test_closing_the_vanes_keeps_the_angle(self):
        kept, left = ask("[[1, .9, .8, .7, .6].map(m => D.triangle(m).over), D.triangle(.6, true).over]")
        self.assertTrue(all(abs(v) < 2 for v in kept), kept)
        self.assertGreater(left, 12)

    def test_schedule_is_the_inverse_of_the_flow_curve(self):
        for m, back in ask("[1, .85, .6].map(m => [m, D.vaneFlow(D.vaneAngle(m))])"):
            self.assertAlmostEqual(m, back, 9)
        self.assertAlmostEqual(ask("D.vaneAngle(.6)"), 43.9, 1)


class Flame(unittest.TestCase):
    def test_delay_matches_the_calculations_it_was_fitted_to(self):
        for ms, T in ((1.17, 1250), (.60, 1303), (.35, 1350), (.21, 1400)):
            self.assertAlmostEqual(ask(f"D.delay({T}, 15)") / ms, 1, delta=.03)

    def test_the_flame_sits_right_only_near_the_design(self):
        self.assertEqual(ask("[970, 1030, 1110].map(C => D.ignition(C).where)"), ["late", "right", "early"])
        self.assertAlmostEqual(ask("D.ignition(1030).ms"), 1.04, 1)


class Cooling(unittest.TestCase):
    def test_bleed_agrees_with_the_cycle(self):
        last, cycle = ask("[D.bleed(12), E.solve({ ratio: 30, fire: 1250, second: 1 }).t[1] - 273.15]")
        self.assertAlmostEqual(last["C"], cycle, 0)
        self.assertAlmostEqual(last["bar"], 30.39, 1)

    def test_one_stage_is_right_for_every_place(self):
        for place, best in (("hpvane", 12), ("lpvane", 9), ("wheels", 6)):
            verdicts = ask(f"Array.from({{ length: 9 }}, (_, i) => D.feed('{place}', i + 4).verdict)")
            self.assertEqual(verdicts[best - 4], "right", place)
            self.assertEqual(verdicts[0], "back", place)
            self.assertEqual(set(verdicts[best - 3:]), {"waste"} if best < 12 else set(), place)
            self.assertLessEqual(set(verdicts[:best - 4]), {"back", "between"}, place)

    def test_metal(self):
        self.assertAlmostEqual(ask("D.cooled(1573, 848, .7 / .7 * .04693, .4, 0)"), 1148, 0)
        for part in ("hpvane", "hpblade"):
            t = ask(f"[0, .5, 1, 1.5].map(w => D.metal('{part}', w))")
            self.assertEqual(t, sorted(t, reverse=True))
            self.assertAlmostEqual(t[2], 845, delta=10)
            self.assertAlmostEqual(t[0], ask(f"D.PARTS.{part}.gas"), 6)


class Blades(unittest.TestCase):
    def test_both_blades_turn_the_flow_most_at_the_foot(self):
        turned = "[0, .5, 1].map(f => { const s = D.section('%s', f); return Math.abs(s.in - s.out) })"
        self.assertEqual(ask(turned % "cold"), [38, 23, 8])
        self.assertEqual(ask(turned % "last"), [76, 65, 52])


class Oil(unittest.TestCase):
    def test_film_and_heat_at_full_speed(self):
        f = ask("D.film(3000)")
        self.assertTrue(60 < f["thin"] < 90 and 250 < f["kW"] < 350, f)

    def test_lift_oil_is_needed_only_when_turning_slowly(self):
        self.assertTrue(ask("D.film(100).thin < D.THIN"))
        self.assertTrue(ask("[400, 1000, 3000].every(n => D.film(n).thin > D.THIN)"))
        thin = ask("[50, 100, 300, 1000, 3000].map(n => D.film(n).thin)")
        self.assertEqual(thin, sorted(thin))

    def test_oil_gets_thinner_when_hot(self):
        self.assertAlmostEqual(ask("D.nu(40)"), 32, delta=1.5)
        self.assertAlmostEqual(ask("D.nu(100)"), 5.4, delta=.4)

    def test_thrust_pads_share_the_play(self):
        near, far, back = ask("[D.thrust(1).near, D.thrust(1).far, D.thrust(-.4).near]")
        self.assertAlmostEqual(near + far, 400)
        self.assertLess(near, 40)
        self.assertGreater(back, 200)

    def test_the_collar_leans_on_the_pads_that_carry_it(self):
        """In the drawing the front is on the left: pushed forwards, the collar must stand left of the middle."""
        code = """(() => { globalThis.add = (svg, tag, look) => (tag === 'path' && look.fill === 'var(--drum)' && (globalThis.collar = look.d), {}); globalThis.still = {}; globalThis.Details = D
          eval(require('fs').readFileSync('./figures.js', 'utf8').replace("'use strict'", '').replace('const Figures', 'globalThis.Figures'))
          return [1, 0, -.4].map(load => { Figures.thrust({}, 400, 215, { load, ...D.thrust(load) }, ['', '']); const x = collar.match(/[\\d.]+(?= )/g).map(Number).slice(1, 5); return (Math.min(...x) + Math.max(...x)) / 2 - 200 }) })()"""
        front, middle, rear = ask(code)
        self.assertLess(front, -10)
        self.assertAlmostEqual(middle, 0, 0)
        self.assertGreater(rear, 10)


class Diagram(unittest.TestCase):
    def test_the_states_lie_on_their_isobars(self):
        """The T-s chart draws its isobars with these formulas: states 2, 3 on p2, 4, 5 on p2/2, 1 and 6 on one bar."""
        code = """(() => { const c = E.solve({ ratio: 30, fire: 1250, second: 1 }), s = x => E.state(c, x).s, T = c.t
          const from = { T: T[1], s: s(.42) }, at = (T, p) => T < from.T ? from.s + E.CP_AIR * Math.log(T / from.T) - E.R_AIR * Math.log(p) : from.s + E.CP_GAS * Math.log(T / from.T) - E.R_GAS * Math.log(p)
          return [[at(T[2], 1), s(.54)], [at(T[3], .5), s(.6)], [at(T[4], .5), s(.712)], [at(T[0], 1 / 30), 0], [at(T[5], 1 / 30), s(1)]] })()"""
        for drawn, state in ask(code)[:4]:
            self.assertAlmostEqual(drawn, state, delta=.012)


class Topics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kinds = {}
        for name in ("engine", "oil", "blades"):
            data = (DOCS / f"{name}.glb").read_bytes()
            nodes = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])["nodes"]
            cls.kinds[name] = {k for n in nodes if "kind" in n.get("extras", {}) for k in (n["extras"]["kind"], *n["extras"].get("zones", {}))}

    def test_every_part_has_a_name_in_both_languages(self):
        code = (DOCS / "stage.js").read_text(encoding="utf-8")
        words = re.search(r"const WORDS = (\{.*?\n  \})\n", code, re.S).group(1)
        for lang in ("en", "zh"):
            known = set(json.loads(subprocess.check_output(["node", "-e", f"console.log(JSON.stringify(Object.keys(({words}).{lang}.kinds)))"], text=True)))
            for file, kinds in self.kinds.items():
                self.assertEqual(kinds - known, set(), f"{file}, {lang}")

    def test_the_drawing_flies_to_parts_that_exist(self):
        asked = set(re.findall(r"W \* \.2\d, '([a-z ]+)'\)|Stage\.focus\('([a-z ]+)'\)", (DOCS / "figures.js").read_text(encoding="utf-8")))
        asked = {a or b for a, b in asked}
        self.assertEqual(len(asked), 6)
        self.assertLessEqual(asked, self.kinds["oil"])


if __name__ == "__main__":
    unittest.main()
