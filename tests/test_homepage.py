# © 2026–2027 刘杨 Yang Liu · github.com/sgyliu8 · All rights reserved, terms: https://github.com/sgyliu8/sgyliu8/blob/main/LICENSE.md
"""The homepage: links, pictures and texts. Needs nothing but the published files."""
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import activity  # noqa: E402

READMES = {n: (ROOT / n).read_text(encoding="utf-8") for n in ("README.md", "README.zh.md")}
RAW = "https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/"


def commit(message, name="Yang", login="sgyliu8", date="2026-12-07"):
    return {"author": {"login": login}, "commit": {"message": message, "author": {"name": name, "date": date + "T23:04:35Z"}}}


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
                             {"(max-width: 500px)", "(max-width: 500px), (min-width: 768px) and (max-width: 900px)", "(prefers-reduced-motion: reduce)", "(max-width: 500px) and (prefers-reduced-motion: reduce)"}, name)

    def test_the_page_stays_short(self):
        """Chinese needs about 1.5 characters for a word."""
        for (name, text), most in zip(READMES.items(), (150, 210)):
            seen = re.sub(r"(?s)<!--.*?-->|<[^>]*>|\]\([^)]*\)", " ", text)
            self.assertLess(len(re.findall(r"[A-Za-z][\w'-]*|[\u4e00-\u9fff]", seen)), most, name)

    def test_chinese_links_open_chinese_pages(self):
        links = re.findall(r'(https://sgyliu8\.github\.io/[^")\s]*)', READMES["README.zh.md"])
        self.assertGreater(len(links), 8)
        for link in links:
            self.assertRegex(link, r"/zh/|lang=zh")

    def test_relative_links_exist(self):
        for text in READMES.values():
            for path in re.findall(r'(?:\]\(|href=")(?!https?:)([^)"#]+)', text):
                self.assertTrue((ROOT / path).exists(), path)

    def test_both_languages_link_to_the_same_places(self):
        same = {"LICENSE.md#%E4%BD%BF%E7%94%A8%E6%9D%A1%E6%AC%BE": "LICENSE.md", "?lang=zh": "", "lang=zh": "lang=en", ".io/zh/": ".io/", "CN205872433U/zh": "CN205872433U/en",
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

    def test_every_drawing_is_used(self):
        used = {path for text in READMES.values() for path in re.findall(re.escape(RAW) + r"assets/([^\"]+)", text)}
        self.assertEqual(used, {f.name for f in (ROOT / "assets").iterdir()})

    def test_drawings_look_right_on_every_page_colour(self):
        """Safari does not tell a drawing that the page is dark. So none asks: each word stands on its own ground, and the rest is clear."""
        for f in (ROOT / "assets").glob("*.svg"):
            drawing = f.read_text(encoding="utf-8"); wide, high = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', drawing).groups()
            self.assertNotIn("prefers-color-scheme", drawing, f.name)
            self.assertNotRegex(drawing, rf'<rect width="{wide}" height="{high}"', f"{f.name} fills the whole picture")

    def test_the_rendered_engine_is_light_enough_and_clear_behind(self):
        for f in (ROOT / "assets").glob("*.webp"):
            head = f.read_bytes()[:40]
            self.assertEqual((head[:4], head[8:16]), (b"RIFF", b"WEBPVP8X"), f.name)
            self.assertTrue(head[20] & 0x10, f"{f.name} has no transparency")
            self.assertEqual(bool(head[20] & 2), not f.stem.endswith("still"), f"{f.name}: only the still pictures stand still")
            self.assertLess(f.stat().st_size, 1_600_000, f.name)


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
