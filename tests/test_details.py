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
            verdicts = dict(ask(f"Array.from({{ length: 10 }}, (_, i) => [i + 3, D.feed('{place}', i + 3).verdict])"))
            self.assertEqual((verdicts[3], verdicts[best]), ("back", "right"), place)
            self.assertEqual({s for s, v in verdicts.items() if v in ("right", "waste")}, {s for s in (6, 9, 12) if s >= best}, place)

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


class Bleed(unittest.TestCase):
    def test_no_cooling_is_the_engine_of_the_other_sections(self):
        none, plain = ask("[D.cost(0), E.solve({ ratio: 30, fire: 1250, second: 1 })]")
        self.assertAlmostEqual(none["power"], 1, 9)
        self.assertAlmostEqual(none["efficiency"], plain["efficiency"], 9)

    def test_air_costs_power_and_lost_air_costs_more(self):
        """A published chart for large engines, which are cooled already: 5 % of the air more, blown away behind the compressor, takes about 13 % of the power."""
        self.assertAlmostEqual(ask("1 - E.cooled([...E.COOLING, [12, .05, 'out']]).work / E.cooled().work"), .13, delta=.02)
        for share in (.05, .1, .2):
            back, lost = ask(f"[D.cost({share}).power, D.cost({share}, true).power]")
            self.assertTrue(lost < back < 1, share)

    def test_earlier_stages_cost_less(self):
        for place, stages in (("hpvane", [12]), ("lpvane", [9, 12]), ("wheels", [6, 9, 12])):      # the ones with enough pressure for it
            cost = ask(f"{stages}.map(s => D.each('{place}', s).power)")
            self.assertTrue(all(c < 0 for c in cost), cost)
            self.assertEqual(cost, sorted(cost, reverse=True), place)


class Mixture(unittest.TestCase):
    def test_from_blown_out_to_flashback(self):
        self.assertEqual(ask("[.3, .43, .55, 1, 1.5].map(f => D.mix(f).state)"), ["out", "clean", "much", "much", "rich"])
        self.assertEqual(ask("[.15, .28, .4].map(f => D.mix(f, true).state)"), ["out", "clean", "home"])

    def test_hottest_just_past_the_exact_mixture(self):
        hot = ask("Array.from({ length: 141 }, (_, i) => D.mix(.2 + i / 100).C)")
        self.assertTrue(1.0 <= .2 + hot.index(max(hot)) / 100 <= 1.12)
        nox = ask("[.4, .5, .6, .7, .8, 1, 1.4].map(f => D.mix(f).nox)")      # the most a little on the lean side, where some oxygen is left
        self.assertEqual(nox, sorted(nox[:5]) + sorted(nox[5:], reverse=True))


class Hum(unittest.TestCase):
    def test_the_delay_decides(self):
        states = ask("Array.from({ length: 61 }, (_, i) => D.hum(2 + i / 10).state)")
        self.assertIn("hums", states)
        self.assertIn("quiet", states)

    def test_the_picture_agrees_with_the_verdict(self):
        """push > 0: the heat comes while the pressure is up. Only then may the wave grow, and strongly pushed waves do grow."""
        for r in ask("Array.from({ length: 61 }, (_, i) => D.hum(2 + i / 10))"):
            if r["growth"] > 0: self.assertGreater(r["push"], -.35, r)
            if r["push"] < -.35: self.assertEqual(r["state"], "quiet", r)


class Holes(unittest.TestCase):
    """The wall with cooling holes. The numbers come from a second program that solves the same equations in another way."""
    def test_without_holes_it_is_the_plain_hum(self):
        wall, plain = ask("[D.holes(0), D.hum(5)]")
        for key in ("growth", "tone", "size"): self.assertAlmostEqual(wall[key], plain[key], 9)
        self.assertEqual((wall["share"], wall["hotter"], wall["state"]), (0, 0, "few"))

    def test_against_the_second_program(self):
        for n, second, growth, tone, hotter, state in ((0, 0, 30.159, 150.176, 0, "few"), (400, 0, 21.415, 150.143, 43.8, "few"), (1450, 0, -1.079, None, 182.5, "hot"), (400, 1, 6.130, None, None, "few"),
                                                       (600, 1, -1.204, 147.559, 20.3, "calm"), (1000, 1, -7.396, None, None, "calm"), (1400, 1, -8.091, 143.657, 48.7, "full")):
            r = ask(f"D.holes({n}, {'true' if second else 'false'})")
            self.assertAlmostEqual(r["growth"], growth, delta=.01, msg=n)
            if tone: self.assertAlmostEqual(r["tone"], tone, delta=.01, msg=n)
            if hotter is not None: self.assertAlmostEqual(r["hotter"], hotter, delta=.1, msg=n)
            self.assertEqual(r["state"], state, n)
        shares = ask("[D.holes(400).share, D.holes(1450).share, D.holes(600, true).share, D.holes(1400, true).share]")
        for got, known in zip(shares, (.05312, .19256, .02520, .05879)): self.assertAlmostEqual(got, known, 5)

    def test_more_holes_never_feed_the_hum(self):
        one, two = ask("[false, true].map(s => Array.from({ length: 33 }, (_, i) => D.holes(i * 50, s)))")
        for a, b in zip(one, one[1:]): self.assertLess(b["growth"], a["growth"])
        for r, s in zip(one[1:], two[1:]):                    # the second sheet does more with less air
            self.assertLess(s["growth"], r["growth"])
            self.assertLess(s["share"], r["share"])


class Flutter(unittest.TestCase):
    def test_against_the_second_program(self):
        for n, offset, fade, per, state in ((5, 0, -.0792, .0824, "feeds"), (2, 0, -.0224, None, "feeds"), (9, 0, .0075, None, "edge"), (-6, 0, .3143, -.2697, "calms"), (5, .05, .1067, -.1012, "broken")):
            r = ask(f"D.flutter({n}, {offset})")
            self.assertAlmostEqual(r["fade"], fade, delta=.0005, msg=n)
            if per is not None: self.assertAlmostEqual(r["per"], per, delta=.0005, msg=n)
            self.assertEqual(r["state"], state, n)
        self.assertAlmostEqual(ask("D.flutter(5).twice"), 8.76, delta=.05)

    def test_the_air_feeds_a_few_patterns_only(self):
        waves, plain, unlike = ask("(all => [all, all.map(n => D.flutter(n)), all.map(n => D.flutter(n, .05))])(Array.from({ length: 26 }, (_, i) => i - 12))")
        self.assertEqual([n for n, r in zip(waves, plain) if r["state"] == "feeds"], list(range(2, 9)))
        self.assertEqual(min(zip((r["fade"] for r in plain), waves))[1], 5)
        self.assertAlmostEqual(min(r["fade"] for r in unlike), .0539, delta=.0005)
        fade = dict(zip(waves, (r["fade"] for r in unlike)))
        for n in range(1, 14): self.assertAlmostEqual(fade[n], fade[n - 13], 9)          # unlike neighbours tie two patterns together

    def test_the_wheel_has_as_many_blades_as_the_calculation(self):
        self.assertEqual(ask("D.FLUTTER.N"), int(re.search(r'= "flutter", (\d+),', (DOCS.parent / "scripts/blender/exhibit_flutter.py").read_text(encoding="utf-8")).group(1)))
        self.assertIn("around * 26.", (DOCS / "view.js").read_text(encoding="utf-8"))


class Rows(unittest.TestCase):
    def test_both_rows_against_their_own_best(self):
        for row, best in (("compressor", 4.25), ("turbine", 0)):
            self.assertAlmostEqual(ask(f"D.loss('{row}', {best})"), 1, 6)
            self.assertGreater(ask(f"Math.min(...Array.from({{ length: 241 }}, (_, i) => D.loss('{row}', -10 + i / 10)))"), .97)

    def test_the_turbine_row_forgives(self):
        self.assertTrue(ask("[-10, -5, 5, 10, 14].every(a => D.loss('turbine', a) < 1.25)"))
        self.assertGreater(ask("D.loss('compressor', 12)"), 3)
        self.assertEqual(ask("[0, 8, 13].map(a => D.shapes(a).state)"), ["right", "off", "stall"])


class Tip(unittest.TestCase):
    def test_the_published_example(self):
        cold, least, warm = ask("[D.tip(0), D.tip(10), D.tip(60)].map(r => r.gap)")
        self.assertAlmostEqual(cold, 4.4, 1)
        self.assertAlmostEqual(least, 1.0, 1)
        self.assertAlmostEqual(warm, 1.95, 1)

    def test_the_gap_lies_between_ring_and_blade(self):
        for hot in ("false", "true"):
            for r in ask(f"Array.from({{ length: 61 }}, (_, i) => D.tip(i, {hot}))"):
                self.assertAlmostEqual(4.4 + r["ring"] - r["blade"], r["gap"], 9)
                self.assertGreater(r["gap"], .2)

    def test_the_hot_start_is_the_tightest(self):
        cold, hot = ask("[false, true].map(h => Math.min(...Array.from({ length: 61 }, (_, i) => D.tip(i, h).gap)))")
        self.assertLess(hot, cold)


class Oil(unittest.TestCase):
    def test_film_and_heat_at_full_speed(self):
        f = ask("D.film(3000)")
        self.assertTrue(30 < f["thin"] < 45 and 100 < f["metal"] < 112, f)
        # what the oil carries away: litres a minute, density and heat capacity of warm turbine oil
        self.assertAlmostEqual(f["litres"] / 60 * .85 * 2 * f["warm"], f["kW"], delta=.05 * f["kW"])

    def test_lift_oil_is_needed_only_when_turning_slowly(self):
        self.assertTrue(ask("[0, 100, 400].every(n => D.film(n).thin < D.THIN)"))
        self.assertTrue(ask("[700, 1000, 3000].every(n => D.film(n).thin > D.THIN)"))
        thin = ask("[50, 100, 300, 1000, 3000].map(n => D.film(n).thin)")
        self.assertEqual(thin, sorted(thin))

    def test_thrust_pads_share_the_play(self):
        near, far, back = ask("[D.thrust(1).near, D.thrust(1).far, D.thrust(-.4).near]")
        self.assertAlmostEqual(near + far, 500)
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
        for name in sorted(p.stem for p in DOCS.glob("*.glb")):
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

    def test_every_state_has_its_sentence_in_both_languages(self):
        script = f"""
        const D = require({json.dumps(str(DOCS / "details.js"))}), W = new Function(require('fs').readFileSync({json.dumps(str(DOCS / "words.js"))}, 'utf8') + ';return TOPIC_WORDS')()
        const sweep = (lo, hi, f) => [...new Set(Array.from({{ length: 101 }}, (_, i) => [f(lo + (hi - lo) * i / 100, false), f(lo + (hi - lo) * i / 100, true)]).flat().map(r => r.state))]
        const reach = {{ swirl: Object.keys(D.SWIRL), mix: sweep(.2, 1.6, D.mix), hum: sweep(2, 8, D.hum), damp: sweep(0, 1600, D.holes), flutter: sweep(-12, 13, (n, unlike) => D.flutter(Math.round(n), unlike ? .05 : 0)), tip: sweep(0, 60, D.tip), shapes: sweep(-10, 14, D.shapes) }}
        console.log(JSON.stringify(Object.entries(reach).flatMap(([view, states]) => ['en', 'zh'].map(lang => [lang, view, states, Object.keys(W[lang][view].say)]))))"""
        for lang, view, reached, said in json.loads(subprocess.check_output(["node", "-e", script], text=True)):
            self.assertGreater(len(reached), 1, view)
            self.assertEqual(set(reached), set(said) - {"safe"}, f"{view}, {lang}")

    def test_every_view_has_a_place_words_and_a_drawing(self):
        script = f"""
        const read = f => require('fs').readFileSync({json.dumps(str(DOCS))} + '/' + f, 'utf8'), W = new Function(read('words.js') + ';return TOPIC_WORDS')(), code = read('topics.js')
        const PLACES = new Function('return ' + code.match(/PLACES = (\\{{.*\\}})/)[1])(), OLD = new Function('return ' + code.match(/OLD = (\\{{.*?\\}})/)[1])()
        const drawn = read('figures.js').match(/FOOT,\\n([^\\]]*?)pulls/)[1].match(/\\w+(?=[,:])/g)
        console.log(JSON.stringify([PLACES, OLD, Object.fromEntries(Object.entries(W).map(([l, w]) => [l, [Object.keys(w), Object.keys(w.places)]])), drawn]))"""
        places, old, words, drawn = json.loads(subprocess.check_output(["node", "-e", script.replace("\\\\", "\\")], text=True))
        views = [v for row in places.values() for v in row]
        self.assertEqual(len(views), len(set(views)))
        self.assertLessEqual(set(old.values()), set(views))
        for lang, (known, named) in words.items():
            self.assertEqual(named, list(places), lang)
            self.assertLessEqual(set(views), set(known), lang)
        self.assertLessEqual(set(views) - {"flow", "cycle"}, set(drawn))

    def test_more_swirl_brings_the_flame_closer(self):
        weak, strong, over = json.loads(subprocess.check_output(["node", "-e", f"const D = require({json.dumps(str(DOCS / 'details.js'))}); console.log(JSON.stringify(Object.values(D.SWIRL)))"], text=True))
        self.assertGreater(weak["tip"], .2)
        self.assertGreater(strong["tip"], over["tip"])
        self.assertLess(over["tip"], 0)                       # inside the burner
        self.assertEqual(weak["back"], 0)
        self.assertGreater(strong["back"], 0)
        self.assertLess((DOCS / "flame.webp").stat().st_size, 60_000)

    def test_the_drawing_flies_to_parts_that_exist(self):
        asked = set(re.findall(r"W \* \.2\d, '([a-z ]+)'\)|Stage\.focus\('([a-z ]+)'\)", (DOCS / "figures.js").read_text(encoding="utf-8")))
        asked = {a or b for a, b in asked}
        self.assertEqual(len(asked), 6)
        self.assertLessEqual(asked, self.kinds["oil"])


if __name__ == "__main__":
    unittest.main()
