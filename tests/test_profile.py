import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import activity  # noqa: E402
import cycle  # noqa: E402

READMES = {n: (ROOT / n).read_text(encoding="utf-8") for n in ("README.md", "README.zh.md")}
RAW = "https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/"


class Cycle(unittest.TestCase):
    def test_energy_balance(self):
        for lit in (True, False):
            c = cycle.solve(lit)
            rejected = cycle.CP_GAS * (c.lp_turbine - c.compressor) + cycle.CP_AIR * (c.compressor - c.inlet)
            self.assertAlmostEqual(c.heat - c.work, rejected, places=6)

    def test_second_burner_adds_work_and_exhaust_heat(self):
        on, off = cycle.solve(True), cycle.solve(False)
        self.assertGreater(on.work, off.work)
        self.assertGreater(on.lp_turbine, off.lp_turbine)
        self.assertEqual(on.hp_turbine, off.hp_turbine)

    def test_readmes_quote_the_calculation(self):
        for name, text in READMES.items():
            for t in cycle.solve().celsius().values():
                self.assertIn(f"{t} °C", text, name)


class Page(unittest.TestCase):
    def node(self, code):
        script = f"const E = require({json.dumps(str(ROOT / 'docs' / 'engine.js'))}); console.log(JSON.stringify({code}))"
        return json.loads(subprocess.check_output(["node", "-e", script], text=True))

    def test_page_and_drawing_share_one_calculation(self):
        for second, lit in ((1, True), (0, False)):
            js = self.node(f"E.solve({{ratio: 30, fire: 1250, second: {second}}})")
            py = cycle.solve(lit)
            for a, b in zip(js["t"], vars(py).values()):
                self.assertAlmostEqual(a, b, places=6)
            self.assertAlmostEqual(js["work"], py.work, places=6)
            self.assertAlmostEqual(js["efficiency"], py.efficiency, places=9)

    def test_gas_state_is_continuous_and_returns_to_ambient_pressure(self):
        worst = self.node("""[10, 25, 40].flatMap(ratio => [1000, 1250, 1500].flatMap(fire => [0, 1].map(second => {
            const c = E.solve({ratio, fire, second}); let jump = 0
            for (let i = 1; i <= 5000; i++) {
              const a = E.state(c, (i - 1) / 5000), b = E.state(c, i / 5000)
              jump = Math.max(jump, Math.abs(a.T - b.T) / 10, Math.abs(a.p - b.p), Math.abs(a.s - b.s) * 50)
            }
            return [jump, E.state(c, 1).p, c.work]
        })))""")
        for jump, outlet, work in worst:
            self.assertLess(jump, 0.6)
            self.assertAlmostEqual(outlet, 1.013, places=6)
            self.assertGreater(work, 0)

    def test_page_has_both_languages(self):
        page = (ROOT / "docs" / "page.js").read_text(encoding="utf-8")
        en, zh = re.search(r"en: \{(.*?)\n  \},\n  zh: \{(.*?)\n  \}\n\}", page, re.S).groups()
        keys = lambda t: set(re.findall(r"(?:^|[\s{])(\w+): (?=['({d])", t))
        self.assertEqual(keys(en), keys(zh))
        for key in re.findall(r'data-t="(\w+)"', (ROOT / "docs" / "index.html").read_text(encoding="utf-8")):
            self.assertIn(key, keys(en))


class Readme(unittest.TestCase):
    def test_images_exist_and_have_alt_text(self):
        for name, text in READMES.items():
            for path in re.findall(re.escape(RAW) + r'([^"]+)', text):
                self.assertTrue((ROOT / path).is_file(), f"{name}: {path}")
            for tag in re.findall(r"<img[^>]*>", text):
                self.assertRegex(tag, r'alt="[^"]{10,}"')

    def test_every_picture_leads_somewhere_useful(self):
        """GitHub links a bare image to its own file, which is a dead end."""
        for name, text in READMES.items():
            outside = re.sub(r"(?s)<a href=.*?</a>", "", text)
            self.assertNotIn("<img", outside, name)

    def test_one_light_is_open_at_a_time(self):
        for text in READMES.values():
            self.assertEqual(text.count('<details name="light"'), 4)
            self.assertEqual(text.count('<details name="light" open>'), 1)

    def test_relative_links_exist(self):
        for text in READMES.values():
            for path in re.findall(r"\]\((?!https?:)([^)#]+)\)", text):
                self.assertTrue((ROOT / path).exists(), path)

    def test_both_languages_link_to_the_same_places(self):
        def outside(text):
            text = re.sub(r"(?s)<!-- activity:start.*?activity:end -->", "", text)
            links = re.findall(r'\]\((https?:[^)]+)\)|<a href="([^"]+)"', text)
            return sorted((a or b).replace("/zh/", "/").replace("lang=zh", "lang=en") for a, b in links)
        self.assertEqual(outside(READMES["README.md"]), outside(READMES["README.zh.md"]))


class Drawings(unittest.TestCase):
    def test_svgs_are_self_contained(self):
        files = sorted((ROOT / "assets").glob("*.svg"))
        self.assertEqual(len(files), 32)
        for f in files:
            text = f.read_text(encoding="utf-8")
            ET.fromstring(text)
            self.assertIsNone(re.search(r"<(script|image|text|foreignObject)|@import|url\((?!#)", text), f.name)
            if "animation:" in text:
                self.assertTrue("prefers-reduced-motion" in text, f.name)
            self.assertLess(len(text.encode()), 120_000, f.name)


def commit(message, name="Yang", login="sgyliu8"):
    return {"html_url": "https://example.org/c", "author": {"login": login},
            "commit": {"message": message, "author": {"name": name, "date": "2026-12-07T23:04:35Z"}}}


class Activity(unittest.TestCase):
    def test_skips_merges_and_bots(self):
        found = activity.newest([commit("Merge pull request #1"), commit("Bump x", "dependabot[bot]"),
                                 commit("fix: real work\n\nbody")])
        self.assertEqual(found["title"], "fix: real work")
        self.assertEqual(found["date"], "2026-12-07")
        self.assertIsNone(activity.newest([]))

    def test_commit_titles_cannot_inject_markup(self):
        out = activity.escape("fix(ui): <img src=x> [a](b) @someone")
        self.assertTrue(out.startswith("\\<img"))
        self.assertNotRegex(out, r"(?<!\\)[<\[\]]")
        self.assertNotIn("@someone", out)

    def test_render_newest_first_and_stable(self):
        row = {"title": "a", "url": "https://example.org"}
        rows = {"Hyper": {**row, "date": "2026-09-12"}, "sgyliu8.github.io": {**row, "date": "2026-12-07"}}
        body = activity.render(rows, "en")
        self.assertEqual(body.split("\n"), ["- [Website](https://sgyliu8.github.io/): 7 December 2026",
                                            "- HyperLab: [A](https://example.org), 12 September 2026"])

    def test_website_commit_titles_are_never_shown(self):
        row = {"title": "private words", "url": "https://example.org/secret", "date": "2026-12-07"}
        for lang in ("en", "zh"):
            body = activity.render({"sgyliu8.github.io": row}, lang)
            self.assertNotIn("private words", body)
            self.assertNotIn("secret", body)

    def test_replace_is_stable(self):
        body = "- new"
        text = f"x\n{activity.START}\nold\n{activity.END}\ny"
        once = activity.replace(text, body)
        self.assertEqual(once, activity.replace(once, body))
        self.assertTrue(once.startswith("x\n") and once.endswith("\ny"))

    def test_missing_markers_fail(self):
        with self.assertRaises(ValueError):
            activity.replace("nothing here", "body")


if __name__ == "__main__":
    unittest.main()
