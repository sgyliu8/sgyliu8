import re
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
        on, off = cycle.solve(True), cycle.solve(False)
        for name, text in READMES.items():
            for c in (on, off):
                self.assertIn(f"{c.work:.0f} kJ", text, name)
                self.assertIn(f"{c.efficiency:.0%}", text, name)
                for t in c.celsius().values():
                    self.assertIn(f"{t} °C", text, name)
            self.assertIn(f"{on.work / off.work - 1:.0%}", text, name)


class Readme(unittest.TestCase):
    def test_images_exist_and_have_alt_text(self):
        for name, text in READMES.items():
            for path in re.findall(re.escape(RAW) + r'([^"]+)', text):
                self.assertTrue((ROOT / path).is_file(), f"{name}: {path}")
            for tag in re.findall(r"<img[^>]*>", text):
                self.assertRegex(tag, r'alt="[^"]{10,}"')

    def test_relative_links_exist(self):
        for text in READMES.values():
            for path in re.findall(r"\]\((?!https?:)([^)#]+)\)", text):
                self.assertTrue((ROOT / path).exists(), path)

    def test_both_languages_link_to_the_same_places(self):
        def outside(text):
            text = re.sub(r"(?s)<!-- activity:start.*?activity:end -->", "", text)
            return sorted(u.replace("/zh/", "/") for u in re.findall(r"\]\((https?:[^)]+)\)", text))
        self.assertEqual(outside(READMES["README.md"]), outside(READMES["README.zh.md"]))


class Drawings(unittest.TestCase):
    def test_svgs_are_self_contained(self):
        files = sorted((ROOT / "assets").glob("*.svg"))
        self.assertEqual(len(files), 16)
        for f in files:
            text = f.read_text(encoding="utf-8")
            ET.fromstring(text)
            self.assertNotRegex(text, r"<(script|image|text|foreignObject)|@import|url\((?!#)")
            self.assertIn("prefers-reduced-motion", text)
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
