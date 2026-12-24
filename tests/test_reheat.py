"""The run and fault modes of the engine page: do they match the model, and are they fair to play?"""
import json
import re
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CHECK = json.loads((ROOT / "tests" / "reheat-check.json").read_text(encoding="utf-8"))
PLACES = ["standard", "cold", "desert", "lapaz"]


def node(code):
    script = f"const P = require({json.dumps(str(DOCS / 'plant.js'))}); console.log(JSON.stringify({code}))"
    return json.loads(subprocess.check_output(["node", "-e", script], text=True))


class Labels(HTMLParser):
    """Every data-t label with the mode it belongs to."""
    @classmethod
    def read(cls, page):
        self = cls()
        self.stack, self.found = [], []
        self.feed(page)
        return self.found

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        mode = attrs.get("data-in", self.stack[-1][1] if self.stack else None)
        if "data-t" in attrs:
            self.found.append((mode, attrs["data-t"]))
        if tag not in ("input", "meta", "link", "br", "img"):
            self.stack.append((tag, mode))

    def handle_endtag(self, tag):
        self.stack.pop()


class Model(unittest.TestCase):
    def test_lookup_matches_points_it_was_not_given(self):
        asked = [dict(place=r[0], levers=dict(vanes=r[1], first=r[2], second=r[3])) for r in CHECK if r[3] is not None]
        self.assertGreaterEqual(len(asked), 28)
        got = node(f"{json.dumps(asked)}.map(q => P.at(q.place, q.levers))")
        solved = [r[4:] for r in CHECK if r[3] is not None]
        for q, a, (power, fuel, *_, exhaust, share) in zip(asked, got, solved):
            self.assertAlmostEqual(a["power"], power, delta=1, msg=q)
            self.assertAlmostEqual(a["efficiency"] * 100, power / fuel * 100, delta=.25, msg=q)
            self.assertAlmostEqual(a["exhaust"], exhaust, delta=1, msg=q)
            self.assertAlmostEqual(a["share"], share, delta=.0025, msg=q)

    def test_full_load_is_the_solved_base_load(self):
        """The schedule finds the exhaust limit by itself; the model solved it directly."""
        full = node(f"{json.dumps(PLACES)}.map(p => P.at(p, P.schedule(p)[0].levers))")
        solved = {r[0]: r[4:] for r in CHECK if r[3] is None}
        for place, a in zip(PLACES, full):
            power, fuel, *_, exhaust, _ = solved[place]
            self.assertAlmostEqual(a["power"], power, delta=.8, msg=place)
            self.assertAlmostEqual(a["efficiency"], power / fuel, delta=.002, msg=place)
            self.assertAlmostEqual(a["exhaust"], exhaust, delta=1, msg=place)
        self.assertEqual([round(a["power"]) for a in full], [345, 445, 240, 269])


class Day(unittest.TestCase):
    def test_automatic_control_can_follow_every_day(self):
        for place, s in zip(PLACES, node(f"{json.dumps(PLACES)}.map(p => P.automatic(p))")):
            self.assertGreater(s["followed"], .985, place)
            self.assertEqual(s["trips"], 0, place)
            self.assertLess(s["over"], .5, place)

    def test_the_schedule_covers_the_demand_and_keeps_the_exhaust_limit(self):
        rows = node(f"""{json.dumps(PLACES)}.flatMap(p => Array.from({{length: 97}}, (_, i) => i / 4).map(h => {{
            const need = P.demand(p, h), a = P.at(p, P.autopilot(p, need)); return [(a.power - need) / P.full(p), a.exhaust - P.LIMIT] }}))""")
        self.assertLess(max(abs(r[0]) for r in rows), .004)
        self.assertLess(max(r[1] for r in rows), 1)

    def test_one_lever_is_not_enough(self):
        """Vanes alone overheat the exhaust, so the protection acts; doing nothing misses most of the day."""
        vanes, idle = node("""[true, false].map(play => { const d = P.day('standard')
            d.want = { vanes: 1, first: P.RANGE.first[1], second: 1 }; if (!play) d.want = { ...d.levers }
            while (!d.done) {
              if (play) d.want.vanes += Math.sign(P.demand('standard', d.time / 90 * 24) - d.now.power) * .01
              d.want.vanes = Math.min(Math.max(d.want.vanes, .6), 1); P.step(d, .05) }
            return P.score(d) })""")
        self.assertGreater(vanes["trips"], 0)
        self.assertLess(idle["followed"], .35)

    def test_hints_are_good_enough_for_a_person(self):
        """A player who moves only the lever furthest from its ring, once a second and not quite exactly."""
        rows = node(f"""{json.dumps(PLACES)}.map(place => {{ let seed = 3; const off = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - .5
            const d = P.day(place); let next = 0
            while (!d.done) {{
              if (d.time >= next) {{ next += 1; const m = P.hint(d), width = k => P.RANGE[k][1] - P.RANGE[k][0]
                const k = Object.keys(m).reduce((a, b) => Math.abs(m[a] - d.want[a]) / width(a) >= Math.abs(m[b] - d.want[b]) / width(b) ? a : b)
                d.want = {{ ...d.want, [k]: Math.min(Math.max(m[k] + off() * .02 * width(k), P.RANGE[k][0]), P.RANGE[k][1]) }} }}
              P.step(d, .02) }}
            return P.score(d) }})""")
        for place, s in zip(PLACES, rows):
            self.assertGreater(s["followed"], .95, place)
            self.assertEqual(s["trips"], 0, place)
            self.assertLess(s["over"], 4, place)

    def test_a_little_too_hot_is_an_alarm_and_not_a_trip(self):
        warm = node("""(() => { const d = P.day('standard'); d.levers = { vanes: .8, first: P.RANGE.first[1], second: 0 }
            while (P.at('standard', d.levers).exhaust < P.LIMIT + 8) d.levers.second += .005
            d.want = { ...d.levers }; for (let i = 0; i < 100; i++) P.step(d, .05); return d })()""")
        self.assertAlmostEqual(warm["over"], 5, delta=.1)
        self.assertEqual(warm["trips"], 0)

    def test_protection_puts_out_the_second_burner_and_lets_go(self):
        d = node("""(() => { const d = P.day('standard'); d.levers = { vanes: .6, first: P.RANGE.first[1], second: 1 }; d.want = { ...d.levers }
            const seen = []; for (let i = 0; i < 80; i++) { P.step(d, .05); seen.push([d.now.exhaust, d.levers.second, d.tripped]) }
            d.want.second = .3; for (let i = 0; i < 60; i++) P.step(d, .05)
            return { trips: d.trips, seen, second: d.levers.second } })()""")
        self.assertEqual(d["trips"], 1)
        self.assertGreater(d["seen"][0][0], 700)
        self.assertLess(d["seen"][-1][0], 636)
        self.assertAlmostEqual(d["second"], .3)


class Faults(unittest.TestCase):
    def test_pressure_and_temperature_tell_fouling_from_erosion(self):
        for load in range(3):
            c, h, l = node(f"P.FAULTS.map(f => P.shift({load}, f, 1))")
            self.assertLess(c[0], -2); self.assertLess(h[0], -2); self.assertAlmostEqual(l[0], 0, delta=.1)
            self.assertGreater(c[1], 2); self.assertLess(h[1], -2)

    def test_cases_are_fair(self):
        """Pick the fault whose letters lie nearest to the dots, as a player would."""
        right = node("""(() => { let seed = 7; const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647
            const sets = { all: [0,1,2,3,4,5,6], best: [1], exhaust: [2] }, hits = {}
            for (const s in sets) { hits[s] = 0; for (let i = 0; i < 3000; i++) { const t = P.trouble(random)
              const far = f => sets[s].reduce((sum, k) => sum + (t.readings[k] - P.shift(t.load, f, 1)[k]) ** 2, 0)
              hits[s] += P.FAULTS.reduce((a, b) => far(a) <= far(b) ? a : b) === t.fault } hits[s] /= 3000 }
            return hits })()""")
        self.assertGreater(right["all"], .97)
        self.assertGreater(right["best"], .75)
        self.assertLess(right["exhaust"], right["best"])

    def test_points_reward_few_gauges(self):
        self.assertEqual(node("[1, 2, 3, 4, 5, 7].map(n => P.points(true, n)).concat(P.points(false, 1))"), [5, 4, 3, 2, 1, 1, 0])


class Words(unittest.TestCase):
    def test_every_mode_speaks_both_languages(self):
        page = (DOCS / "index.html").read_text(encoding="utf-8")
        order = re.findall(r'<script src="([^"]+)"', page)
        for f in order:
            self.assertTrue((DOCS / f).is_file(), f)
        code = "".join((DOCS / f"{m}.js").read_text(encoding="utf-8") for m in ("learn", "run", "find"))
        blocks = re.findall(r"const WORDS = (\{.*?\n  \})\n", code, re.S)
        shell = re.search(r"const TEXT = (\{.*?\n\})\n", (DOCS / "page.js").read_text(encoding="utf-8"), re.S).group(1)
        script = """const shape = o => Object.keys(o).sort().map(k => k + (o[k] && typeof o[k] === 'object' ? JSON.stringify(shape(o[k])) : typeof o[k]))
            console.log(JSON.stringify([%s].map(w => [shape(w.en), shape(w.zh), Object.keys(w.en)])))""" % ",".join(f"({b})" for b in [*blocks, shell])
        words = json.loads(subprocess.check_output(["node", "-e", script], text=True))
        self.assertEqual(len(words), 4)
        for en, zh, _ in words:
            self.assertEqual(en, zh)
        known = {"learn": words[0][2], "run": words[1][2], "find": words[2][2], None: words[3][2]}
        for mode, key in Labels.read(page):
            self.assertIn(key, known[mode], mode)



if __name__ == "__main__":
    unittest.main()
