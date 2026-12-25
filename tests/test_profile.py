import json
import re
import struct
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import activity  # noqa: E402
import cycle  # noqa: E402
import shape  # noqa: E402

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

    def test_the_numbers_on_the_profile_page_are_what_the_page_shows_for_that_part(self):
        exits = dict(re.findall(r"(\w+): \[[\d.]+, [\d.]+, ([\d.]+), \{", (ROOT / "docs/stage.js").read_text(encoding="utf-8")))
        for name, text in READMES.items():
            for part, words, shown in re.findall(r"part=(\w+)\"><picture>.*?alt=\"([^\"]*?) (\d+) °C\"", text):
                there = self.node(f"(s => [E.partAt(s), Math.round(E.state(E.solve({{ratio: 30, fire: 1250, second: 1}}), s).C)])({exits[part]})")
                self.assertEqual(there, [part, int(shown)], f"{name}: {words}")
        self.assertEqual(len(exits), 7)

    def test_page_and_model_share_one_outline(self):
        self.assertEqual(self.node("[E.CASING, E.HUB]"), [[list(k) for k in shape.CASING], [list(k) for k in shape.HUB]])
        for i in range(0, 101, 5):
            self.assertAlmostEqual(self.node(f"E.casing({i / 100})"), shape.casing(i / 100), places=9)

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
                             {"(max-width: 500px)", "(prefers-reduced-motion: reduce)", "(max-width: 500px) and (prefers-reduced-motion: reduce)"}, name)

    def test_the_page_stays_short(self):
        for name, text in READMES.items():
            seen = re.sub(r"(?s)<!--.*?-->|<[^>]*>|\]\([^)]*\)", " ", text)
            self.assertLess(len(re.findall(r"[A-Za-z][\w'-]*|[\u4e00-\u9fff]", seen)), 180, name)

    def test_every_part_opens_in_the_model(self):
        tags = re.search(r"(?s)const TAGS = \{(.*?)\n  \}", (ROOT / "docs/stage.js").read_text(encoding="utf-8")).group(1)
        for name, text in READMES.items():
            parts = re.findall(r"&amp;part=(\w+)", text)
            self.assertEqual(len(parts), 6, name)
            for part in parts:
                self.assertIn(part + ":", tags)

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
        for f in sorted((ROOT / "assets").glob("*.svg")):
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
            if name.endswith(".svg"):
                self.assertIn("prefers-color-scheme:dark", (ROOT / "assets" / name).read_text(encoding="utf-8"), name)

    def test_the_rendered_engine_is_light_enough_and_clear_behind(self):
        for f in (ROOT / "assets").glob("*.webp"):
            head = f.read_bytes()[:40]
            self.assertEqual((head[:4], head[8:16]), (b"RIFF", b"WEBPVP8X"), f.name)
            self.assertTrue(head[20] & 0x10, f"{f.name} has no transparency")
            self.assertEqual(bool(head[20] & 2), not f.stem.endswith("still"), f"{f.name}: only the still pictures stand still")
            self.assertLess(f.stat().st_size, 1_600_000, f.name)


class Model(unittest.TestCase):
    """docs/engine.glb is what scripts/blender exports: each part once, with the angles at which it stands."""
    @classmethod
    def setUpClass(cls):
        data = (ROOT / "docs/engine.glb").read_bytes()
        size, kind = struct.unpack("<II", data[12:20])
        cls.size, cls.model = len(data), json.loads(data[20:20 + size])
        cls.parts = [n for n in cls.model["nodes"] if "part" in n.get("extras", {})]

    def test_it_is_small_and_complete(self):
        self.assertLess(self.size, 2_500_000)
        self.assertEqual({n["extras"]["part"] for n in self.parts}, {"rotor", "casing.top", "casing.low"})
        self.assertTrue(all(n["extras"].get("kind") for n in self.parts), "a part without a name")
        for name in ("flame1", "flame2"):
            self.assertTrue(any(n["name"].startswith(name) for n in self.parts), name)
        self.assertTrue(any(m["name"].startswith("gas") for m in self.model["materials"]))

    def test_the_page_can_name_every_part(self):
        code = (ROOT / "docs/stage.js").read_text(encoding="utf-8")
        kinds = re.findall(r"kinds: \{(.*?)\}", code, re.S)
        self.assertEqual(len(kinds), 2)
        for words in kinds:
            known = {a or b for a, b in re.findall(r"(?:'([^']+)'|(\b[a-z]+)): '", words)}
            self.assertEqual({n["extras"]["kind"] for n in self.parts} - known, set())


def commit(message, name="Yang", login="sgyliu8", date="2026-12-07"):
    return {"author": {"login": login}, "commit": {"message": message, "author": {"name": name, "date": date + "T23:04:35Z"}}}


class Activity(unittest.TestCase):
    def test_skips_merges_and_bots(self):
        found = activity.newest([commit("Merge pull request #1", date="2026-12-09"), commit("Bump x", "dependabot[bot]", date="2026-12-08"),
                                 commit("fix: real work")])
        self.assertEqual(found, "2026-12-07")
        self.assertIsNone(activity.newest([]))

    def test_only_the_newest_date_is_shown(self):
        dates = ["2026-09-12", "2026-12-07"]
        self.assertEqual(activity.render(dates, "en"), "<sub>Last updated 7 December 2026.</sub>")
        self.assertEqual(activity.render(dates, "zh"), "<sub>最近更新：2026 年 12 月 7 日。</sub>")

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
