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


class Readme(unittest.TestCase):
    def test_images_exist_and_have_alt_text(self):
        for name, text in READMES.items():
            for path in re.findall(re.escape(RAW) + r'([^"]+)', text):
                self.assertTrue((ROOT / path).is_file(), f"{name}: {path}")
            for tag in re.findall(r"<img[^>]*>", text):
                self.assertRegex(tag, r'alt="[^"]{5,}"')

    def test_every_picture_leads_somewhere_useful(self):
        """GitHub links a bare image to its own file, which is a dead end. A picture inside a summary is safe."""
        for name, text in READMES.items():
            outside = re.sub(r"(?s)<a href=.*?</a>|<summary><picture>.*?</picture></summary>", "", text)
            self.assertNotIn("<img", outside, name)

    def test_the_theme_is_never_chosen_in_a_source(self):
        """GitHub rewrites such sources for visitors with a fixed theme, and then shows the phone drawings on a computer."""
        for name, text in READMES.items():
            self.assertNotIn("prefers-color-scheme", text, name)
            self.assertEqual(set(re.findall(r'<source media="([^"]*)"', text)), 
                             {f"(max-width: {px}px)" for px in (500, 900, 1100)}, name)

    def test_the_rotor_is_small_and_has_real_normals(self):
        for name, text in READMES.items():
            stl = re.search(r"(?s)<!-- rotor:start -->\s*```stl\n(.*?)\n```\s*<!-- rotor:end -->", text).group(1)
            self.assertLess(len(stl), 120_000, name)
            self.assertEqual(stl.count("facet normal"), stl.count("endfacet"))
            self.assertNotIn("facet normal 0 0 0", stl)
            points = [[float(x) for x in p.split()] for p in re.findall(r"vertex (.*)", stl)]
            volume = sum(a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])
                         for a, b, c in zip(points[::3], points[1::3], points[2::3])) / 6
            self.assertGreater(volume, 0, "the drum is inside out")

    def test_chinese_links_open_chinese_pages(self):
        links = re.findall(r'(https://sgyliu8\.github\.io/[^")\s]*)', READMES["README.zh.md"])
        self.assertGreater(len(links), 8)
        for link in links:
            self.assertRegex(link, r"/zh/|lang=zh")

    def test_relative_links_exist(self):
        for text in READMES.values():
            for path in re.findall(r"\]\((?!https?:)([^)#]+)\)", text):
                self.assertTrue((ROOT / path).exists(), path)

    def test_both_languages_link_to_the_same_places(self):
        same = {"?lang=zh": "", "lang=zh": "lang=en", ".io/zh/": ".io/", "CN205872433U/zh": "CN205872433U/en",
                "LeRobot#%E7%8E%B0%E5%9C%A8%E8%B5%B0%E5%88%B0%E4%BA%86%E5%93%AA%E4%B8%80%E6%AD%A5": "LeRobot/blob/main/README.en.md#what-has-actually-been-verified"}

        def plain(link):
            for chinese, english in same.items():
                link = link.replace(chinese, english)
            return link

        def outside(text):
            text = re.sub(r"(?s)<!-- activity:start.*?activity:end -->", "", text)
            text = text.replace("[English](https://github.com/sgyliu8)", "")
            links = re.findall(r'\]\((https?:[^)]+)\)|<a href="([^"]+)"', text)
            return sorted(plain(a or b) for a, b in links)
        self.assertEqual(outside(READMES["README.md"]), outside(READMES["README.zh.md"]))


class Drawings(unittest.TestCase):
    def test_svgs_are_self_contained(self):
        for f in sorted((ROOT / "assets").iterdir()):
            text = f.read_text(encoding="utf-8")
            ET.fromstring(text)
            self.assertIsNone(re.search(r"<(script|text|foreignObject)|@import|url\((?!#)|href=\"(?!#|data:image/(webp|png);)", text), f.name)
            if "animation:" in text:
                self.assertIn("prefers-reduced-motion:no-preference", text, f.name)
            self.assertLess(len(text.encode()), 150_000, f.name)

    def test_every_drawing_is_used_and_serves_both_themes(self):
        used = {path for text in READMES.values() for path in re.findall(re.escape(RAW) + r"assets/([^\"]+)", text)}
        self.assertEqual(used, {f.name for f in (ROOT / "assets").iterdir()})
        for name in used:
            text = (ROOT / "assets" / name).read_text(encoding="utf-8")
            if not name.startswith(("light-", "scratch-")):         # a photograph is dark in both themes
                self.assertIn("prefers-color-scheme:dark", text, name)


def commit(message, name="Yang", login="sgyliu8", date="2026-12-07"):
    return {"author": {"login": login}, "commit": {"message": message, "author": {"name": name, "date": date + "T23:04:35Z"}}}


class Activity(unittest.TestCase):
    def test_skips_merges_and_bots(self):
        found = activity.newest([commit("Merge pull request #1", date="2026-12-09"), commit("Bump x", "dependabot[bot]", date="2026-12-08"),
                                 commit("fix: real work")])
        self.assertEqual(found, "2026-12-07")
        self.assertIsNone(activity.newest([]))

    def test_one_line_newest_first(self):
        dates = {"Hyper": "2026-09-12", "sgyliu8.github.io": "2026-12-07"}
        self.assertEqual(activity.render(dates, "en"), "Last updated: website 7 December 2026, HyperLab 12 September 2026.")
        self.assertEqual(activity.render(dates, "zh"), "最近更新：网站 2026 年 12 月 7 日，HyperLab 2026 年 9 月 12 日。")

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
